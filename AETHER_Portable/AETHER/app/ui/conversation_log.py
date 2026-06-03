from PyQt6.QtWidgets import (QFrame, QVBoxLayout, QHBoxLayout, QLabel,
                              QTextEdit, QPushButton, QLineEdit, QWidget)
from PyQt6.QtCore import Qt, pyqtSignal
from datetime import datetime
from ui.styles import COLORS
from ui.corner_dots import CornerDots
from ui.holo_panel import HoloFrame
from ui.command_popup import CommandPopup
from ui.traffic_lights import TrafficLights


class CommandLineEdit(QLineEdit):
    """LineEdit with arrow key navigation for popup."""
    arrow_up = pyqtSignal()
    arrow_down = pyqtSignal()
    enter_pressed_with_popup = pyqtSignal()
    popup_visible_check = None

    def keyPressEvent(self, event):
        key = event.key()
        popup_open = self.popup_visible_check() if self.popup_visible_check else False
        if popup_open:
            if key == Qt.Key.Key_Up:
                self.arrow_up.emit()
                return
            if key == Qt.Key.Key_Down:
                self.arrow_down.emit()
                return
            if key in (Qt.Key.Key_Tab, Qt.Key.Key_Right):
                self.enter_pressed_with_popup.emit()
                return
            if key == Qt.Key.Key_Escape:
                # Hide popup, keep focus
                self.parent()._hide_popup_if_any()
                return
        super().keyPressEvent(event)


class ConversationLog(HoloFrame):
    message_sent = pyqtSignal(str)

    def __init__(self):
        self.entry_count = 0
        super().__init__(accent="cyan")
        self.setObjectName("glassPanel")
        self.setFixedHeight(290)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 14, 20, 16)
        layout.setSpacing(10)

        # ===== Header with functional traffic lights =====
        header = QHBoxLayout()
        header.setSpacing(7)

        self._traffic = TrafficLights(window=None, allow_minimize=True)
        header.addWidget(self._traffic)

        header.addSpacing(15)

        title = QLabel("A.E.T.H.E.R  ◇  CONVERSATION LOG")
        title.setStyleSheet(
            f"color: {COLORS['purple_light']}; font-size: 11px; "
            f"font-weight: 700; letter-spacing: 2px;"
        )
        header.addWidget(title)
        header.addStretch()

        self.clear_btn = QPushButton("Clear")
        self.clear_btn.setObjectName("clearBtn")
        self.clear_btn.clicked.connect(self.clear_log)
        header.addWidget(self.clear_btn)

        self.count_label = QLabel("0 entries")
        self.count_label.setStyleSheet(f"color: {COLORS['text_faded']}; font-size: 10px;")
        header.addWidget(self.count_label)
        header.addSpacing(8)
        header.addWidget(CornerDots())

        layout.addLayout(header)

        # ===== Log area =====
        self.log = QTextEdit()
        self.log.setObjectName("logBox")
        self.log.setReadOnly(True)
        layout.addWidget(self.log, 1)

        # ===== Input row =====
        input_row = QHBoxLayout()
        input_row.setSpacing(10)

        self.input_box = CommandLineEdit()
        self.input_box.setObjectName("chatInput")
        self.input_box.setPlaceholderText("  Type a message or /command...")
        self.input_box.returnPressed.connect(self._send)
        self.input_box.textChanged.connect(self._on_text_changed)
        self.input_box.setMinimumHeight(40)
        input_row.addWidget(self.input_box, 1)

        self.send_btn = QPushButton("SEND")
        self.send_btn.setObjectName("sendBtn")
        self.send_btn.clicked.connect(self._send)
        input_row.addWidget(self.send_btn)
        layout.addLayout(input_row)

        # ===== Command popup =====
        self.popup = CommandPopup(self)
        self.popup.set_input_ref(self.input_box)  # so popup returns focus
        self.popup.command_selected.connect(self._on_command_selected)
        self.popup.hide()

        self.input_box.popup_visible_check = lambda: self.popup.isVisible()
        self.input_box.arrow_up.connect(self.popup.move_up)
        self.input_box.arrow_down.connect(self.popup.move_down)
        self.input_box.enter_pressed_with_popup.connect(self.popup.select_current)

    def connect_window(self, window):
        """Wire traffic lights to actual window."""
        self._traffic.window_ref = window

    def _hide_popup_if_any(self):
        """Called by input box on Escape."""
        if self.popup.isVisible():
            self.popup.hide()

    def _on_text_changed(self, text):
        if text.startswith('/'):
            ok = self.popup.filter(text)
            if ok:
                self._show_popup()
            else:
                self.popup.hide()
        else:
            self.popup.hide()

    def _show_popup(self):
        """Position compact popup above input box. KEEP focus on input."""
        pos = self.input_box.mapToGlobal(self.input_box.rect().topLeft())
        popup_w = 290
        self.popup.setFixedWidth(popup_w)
        x = pos.x() + 4
        y = pos.y() - self.popup.height() - 6
        self.popup.move(x, y)
        self.popup.show()
        # Don't raise — keep focus on input box
        # User can keep typing or click an item

    def _on_command_selected(self, cmd):
        """Called when user picks a command from popup."""
        # Set text + add space for argument
        self.input_box.setText(cmd + " ")
        # Force focus back to input box
        self.input_box.setFocus()
        self.input_box.activateWindow()
        # Move cursor to end
        self.input_box.setCursorPosition(len(self.input_box.text()))

    def _send(self):
        text = self.input_box.text().strip()
        if text:
            self.popup.hide()
            self.add_entry("USER", text)
            self.message_sent.emit(text)
            self.input_box.clear()
            # Keep focus on input box for next message
            self.input_box.setFocus()

    def add_entry(self, source, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        color = COLORS['green']
        if source == "SYS":
            color = COLORS['cyan']
        elif source == "MIC":
            color = COLORS['yellow']
        elif source == "USER":
            color = COLORS['purple_glow']
        elif source == "AETHER":
            color = COLORS['green']
        elif source == "PROTO":
            color = COLORS['pink']

        html = (
            f'<span style="color:{COLORS["text_faded"]}">{timestamp}</span>  '
            f'<span style="color:{color}; font-weight:bold">{source:<7}</span>  '
            f'<span style="color:{COLORS["text"]}">{message}</span><br>'
        )
        self.log.insertHtml(html)
        self.log.verticalScrollBar().setValue(self.log.verticalScrollBar().maximum())
        self.entry_count += 1
        self.count_label.setText(f"{self.entry_count} entries")

    def clear_log(self):
        self.log.clear()
        self.entry_count = 0
        self.count_label.setText("0 entries")