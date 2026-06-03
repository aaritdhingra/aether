"""AETHER Protocol Manager — full power: voice, startup, hotkey, schedule."""

import json
import os
import subprocess
import webbrowser
import time
import threading


_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROTOCOLS_FILE = os.path.join(_root, "data", "protocols.json")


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
            # Use new thread for webbrowser to prevent blocking/crash
            def open_url():
                try:
                    webbrowser.open(value, new=2, autoraise=True)
                except Exception as e:
                    print(f"[Protocol] Web open failed: {e}")
            t = threading.Thread(target=open_url, daemon=True)
            t.start()
            return f"🌐 Opened {value}"

        elif a_type == 'app':
            # Use DETACHED_PROCESS so app doesn't get killed when AETHER closes
            def launch_app():
                try:
                    if os.name == 'nt':
                        # Windows: launch detached
                        DETACHED_PROCESS = 0x00000008
                        CREATE_NEW_PROCESS_GROUP = 0x00000200
                        subprocess.Popen(
                            value,
                            shell=True,
                            creationflags=DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP,
                            stdin=subprocess.DEVNULL,
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL,
                            close_fds=True
                        )
                    else:
                        subprocess.Popen(value, shell=True)
                except Exception as e:
                    print(f"[Protocol] App launch failed: {e}")
            t = threading.Thread(target=launch_app, daemon=True)
            t.start()
            return f"💻 Launched {value}"

        elif a_type == 'file':
            def open_file():
                try:
                    os.startfile(value)
                except Exception as e:
                    print(f"[Protocol] File open failed: {e}")
            t = threading.Thread(target=open_file, daemon=True)
            t.start()
            return f"📂 Opened {value}"

        elif a_type == 'cmd':
            def run_cmd():
                try:
                    subprocess.Popen(
                        value,
                        shell=True,
                        stdin=subprocess.DEVNULL,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                except Exception as e:
                    print(f"[Protocol] Cmd failed: {e}")
            t = threading.Thread(target=run_cmd, daemon=True)
            t.start()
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
                try:
                    voice_engine.speak(value)
                    return f"🔊 Spoke"
                except Exception as e:
                    return f"❌ Speak failed: {e}"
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
#  PROTOCOL EXECUTOR (crash-safe)
# ============================================================
def execute_protocol(protocol, voice_engine=None, log_callback=None):
    name = protocol.get('name', 'Unknown')
    actions = protocol.get('actions', [])

    if not actions:
        return f"⚠ Protocol '{name}' has no actions."

    # Announce (safely, in separate thread)
    if voice_engine:
        try:
            def announce():
                try:
                    voice_engine.speak(f"Initialising {name} now, sir.")
                except Exception as e:
                    print(f"[Protocol] Announce failed: {e}")
            threading.Thread(target=announce, daemon=True).start()
        except:
            pass

    if log_callback:
        try:
            log_callback(f"⚡ Executing: {name}")
        except:
            pass

    # Log to memory
    try:
        from core.memory import log_action
        log_action(f"Executed: {name}")
    except:
        pass

    # Execute each action
    for i, action in enumerate(actions, 1):
        try:
            result = execute_action(action, voice_engine)
            if log_callback:
                try:
                    log_callback(f"  [{i}/{len(actions)}] {result}")
                except:
                    pass
        except Exception as e:
            print(f"[Protocol] Action {i} failed: {e}")
            if log_callback:
                try:
                    log_callback(f"  [{i}] ❌ Failed: {e}")
                except:
                    pass

    return f"✅ Protocol '{name}' done."


def execute_protocol_async(protocol, voice_engine=None, log_callback=None):
    """Run protocol in background thread — completely isolated."""
    def runner():
        try:
            execute_protocol(protocol, voice_engine, log_callback)
        except Exception as e:
            print(f"[Protocol] Async runner crashed: {e}")

    t = threading.Thread(target=runner, daemon=True)
    t.start()


# ============================================================
#  STARTUP PROTOCOLS
# ============================================================
def run_startup_protocols(voice_engine=None, log_callback=None):
    try:
        protocols = load_protocols()
        for proto in protocols:
            if not proto.get('enabled', True):
                continue
            if proto.get('triggers', {}).get('startup', False):
                execute_protocol_async(proto, voice_engine, log_callback)
    except Exception as e:
        print(f"[Startup] Failed: {e}")


# ============================================================
#  HOTKEY MANAGER
# ============================================================
class HotkeyManager:
    def __init__(self, voice_engine=None, log_callback=None):
        self.voice_engine = voice_engine
        self.log_callback = log_callback
        self.registered = []
        try:
            import keyboard
            self.keyboard = keyboard
            self.available = True
        except ImportError:
            self.keyboard = None
            self.available = False
            print("[Hotkeys] 'keyboard' library not installed.")

    def register_all(self):
        if not self.available:
            return
        self.unregister_all()

        protocols = load_protocols()
        for proto in protocols:
            if not proto.get('enabled', True):
                continue
            hotkey = proto.get('triggers', {}).get('hotkey', '').strip()
            if hotkey:
                try:
                    self.keyboard.add_hotkey(
                        hotkey,
                        lambda p=proto: execute_protocol_async(
                            p, self.voice_engine, self.log_callback
                        )
                    )
                    self.registered.append(hotkey)
                    print(f"[Hotkeys] Registered: {hotkey} -> {proto['name']}")
                except Exception as e:
                    print(f"[Hotkeys] Failed {hotkey}: {e}")

    def unregister_all(self):
        if not self.available:
            return
        try:
            self.keyboard.unhook_all_hotkeys()
        except:
            pass
        self.registered = []

    def reload(self):
        self.register_all()


# ============================================================
#  SCHEDULE MANAGER
# ============================================================
class ScheduleManager:
    def __init__(self, voice_engine=None, log_callback=None):
        self.voice_engine = voice_engine
        self.log_callback = log_callback
        self.running = False
        self.thread = None
        try:
            import schedule
            self.schedule = schedule
            self.available = True
        except ImportError:
            self.schedule = None
            self.available = False
            print("[Schedule] 'schedule' library not installed.")

    def register_all(self):
        if not self.available:
            return
        self.schedule.clear()

        protocols = load_protocols()
        for proto in protocols:
            if not proto.get('enabled', True):
                continue
            sched_time = proto.get('triggers', {}).get('schedule', '').strip()
            if sched_time:
                try:
                    self.schedule.every().day.at(sched_time).do(
                        lambda p=proto: execute_protocol_async(
                            p, self.voice_engine, self.log_callback
                        )
                    )
                    print(f"[Schedule] {sched_time} -> {proto['name']}")
                except Exception as e:
                    print(f"[Schedule] Failed {sched_time}: {e}")

    def start(self):
        if not self.available or self.running:
            return
        self.running = True

        def loop():
            while self.running:
                try:
                    self.schedule.run_pending()
                except:
                    pass
                time.sleep(30)

        self.thread = threading.Thread(target=loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False

    def reload(self):
        self.register_all()