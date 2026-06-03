import sys
import os

# Portable mode setup
_app_dir = os.path.dirname(os.path.abspath(__file__))
if _app_dir not in sys.path:
    sys.path.insert(0, _app_dir)
os.chdir(_app_dir)

import sys
import os
import ctypes
import multiprocessing


if getattr(sys, 'frozen', False):
    try:
        log_path = os.path.join(os.path.dirname(sys.executable), 'aether_debug.log')
        sys.stdout = open(log_path, 'w', encoding='utf-8', buffering=1)
        sys.stderr = sys.stdout
    except:
        pass


def main():
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtGui import QIcon
    from ui.main_window import MainWindow

    if sys.platform == "win32":
        try:
            myappid = "aether.ai.assistant.v8"
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
        except:
            pass

    app = QApplication(sys.argv)

    icon_path = os.path.abspath("icon.ico")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    multiprocessing.freeze_support()
    if getattr(sys, 'frozen', False):
        try:
            multiprocessing.set_start_method('spawn', force=True)
        except:
            pass
    main()