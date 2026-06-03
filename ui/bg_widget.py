from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QTimer, QPointF
from PyQt6.QtGui import QPainter, QColor, QBrush, QRadialGradient
import math


class GlowBackground(QWidget):
    """Animated background — blobs color + opacity change with theme/transparency."""

    def __init__(self):
        super().__init__()
        self.t = 0
        self.theme_colors = [
            (168, 85, 247),   # purple
            (236, 72, 153),   # pink
            (139, 92, 246),   # violet
        ]
        self.opacity_strength = 55  # base alpha for blobs (controls visibility)
        self.bg_color = "#08010f"
        self._build_blobs()

        self.timer = QTimer()
        self.timer.timeout.connect(self.animate)
        self.timer.start(40)

    def _build_blobs(self):
        c1, c2, c3 = self.theme_colors
        a = self.opacity_strength
        self.blobs = [
            {"x": 0.2,  "y": 0.3,  "r": 380, "color": (*c1, a),         "sx": 0.0008,  "sy": 0.0006},
            {"x": 0.8,  "y": 0.2,  "r": 340, "color": (*c2, int(a*0.8)), "sx": -0.0007, "sy": 0.0009},
            {"x": 0.7,  "y": 0.8,  "r": 400, "color": (*c3, int(a*0.85)),"sx": 0.0006,  "sy": -0.0008},
            {"x": 0.15, "y": 0.85, "r": 360, "color": (*c1, int(a*0.9)), "sx": -0.0009, "sy": -0.0005},
            {"x": 0.5,  "y": 0.5,  "r": 280, "color": (*c2, int(a*0.7)), "sx": 0.0005,  "sy": 0.0007},
        ]

    def apply_theme(self, theme_dict, transparency):
        """Called from main_window when settings change."""
        self.theme_colors = [
            theme_dict.get('blob1', (168, 85, 247)),
            theme_dict.get('blob2', (236, 72, 153)),
            theme_dict.get('blob3', (139, 92, 246)),
        ]
        self.bg_color = theme_dict.get('bg_primary', '#08010f')
        # transparency 0.05–0.80 → blob alpha 20–140 (higher transparency = more visible blobs)
        self.opacity_strength = int(20 + transparency * 150)
        self._build_blobs()
        self.update()

    def animate(self):
        self.t += 1
        for b in self.blobs:
            b["x"] += b["sx"]
            b["y"] += b["sy"]
            if b["x"] < 0.05 or b["x"] > 0.95:
                b["sx"] *= -1
            if b["y"] < 0.05 or b["y"] > 0.95:
                b["sy"] *= -1
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor(self.bg_color))

        w, h = self.width(), self.height()
        p.setPen(Qt.PenStyle.NoPen)
        for b in self.blobs:
            cx = b["x"] * w
            cy = b["y"] * h
            pulse = 1 + math.sin(self.t * 0.02 + b["x"] * 5) * 0.05
            r = b["r"] * pulse
            grad = QRadialGradient(cx, cy, r)
            c = QColor(*b["color"])
            grad.setColorAt(0, c)
            c2 = QColor(c.red(), c.green(), c.blue(), 0)
            grad.setColorAt(1, c2)
            p.setBrush(QBrush(grad))
            p.drawEllipse(QPointF(cx, cy), r, r)