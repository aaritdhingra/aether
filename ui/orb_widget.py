from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QTimer, QPointF
from PyQt6.QtGui import QPainter, QPen, QColor, QBrush, QRadialGradient, QLinearGradient
import math
import random


class OrbWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(380, 380)
        self.setMaximumSize(420, 420)
        self.angle = 0
        self.pulse = 0
        self.scan_angle = 0
        self.particles = []
        self.outer_particles = []
        self.energy_lines = []

        # === STATE (controls color + animation intensity) ===
        self.state = "STANDBY"  # STANDBY, LISTENING, THINKING, SPEAKING
        self.state_colors = {
            "STANDBY":   {"primary": (168, 85, 247), "secondary": (34, 211, 238), "intensity": 1.0},
            "LISTENING": {"primary": (74, 222, 128), "secondary": (34, 211, 238), "intensity": 1.8},
            "THINKING":  {"primary": (251, 191, 36), "secondary": (251, 146, 60), "intensity": 1.4},
            "SPEAKING":  {"primary": (236, 72, 153), "secondary": (192, 132, 252), "intensity": 1.6},
        }

        self._init_particles()

        self.timer = QTimer()
        self.timer.timeout.connect(self.animate)
        self.timer.start(30)

    def set_state(self, state):
        """Change orb visual state."""
        if state in self.state_colors:
            self.state = state
            self.update()

    def _init_particles(self):
        for _ in range(70):
            self.particles.append({
                'angle': random.uniform(0, 360),
                'radius': random.uniform(30, 125),
                'size': random.uniform(0.8, 2.2),
                'speed': random.uniform(0.15, 0.6),
                'opacity': random.randint(120, 240),
                'color_shift': random.random(),
            })
        for _ in range(35):
            self.outer_particles.append({
                'angle': random.uniform(0, 360),
                'radius': random.uniform(165, 195),
                'size': random.uniform(0.5, 1.6),
                'speed': random.uniform(0.08, 0.3),
                'opacity': random.randint(60, 150),
            })
        for _ in range(6):
            self.energy_lines.append({
                'angle': random.uniform(0, 360),
                'length': random.uniform(60, 140),
                'speed': random.uniform(0.5, 1.5),
            })

    def animate(self):
        intensity = self.state_colors[self.state]["intensity"]
        self.angle = (self.angle + 0.4 * intensity) % 360
        self.scan_angle = (self.scan_angle + 1.5 * intensity) % 360
        self.pulse = (self.pulse + 0.04 * intensity) % (2 * math.pi)

        for p in self.particles:
            p['angle'] = (p['angle'] + p['speed'] * intensity) % 360
        for p in self.outer_particles:
            p['angle'] = (p['angle'] + p['speed'] * intensity) % 360
        for line in self.energy_lines:
            line['angle'] = (line['angle'] + line['speed'] * intensity) % 360
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        cx, cy = self.width() / 2, self.height() / 2
        base_radius = 150
        intensity = self.state_colors[self.state]["intensity"]
        pulse_offset = math.sin(self.pulse) * 3 * intensity
        radius = base_radius + pulse_offset

        primary = self.state_colors[self.state]["primary"]
        secondary = self.state_colors[self.state]["secondary"]

        # ===== HALO RINGS =====
        for i in range(5):
            halo_r = radius + 22 + i * 10
            alpha = int(22 - i * 4)
            painter.setPen(QPen(QColor(*primary, alpha), 1.2))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(QPointF(cx, cy), halo_r, halo_r)

        # ===== OUTER PARTICLES =====
        painter.setPen(Qt.PenStyle.NoPen)
        for p in self.outer_particles:
            rad = math.radians(p['angle'])
            x = cx + p['radius'] * math.cos(rad)
            y = cy + p['radius'] * math.sin(rad)
            color = QColor(*primary, p['opacity'])
            painter.setBrush(QBrush(color))
            painter.drawEllipse(QPointF(x, y), p['size'], p['size'])

        # ===== OUTER WAVY (secondary color) =====
        painter.setPen(QPen(QColor(*secondary, 110), 1.2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        points = []
        for i in range(0, 360, 2):
            rad = math.radians(i)
            wave = math.sin(rad * 6 + math.radians(self.angle * 2)) * 5 * intensity
            r = radius + wave + 12
            x = cx + r * math.cos(rad)
            y = cy + r * math.sin(rad)
            points.append(QPointF(x, y))
        for i in range(len(points)):
            painter.drawLine(points[i], points[(i + 1) % len(points)])

        # ===== INNER WAVY (primary color) =====
        painter.setPen(QPen(QColor(*primary, 170), 1.5))
        points = []
        for i in range(0, 360, 2):
            rad = math.radians(i)
            wave = math.sin(rad * 8 + math.radians(-self.angle * 3)) * 6 * intensity
            r = radius + wave
            x = cx + r * math.cos(rad)
            y = cy + r * math.sin(rad)
            points.append(QPointF(x, y))
        for i in range(len(points)):
            painter.drawLine(points[i], points[(i + 1) % len(points)])

        # ===== INNER GLOW =====
        gradient = QRadialGradient(cx, cy, radius)
        gradient.setColorAt(0, QColor(*primary, 120))
        gradient.setColorAt(0.3, QColor(*primary, 75))
        gradient.setColorAt(0.65, QColor(*primary, 40))
        gradient.setColorAt(1, QColor(15, 5, 32, 0))
        painter.setBrush(QBrush(gradient))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QPointF(cx, cy), radius, radius)

        # ===== ENERGY LINES =====
        for line in self.energy_lines:
            rad = math.radians(line['angle'])
            end_x = cx + line['length'] * math.cos(rad)
            end_y = cy + line['length'] * math.sin(rad)
            grad = QLinearGradient(cx, cy, end_x, end_y)
            grad.setColorAt(0, QColor(*primary, 0))
            grad.setColorAt(0.5, QColor(*primary, 110))
            grad.setColorAt(1, QColor(*secondary, 190))
            painter.setPen(QPen(QBrush(grad), 1.1))
            painter.drawLine(QPointF(cx, cy), QPointF(end_x, end_y))

        # ===== INNER PARTICLES =====
        painter.setPen(Qt.PenStyle.NoPen)
        for p in self.particles:
            rad = math.radians(p['angle'])
            x = cx + p['radius'] * math.cos(rad)
            y = cy + p['radius'] * math.sin(rad)
            if p['color_shift'] > 0.7:
                color = QColor(*secondary, p['opacity'])
            else:
                color = QColor(*primary, p['opacity'])
            painter.setBrush(QBrush(color))
            painter.drawEllipse(QPointF(x, y), p['size'], p['size'])

        # ===== SCAN LINE =====
        scan_rad = math.radians(self.scan_angle)
        end_x = cx + radius * math.cos(scan_rad)
        end_y = cy + radius * math.sin(scan_rad)
        scan_grad = QLinearGradient(cx, cy, end_x, end_y)
        scan_grad.setColorAt(0, QColor(*secondary, 0))
        scan_grad.setColorAt(0.6, QColor(*secondary, 80))
        scan_grad.setColorAt(1, QColor(*secondary, 220))
        painter.setPen(QPen(QBrush(scan_grad), 2))
        painter.drawLine(QPointF(cx, cy), QPointF(end_x, end_y))

        # ===== LISTENING SPECIAL: pulsing voice rings =====
        if self.state == "LISTENING":
            for i in range(3):
                pulse_r = radius * 0.3 + (math.sin(self.pulse + i * 1.0) * 30 + 30)
                alpha = max(0, int(200 - pulse_r * 0.8))
                painter.setPen(QPen(QColor(*primary, alpha), 2))
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawEllipse(QPointF(cx, cy), pulse_r, pulse_r)

        # ===== SPEAKING SPECIAL: rippling waveform =====
        if self.state == "SPEAKING":
            for i in range(4):
                ring_r = radius * 0.4 + (math.sin(self.pulse * 2 + i * 0.7) * 20 + 20)
                alpha = max(0, int(180 - ring_r * 0.6))
                painter.setPen(QPen(QColor(*primary, alpha), 1.8))
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawEllipse(QPointF(cx, cy), ring_r, ring_r)

        # ===== THINKING SPECIAL: rotating dashed ring =====
        if self.state == "THINKING":
            painter.setPen(QPen(QColor(*primary, 200), 2, Qt.PenStyle.DashLine))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            from PyQt6.QtCore import QRectF
            think_r = radius * 0.7
            rect = QRectF(cx - think_r, cy - think_r, think_r * 2, think_r * 2)
            painter.drawArc(rect, int(self.angle * 16), 90 * 16)
            painter.drawArc(rect, int((self.angle + 180) * 16), 90 * 16)

        # ===== DIAMOND GLOW RINGS =====
        for i in range(4):
            glow_r = 24 + i * 5
            alpha = 55 - i * 11
            painter.setPen(QPen(QColor(*primary, alpha), 1))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(QPointF(cx, cy), glow_r, glow_r)

        # ===== CENTER DIAMOND =====
        diamond_size = 18 + (3 * intensity if self.state != "STANDBY" else 0)
        diamond = [
            QPointF(cx, cy - diamond_size),
            QPointF(cx + diamond_size, cy),
            QPointF(cx, cy + diamond_size),
            QPointF(cx - diamond_size, cy),
        ]
        diamond_grad = QRadialGradient(cx, cy, diamond_size)
        diamond_grad.setColorAt(0, QColor(255, 255, 255, 255))
        diamond_grad.setColorAt(0.5, QColor(*primary, 220))
        diamond_grad.setColorAt(1, QColor(*primary, 180))
        painter.setBrush(QBrush(diamond_grad))
        painter.setPen(QPen(QColor(*primary, 255), 2))
        painter.drawPolygon(diamond)

        # Inner highlight diamond
        small_size = 7
        small_diamond = [
            QPointF(cx, cy - small_size),
            QPointF(cx + small_size, cy),
            QPointF(cx, cy + small_size),
            QPointF(cx - small_size, cy),
        ]
        painter.setBrush(QBrush(QColor(255, 255, 255, 220)))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPolygon(small_diamond)