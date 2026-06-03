from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QListWidget,
                              QListWidgetItem, QFrame, QHBoxLayout)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor


COMMANDS = [
    ("/help",    "Show all commands"),
    ("/clear",   "Clear conversation log"),
    ("/reset",   "Reset AETHER memory"),
    ("/history", "Show last 5 messages"),
    ("/time",    "Show current time"),
    ("/date",    "Show today's date"),
    ("/online",  "Check internet status"),
    ("/model",   "Show active AI model"),
    ("/about",   "About AETHER"),
    ("/admin",   "Show admin mode status"),
    ("/say",     "Make AETHER repeat text"),
    ("/weather", "Get weather for a city"),
    ("/open",    "Open an app (notepad, chrome...)"),
    ("/roll",    "Roll a dice"),
    ("/coin",    "Toss a coin"),
    ("/timer",   "Set a timer in seconds"),
    ("/joke",    "Get a random joke"),
    ("/specs",   "Show system specs"),
    ("/mics",    "List available microphones"),
]


class CommandPopup(QFrame):
    """Compact solid popup above input box (WhatsApp style)."""
    command_selected = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(None)
        self._input_ref = None  # reference to input box for focus return
        self.setObjectName("cmdPopup")
        self.setWindowFlags(
            Qt.WindowType.Popup |
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.NoDropShadowWindowHint
        )

        self.setStyleSheet("""
            QFrame#cmdPopup {
                background-color: #1a0b35;
                border: 1px solid #a855f7;
                border-radius: 10px;
            }
            QListWidget {
                background-color: #1a0b35;
                border: none;
                color: #e9d5ff;
                font-family: 'Segoe UI', sans-serif;
                font-size: 10px;
                outline: 0;
                padding: 2px;
            }
            QListWidget::item {
                padding: 4px 10px;
                border-radius: 4px;
                margin: 1px 2px;
                background-color: transparent;
            }
            QListWidget::item:hover {
                background-color: #2d1657;
            }
            QListWidget::item:selected {
                background-color: #a855f7;
                color: white;
            }
            QLabel#header {
                color: #c084fc;
                font-size: 9px;
                font-weight: 700;
                letter-spacing: 1.5px;
                padding: 5px 10px 2px 10px;
                background-color: #1a0b35;
                border: none;
            }
            QScrollBar:vertical {
                background: #13072e;
                width: 6px;
                border-radius: 3px;
                margin: 2px 2px 2px 0px;
            }
            QScrollBar::handle:vertical {
                background: #a855f7;
                border-radius: 3px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background: #c084fc;
            }
            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0;
                border: none;
            }
            QScrollBar::add-page:vertical,
            QScrollBar::sub-page:vertical {
                background: transparent;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 4)
        layout.setSpacing(0)

        header = QLabel("◆  COMMANDS")
        header.setObjectName("header")
        layout.addWidget(header)

        self.list = QListWidget()
        self.list.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        # Single click selects + closes (no need to double-click)
        self.list.itemClicked.connect(self._on_item_clicked)
        layout.addWidget(self.list)

        self.all_items = COMMANDS
        self.item_height = 22
        self.header_height = 24
        self.max_visible = 6
        self.filter("")

    def set_input_ref(self, input_box):
        """Save reference to input box for focus return."""
        self._input_ref = input_box

    def filter(self, text):
        """Filter commands by prefix match."""
        self.list.clear()
        text = text.lower().strip()
        matched = 0
        for cmd, desc in self.all_items:
            if not text or cmd.startswith(text):
                item = QListWidgetItem(f"{cmd:<10}  {desc}")
                item.setData(Qt.ItemDataRole.UserRole, cmd)
                item.setSizeHint(item.sizeHint().__class__(0, self.item_height))
                self.list.addItem(item)
                matched += 1

        if matched == 0:
            self.hide()
            return False

        visible = min(matched, self.max_visible)
        total_h = self.header_height + (visible * self.item_height) + 10
        self.setFixedHeight(total_h)

        if self.list.count() > 0:
            self.list.setCurrentRow(0)
        return True

    def _on_item_clicked(self, item):
        cmd = item.data(Qt.ItemDataRole.UserRole)
        self.command_selected.emit(cmd)
        self.hide()
        # Return focus to input box so user can type without clicking
        if self._input_ref:
            self._input_ref.setFocus()
            # Move cursor to end
            self._input_ref.setCursorPosition(len(self._input_ref.text()))

    def move_up(self):
        row = self.list.currentRow()
        if row > 0:
            self.list.setCurrentRow(row - 1)
            self.list.scrollToItem(self.list.currentItem())

    def move_down(self):
        row = self.list.currentRow()
        if row < self.list.count() - 1:
            self.list.setCurrentRow(row + 1)
            self.list.scrollToItem(self.list.currentItem())

    def select_current(self):
        item = self.list.currentItem()
        if item:
            self._on_item_clicked(item)