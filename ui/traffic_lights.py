"""Mac-style functional traffic light buttons: red=close, yellow=minimize, green=maximize."""

from PyQt6.QtWidgets import QWidget, QHBoxLayout
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPainter, QBrush, QColor, QFont


class TrafficLight(QWidget):
    """One clickable traffic light dot with hover icon."""
    clicked = pyqtSignal()

    def __init__(self, color, icon=""):
        super().__init__()
        self.color = QColor(color)
        self.icon = icon
        self.hover = False
        self.setFixedSize(16, 16)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def enterEvent(self, event):
        self.hover = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.hover = False
        self.update()
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Dark border
        p.setBrush(QBrush(self.color.darker(160)))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(0, 0, 16, 16)

        # Main color
        p.setBrush(QBrush(self.color))
        p.drawEllipse(1, 1, 14, 14)

        # Highlight shine
        highlight = QColor(255, 255, 255, 90)
        p.setBrush(QBrush(highlight))
        p.drawEllipse(4, 2, 7, 5)

        # Icon on hover
        if self.hover and self.icon:
            p.setPen(QColor(0, 0, 0, 220))
            f = QFont("Segoe UI", 7)
            f.setBold(True)
            p.setFont(f)
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.icon)


class TrafficLights(QWidget):
    """Row of 3 traffic lights."""

    def __init__(self, window=None, allow_minimize=True, allow_maximize=False):
        super().__init__()
        self.window_ref = window

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(7)

        self.red = TrafficLight("#ff5f57", "✕")
        self.red.clicked.connect(self._on_close)
        layout.addWidget(self.red)

        self.yellow = TrafficLight("#febc2e", "—")
        if allow_minimize:
            self.yellow.clicked.connect(self._on_minimize)
        layout.addWidget(self.yellow)

        self.green = TrafficLight("#28c840", "+")
        if allow_maximize:
            self.green.clicked.connect(self._on_maximize)
        layout.addWidget(self.green)

    def _on_close(self):
        if self.window_ref:
            self.window_ref.close()

    def _on_minimize(self):
        if self.window_ref:
            self.window_ref.showMinimized()

    def _on_maximize(self):
        if self.window_ref:
            if self.window_ref.isMaximized():
                self.window_ref.showNormal()
            else:
                self.window_ref.showMaximized()