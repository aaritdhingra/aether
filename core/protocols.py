"""AETHER Protocol Manager — voice, startup, hotkey, schedule."""

import json
import os
import subprocess
import webbrowser
import time
import threading
import sys
import re
from datetime import datetime


_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROTOCOLS_FILE = os.path.join(_root, "data", "protocols.json")


# ============================================================
#  SMART TIME PARSING
# ============================================================
def parse_time_input(time_str):
    """Accepts: 14:40, 1440, 14, 2:40pm, 2pm, 9:30am, 930, 0930."""
    if not time_str:
        return None

    s = str(time_str).strip().lower().replace(' ', '')

    is_pm = False
    is_am = False
    if 'pm' in s:
        is_pm = True
        s = s.replace('pm', '')
    elif 'am' in s:
        is_am = True
        s = s.replace('am', '')

    hour = None
    minute = 0

    try:
        if ':' in s:
            parts = s.split(':')
            hour = int(parts[0])
            minute = int(parts[1]) if len(parts) > 1 and parts[1] else 0
        else:
            digits = re.sub(r'\D', '', s)
            if not digits:
                return None

            if len(digits) <= 2:
                hour = int(digits)
                minute = 0
            elif len(digits) == 3:
                hour = int(digits[0])
                minute = int(digits[1:])
            elif len(digits) == 4:
                hour = int(digits[:2])
                minute = int(digits[2:])
            else:
                return None

        if is_pm and hour < 12:
            hour += 12
        elif is_am and hour == 12:
            hour = 0

        if 0 <= hour <= 23 and 0 <= minute <= 59:
            return f"{hour:02d}:{minute:02d}"
        return None
    except Exception as e:
        print(f"[Time Parser] Failed for '{time_str}': {e}")
        return None


def format_time_display(time_str):
    if not time_str or ':' not in time_str:
        return time_str
    try:
        h, m = time_str.split(':')
        h, m = int(h), int(m)
        ampm = 'AM' if h < 12 else 'PM'
        display_h = h if h <= 12 else h - 12
        if display_h == 0:
            display_h = 12
        return f"{time_str}  ({display_h}:{m:02d} {ampm})"
    except:
        return time_str


# ============================================================
#  STORAGE
# ============================================================
def load_protocols():
    if not os.path.exists(PROTOCOLS_FILE):
        save_protocols([])
        return []
    try:
        with open(PROTOCOLS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except Exception as e:
        print(f"[Protocols] Load failed: {e}")
        return []


def save_protocols(protocols):
    try:
        os.makedirs(os.path.dirname(PROTOCOLS_FILE), exist_ok=True)
        with open(PROTOCOLS_FILE, 'w', encoding='utf-8') as f:
            json.dump(protocols, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"[Protocols] Save failed: {e}")
        return False


def add_protocol(protocol):
    protocols = load_protocols()
    protocols.append(protocol)
    save_protocols(protocols)


def delete_protocol(index):
    protocols = load_protocols()
    if 0 <= index < len(protocols):
        protocols.pop(index)
        save_protocols(protocols)
        return True
    return False


def update_protocol(index, protocol):
    protocols = load_protocols()
    if 0 <= index < len(protocols):
        protocols[index] = protocol
        save_protocols(protocols)
        return True
    return False


def get_default_protocol():
    return {
        'name': '',
        'enabled': True,
        'triggers': {
            'voice': [],
            'startup': False,
            'hotkey': '',
            'schedule': '',
        },
        'actions': [],
    }


# ============================================================
#  VOICE MATCHING
# ============================================================
def match_protocol(user_input):
    protocols = load_protocols()
    text = user_input.lower().strip()

    for proto in protocols:
        if not proto.get('enabled', True):
            continue
        triggers = proto.get('triggers', {})
        voice_triggers = triggers.get('voice', [])
        for trigger in voice_triggers:
            trigger_lower = trigger.lower().strip()
            if not trigger_lower:
                continue
            if trigger_lower in text:
                return proto
    return None


# ============================================================
#  ACTION EXECUTOR (crash-safe)
# ============================================================
def execute_action(action, voice_engine=None):
    a_type = action.get('type', '')
    value = action.get('value', '')

    if not value and a_type != 'wait':
        return f"⚠ Empty value for {a_type}"

    try:
        if a_type == 'web':
            def open_url():
                try:
                    webbrowser.open(value, new=2, autoraise=True)
                    print(f"[Protocol] Opened URL: {value}")
                except Exception as e:
                    print(f"[Protocol] Web open failed: {e}")
            threading.Thread(target=open_url, daemon=True).start()
            return f"🌐 Opened {value}"

        elif a_type == 'app':
            def launch_app():
                try:
                    if os.name == 'nt':
                        DETACHED_PROCESS = 0x00000008
                        CREATE_NEW_PROCESS_GROUP = 0x00000200
                        subprocess.Popen(
                            value, shell=True,
                            creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP,
                            stdin=subprocess.DEVNULL,
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                            close_fds=True
                        )
                    else:
                        subprocess.Popen(value, shell=True)
                    print(f"[Protocol] Launched: {value}")
                except Exception as e:
                    print(f"[Protocol] App launch failed: {e}")
            threading.Thread(target=launch_app, daemon=True).start()
            return f"💻 Launched {value}"

        elif a_type == 'file':
            def open_file():
                try:
                    os.startfile(value)
                except Exception as e:
                    print(f"[Protocol] File open failed: {e}")
            threading.Thread(target=open_file, daemon=True).start()
            return f"📂 Opened {value}"

        elif a_type == 'cmd':
            def run_cmd():
                try:
                    subprocess.Popen(
                        value, shell=True,
                        stdin=subprocess.DEVNULL,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                except Exception as e:
                    print(f"[Protocol] Cmd failed: {e}")
            threading.Thread(target=run_cmd, daemon=True).start()
            return f"⚡ Ran: {value[:50]}"

        elif a_type == 'type':
            try:
                import pyautogui
                time.sleep(0.5)
                pyautogui.typewrite(value, interval=0.02)
                return f"📋 Typed text"
            except ImportError:
                return "❌ pyautogui not installed"
            except Exception as e:
                return f"❌ Type failed: {e}"

        elif a_type == 'speak':
            if voice_engine:
                def do_speak_safe():
                    try:
                        voice_engine.speak(value)
                    except Exception as e:
                        print(f"[Protocol] Speak error: {e}")
                try:
                    t = threading.Thread(target=do_speak_safe, daemon=True)
                    t.start()
                    return f"🔊 Speaking"
                except Exception as e:
                    return f"❌ Speak thread failed: {e}"
            return f"🔊 (no voice) {value}"

        elif a_type == 'wait':
            try:
                seconds = float(value) if value else 1.0
                time.sleep(seconds)
                return f"⏸ Waited {seconds}s"
            except:
                return "⚠ Invalid wait value"

        else:
            return f"⚠ Unknown action: {a_type}"

    except FileNotFoundError:
        return f"❌ Not found: {value}"
    except Exception as e:
        return f"❌ {a_type} failed: {str(e)[:80]}"


# ============================================================
#  PROTOCOL EXECUTOR
# ============================================================
def execute_protocol(protocol, voice_engine=None, log_callback=None, announce=True):
    name = protocol.get('name', 'Unknown')
    actions = protocol.get('actions', [])

    if not actions:
        return f"⚠ Protocol '{name}' has no actions."

    # Safe announce
    if voice_engine and announce:
        try:
            announce_text = f"Initialising {name} now, sir."
            def do_announce():
                try:
                    voice_engine.speak(announce_text)
                except Exception as e:
                    print(f"[Protocol] Announce failed: {e}")
            t = threading.Thread(target=do_announce, daemon=True)
            t.start()
            time.sleep(0.2)
        except Exception as e:
            print(f"[Protocol] Announce setup failed: {e}")

    if log_callback:
        try:
            log_callback(f"⚡ Executing: {name}")
        except:
            pass

    try:
        from core.memory import log_action
        log_action(f"Executed: {name}")
    except:
        pass

    time.sleep(0.3)

    for i, action in enumerate(actions, 1):
        try:
            result = execute_action(action, voice_engine)
            if log_callback:
                try:
                    log_callback(f"  [{i}/{len(actions)}] {result}")
                except:
                    pass
            time.sleep(0.2)
        except Exception as e:
            print(f"[Protocol] Action {i} failed: {e}")
            if log_callback:
                try:
                    log_callback(f"  [{i}] ❌ Failed: {e}")
                except:
                    pass

    return f"✅ Protocol '{name}' done."


def execute_protocol_async(protocol, voice_engine=None, log_callback=None):
    def runner():
        try:
            execute_protocol(protocol, voice_engine, log_callback)
        except Exception as e:
            print(f"[Protocol] Async runner crashed: {e}")
    threading.Thread(target=runner, daemon=True).start()


def run_startup_protocols(voice_engine=None, log_callback=None):
    try:
        protocols = load_protocols()
        for proto in protocols:
            if not proto.get('enabled', True):
                continue
            if proto.get('triggers', {}).get('startup', False):
                print(f"[Startup] Running: {proto.get('name')}")
                execute_protocol_async(proto, voice_engine, log_callback)
    except Exception as e:
        print(f"[Startup] Failed: {e}")


# ============================================================
#  HOTKEY MANAGER (pynput-based — no admin needed)
# ============================================================
class HotkeyManager:
    def __init__(self, voice_engine=None, log_callback=None):
        self.voice_engine = voice_engine
        self.log_callback = log_callback
        self.registered = []
        self.listener = None
        self.hotkey_map = {}
        self.available = False
        self.pynput_kb = None

        try:
            from pynput import keyboard as pynput_kb
            self.pynput_kb = pynput_kb
            self.available = True
            print("[Hotkeys] pynput loaded successfully.")
        except ImportError:
            print("[Hotkeys] pynput not installed.")
        except Exception as e:
            print(f"[Hotkeys] Failed to load pynput: {e}")

    def _parse_hotkey(self, hotkey_str):
        """Convert 'ctrl+shift+y' → '<ctrl>+<shift>+y' (pynput format)."""
        parts = hotkey_str.lower().replace(' ', '').split('+')
        modifiers = {'ctrl', 'shift', 'alt', 'cmd', 'win'}
        result = []
        for p in parts:
            if p in modifiers:
                if p == 'win':
                    result.append('<cmd>')
                else:
                    result.append(f'<{p}>')
            else:
                result.append(p)
        return '+'.join(result)

    def register_all(self):
        if not self.available:
            print("[Hotkeys] Cannot register — pynput not available.")
            return

        self.unregister_all()

        protocols = load_protocols()
        self.hotkey_map = {}

        for proto in protocols:
            if not proto.get('enabled', True):
                continue
            hotkey = proto.get('triggers', {}).get('hotkey', '').strip()
            if hotkey:
                normalized = hotkey.lower().replace(' ', '')
                self.hotkey_map[normalized] = proto

        if not self.hotkey_map:
            print("[Hotkeys] No hotkeys to register.")
            return

        try:
            hotkeys_config = {}
            for hk, proto in self.hotkey_map.items():
                pynput_format = self._parse_hotkey(hk)
                hotkeys_config[pynput_format] = lambda p=proto: execute_protocol_async(
                    p, self.voice_engine, self.log_callback
                )
                self.registered.append(hk)
                print(f"[Hotkeys] ✓ Registered: {hk} -> {proto['name']}")

            self.listener = self.pynput_kb.GlobalHotKeys(hotkeys_config)
            self.listener.start()
            print(f"[Hotkeys] Listening for {len(self.registered)} hotkey(s)")
        except Exception as e:
            print(f"[Hotkeys] Registration failed: {e}")

    def unregister_all(self):
        if self.listener:
            try:
                self.listener.stop()
            except:
                pass
            self.listener = None
        self.registered = []

    def reload(self):
        self.register_all()


# ============================================================
#  SCHEDULE MANAGER (CRASH-PROOF)
# ============================================================
class ScheduleManager:
    def __init__(self, voice_engine=None, log_callback=None):
        self.voice_engine = voice_engine
        self.log_callback = log_callback
        self.running = False
        self.thread = None
        self.registered_schedules = []
        self._last_triggered = {}

    def register_all(self):
        self.registered_schedules = []
        self._last_triggered = {}

        try:
            protocols = load_protocols()
            for proto in protocols:
                if not proto.get('enabled', True):
                    continue
                sched_raw = proto.get('triggers', {}).get('schedule', '').strip()
                if not sched_raw:
                    continue

                parsed = parse_time_input(sched_raw)
                if parsed:
                    self.registered_schedules.append((parsed, proto))
                    print(f"[Schedule] ✓ Registered: {parsed} -> {proto['name']}")
                else:
                    print(f"[Schedule] ✗ Invalid time '{sched_raw}' for '{proto['name']}'")

            if self.registered_schedules:
                print(f"[Schedule] Total: {len(self.registered_schedules)} scheduled protocol(s)")
        except Exception as e:
            print(f"[Schedule] register_all error: {e}")

    def start(self):
        if self.running:
            return
        self.running = True

        def loop():
            print("[Schedule] Manager started — checking every 10s")
            last_check_minute = ""

            while self.running:
                try:
                    now = datetime.now()
                    current_time = f"{now.hour:02d}:{now.minute:02d}"
                    minute_key = f"{now.year}{now.month:02d}{now.day:02d}{now.hour:02d}{now.minute:02d}"

                    if current_time != last_check_minute:
                        schedules_copy = list(self.registered_schedules)

                        for sched_time, proto in schedules_copy:
                            try:
                                if sched_time == current_time:
                                    trigger_key = f"{minute_key}_{proto.get('name', 'unknown')}"
                                    if trigger_key not in self._last_triggered:
                                        self._last_triggered[trigger_key] = True
                                        proto_name = proto.get('name', 'Unknown')
                                        print(f"[Schedule] ⏰ TRIGGERED at {current_time}: {proto_name}")

                                        if len(self._last_triggered) > 100:
                                            keys = list(self._last_triggered.keys())
                                            for k in keys[:50]:
                                                try:
                                                    del self._last_triggered[k]
                                                except:
                                                    pass

                                        self._safe_execute(proto)

                                        if self.log_callback:
                                            try:
                                                self.log_callback(f"⏰ Schedule fired: {proto_name}")
                                            except Exception as cb_err:
                                                print(f"[Schedule] Callback error: {cb_err}")
                            except Exception as inner_e:
                                print(f"[Schedule] Inner trigger error: {inner_e}")

                        last_check_minute = current_time

                except Exception as e:
                    print(f"[Schedule] Loop error: {e}")
                    import traceback
                    traceback.print_exc()

                for _ in range(10):
                    if not self.running:
                        break
                    time.sleep(1)

            print("[Schedule] Manager stopped.")

        self.thread = threading.Thread(target=loop, daemon=True)
        self.thread.start()

    def _safe_execute(self, proto):
        """Isolated, crash-proof execution."""
        def safe_runner():
            try:
                proto_copy = dict(proto)
                execute_protocol(
                    proto_copy,
                    voice_engine=self.voice_engine,
                    log_callback=None
                )
            except Exception as e:
                print(f"[Schedule] Safe execute error: {e}")
                import traceback
                traceback.print_exc()

        try:
            t = threading.Thread(target=safe_runner, daemon=True)
            t.start()
        except Exception as e:
            print(f"[Schedule] Thread spawn failed: {e}")

    def stop(self):
        self.running = False

    def reload(self):
        self.register_all()