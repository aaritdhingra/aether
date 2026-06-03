"""AETHER Settings Window."""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QSlider, QCheckBox, QFrame,
                              QGridLayout, QApplication, QComboBox, QLineEdit,
                              QScrollArea, QFileDialog, QMessageBox)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIcon
import os

from core.settings import (load_settings, save_settings, THEMES,
                            DEFAULT_SETTINGS, get_available_models,
                            PERSONALITY_MODES)
from core.sounds import SoundManager
from ui.traffic_lights import TrafficLights


class ThemeCard(QFrame):
    clicked = pyqtSignal(str)

    def __init__(self, theme_key, theme_data, selected=False):
        super().__init__()
        self.theme_key = theme_key
        self.theme_data = theme_data
        self.selected = selected
        self.setFixedSize(140, 80)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._build()

    def _build(self):
        accent = self.theme_data['accent']
        bg = self.theme_data['bg_primary']
        border = accent if self.selected else "#3d2566"
        border_w = 2 if self.selected else 1

        self.setStyleSheet(f"""
            QFrame {{
                background-color: {bg};
                border: {border_w}px solid {border};
                border-radius: 10px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(4)

        dot_row = QHBoxLayout()
        dot_row.setContentsMargins(0, 0, 0, 0)
        dot = QLabel("●")
        dot.setStyleSheet(f"color: {accent}; font-size: 16px; border: none;")
        dot_row.addWidget(dot)
        dot_row.addStretch()
        if self.selected:
            check = QLabel("✓")
            check.setStyleSheet(f"color: {accent}; font-size: 12px; font-weight: bold; border: none;")
            dot_row.addWidget(check)
        layout.addLayout(dot_row)

        name = QLabel(self.theme_data['name'].upper())
        name.setStyleSheet(
            f"color: {accent}; font-size: 10px; font-weight: 700; "
            f"letter-spacing: 1.5px; border: none; background: transparent;"
        )
        layout.addWidget(name)

        code = QLabel(self.theme_data['accent'].upper())
        code.setStyleSheet(
            f"color: #8b6bb1; font-size: 8px; border: none; background: transparent;"
        )
        layout.addWidget(code)

    def mousePressEvent(self, event):
        self.clicked.emit(self.theme_key)
        super().mousePressEvent(event)


class ModeCard(QFrame):
    """Toggle card for Formal/Casual personality mode."""
    clicked = pyqtSignal(str)

    def __init__(self, mode_key, mode_data, selected=False):
        super().__init__()
        self.mode_key = mode_key
        self.mode_data = mode_data
        self.selected = selected
        self.setFixedSize(180, 75)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._build()

    def _build(self):
        if self.mode_key == "casual":
            accent = "#4ade80"
        else:
            accent = "#22d3ee"

        border = accent if self.selected else "#3d2566"
        border_w = 2 if self.selected else 1

        self.setStyleSheet(f"""
            QFrame {{
                background-color: #13072e;
                border: {border_w}px solid {border};
                border-radius: 10px;
            }}
            QFrame:hover {{
                border: 1px solid {accent};
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(3)

        head_row = QHBoxLayout()
        head_row.setContentsMargins(0, 0, 0, 0)

        if self.mode_key == "casual":
            icon = QLabel("◉")
        else:
            icon = QLabel("◆")
        icon.setStyleSheet(f"color: {accent}; font-size: 14px; border: none;")
        head_row.addWidget(icon)

        name = QLabel(self.mode_data['name'])
        name.setStyleSheet(
            f"color: {accent}; font-size: 11px; font-weight: 700; "
            f"letter-spacing: 1px; border: none; background: transparent;"
        )
        head_row.addWidget(name)
        head_row.addStretch()

        if self.selected:
            check = QLabel("✓")
            check.setStyleSheet(f"color: {accent}; font-size: 13px; font-weight: bold; border: none;")
            head_row.addWidget(check)

        layout.addLayout(head_row)

        desc = QLabel(self.mode_data['desc'])
        desc.setStyleSheet(
            "color: #8b6bb1; font-size: 9px; border: none; background: transparent;"
        )
        desc.setWordWrap(True)
        layout.addWidget(desc)

    def mousePressEvent(self, event):
        self.clicked.emit(self.mode_key)
        super().mousePressEvent(event)


class SettingsWindow(QWidget):
    settings_saved = pyqtSignal(dict)
    settings_preview = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(None)
        self.setWindowTitle("AETHER · Settings")
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(660, 820)

        if os.path.exists("icon.ico"):
            self.setWindowIcon(QIcon("icon.ico"))

        self.settings = load_settings()
        self.original_settings = self._deep_copy(self.settings)
        self._drag_pos = None
        self._sound_checkboxes = {}
        self._build()

    def _deep_copy(self, d):
        import copy
        return copy.deepcopy(d)

    def _build(self):
        outer = QFrame()
        outer.setStyleSheet("""
            QFrame {
                background-color: #0a0218;
                border: 1.5px solid #a855f7;
                border-radius: 16px;
            }
        """)

        wrapper = QVBoxLayout(self)
        wrapper.setContentsMargins(0, 0, 0, 0)
        wrapper.addWidget(outer)

        outer_layout = QVBoxLayout(outer)
        outer_layout.setContentsMargins(20, 14, 20, 18)
        outer_layout.setSpacing(8)

        header = QHBoxLayout()
        header.setSpacing(8)
        traffic = TrafficLights(window=self, allow_minimize=True)
        header.addWidget(traffic)
        header.addSpacing(12)

        diamond = QLabel("◆")
        diamond.setStyleSheet("color: #ec4899; font-size: 20px; border: none; background: transparent;")
        title = QLabel("SETTINGS")
        title.setStyleSheet(
            "color: #d8b4fe; font-size: 16px; font-weight: 700; "
            "letter-spacing: 4px; border: none; background: transparent;"
        )
        header.addWidget(diamond)
        header.addSpacing(6)
        header.addWidget(title)
        header.addStretch()
        outer_layout.addLayout(header)

        sub = QLabel("Live preview · Click SAVE to apply")
        sub.setStyleSheet("color: #8b6bb1; font-size: 9px; letter-spacing: 1px; border: none; background: transparent;")
        outer_layout.addWidget(sub)

        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background-color: #3d2566; border: none;")
        outer_layout.addWidget(sep)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea { background: transparent; border: none; }
            QScrollBar:vertical {
                background: #0a0218; width: 6px; border-radius: 3px;
            }
            QScrollBar::handle:vertical {
                background: #a855f7; border-radius: 3px; min-height: 20px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        """)

        content = QWidget()
        content.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 4, 8, 4)
        layout.setSpacing(12)

        # PERSONALITY MODE
        layout.addWidget(self._section_label("◆  PERSONALITY MODE"))
        self.mode_grid = QGridLayout()
        self.mode_grid.setSpacing(10)
        self._build_mode_cards()
        layout.addLayout(self.mode_grid)

        mode_hint = QLabel("Switch mode anytime. AETHER's personality changes instantly.")
        mode_hint.setStyleSheet(
            "color: #6b21a8; font-size: 9px; font-style: italic; "
            "border: none; background: transparent;"
        )
        layout.addWidget(mode_hint)

        # THEME
        layout.addWidget(self._section_label("◆  THEME"))
        self.theme_grid = QGridLayout()
        self.theme_grid.setSpacing(8)
        self._build_theme_cards()
        layout.addLayout(self.theme_grid)

        # TRANSPARENCY
        layout.addWidget(self._section_label("◆  GLASS TRANSPARENCY"))
        trans_row = QHBoxLayout()
        self.trans_slider = QSlider(Qt.Orientation.Horizontal)
        self.trans_slider.setMinimum(5)
        self.trans_slider.setMaximum(80)
        self.trans_slider.setValue(int(self.settings['transparency'] * 100))
        self.trans_slider.setStyleSheet(self._slider_style())
        self.trans_slider.valueChanged.connect(self._on_transparency_change)
        trans_row.addWidget(self.trans_slider, 1)

        self.trans_value = QLabel(f"{int(self.settings['transparency']*100)}%")
        self.trans_value.setStyleSheet(
            "color: #d8b4fe; font-size: 11px; font-weight: 700; "
            "min-width: 40px; border: none; background: transparent;"
        )
        self.trans_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        trans_row.addWidget(self.trans_value)
        layout.addLayout(trans_row)

        # WINDOW MODE
        layout.addWidget(self._section_label("◆  WINDOW"))
        win_row = QHBoxLayout()
        win_row.addWidget(self._small_label("Mode"))
        self.window_combo = QComboBox()
        self.window_combo.addItems(["centered", "maximized", "fullscreen"])
        self.window_combo.setCurrentText(self.settings.get('window_mode', 'centered'))
        self.window_combo.setStyleSheet(self._combo_style())
        self.window_combo.currentTextChanged.connect(self._on_window_mode_change)
        win_row.addWidget(self.window_combo, 1)
        layout.addLayout(win_row)

        win_hint = QLabel("(Restart AETHER to apply)")
        win_hint.setStyleSheet(
            "color: #6b21a8; font-size: 9px; font-style: italic; "
            "border: none; background: transparent; margin-left: 100px;"
        )
        layout.addWidget(win_hint)

        # AI MODEL
        layout.addWidget(self._section_label("◆  AI MODEL"))
        model_row = QHBoxLayout()
        model_row.addWidget(self._small_label("Model"))
        self.model_combo = QComboBox()
        self.model_combo.setStyleSheet(self._combo_style())
        self._populate_models()
        self.model_combo.currentIndexChanged.connect(self._on_model_change)
        model_row.addWidget(self.model_combo, 1)

        refresh_models_btn = QPushButton("↻")
        refresh_models_btn.setFixedSize(28, 28)
        refresh_models_btn.setToolTip("Refresh model list")
        refresh_models_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #22d3ee;
                border: 1px solid #0e7490; border-radius: 6px;
                font-size: 12px; font-weight: bold;
            }
            QPushButton:hover { background: rgba(34,211,238,0.15); }
        """)
        refresh_models_btn.clicked.connect(self._populate_models)
        model_row.addWidget(refresh_models_btn)
        layout.addLayout(model_row)

        model_hint = QLabel("⬇ items show install command — click to copy")
        model_hint.setStyleSheet(
            "color: #6b21a8; font-size: 9px; font-style: italic; "
            "border: none; background: transparent; margin-left: 100px;"
        )
        layout.addWidget(model_hint)

        # VOICE
        layout.addWidget(self._section_label("◆  VOICE"))

        gender_row = QHBoxLayout()
        gender_row.addWidget(self._small_label("Gender"))
        self.gender_combo = QComboBox()
        self.gender_combo.addItems(["male", "female"])
        self.gender_combo.setCurrentText(self.settings.get('voice_gender', 'male'))
        self.gender_combo.setStyleSheet(self._combo_style())
        self.gender_combo.currentTextChanged.connect(self._on_gender_change)
        gender_row.addWidget(self.gender_combo, 1)
        layout.addLayout(gender_row)

        lang_row = QHBoxLayout()
        lang_row.addWidget(self._small_label("Language"))
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["english", "hindi", "hinglish"])
        self.lang_combo.setCurrentText(self.settings.get('voice_language', 'english'))
        self.lang_combo.setStyleSheet(self._combo_style())
        self.lang_combo.currentTextChanged.connect(self._on_lang_change)
        lang_row.addWidget(self.lang_combo, 1)
        layout.addLayout(lang_row)

        lang_hint = QLabel("Voice output language (Hindi voice if installed on Windows)")
        lang_hint.setStyleSheet(
            "color: #6b21a8; font-size: 9px; font-style: italic; "
            "border: none; background: transparent; margin-left: 100px;"
        )
        layout.addWidget(lang_hint)

        # INTRO
        layout.addWidget(self._section_label("◆  STARTUP INTRO"))
        self.intro_cb = QCheckBox("Speak intro on startup")
        self.intro_cb.setChecked(self.settings.get('intro_enabled', True))
        self.intro_cb.setStyleSheet(self._checkbox_style())
        self.intro_cb.stateChanged.connect(self._on_intro_toggle)
        layout.addWidget(self.intro_cb)

        intro_row = QHBoxLayout()
        intro_row.addWidget(self._small_label("Custom line"))
        self.intro_input = QLineEdit()
        self.intro_input.setText(self.settings.get('intro_line', ''))
        self.intro_input.setPlaceholderText("Leave empty for auto greeting (based on mode)")
        self.intro_input.setStyleSheet(self._input_style())
        self.intro_input.textChanged.connect(self._on_intro_text)
        intro_row.addWidget(self.intro_input, 1)
        layout.addLayout(intro_row)

        title_row = QHBoxLayout()
        title_row.addWidget(self._small_label("Address as"))
        self.title_input = QLineEdit()
        self.title_input.setText(self.settings.get('user_title', 'sir'))
        self.title_input.setPlaceholderText("sir / boss / captain (formal mode only)")
        self.title_input.setStyleSheet(self._input_style())
        self.title_input.textChanged.connect(self._on_title_change)
        title_row.addWidget(self.title_input, 1)
        layout.addLayout(title_row)

        # AUTO LISTEN
        layout.addWidget(self._section_label("◆  AUTO LISTEN"))
        self.auto_cb = QCheckBox("Enable auto-listen on startup")
        self.auto_cb.setChecked(self.settings.get('auto_listen', False))
        self.auto_cb.setStyleSheet(self._checkbox_style())
        self.auto_cb.stateChanged.connect(self._on_auto_toggle)
        layout.addWidget(self.auto_cb)

        wake_row = QHBoxLayout()
        wake_row.addWidget(self._small_label("Wake words"))
        wake_words = self.settings.get('wake_words', ['hey aether', 'aether', 'awake'])
        if not isinstance(wake_words, list):
            wake_words = ['hey aether', 'aether', 'awake']
        self.wake_input = QLineEdit()
        self.wake_input.setText(', '.join(wake_words))
        self.wake_input.setPlaceholderText("hey aether, aether, awake")
        self.wake_input.setStyleSheet(self._input_style())
        self.wake_input.textChanged.connect(self._on_wake_words)
        wake_row.addWidget(self.wake_input, 1)
        layout.addLayout(wake_row)

        wake_hint = QLabel("Comma-separated. Saved when you click SAVE.")
        wake_hint.setStyleSheet(
            "color: #6b21a8; font-size: 9px; font-style: italic; "
            "border: none; background: transparent; margin-left: 100px;"
        )
        layout.addWidget(wake_hint)

        # SOUND EFFECTS
        layout.addWidget(self._section_label("◆  SOUND EFFECTS"))
        self.sounds_master_cb = QCheckBox("Master sound (all sounds)")
        self.sounds_master_cb.setChecked(self.settings.get('sounds_master', True))
        self.sounds_master_cb.setStyleSheet(self._checkbox_style())
        self.sounds_master_cb.stateChanged.connect(self._on_sounds_master)
        layout.addWidget(self.sounds_master_cb)

        sounds_grid = QGridLayout()
        sounds_grid.setSpacing(4)
        enabled_sounds = self.settings.get('sounds_enabled', {})
        row, col = 0, 0
        for s_type, desc in SoundManager.SOUND_TYPES.items():
            cb = QCheckBox(f"{s_type.title()} — {desc['desc']}")
            cb.setChecked(enabled_sounds.get(s_type, True))
            cb.setStyleSheet(self._mini_checkbox_style())
            cb.stateChanged.connect(lambda state, t=s_type: self._on_sound_toggle(t, state))
            self._sound_checkboxes[s_type] = cb
            sounds_grid.addWidget(cb, row, col)
            col += 1
            if col >= 2:
                col = 0
                row += 1
        layout.addLayout(sounds_grid)

        # SCREENSHOT
        layout.addWidget(self._section_label("◆  SCREENSHOT"))

        folder_row = QHBoxLayout()
        folder_row.addWidget(self._small_label("Save folder"))
        self.folder_input = QLineEdit()
        self.folder_input.setText(self.settings.get('screenshot_folder', ''))
        self.folder_input.setPlaceholderText("(default: data/screenshots)")
        self.folder_input.setStyleSheet(self._input_style())
        self.folder_input.textChanged.connect(self._on_folder_change)
        folder_row.addWidget(self.folder_input, 1)

        browse_btn = QPushButton("Browse")
        browse_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #22d3ee;
                border: 1px solid #0e7490; border-radius: 6px;
                padding: 5px 12px; font-size: 9px; font-weight: 700;
            }
            QPushButton:hover { background: rgba(34,211,238,0.15); }
        """)
        browse_btn.clicked.connect(self._browse_folder)
        folder_row.addWidget(browse_btn)
        layout.addLayout(folder_row)

        self.hide_cb = QCheckBox("Hide AETHER window when taking screenshot")
        self.hide_cb.setChecked(self.settings.get('screenshot_hide_aether', True))
        self.hide_cb.setStyleSheet(self._checkbox_style())
        self.hide_cb.stateChanged.connect(self._on_hide_aether)
        layout.addWidget(self.hide_cb)

        layout.addStretch()

        scroll.setWidget(content)
        outer_layout.addWidget(scroll, 1)

        # ACTION BUTTONS
        actions = QHBoxLayout()
        actions.addStretch()

        reset_btn = QPushButton("RESET DEFAULTS")
        reset_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #c084fc;
                border: 1px solid #6b21a8; border-radius: 8px;
                padding: 6px 14px; font-size: 9px; font-weight: 700;
                letter-spacing: 1px;
            }
            QPushButton:hover { background: rgba(168,85,247,0.15); border: 1px solid #a855f7; }
        """)
        reset_btn.clicked.connect(self._reset_defaults)
        actions.addWidget(reset_btn)

        actions.addSpacing(6)

        cancel_btn = QPushButton("CANCEL")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #c084fc;
                border: 1px solid #6b21a8; border-radius: 8px;
                padding: 6px 14px; font-size: 9px; font-weight: 700;
                letter-spacing: 1px;
            }
            QPushButton:hover { background: rgba(239,68,68,0.15); border: 1px solid #ef4444; color: #fca5a5; }
        """)
        cancel_btn.clicked.connect(self._cancel_close)
        actions.addWidget(cancel_btn)

        actions.addSpacing(6)

        save_btn = QPushButton("SAVE & CLOSE")
        save_btn.setStyleSheet("""
            QPushButton {
                background: #a855f7; color: white; border: none;
                border-radius: 8px; padding: 6px 16px;
                font-size: 9px; font-weight: 700; letter-spacing: 1px;
            }
            QPushButton:hover { background: #c084fc; }
        """)
        save_btn.clicked.connect(self._save_and_close)
        actions.addWidget(save_btn)
        outer_layout.addLayout(actions)

    # HELPERS
    def _section_label(self, text):
        l = QLabel(text)
        l.setStyleSheet(
            "color: #c084fc; font-size: 11px; font-weight: 700; "
            "letter-spacing: 2px; border: none; background: transparent; margin-top: 4px;"
        )
        return l

    def _small_label(self, text):
        l = QLabel(text)
        l.setStyleSheet(
            "color: #8b6bb1; font-size: 10px; font-weight: 600; "
            "letter-spacing: 1px; border: none; background: transparent;"
        )
        l.setFixedWidth(95)
        return l

    def _input_style(self):
        return """
            QLineEdit {
                background: #13072e; border: 1px solid #6b21a8;
                border-radius: 6px; padding: 5px 10px;
                color: #e9d5ff; font-size: 10px;
            }
            QLineEdit:focus { border: 1px solid #a855f7; }
        """

    def _combo_style(self):
        return """
            QComboBox {
                background: #13072e; border: 1px solid #6b21a8;
                border-radius: 6px; padding: 5px 10px;
                color: #e9d5ff; font-size: 10px;
            }
            QComboBox:focus { border: 1px solid #a855f7; }
            QComboBox::drop-down { border: none; }
            QComboBox QAbstractItemView {
                background: #13072e; color: #e9d5ff;
                border: 1px solid #6b21a8; selection-background-color: #a855f7;
            }
        """

    def _slider_style(self):
        return """
            QSlider::groove:horizontal {
                background: #2d1657; height: 5px; border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: #c084fc; border: 2px solid #a855f7;
                width: 14px; height: 14px; margin: -6px 0; border-radius: 8px;
            }
            QSlider::handle:horizontal:hover { background: #d8b4fe; }
            QSlider::sub-page:horizontal { background: #a855f7; border-radius: 3px; }
        """

    def _checkbox_style(self):
        return """
            QCheckBox {
                color: #e9d5ff; font-size: 10px; spacing: 8px;
                background: transparent; border: none;
            }
            QCheckBox::indicator {
                width: 32px; height: 16px; border-radius: 8px;
                background: #2d1657; border: 1px solid #6b21a8;
            }
            QCheckBox::indicator:checked {
                background: #a855f7; border: 1px solid #c084fc;
            }
        """

    def _mini_checkbox_style(self):
        return """
            QCheckBox {
                color: #e9d5ff; font-size: 9px; spacing: 6px;
                background: transparent; border: none; padding: 2px;
            }
            QCheckBox::indicator {
                width: 14px; height: 14px; border-radius: 3px;
                background: #2d1657; border: 1px solid #6b21a8;
            }
            QCheckBox::indicator:checked {
                background: #a855f7; border: 1px solid #c084fc;
            }
        """

    def _build_theme_cards(self):
        for i in reversed(range(self.theme_grid.count())):
            w = self.theme_grid.itemAt(i).widget()
            if w:
                w.deleteLater()

        row, col = 0, 0
        for key, data in THEMES.items():
            card = ThemeCard(key, data, selected=(key == self.settings['theme']))
            card.clicked.connect(self._on_theme_pick)
            self.theme_grid.addWidget(card, row, col)
            col += 1
            if col >= 4:
                col = 0
                row += 1

    def _build_mode_cards(self):
        for i in reversed(range(self.mode_grid.count())):
            w = self.mode_grid.itemAt(i).widget()
            if w:
                w.deleteLater()

        current_mode = self.settings.get('personality_mode', 'formal')
        col = 0
        for key, data in PERSONALITY_MODES.items():
            card = ModeCard(key, data, selected=(key == current_mode))
            card.clicked.connect(self._on_mode_pick)
            self.mode_grid.addWidget(card, 0, col)
            col += 1

    def _populate_models(self):
        self.model_combo.blockSignals(True)
        self.model_combo.clear()
        models = get_available_models()

        for m in models:
            self.model_combo.addItem(f"✓  {m}", m)

        try:
            from core.brain import Brain
            temp_brain = Brain(model=models[0] if models else "qwen2.5:3b")
            suggestions = temp_brain.get_model_suggestions()
            if suggestions:
                self.model_combo.insertSeparator(self.model_combo.count())
                for s in suggestions:
                    label = f"⬇  {s['name']}  ({s['size']}) — {s['desc'][:28]}"
                    self.model_combo.addItem(label, f"INSTALL:{s['command']}")
        except Exception as e:
            print(f"[Settings] Could not load suggestions: {e}")

        current = self.settings.get('ai_model', 'qwen2.5:3b')
        idx = self.model_combo.findData(current)
        if idx >= 0:
            self.model_combo.setCurrentIndex(idx)
        self.model_combo.blockSignals(False)

    def _on_model_change(self, index):
        data = self.model_combo.itemData(index)
        if not data:
            return

        if isinstance(data, str) and data.startswith("INSTALL:"):
            install_cmd = data.replace("INSTALL:", "")
            self._show_install_dialog(install_cmd)
            self.model_combo.blockSignals(True)
            current = self.settings.get('ai_model', 'qwen2.5:3b')
            cidx = self.model_combo.findData(current)
            if cidx >= 0:
                self.model_combo.setCurrentIndex(cidx)
            self.model_combo.blockSignals(False)
            return

        self.settings['ai_model'] = data

    def _show_install_dialog(self, install_cmd):
        msg = QMessageBox(self)
        msg.setWindowTitle("Install Model")
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setText(f"To install this model, run this command:\n\n{install_cmd}")
        msg.setInformativeText(
            "1. Open Command Prompt\n"
            "2. Paste the command above\n"
            "3. Wait for download (1-5 GB depending on model)\n"
            "4. Restart AETHER and refresh model list (↻)"
        )
        msg.setStandardButtons(
            QMessageBox.StandardButton.Ok |
            QMessageBox.StandardButton.Cancel
        )
        msg.button(QMessageBox.StandardButton.Ok).setText("Copy Command")
        msg.button(QMessageBox.StandardButton.Cancel).setText("Close")

        msg.setStyleSheet("""
            QMessageBox { background-color: #0a0218; }
            QMessageBox QLabel { color: #e9d5ff; }
            QPushButton {
                background: #a855f7; color: white;
                border: none; border-radius: 6px;
                padding: 6px 14px; font-weight: 700; min-width: 80px;
            }
            QPushButton:hover { background: #c084fc; }
        """)

        result = msg.exec()
        if result == QMessageBox.StandardButton.Ok:
            QApplication.clipboard().setText(install_cmd)
            confirm = QMessageBox(self)
            confirm.setWindowTitle("Copied!")
            confirm.setText("Command copied to clipboard.\nPaste it in Command Prompt.")
            confirm.setStyleSheet(msg.styleSheet())
            confirm.exec()

    # HANDLERS
    def _on_theme_pick(self, key):
        self.settings['theme'] = key
        self._build_theme_cards()
        self.settings_preview.emit(self.settings)

    def _on_mode_pick(self, key):
        self.settings['personality_mode'] = key
        self._build_mode_cards()
        print(f"[Settings] Personality mode: {key}")

    def _on_transparency_change(self, value):
        self.settings['transparency'] = value / 100.0
        self.trans_value.setText(f"{value}%")
        self.settings_preview.emit(self.settings)

    def _on_window_mode_change(self, mode):
        self.settings['window_mode'] = mode

    def _on_gender_change(self, gender):
        self.settings['voice_gender'] = gender

    def _on_lang_change(self, lang):
        self.settings['voice_language'] = lang

    def _on_intro_toggle(self, state):
        self.settings['intro_enabled'] = bool(state)

    def _on_intro_text(self, text):
        self.settings['intro_line'] = text.strip()

    def _on_title_change(self, text):
        self.settings['user_title'] = text.strip() or 'sir'

    def _on_auto_toggle(self, state):
        self.settings['auto_listen'] = bool(state)

    def _on_wake_words(self, text):
        words = [w.strip().lower() for w in text.split(',') if w.strip()]
        if words:
            self.settings['wake_words'] = words
            print(f"[Settings] Wake words updated: {words}")
        else:
            self.settings['wake_words'] = ['hey aether', 'aether', 'awake']

    def _on_sounds_master(self, state):
        self.settings['sounds_master'] = bool(state)

    def _on_sound_toggle(self, sound_type, state):
        if 'sounds_enabled' not in self.settings:
            self.settings['sounds_enabled'] = {}
        self.settings['sounds_enabled'][sound_type] = bool(state)

    def _on_folder_change(self, text):
        self.settings['screenshot_folder'] = text.strip()

    def _on_hide_aether(self, state):
        self.settings['screenshot_hide_aether'] = bool(state)

    def _browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Screenshot Folder")
        if folder:
            self.folder_input.setText(folder)
            self.settings['screenshot_folder'] = folder

    def _reset_defaults(self):
        self.settings = self._deep_copy(DEFAULT_SETTINGS)
        self.trans_slider.setValue(int(self.settings['transparency'] * 100))
        self.window_combo.setCurrentText(self.settings['window_mode'])
        self.gender_combo.setCurrentText(self.settings['voice_gender'])
        self.lang_combo.setCurrentText(self.settings['voice_language'])
        self.intro_cb.setChecked(self.settings['intro_enabled'])
        self.intro_input.setText(self.settings['intro_line'])
        self.title_input.setText(self.settings['user_title'])
        self.auto_cb.setChecked(self.settings['auto_listen'])
        self.wake_input.setText(', '.join(self.settings['wake_words']))
        self.sounds_master_cb.setChecked(self.settings['sounds_master'])
        for s_type, cb in self._sound_checkboxes.items():
            cb.setChecked(self.settings['sounds_enabled'].get(s_type, True))
        self.folder_input.setText(self.settings.get('screenshot_folder', ''))
        self.hide_cb.setChecked(self.settings['screenshot_hide_aether'])
        self._populate_models()
        self._build_theme_cards()
        self._build_mode_cards()
        self.settings_preview.emit(self.settings)

    def _save_and_close(self):
        save_settings(self.settings)
        self.settings_saved.emit(self.settings)
        self.close()

    def _cancel_close(self):
        self.settings = self._deep_copy(self.original_settings)
        self.settings_preview.emit(self.settings)
        self.close()

    # DRAG
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if self._drag_pos and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None