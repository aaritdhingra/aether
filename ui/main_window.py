import os
import sys
import random

from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                              QLabel, QPushButton, QCheckBox, QFrame, QApplication)
from PyQt6.QtCore import Qt, QTimer, QThread
from PyQt6.QtGui import QIcon

from ui.styles import MAIN_STYLE, COLORS
from ui.orb_widget import OrbWidget
from ui.side_panels import LeftPanel, RightPanel
from ui.conversation_log import ConversationLog
from ui.corner_dots import CornerDots
from ui.bg_widget import GlowBackground
from ui.holo_panel import HoloFrame
from ui.settings_window import SettingsWindow
from ui.hud_icons import (ProtocolIconButton, MicIconButton,
                          SettingsIconButton, ScreenshotIconButton)

from core.system_monitor import SystemMonitor
from core.brain import Brain
from core.worker import BrainWorker, VoiceListenWorker, VoiceSpeakWorker, WakeWordWorker
from core.voice import Voice
from core.settings import load_settings, get_theme, get_welcome_message, get_welcome_message
from core.protocols import (match_protocol, execute_protocol_async,
                             run_startup_protocols, HotkeyManager, ScheduleManager)
from core.sounds import SoundManager
from core.screenshot import ScreenshotManager, is_screenshot_command


STATUS_STYLES = {
    "STANDBY":   {"color": "#c084fc", "icon": "●"},
    "LISTENING": {"color": "#4ade80", "icon": "◉"},
    "THINKING":  {"color": "#fbbf24", "icon": "◆"},
    "SPEAKING":  {"color": "#ec4899", "icon": "♪"},
    "AWAITING":  {"color": "#22d3ee", "icon": "◎"},
}

STOP_WORDS = [
    'stop', 'stop it', 'shut up', 'quiet', 'be quiet',
    'chup', 'chup ho ja', 'bas', 'enough', 'nevermind',
    'never mind', 'cancel', 'forget it', 'leave it',
    'thanks', 'thank you', 'thats all', "that's all",
    'ok bye', 'bye', 'no thanks', 'no thank you',
    'kuch nahi', 'nothing', 'no', 'nope', 'na',
    'dismiss', 'goodbye', 'sleep', 'go away',
]


def is_stop_word(text):
    t = text.lower().strip().rstrip('.!?,')
    if t in STOP_WORDS:
        return True
    if len(t.split()) <= 3:
        for sw in STOP_WORDS:
            if sw in t:
                return True
    return False


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("A.E.T.H.E.R")
        self.setStyleSheet(MAIN_STYLE)

        icon_path = os.path.abspath("icon.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.app_settings = load_settings()

        screen = QApplication.primaryScreen().availableGeometry()
        screen_w = screen.width()
        screen_h = screen.height()
        window_mode = self.app_settings.get('window_mode', 'centered')

        if window_mode == 'fullscreen':
            self.resize(screen_w, screen_h)
            self.move(screen.x(), screen.y())
        elif window_mode == 'maximized':
            win_w = int(screen_w * 0.95)
            win_h = int(screen_h * 0.95)
            self.resize(win_w, win_h)
            self.move(screen.x() + (screen_w - win_w) // 2,
                     screen.y() + (screen_h - win_h) // 2)
        else:
            win_w = int(screen_w * 0.92)
            win_h = int(screen_h * 0.92)
            self.resize(win_w, win_h)
            center_x = screen.x() + (screen_w - win_w) // 2
            center_y = screen.y() + (screen_h - win_h) // 2
            self.move(center_x, center_y)

        self.settings_window = None
        self.protocols_window = None
        self.screenshots_window = None

        self.monitor = SystemMonitor()

        self.sounds = SoundManager(
            enabled_sounds=self.app_settings.get('sounds_enabled', {}),
            master_volume=self.app_settings.get('sounds_master', True)
        )

        ss_folder = self.app_settings.get('screenshot_folder', '') or None
        self.screenshot_mgr = ScreenshotManager(save_folder=ss_folder)

        model = self.app_settings.get('ai_model', 'qwen2.5:3b')
        self.brain = Brain(model=model)
        self.thread = None
        self.worker = None

        try:
            gender = self.app_settings.get('voice_gender', 'male')
            language = self.app_settings.get('voice_language', 'english')
            self.voice = Voice(gender=gender, language=language)
            self.voice_ready = True
            print(f"[Voice] Engine ready · mic: {self.voice.mic_name}")
        except Exception as e:
            self.voice = None
            self.voice_ready = False
            print(f"[Voice] Init failed: {e}")

        self.listen_thread = None
        self.listen_worker = None
        self.speak_thread = None
        self.speak_worker = None
        self.wake_thread = None
        self.wake_worker = None
        self.auto_listen_active = False
        self._listening_for_command = False
        self._listening_for_answer = False
        self._conversation_active = False
        self._active_threads = []

        log_cb = lambda msg: self.log.add_entry("PROTO", msg)
        self.hotkey_mgr = HotkeyManager(
            voice_engine=self.voice if self.voice_ready else None,
            log_callback=log_cb
        )
        self.schedule_mgr = ScheduleManager(
            voice_engine=self.voice if self.voice_ready else None,
            log_callback=log_cb
        )

        central = GlowBackground()
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)

        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(14, 14, 14, 14)
        main_layout.setSpacing(10)

        top_frame = HoloFrame(accent="purple")
        top_frame.setObjectName("glassPanelTop")
        top_frame.setFixedHeight(66)
        top_layout = QHBoxLayout(top_frame)
        top_layout.setContentsMargins(22, 8, 18, 8)
        self._build_topbar(top_layout)
        main_layout.addWidget(top_frame)

        middle = QHBoxLayout()
        middle.setSpacing(10)

        self.left_panel = LeftPanel()
        self.right_panel = RightPanel()

        center_frame = HoloFrame(accent="cyan")
        center_frame.setObjectName("glassPanel")
        center_layout = QVBoxLayout(center_frame)
        center_layout.setContentsMargins(20, 14, 20, 18)
        center_layout.setSpacing(4)

        center_top = QHBoxLayout()
        center_top.addStretch()
        center_top.addWidget(CornerDots())
        center_layout.addLayout(center_top)

        self.orb = OrbWidget()
        center_layout.addStretch()
        center_layout.addWidget(self.orb, alignment=Qt.AlignmentFlag.AlignCenter)

        self.status_label = QLabel("STANDBY")
        self.status_label.setObjectName("orbStatus")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_layout.addSpacing(6)
        center_layout.addWidget(self.status_label)
        center_layout.addStretch()

        middle.addWidget(self.left_panel)
        middle.addWidget(center_frame, 1)
        middle.addWidget(self.right_panel)
        main_layout.addLayout(middle, 2)

        self.log = ConversationLog()
        self.log.connect_window(self)
        self.log.message_sent.connect(self._on_user_message)
        main_layout.addWidget(self.log)

        # Welcome message based on personality mode
        intro_enabled = self.app_settings.get('intro_enabled', True)
        intro_line = self.app_settings.get('intro_line', '')
        mode = self.app_settings.get('personality_mode', 'formal')
        title = self.app_settings.get('user_title', 'sir')

        if intro_enabled and intro_line:
            welcome_msg = intro_line
        elif intro_enabled:
            welcome_msg = get_welcome_message(mode, title)
        else:
            welcome_msg = None

        if welcome_msg:
            self.log.add_entry("AETHER", welcome_msg)

        self.log.add_entry("SYS", f"Reasoning core: ollama:{self.brain.model} · LIVE")
        self.log.add_entry("SYS", f"Mode: {mode.upper()}")
        if self.voice_ready:
            self.log.add_entry("SYS", f"🎙 Voice ready · mic: {self.voice.mic_name}")
        else:
            self.log.add_entry("SYS", "⚠ Voice engine offline.")

        self.sounds.play_chime('startup')

        if self.voice_ready and welcome_msg and intro_enabled:
            QTimer.singleShot(1500, lambda: self._speak(welcome_msg))

        self.hotkey_mgr.register_all()
        self.schedule_mgr.register_all()
        self.schedule_mgr.start()

        QTimer.singleShot(
            2500,
            lambda: run_startup_protocols(
                voice_engine=self.voice if self.voice_ready else None,
                log_callback=lambda msg: self.log.add_entry("PROTO", msg)
            )
        )

        self._apply_settings_on_startup()
        self._set_status("STANDBY")

        if self.app_settings.get('auto_listen', False) and self.voice_ready:
            QTimer.singleShot(7000, self._enable_auto_listen_silently)

        self.sys_timer = QTimer()
        self.sys_timer.timeout.connect(self.update_system)
        self.sys_timer.start(1500)

        self.context_timer = QTimer()
        self.context_timer.timeout.connect(self._refresh_neural_context)
        self.context_timer.start(2000)
        self._refresh_neural_context()

    def _enable_auto_listen_silently(self):
        self.auto_listen.blockSignals(True)
        self.auto_listen.setChecked(True)
        self.auto_listen.blockSignals(False)
        self._start_auto_listen()

    def _build_topbar(self, bar):
        diamond = QLabel("◆")
        diamond.setStyleSheet(f"color: {COLORS['pink']}; font-size: 26px;")
        diamond.setFixedWidth(32)

        logo_box = QVBoxLayout()
        logo_box.setSpacing(0)
        logo_box.setContentsMargins(0, 0, 0, 0)
        title = QLabel("A.E.T.H.E.R")
        title.setObjectName("title")
        sub = QLabel("◇  shadow protocol active")
        sub.setObjectName("subtitle")
        logo_box.addWidget(title)
        logo_box.addWidget(sub)

        bar.addWidget(diamond)
        bar.addSpacing(8)
        bar.addLayout(logo_box)
        bar.addStretch()

        self.status_pill = QLabel("●  STANDBY")
        self.status_pill.setObjectName("statusPill")
        bar.addWidget(self.status_pill)
        bar.addSpacing(16)

        self.auto_listen = QCheckBox("Auto Listen")
        self.auto_listen.stateChanged.connect(self._on_auto_listen_toggle)
        bar.addWidget(self.auto_listen)
        bar.addSpacing(12)

        self.mic_btn = MicIconButton()
        self.mic_btn.setToolTip("Click to speak")
        self.mic_btn.clicked.connect(self._on_mic_clicked)
        bar.addWidget(self.mic_btn)

        self.screenshot_btn = ScreenshotIconButton()
        self.screenshot_btn.setToolTip("Screenshots")
        self.screenshot_btn.clicked.connect(self._open_screenshots)
        bar.addWidget(self.screenshot_btn)

        self.proto_btn = ProtocolIconButton()
        self.proto_btn.setToolTip("Protocols")
        self.proto_btn.clicked.connect(self._open_protocols)
        bar.addWidget(self.proto_btn)

        self.settings_btn = SettingsIconButton()
        self.settings_btn.setToolTip("Settings")
        self.settings_btn.clicked.connect(self._open_settings)
        bar.addWidget(self.settings_btn)

        bar.addSpacing(12)
        bar.addWidget(CornerDots())
        
    def _on_user_message(self, text):
        self.sounds.play('send')

        if is_stop_word(text) and self._conversation_active:
            self.log.add_entry("USER", text)
            self.log.add_entry("AETHER", "Understood.")
            self._conversation_active = False
            self._listening_for_answer = False
            self._set_status("AWAITING" if self.auto_listen_active else "STANDBY")
            return

        from core.filters import check_admin_command
        handled, msg = check_admin_command(text)
        if handled:
            self.log.add_entry("SYS", msg)
            return

        if is_screenshot_command(text):
            self.log.add_entry("SYS", "📸 Screenshot command detected")
            self._take_screenshot_via_command()
            return

        if not hasattr(self, 'commands'):
            from core.commands import Commands
            self.commands = Commands(self.brain, self.log)

        if self.commands.is_command(text):
            reply = self.commands.handle(text)
            self.log.add_entry("SYS", reply)
            return

        self._send_to_brain(text)

    def _send_to_brain(self, text):
        proto = match_protocol(text)
        if proto:
            self.log.add_entry("SYS", f"⚡ Protocol matched: {proto['name']}")
            self.sounds.play('protocol')
            try:
                from core.memory import log_action
                log_action(f"Protocol: {proto['name']}")
            except:
                pass
            execute_protocol_async(
                proto,
                voice_engine=self.voice if self.voice_ready else None,
                log_callback=lambda msg: self.log.add_entry("PROTO", msg)
            )
            self._set_status("STANDBY")
            return

        self._set_status("THINKING")
        self.log.input_box.setEnabled(False)
        self.log.send_btn.setEnabled(False)

        thread = QThread()
        worker = BrainWorker(self.brain, text)
        worker.moveToThread(thread)
        thread.started.connect(worker.run)
        worker.finished.connect(self._on_brain_reply)
        worker.error.connect(self._on_brain_error)
        worker.finished.connect(thread.quit)
        worker.error.connect(thread.quit)
        thread.finished.connect(lambda: self._cleanup_thread(thread, worker))

        self._active_threads.append((thread, worker))
        self.thread = thread
        self.worker = worker
        thread.start()

    def _cleanup_thread(self, thread, worker):
        try:
            worker.deleteLater()
        except:
            pass
        try:
            thread.deleteLater()
        except:
            pass
        try:
            self._active_threads.remove((thread, worker))
        except:
            pass

    def _on_brain_reply(self, reply):
        self.log.add_entry("AETHER", reply)
        self.sounds.play('reply')
        self.log.input_box.setEnabled(True)
        self.log.send_btn.setEnabled(True)
        self.log.input_box.setFocus()

        try:
            from core.memory import log_action
            log_action(f"Replied: {reply[:50]}")
        except:
            pass

        self._speak(reply)

        ends_with_question = reply.strip().endswith('?')
        is_real_question = len(reply.split()) > 3

        if ends_with_question and is_real_question and self.voice_ready:
            self._conversation_active = True
            estimated_speak_time = max(2, len(reply.split()) * 0.4)
            delay_ms = int((estimated_speak_time + 1.5) * 1000)
            QTimer.singleShot(delay_ms, self._auto_listen_for_answer)
        else:
            self._conversation_active = False

    def _auto_listen_for_answer(self):
        if not self.voice_ready:
            return
        if not self._conversation_active:
            return
        if self.auto_listen_active and self._listening_for_command:
            return
        if self.voice.is_listening:
            return

        self._kill_listen_thread()

        self._listening_for_answer = True
        self._set_status("LISTENING")
        self.sounds.play('listen')
        self.mic_btn.setEnabled(False)
        self.log.add_entry("MIC", "🎙 Waiting for your answer... (say 'stop' to dismiss)")

        self.listen_thread = QThread()
        self.listen_worker = VoiceListenWorker(self.voice)
        self.listen_worker.moveToThread(self.listen_thread)

        self.listen_thread.started.connect(self.listen_worker.run)
        self.listen_worker.heard.connect(self._on_answer_heard)
        self.listen_worker.no_speech.connect(self._on_answer_no_speech)
        self.listen_worker.error.connect(self._on_answer_error)
        self.listen_worker.stopped.connect(self.listen_thread.quit)

        self.listen_thread.start()

    def _on_answer_heard(self, text):
        self._listening_for_answer = False
        self.mic_btn.setEnabled(True)
        self.log.add_entry("USER", text + "  🎙")

        if is_stop_word(text):
            self.log.add_entry("AETHER", "Understood.")
            self._conversation_active = False
            self._set_status("AWAITING" if self.auto_listen_active else "STANDBY")
            return

        self._send_to_brain(text)

    def _on_answer_no_speech(self):
        self._listening_for_answer = False
        self.mic_btn.setEnabled(True)
        self.log.add_entry("SYS", "🔇 No answer heard.")
        self._conversation_active = False
        self._set_status("AWAITING" if self.auto_listen_active else "STANDBY")

    def _on_answer_error(self, err):
        self._listening_for_answer = False
        self.mic_btn.setEnabled(True)
        self._conversation_active = False
        self._set_status("AWAITING" if self.auto_listen_active else "STANDBY")
        self.log.add_entry("SYS", f"⚠ {err}")

    def _on_brain_error(self, err):
        self.log.add_entry("SYS", f"⚠ Brain error: {err}")
        self.sounds.play_chime('error')
        self._set_status("STANDBY")
        self.log.input_box.setEnabled(True)
        self.log.send_btn.setEnabled(True)

    def _set_status(self, status):
        style = STATUS_STYLES.get(status, STATUS_STYLES["STANDBY"])
        color = style["color"]
        icon = style["icon"]

        self.status_label.setText(status)
        self.status_label.setStyleSheet(
            f"color: {color}; font-size: 13px; font-weight: 700; "
            f"letter-spacing: 5px; background-color: transparent;"
        )

        self.status_pill.setText(f"{icon}  {status}")
        self.status_pill.setStyleSheet(f"""
            color: {color};
            font-size: 10px;
            padding: 6px 16px;
            border: 1px solid {color};
            border-radius: 14px;
            background-color: rgba(40, 20, 75, 0.4);
            font-weight: 700;
            letter-spacing: 1.5px;
        """)

        if hasattr(self, 'orb'):
            self.orb.set_state(status)

        if hasattr(self, 'mic_btn'):
            self.mic_btn.set_active(status in ("LISTENING", "AWAITING"))

    def update_system(self):
        s = self.monitor.get_stats()
        self.right_panel.update_stats(
            s['cpu'], s['ram_pct'], s['ram_text'],
            s['gpu'], s['battery'], s['net_up'], s['net_down']
        )

    def _refresh_neural_context(self):
        try:
            self.left_panel.refresh()
        except:
            pass

    def _apply_settings_on_startup(self):
        theme = get_theme(self.app_settings.get('theme', 'purple'))
        transparency = self.app_settings.get('transparency', 0.25)
        self._apply_theme_full(theme, transparency)

    def _open_settings(self):
        if self.settings_window is None or not self.settings_window.isVisible():
            self.settings_window = SettingsWindow(self)
            self.settings_window.settings_preview.connect(self._on_settings_preview)
            self.settings_window.settings_saved.connect(self._on_settings_saved)
            geom = self.geometry()
            x = geom.x() + (geom.width() - self.settings_window.width()) // 2
            y = geom.y() + (geom.height() - self.settings_window.height()) // 2
            self.settings_window.move(x, y)
        self.settings_window.show()
        self.settings_window.raise_()
        self.settings_window.activateWindow()

    def _on_settings_preview(self, new_settings):
        self.app_settings = new_settings
        theme = get_theme(new_settings.get('theme', 'purple'))
        transparency = new_settings.get('transparency', 0.25)
        self._apply_theme_full(theme, transparency)

    def _on_settings_saved(self, new_settings):
        self.app_settings = new_settings
        theme = get_theme(new_settings.get('theme', 'purple'))
        transparency = new_settings.get('transparency', 0.25)
        self._apply_theme_full(theme, transparency)

        if self.voice_ready:
            self.voice.set_gender(new_settings.get('voice_gender', 'male'))
            self.voice.set_language(new_settings.get('voice_language', 'english'))
            self.voice.refresh_mic()

        # Reload personality
        self.brain.reload_personality()

        self.sounds.update_settings(
            enabled_sounds=new_settings.get('sounds_enabled', {}),
            master_volume=new_settings.get('sounds_master', True)
        )

        ss_folder = new_settings.get('screenshot_folder', '') or None
        if ss_folder:
            self.screenshot_mgr.set_folder(ss_folder)

        new_model = new_settings.get('ai_model', 'qwen2.5:3b')
        if new_model != self.brain.model:
            self.brain.set_model(new_model)
            self.log.add_entry("SYS", f"🧠 Brain model → {new_model}")

        mode = new_settings.get('personality_mode', 'formal')
        self.log.add_entry("SYS", f"⚙ Settings saved · Theme: {theme['name']} · Mode: {mode}")

        if self.auto_listen_active:
            self.log.add_entry("SYS", "◎ Reloading wake words...")
            self._stop_auto_listen()
            QTimer.singleShot(500, self._start_auto_listen)

    def _apply_theme_full(self, theme, transparency):
        central = self.centralWidget()
        if hasattr(central, 'apply_theme'):
            central.apply_theme(theme, transparency)
        self._restyle_glass_panels(theme['accent'], transparency)

    def _restyle_glass_panels(self, accent, transparency):
        glass_alpha = 0.10 + transparency * 0.5

        def hex_to_rgb(h):
            h = h.lstrip('#')
            return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
        r, g, b = hex_to_rgb(accent)

        glass_style = f"""
            QFrame#glassPanel {{
                background-color: rgba(30, 12, 60, {glass_alpha});
                border: 1px solid rgba({r}, {g}, {b}, 0.35);
                border-radius: 14px;
            }}
            QFrame#glassPanelTop {{
                background-color: rgba(30, 12, 60, {glass_alpha + 0.05});
                border: 1px solid rgba({r}, {g}, {b}, 0.4);
                border-radius: 12px;
            }}
        """
        self.setStyleSheet(MAIN_STYLE + glass_style)

    def _open_protocols(self):
        from ui.protocols_window import ProtocolsWindow
        if self.protocols_window is None or not self.protocols_window.isVisible():
            self.protocols_window = ProtocolsWindow(self)
            self.protocols_window.protocols_changed.connect(self._reload_protocols)
            geom = self.geometry()
            x = geom.x() + (geom.width() - self.protocols_window.width()) // 2
            y = geom.y() + (geom.height() - self.protocols_window.height()) // 2
            self.protocols_window.move(x, y)
        self.protocols_window.show()
        self.protocols_window.raise_()
        self.protocols_window.activateWindow()

    def _reload_protocols(self):
        self.hotkey_mgr.reload()
        self.schedule_mgr.reload()
        self.log.add_entry("SYS", "⚡ Protocols reloaded")

    def _open_screenshots(self):
        from ui.screenshots_window import ScreenshotsWindow
        if self.screenshots_window is None or not self.screenshots_window.isVisible():
            self.screenshots_window = ScreenshotsWindow(self, self.screenshot_mgr)
            geom = self.geometry()
            x = geom.x() + (geom.width() - self.screenshots_window.width()) // 2
            y = geom.y() + (geom.height() - self.screenshots_window.height()) // 2
            self.screenshots_window.move(x, y)
        self.screenshots_window.show()
        self.screenshots_window.raise_()
        self.screenshots_window.activateWindow()

    def _take_screenshot_via_command(self):
        title = self.app_settings.get('user_title', 'sir')
        self.log.add_entry("AETHER", f"Capturing your screen now, {title}.")
        self._speak(f"Capturing your screen now, {title}.")
        self.sounds.play('notify')

        hide_aether = self.app_settings.get('screenshot_hide_aether', True)
        if hide_aether:
            self.showMinimized()

        def do_capture():
            def on_done(result, success):
                def restore():
                    if hide_aether:
                        self.showNormal()
                        self.raise_()
                        self.activateWindow()
                    if success:
                        fname = os.path.basename(result)
                        self.log.add_entry("SYS", f"📸 Saved: {fname}")
                        self.sounds.play('notify')
                        try:
                            from core.memory import log_action
                            log_action(f"Screenshot: {fname}")
                        except:
                            pass
                    else:
                        self.log.add_entry("SYS", f"⚠ Screenshot failed: {result}")
                        self.sounds.play_chime('error')
                QTimer.singleShot(400, restore)
            self.screenshot_mgr.capture(delay=0.5, on_done=on_done)
        QTimer.singleShot(800, do_capture)

    def _on_auto_listen_toggle(self, state):
        if state:
            self._start_auto_listen()
        else:
            self._stop_auto_listen()

    def _start_auto_listen(self):
        if not self.voice_ready:
            self.log.add_entry("SYS", "⚠ Cannot auto-listen: voice not available.")
            self.auto_listen.blockSignals(True)
            self.auto_listen.setChecked(False)
            self.auto_listen.blockSignals(False)
            return

        if self.auto_listen_active:
            return

        self._kill_wake_thread()
        self._kill_listen_thread()

        from core.settings import load_settings as fresh_load
        fresh_settings = fresh_load()
        wake_words = fresh_settings.get('wake_words', ['hey aether', 'aether', 'awake'])

        if isinstance(wake_words, str):
            wake_words = [w.strip() for w in wake_words.split(',') if w.strip()]
        if not wake_words:
            wake_words = ['hey aether', 'aether', 'awake']

        self.auto_listen_active = True
        self._set_status("AWAITING")
        self.log.add_entry("SYS", f"◎ Auto-listen ON · say: {', '.join(wake_words)}")

        self._spawn_wake_thread(wake_words)

    def _spawn_wake_thread(self, wake_words):
        self.wake_thread = QThread()
        self.wake_worker = WakeWordWorker(self.voice, wake_words)
        self.wake_worker.moveToThread(self.wake_thread)
        self.wake_thread.started.connect(self.wake_worker.run)
        self.wake_worker.wake_detected.connect(self._on_wake_detected)
        self.wake_worker.stopped.connect(self.wake_thread.quit)
        self.wake_thread.start()

    def _kill_wake_thread(self):
        if self.wake_worker is not None:
            try:
                self.wake_worker.stop()
            except:
                pass
        if self.wake_thread is not None:
            try:
                if self.wake_thread.isRunning():
                    self.wake_thread.wait(3000)
                    if self.wake_thread.isRunning():
                        self.wake_thread.terminate()
                        self.wake_thread.wait(500)
            except:
                pass
        self.wake_worker = None
        self.wake_thread = None

    def _kill_listen_thread(self):
        if self.listen_worker is not None:
            try:
                if hasattr(self.listen_worker, 'cancel'):
                    self.listen_worker.cancel()
            except:
                pass
        if self.listen_thread is not None:
            try:
                if self.listen_thread.isRunning():
                    self.listen_thread.wait(7000)
                    if self.listen_thread.isRunning():
                        self.listen_thread.terminate()
                        self.listen_thread.wait(500)
            except:
                pass
        self.listen_worker = None
        self.listen_thread = None
        self._listening_for_command = False
        self._listening_for_answer = False

    def _stop_auto_listen(self):
        self.auto_listen_active = False
        self._conversation_active = False
        self._kill_wake_thread()
        if self._listening_for_command or self._listening_for_answer:
            try:
                self._kill_listen_thread()
            except:
                pass
        try:
            self.mic_btn.setEnabled(True)
        except:
            pass
        self._set_status("STANDBY")
        self.log.add_entry("SYS", "◎ Auto-listen OFF.")

    def _on_wake_detected(self):
        if not self.auto_listen_active:
            return

        self.sounds.play('wake')

        if self.wake_worker:
            self.wake_worker.stop()

        title = self.app_settings.get('user_title', 'sir')
        mode = self.app_settings.get('personality_mode', 'formal')

        if mode == "casual":
            ack = random.choice([
                "Yo, what's up?",
                "Hey! Talk to me.",
                "Haan bhai, bol!",
                "Yeah? What do you need?",
            ])
        else:
            ack = random.choice([
                f"Yes, {title}?",
                f"I'm here, {title}.",
                f"Listening, {title}.",
                f"At your service, {title}.",
            ])

        self.log.add_entry("AETHER", ack)
        self._speak(ack)

        QTimer.singleShot(2500, self._start_command_listen)

    def _start_command_listen(self):
        if not self.auto_listen_active:
            return

        self._kill_listen_thread()

        self._listening_for_command = True
        self._set_status("LISTENING")
        self.sounds.play('listen')
        self.log.add_entry("MIC", "🎙 Listening for command...")

        self.listen_thread = QThread()
        self.listen_worker = VoiceListenWorker(self.voice)
        self.listen_worker.moveToThread(self.listen_thread)
        self.listen_thread.started.connect(self.listen_worker.run)
        self.listen_worker.heard.connect(self._on_auto_listen_heard)
        self.listen_worker.no_speech.connect(self._on_auto_listen_no_speech)
        self.listen_worker.error.connect(self._on_auto_listen_error)
        self.listen_worker.stopped.connect(self.listen_thread.quit)
        self.listen_thread.start()

    def _on_auto_listen_heard(self, text):
        self._listening_for_command = False
        if not self.auto_listen_active:
            return
        self.log.add_entry("USER", text + "  🎙")

        if is_stop_word(text):
            self.log.add_entry("AETHER", "Understood.")
            self._conversation_active = False
            QTimer.singleShot(2000, self._resume_auto_listen)
            return

        self._send_to_brain(text)
        QTimer.singleShot(5000, self._resume_auto_listen)

    def _on_auto_listen_no_speech(self):
        self._listening_for_command = False
        if not self.auto_listen_active:
            return
        self.log.add_entry("SYS", "🔇 No command heard.")
        QTimer.singleShot(1500, self._resume_auto_listen)

    def _on_auto_listen_error(self, err):
        self._listening_for_command = False
        if not self.auto_listen_active:
            return
        self.log.add_entry("SYS", f"⚠ {err}")
        QTimer.singleShot(1500, self._resume_auto_listen)

    def _resume_auto_listen(self):
        if not (self.auto_listen_active and self.auto_listen.isChecked()):
            self._set_status("STANDBY")
            return

        self._kill_wake_thread()
        self._set_status("AWAITING")

        from core.settings import load_settings as fresh_load
        fresh_settings = fresh_load()
        wake_words = fresh_settings.get('wake_words', ['hey aether', 'aether', 'awake'])
        if isinstance(wake_words, str):
            wake_words = [w.strip() for w in wake_words.split(',') if w.strip()]
        if not wake_words:
            wake_words = ['hey aether', 'aether', 'awake']

        self._spawn_wake_thread(wake_words)

    def _on_mic_clicked(self):
        if not self.voice_ready:
            self.log.add_entry("SYS", "⚠ Voice not available.")
            return

        if self.voice.is_listening:
            return

        was_auto = self.auto_listen_active
        if was_auto:
            self._stop_auto_listen()

        self._kill_listen_thread()

        self._set_status("LISTENING")
        self.sounds.play('listen')
        self.mic_btn.setEnabled(False)
        self.log.add_entry("MIC", "🎙 Listening... speak now")

        self.listen_thread = QThread()
        self.listen_worker = VoiceListenWorker(self.voice)
        self.listen_worker.moveToThread(self.listen_thread)
        self.listen_thread.started.connect(self.listen_worker.run)
        self.listen_worker.heard.connect(self._on_voice_heard)
        self.listen_worker.no_speech.connect(self._on_voice_no_speech)
        self.listen_worker.error.connect(self._on_voice_error)
        self.listen_worker.stopped.connect(self.listen_thread.quit)

        if was_auto:
            self.listen_thread.finished.connect(
                lambda: QTimer.singleShot(2000, self._enable_auto_listen_silently)
            )

        self.listen_thread.start()

    def _on_voice_heard(self, text):
        self.mic_btn.setEnabled(True)
        self.log.add_entry("USER", text + "  🎙")
        self._send_to_brain(text)

    def _on_voice_no_speech(self):
        self.mic_btn.setEnabled(True)
        self._set_status("STANDBY")
        self.log.add_entry("SYS", "🔇 No speech detected.")

    def _on_voice_error(self, err):
        self.mic_btn.setEnabled(True)
        self._set_status("STANDBY")
        self.sounds.play_chime('error')
        self.log.add_entry("SYS", f"⚠ Mic error: {err}")

    def _speak(self, text):
        if not self.voice_ready or not text:
            self._set_status("STANDBY")
            return

        if self.speak_thread is not None:
            try:
                if self.speak_thread.isRunning():
                    return
            except:
                pass

        self._set_status("SPEAKING")

        self.speak_thread = QThread()
        self.speak_worker = VoiceSpeakWorker(self.voice, text)
        self.speak_worker.moveToThread(self.speak_thread)
        self.speak_thread.started.connect(self.speak_worker.run)
        self.speak_worker.finished.connect(self._on_speak_done)
        self.speak_worker.error.connect(self._on_speak_done)
        self.speak_worker.finished.connect(self.speak_thread.quit)
        self.speak_worker.error.connect(self.speak_thread.quit)
        self.speak_thread.start()

    def _on_speak_done(self, *args):
        if self.auto_listen_active and not self._listening_for_command and not self._listening_for_answer:
            self._set_status("AWAITING")
        elif not self.auto_listen_active and not self._listening_for_answer:
            self._set_status("STANDBY")

    def closeEvent(self, event):
        print("[AETHER] Shutting down...")
        self.auto_listen_active = False
        self._conversation_active = False
        self._kill_wake_thread()
        self._kill_listen_thread()
        try:
            self.schedule_mgr.stop()
        except:
            pass
        try:
            self.hotkey_mgr.unregister_all()
        except:
            pass
        if self.speak_thread is not None:
            try:
                if self.speak_thread.isRunning():
                    self.speak_thread.quit()
                    self.speak_thread.wait(1000)
            except:
                pass
        for t, w in self._active_threads[:]:
            try:
                if t.isRunning():
                    t.quit()
                    t.wait(1000)
            except:
                pass
        print("[AETHER] Shutdown complete.")
        event.accept()