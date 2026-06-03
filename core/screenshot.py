"""AETHER Screenshot Manager."""

import os
import json
import time
from datetime import datetime
import threading


_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCREENSHOTS_INDEX = os.path.join(_root, "data", "screenshots.json")


class ScreenshotManager:
    """Captures screenshots, saves them, maintains index."""

    def __init__(self, save_folder=None):
        if save_folder is None:
            save_folder = os.path.join(_root, "data", "screenshots")
        self.save_folder = save_folder
        os.makedirs(self.save_folder, exist_ok=True)

    def set_folder(self, folder):
        if folder and os.path.isdir(os.path.dirname(folder) or '.'):
            os.makedirs(folder, exist_ok=True)
            self.save_folder = folder

    def capture_now(self):
        """
        Capture screenshot synchronously (blocking).
        Returns (filepath, success).
        """
        try:
            import mss
            import mss.tools
            with mss.mss() as sct:
                # All monitors combined
                monitor = sct.monitors[0]
                img = sct.grab(monitor)

                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"aether_{timestamp}.png"
                filepath = os.path.join(self.save_folder, filename)

                mss.tools.to_png(img.rgb, img.size, output=filepath)

                self._add_to_index(filepath, timestamp)
                print(f"[Screenshot] Saved: {filepath}")
                return filepath, True
        except Exception as e:
            print(f"[Screenshot] Failed: {e}")
            return str(e), False

    def capture(self, delay=0.4, on_done=None):
        """
        Capture screenshot in background thread.
        delay: seconds to wait before capture (lets window minimize)
        on_done: callback(filepath, success)
        """
        def _thread():
            time.sleep(delay)
            result, success = self.capture_now()
            if on_done:
                on_done(result, success)

        threading.Thread(target=_thread, daemon=True).start()

    def _add_to_index(self, filepath, timestamp):
        try:
            data = self.load_index()
            data.append({
                'path': filepath,
                'name': os.path.basename(filepath),
                'time': datetime.now().isoformat(),
                'timestamp': timestamp,
            })
            if len(data) > 100:
                data = data[-100:]
            with open(SCREENSHOTS_INDEX, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[Screenshot] Index update failed: {e}")

    def load_index(self):
        if not os.path.exists(SCREENSHOTS_INDEX):
            return []
        try:
            with open(SCREENSHOTS_INDEX, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return [item for item in data if os.path.exists(item.get('path', ''))]
        except:
            return []

    def delete_screenshot(self, filepath):
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
            data = self.load_index()
            data = [item for item in data if item.get('path') != filepath]
            with open(SCREENSHOTS_INDEX, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"[Screenshot] Delete failed: {e}")
            return False

    def open_screenshot(self, filepath):
        try:
            if os.path.exists(filepath):
                os.startfile(filepath)
                return True
        except Exception as e:
            print(f"[Screenshot] Open failed: {e}")
        return False

    def open_folder(self):
        try:
            os.startfile(self.save_folder)
        except:
            pass


def is_screenshot_command(text):
    """Check if user said 'take screenshot' or similar."""
    t = text.lower().strip()
    triggers = [
        'take screenshot', 'take a screenshot', 'capture screen',
        'screenshot', 'screen shot', 'capture screen',
        'screen capture', 'snap screen', 'grab screen',
        'screenshot lo', 'screen shot lo', 'ss lo',
        'le screenshot', 'screenshot le', 'snap it',
    ]
    return any(trig in t for trig in triggers)