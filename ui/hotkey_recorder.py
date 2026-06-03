"""Minecraft-style hotkey recorder — press keys, auto-detects combo."""

from PyQt6.QtWidgets import QLineEdit
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QKeyEvent


class HotkeyRecorder(QLineEdit):
    """
    A QLineEdit that records keyboard shortcuts when focused.
    Click on it → it says "Press keys..." → user presses combo → saved.
    Press Escape to cancel.
    Press Backspace/Delete to clear.
    """

    hotkey_changed = pyqtSignal(str)

    # Modifier key map
    MODIFIER_MAP = {
        Qt.Key.Key_Control: 'ctrl',
        Qt.Key.Key_Shift: 'shift',
        Qt.Key.Key_Alt: 'alt',
        Qt.Key.Key_Meta: 'win',  # Windows key
    }

    # Special keys that need names instead of characters
    SPECIAL_KEYS = {
        Qt.Key.Key_F1: 'f1', Qt.Key.Key_F2: 'f2', Qt.Key.Key_F3: 'f3',
        Qt.Key.Key_F4: 'f4', Qt.Key.Key_F5: 'f5', Qt.Key.Key_F6: 'f6',
        Qt.Key.Key_F7: 'f7', Qt.Key.Key_F8: 'f8', Qt.Key.Key_F9: 'f9',
        Qt.Key.Key_F10: 'f10', Qt.Key.Key_F11: 'f11', Qt.Key.Key_F12: 'f12',
        Qt.Key.Key_Space: 'space',
        Qt.Key.Key_Return: 'enter',
        Qt.Key.Key_Enter: 'enter',
        Qt.Key.Key_Tab: 'tab',
        Qt.Key.Key_Home: 'home',
        Qt.Key.Key_End: 'end',
        Qt.Key.Key_PageUp: 'page_up',
        Qt.Key.Key_PageDown: 'page_down',
        Qt.Key.Key_Insert: 'insert',
        Qt.Key.Key_Up: 'up',
        Qt.Key.Key_Down: 'down',
        Qt.Key.Key_Left: 'left',
        Qt.Key.Key_Right: 'right',
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setReadOnly(True)
        self.setPlaceholderText("Click here, then press your key combo...")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.recording = False
        self._current_hotkey = ""
        self._pressed_modifiers = set()
        self._normal_style()

    def _normal_style(self):
        self.setStyleSheet("""
            QLineEdit {
                background: #13072e;
                border: 1px solid #6b21a8;
                border-radius: 6px;
                padding: 5px 10px;
                color: #e9d5ff;
                font-size: 10px;
                font-weight: 600;
                letter-spacing: 1px;
            }
            QLineEdit:hover {
                border: 1px solid #a855f7;
            }
        """)

    def _recording_style(self):
        self.setStyleSheet("""
            QLineEdit {
                background: rgba(74, 222, 128, 0.15);
                border: 2px solid #4ade80;
                border-radius: 6px;
                padding: 4px 10px;
                color: #4ade80;
                font-size: 10px;
                font-weight: 700;
                letter-spacing: 2px;
            }
        """)

    def _success_style(self):
        self.setStyleSheet("""
            QLineEdit {
                background: rgba(34, 211, 238, 0.15);
                border: 2px solid #22d3ee;
                border-radius: 6px;
                padding: 4px 10px;
                color: #22d3ee;
                font-size: 10px;
                font-weight: 700;
                letter-spacing: 1px;
            }
        """)

    def set_hotkey(self, hotkey_str):
        """Set a hotkey programmatically (e.g., when loading from saved data)."""
        self._current_hotkey = hotkey_str
        self.setText(self._format_display(hotkey_str))
        self._normal_style()

    def get_hotkey(self):
        """Return the current hotkey string (e.g., 'ctrl+shift+y')."""
        return self._current_hotkey

    def _format_display(self, hotkey):
        """Make it pretty: 'ctrl+shift+y' → 'Ctrl + Shift + Y'."""
        if not hotkey:
            return ""
        parts = hotkey.split('+')
        return ' + '.join([p.upper() if len(p) == 1 else p.capitalize() for p in parts])

    def mousePressEvent(self, event):
        """Click → start recording."""
        super().mousePressEvent(event)
        self._start_recording()

    def focusInEvent(self, event):
        super().focusInEvent(event)
        if not self.recording:
            self._start_recording()

    def focusOutEvent(self, event):
        super().focusOutEvent(event)
        if self.recording:
            self._stop_recording()

    def _start_recording(self):
        self.recording = True
        self._pressed_modifiers = set()
        self.setText("◉  PRESS KEYS NOW...")
        self._recording_style()

    def _stop_recording(self):
        self.recording = False
        if self._current_hotkey:
            self.setText(self._format_display(self._current_hotkey))
            self._success_style()
            QTimer.singleShot(1500, self._normal_style)
        else:
            self.setText("")
            self._normal_style()

    def keyPressEvent(self, event: QKeyEvent):
        if not self.recording:
            super().keyPressEvent(event)
            return

        key = event.key()

        # Escape → cancel
        if key == Qt.Key.Key_Escape:
            self._current_hotkey = ""
            self.setText("")
            self._stop_recording()
            self.clearFocus()
            return

        # Backspace/Delete → clear
        if key in (Qt.Key.Key_Backspace, Qt.Key.Key_Delete):
            self._current_hotkey = ""
            self.setText("")
            self.hotkey_changed.emit("")
            return

        # Track modifiers
        if key in self.MODIFIER_MAP:
            self._pressed_modifiers.add(self.MODIFIER_MAP[key])
            # Show currently pressed modifiers as visual feedback
            mods = self._sort_modifiers(list(self._pressed_modifiers))
            display = ' + '.join([m.capitalize() for m in mods]) + ' + ...'
            self.setText(display.upper())
            return

        # Got a real key — combine with modifiers
        key_name = self._get_key_name(event)
        if not key_name:
            return

        # Build hotkey string
        mods = self._sort_modifiers(list(self._pressed_modifiers))
        all_parts = mods + [key_name]
        hotkey = '+'.join(all_parts)

        self._current_hotkey = hotkey
        self.hotkey_changed.emit(hotkey)
        self._stop_recording()
        self.clearFocus()

    def keyReleaseEvent(self, event: QKeyEvent):
        if not self.recording:
            super().keyReleaseEvent(event)
            return

        key = event.key()
        # Remove from modifiers when released
        if key in self.MODIFIER_MAP:
            self._pressed_modifiers.discard(self.MODIFIER_MAP[key])

    def _get_key_name(self, event):
        """Convert key event to lowercase name."""
        key = event.key()

        # Special keys
        if key in self.SPECIAL_KEYS:
            return self.SPECIAL_KEYS[key]

        # Letters A-Z
        if Qt.Key.Key_A <= key <= Qt.Key.Key_Z:
            return chr(key).lower()

        # Numbers 0-9
        if Qt.Key.Key_0 <= key <= Qt.Key.Key_9:
            return chr(key)

        # Other printable keys
        text = event.text().lower().strip()
        if text and text.isprintable() and len(text) == 1:
            return text

        return None

    def _sort_modifiers(self, mods):
        """Sort modifiers in standard order: ctrl, shift, alt, win."""
        order = {'ctrl': 0, 'shift': 1, 'alt': 2, 'win': 3}
        return sorted(mods, key=lambda m: order.get(m, 99))