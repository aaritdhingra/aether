from PyQt6.QtWidgets import QWidget, QHBoxLayout
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPainter, QColor, QBrush, QRadialGradient


class GlowDot(QWidget):
    """Small glowing purple/cyan dot for panel corners."""
    def __init__(self, color="#c084fc", size=10):
        super().__init__()
        self.color = QColor(color)
        self.dot_size = size
        self.setFixedSize(size + 4, size + 4)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        cx, cy = self.width() / 2, self.height() / 2
        # Outer glow
        grad = QRadialGradient(cx, cy, self.dot_size)
        c = QColor(self.color)
        c.setAlpha(120)
        grad.setColorAt(0, c)
        grad.setColorAt(1, QColor(self.color.red(), self.color.green(), self.color.blue(), 0))
        p.setBrush(QBrush(grad))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(0, 0, self.width(), self.height())
        # Solid center
        p.setBrush(QBrush(self.color))
        r = self.dot_size / 2
        p.drawEllipse(int(cx - r/1.4), int(cy - r/1.4), int(r*1.4), int(r*1.4))


class CornerDots(QWidget):
    """3 glowing dots row for top-right of panels."""
    def __init__(self, colors=None):
        super().__init__()
        if colors is None:
            colors = ["#ec4899", "#c084fc", "#22d3ee"]  # pink, purple, cyan
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        for c in colors:
            layout.addWidget(GlowDot(c, 8))