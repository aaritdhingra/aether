from PyQt6.QtWidgets import QFrame
from PyQt6.QtCore import Qt, QTimer, QPointF, QRectF
from PyQt6.QtGui import QPainter, QPen, QColor, QBrush, QLinearGradient, QPainterPath


class HoloFrame(QFrame):
    """Holographic glass frame with corner brackets, scanlines & shimmer border."""

    def __init__(self, accent="purple"):
        super().__init__()
        self.accent = accent  # "purple", "cyan", "pink"
        self.shimmer = 0
        self.scanline_y = 0

        self.timer = QTimer()
        self.timer.timeout.connect(self._animate)
        self.timer.start(50)

    def _animate(self):
        self.shimmer = (self.shimmer + 1) % 360
        self.scanline_y = (self.scanline_y + 2) % (self.height() + 40)
        self.update()

    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        w, h = self.width(), self.height()
        radius = 14

        # ===== Inner glow (soft) =====
        path = QPainterPath()
        path.addRoundedRect(QRectF(1, 1, w - 2, h - 2), radius, radius)
        p.setClipPath(path)

        # ===== Scanlines (subtle horizontal lines) =====
        p.setPen(QPen(QColor(192, 132, 252, 8), 1))
        for y in range(0, h, 3):
            p.drawLine(0, y, w, y)

        # ===== Moving scanline highlight =====
        scan_grad = QLinearGradient(0, self.scanline_y - 20, 0, self.scanline_y + 20)
        scan_grad.setColorAt(0, QColor(34, 211, 238, 0))
        scan_grad.setColorAt(0.5, QColor(34, 211, 238, 35))
        scan_grad.setColorAt(1, QColor(34, 211, 238, 0))
        p.fillRect(0, self.scanline_y - 20, w, 40, QBrush(scan_grad))

        p.setClipping(False)

        # ===== Animated chromatic border (shimmer) =====
        import math
        shift = math.sin(math.radians(self.shimmer)) * 0.5 + 0.5
        border_grad = QLinearGradient(0, 0, w, h)
        border_grad.setColorAt(0, QColor(192, 132, 252, 180))
        border_grad.setColorAt(shift, QColor(34, 211, 238, 200))
        border_grad.setColorAt(1, QColor(236, 72, 153, 160))
        pen = QPen(QBrush(border_grad), 1.5)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(QRectF(0.5, 0.5, w - 1, h - 1), radius, radius)

        # ===== Corner brackets (sci-fi HUD) =====
        bracket_len = 16
        bracket_color = QColor(103, 232, 249, 230)
        p.setPen(QPen(bracket_color, 2))

        # Top-left
        p.drawLine(6, 14, 6, 6)
        p.drawLine(6, 6, 14, 6)
        # Top-right
        p.drawLine(w - 6, 14, w - 6, 6)
        p.drawLine(w - 6, 6, w - 14, 6)
        # Bottom-left
        p.drawLine(6, h - 14, 6, h - 6)
        p.drawLine(6, h - 6, 14, h - 6)
        # Bottom-right
        p.drawLine(w - 6, h - 14, w - 6, h - 6)
        p.drawLine(w - 6, h - 6, w - 14, h - 6)