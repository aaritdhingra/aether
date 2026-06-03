"""Custom animated HUD-style icons for top bar."""

from PyQt6.QtWidgets import QPushButton
from PyQt6.QtCore import Qt, QTimer, QPointF
from PyQt6.QtGui import QPainter, QPen, QColor, QBrush
import math


class BaseHUDButton(QPushButton):
    """Base class for animated HUD-style icons."""

    def __init__(self):
        super().__init__()
        self.setFixedSize(42, 42)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.angle = 0
        self.hover = False
        self.pulse = 0

        self.timer = QTimer()
        self.timer.timeout.connect(self._tick)
        self.timer.start(50)

        self.setStyleSheet("QPushButton { background: transparent; border: none; }")

    def _tick(self):
        self.angle = (self.angle + 1.2) % 360
        self.pulse = (self.pulse + 0.08) % (2 * math.pi)
        self.update()

    def enterEvent(self, event):
        self.hover = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.hover = False
        self.update()
        super().leaveEvent(event)


class ProtocolIconButton(BaseHUDButton):
    """Rotating hexagon + counter-rotating triangle."""

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        cx, cy = self.width() / 2, self.height() / 2
        R = 18
        accent = QColor(216, 180, 254) if self.hover else QColor(192, 132, 252)

        if self.hover:
            p.setBrush(QBrush(QColor(168, 85, 247, 50)))
            p.setPen(QPen(accent, 1.5))
        else:
            p.setBrush(QBrush(QColor(30, 12, 60, 100)))
            p.setPen(QPen(QColor(168, 85, 247, 120), 1))
        p.drawEllipse(QPointF(cx, cy), R + 2, R + 2)

        p.setPen(QPen(accent, 1.8))
        p.setBrush(Qt.BrushStyle.NoBrush)
        points = []
        for i in range(6):
            a = math.radians(self.angle + i * 60)
            points.append(QPointF(cx + R * math.cos(a), cy + R * math.sin(a)))
        for i in range(6):
            p.drawLine(points[i], points[(i + 1) % 6])

        r2 = R * 0.55
        p.setPen(QPen(QColor(34, 211, 238, 220), 1.5))
        tri = []
        for i in range(3):
            a = math.radians(-self.angle * 1.5 + i * 120)
            tri.append(QPointF(cx + r2 * math.cos(a), cy + r2 * math.sin(a)))
        for i in range(3):
            p.drawLine(tri[i], tri[(i + 1) % 3])

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(QColor(168, 85, 247)))
        p.drawEllipse(QPointF(cx, cy), 3, 3)
        p.setBrush(QBrush(QColor(243, 232, 255)))
        p.drawEllipse(QPointF(cx, cy), 1.2, 1.2)


class MicIconButton(BaseHUDButton):
    """Animated mic with pulsing rings."""

    def __init__(self):
        super().__init__()
        self.active = False

    def set_active(self, active):
        self.active = active
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        cx, cy = self.width() / 2, self.height() / 2
        R = 18

        if self.active:
            accent = QColor(134, 239, 172) if self.hover else QColor(74, 222, 128)
            glow = QColor(74, 222, 128)
        else:
            accent = QColor(216, 180, 254) if self.hover else QColor(192, 132, 252)
            glow = QColor(168, 85, 247)

        if self.hover:
            p.setBrush(QBrush(QColor(glow.red(), glow.green(), glow.blue(), 50)))
            p.setPen(QPen(accent, 1.5))
        else:
            p.setBrush(QBrush(QColor(30, 12, 60, 100)))
            p.setPen(QPen(QColor(glow.red(), glow.green(), glow.blue(), 120), 1))
        p.drawEllipse(QPointF(cx, cy), R + 2, R + 2)

        if self.active:
            for i in range(3):
                pulse_r = R - 2 + (math.sin(self.pulse + i * 0.8) * 4 + 4)
                alpha = max(0, int(180 - i * 50))
                p.setPen(QPen(QColor(74, 222, 128, alpha), 1.2))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawEllipse(QPointF(cx, cy), pulse_r, pulse_r)

        p.setPen(QPen(accent, 1.8))
        p.setBrush(QBrush(QColor(accent.red(), accent.green(), accent.blue(), 80)))
        mic_w, mic_h = 8, 12
        p.drawRoundedRect(
            int(cx - mic_w / 2), int(cy - mic_h / 2 - 2),
            mic_w, mic_h, 4, 4
        )

        p.setPen(QPen(accent, 1.8))
        p.setBrush(Qt.BrushStyle.NoBrush)
        from PyQt6.QtCore import QRectF
        arc_rect = QRectF(cx - 7, cy - 2, 14, 10)
        p.drawArc(arc_rect, 180 * 16, 180 * 16)
        p.drawLine(QPointF(cx, cy + 8), QPointF(cx, cy + 12))
        p.drawLine(QPointF(cx - 4, cy + 12), QPointF(cx + 4, cy + 12))


class SettingsIconButton(BaseHUDButton):
    """Animated gear icon with rotating teeth."""

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        cx, cy = self.width() / 2, self.height() / 2
        R = 18
        accent = QColor(216, 180, 254) if self.hover else QColor(192, 132, 252)
        glow = QColor(168, 85, 247)

        if self.hover:
            p.setBrush(QBrush(QColor(168, 85, 247, 50)))
            p.setPen(QPen(accent, 1.5))
        else:
            p.setBrush(QBrush(QColor(30, 12, 60, 100)))
            p.setPen(QPen(QColor(168, 85, 247, 120), 1))
        p.drawEllipse(QPointF(cx, cy), R + 2, R + 2)

        outer_r = R * 0.85
        inner_r = R * 0.65
        teeth = 8

        p.setPen(QPen(accent, 1.8))
        p.setBrush(Qt.BrushStyle.NoBrush)

        for i in range(teeth):
            a = math.radians(self.angle + i * (360 / teeth))
            x1 = cx + inner_r * math.cos(a)
            y1 = cy + inner_r * math.sin(a)
            x2 = cx + outer_r * math.cos(a)
            y2 = cy + outer_r * math.sin(a)
            p.drawLine(QPointF(x1, y1), QPointF(x2, y2))

        p.setPen(QPen(accent, 1.5))
        p.drawEllipse(QPointF(cx, cy), inner_r, inner_r)

        p.setPen(QPen(QColor(34, 211, 238, 200), 1.2))
        small_r = inner_r * 0.6
        for i in range(6):
            a = math.radians(-self.angle * 1.5 + i * 60)
            x1 = cx + small_r * 0.7 * math.cos(a)
            y1 = cy + small_r * 0.7 * math.sin(a)
            x2 = cx + small_r * math.cos(a)
            y2 = cy + small_r * math.sin(a)
            p.drawLine(QPointF(x1, y1), QPointF(x2, y2))

        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(glow))
        p.drawEllipse(QPointF(cx, cy), 3, 3)
        p.setBrush(QBrush(QColor(243, 232, 255)))
        p.drawEllipse(QPointF(cx, cy), 1.2, 1.2)


class ScreenshotIconButton(BaseHUDButton):
    """Camera-style icon with shutter rings."""

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        cx, cy = self.width() / 2, self.height() / 2
        R = 18
        accent = QColor(252, 211, 77) if self.hover else QColor(251, 191, 36)  # yellow
        glow = QColor(245, 158, 11)

        # Background circle
        if self.hover:
            p.setBrush(QBrush(QColor(251, 191, 36, 50)))
            p.setPen(QPen(accent, 1.5))
        else:
            p.setBrush(QBrush(QColor(30, 12, 60, 100)))
            p.setPen(QPen(QColor(251, 191, 36, 120), 1))
        p.drawEllipse(QPointF(cx, cy), R + 2, R + 2)

        # Camera body rectangle
        p.setPen(QPen(accent, 1.8))
        p.setBrush(QBrush(QColor(accent.red(), accent.green(), accent.blue(), 60)))
        body_w, body_h = 22, 16
        p.drawRoundedRect(
            int(cx - body_w / 2), int(cy - body_h / 2 + 1),
            body_w, body_h, 3, 3
        )

        # Camera viewfinder bump (top)
        p.setBrush(QBrush(QColor(accent.red(), accent.green(), accent.blue(), 80)))
        p.drawRoundedRect(
            int(cx - 4), int(cy - body_h / 2 - 2),
            8, 4, 1, 1
        )

        # Rotating lens rings
        lens_r = 5.5
        for i in range(3):
            ring_r = lens_r - i * 1.3 + math.sin(self.pulse + i) * 0.3
            alpha = 255 - i * 60
            p.setPen(QPen(QColor(245, 158, 11, alpha), 1.2))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QPointF(cx, cy + 1), ring_r, ring_r)

        # Lens center dot
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(QColor(255, 237, 213)))
        p.drawEllipse(QPointF(cx, cy + 1), 1.5, 1.5)

        # Flash indicator dot
        p.setBrush(QBrush(QColor(34, 211, 238)))
        p.drawEllipse(QPointF(cx + 7, cy - 4), 1.2, 1.2)