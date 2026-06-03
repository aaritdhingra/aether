"""AETHER Screenshots Gallery Window."""

import os
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QFrame, QScrollArea, QGridLayout)
from PyQt6.QtCore import Qt, pyqtSignal, QSize, QTimer
from PyQt6.QtGui import QIcon, QPixmap
from datetime import datetime

from core.screenshot import ScreenshotManager
from ui.traffic_lights import TrafficLights


class ScreenshotThumb(QFrame):
    clicked = pyqtSignal(str)
    delete_clicked = pyqtSignal(str)

    def __init__(self, filepath, timestamp):
        super().__init__()
        self.filepath = filepath
        self.timestamp = timestamp
        self.setFixedSize(220, 180)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self.setStyleSheet("""
            QFrame {
                background-color: #13072e;
                border: 1px solid #3d2566;
                border-radius: 10px;
            }
            QFrame:hover {
                border: 1px solid #a855f7;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 6)
        layout.setSpacing(4)

        self.img_label = QLabel()
        self.img_label.setFixedSize(204, 115)
        self.img_label.setStyleSheet(
            "background-color: #0a0218; border-radius: 6px; border: none;"
        )
        self.img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._load_thumb()
        layout.addWidget(self.img_label)

        info_row = QHBoxLayout()
        info_row.setContentsMargins(0, 0, 0, 0)
        info_row.setSpacing(4)

        try:
            dt = datetime.fromisoformat(timestamp) if 'T' in str(timestamp) else None
            if dt:
                time_str = dt.strftime("%d %b · %H:%M")
            else:
                time_str = str(timestamp)[:16]
        except:
            time_str = "—"

        time_label = QLabel(time_str)
        time_label.setStyleSheet(
            "color: #c084fc; font-size: 10px; font-weight: 600; border: none;"
        )
        info_row.addWidget(time_label, 1)

        open_btn = QPushButton("⤢")
        open_btn.setFixedSize(24, 24)
        open_btn.setToolTip("Open in viewer")
        open_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #22d3ee;
                border: 1px solid #0e7490; border-radius: 5px;
                font-size: 12px; font-weight: bold;
            }
            QPushButton:hover {
                background: rgba(34, 211, 238, 0.2); border: 1px solid #22d3ee;
            }
        """)
        open_btn.clicked.connect(lambda: self.clicked.emit(self.filepath))
        info_row.addWidget(open_btn)

        del_btn = QPushButton("✕")
        del_btn.setFixedSize(24, 24)
        del_btn.setToolTip("Delete")
        del_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #ef4444;
                border: 1px solid #7f1d1d; border-radius: 5px;
                font-size: 11px; font-weight: bold;
            }
            QPushButton:hover {
                background: rgba(239, 68, 68, 0.2); border: 1px solid #ef4444;
            }
        """)
        del_btn.clicked.connect(lambda: self.delete_clicked.emit(self.filepath))
        info_row.addWidget(del_btn)

        layout.addLayout(info_row)

    def _load_thumb(self):
        try:
            if os.path.exists(self.filepath):
                pixmap = QPixmap(self.filepath)
                if not pixmap.isNull():
                    scaled = pixmap.scaled(
                        QSize(204, 115),
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation
                    )
                    self.img_label.setPixmap(scaled)
                    return
            self.img_label.setText("✕ Missing")
            self.img_label.setStyleSheet(
                "background-color: #0a0218; color: #ef4444; "
                "border-radius: 6px; font-size: 11px;"
            )
        except Exception as e:
            self.img_label.setText("⚠ Error")

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.filepath)
        super().mousePressEvent(event)


class ScreenshotsWindow(QWidget):
    """Gallery window for all captured screenshots."""

    def __init__(self, parent=None, screenshot_manager=None):
        super().__init__(None)
        self._parent_window = parent  # reference to main window
        self.setWindowTitle("AETHER · Screenshots")
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(760, 620)

        if os.path.exists("icon.ico"):
            self.setWindowIcon(QIcon("icon.ico"))

        self.sm = screenshot_manager or ScreenshotManager()
        self._drag_pos = None
        self._build()
        self._refresh()

    def _build(self):
        outer = QFrame()
        outer.setStyleSheet("""
            QFrame {
                background-color: #0a0218;
                border: 1.5px solid #a855f7;
                border-radius: 16px;
            }
        """)

        wrapper = QVBoxLayout(self)
        wrapper.setContentsMargins(0, 0, 0, 0)
        wrapper.addWidget(outer)

        layout = QVBoxLayout(outer)
        layout.setContentsMargins(20, 14, 20, 18)
        layout.setSpacing(10)

        header = QHBoxLayout()
        header.setSpacing(8)
        traffic = TrafficLights(window=self, allow_minimize=True)
        header.addWidget(traffic)
        header.addSpacing(12)

        diamond = QLabel("◆")
        diamond.setStyleSheet("color: #22d3ee; font-size: 20px; border: none; background: transparent;")
        title = QLabel("SCREENSHOTS")
        title.setStyleSheet(
            "color: #d8b4fe; font-size: 16px; font-weight: 700; "
            "letter-spacing: 4px; border: none; background: transparent;"
        )
        header.addWidget(diamond)
        header.addSpacing(6)
        header.addWidget(title)
        header.addStretch()

        capture_btn = QPushButton("📸  CAPTURE NOW")
        capture_btn.setStyleSheet("""
            QPushButton {
                background: #a855f7; color: white; border: none;
                border-radius: 8px; padding: 6px 14px;
                font-size: 10px; font-weight: 700; letter-spacing: 1px;
            }
            QPushButton:hover { background: #c084fc; }
        """)
        capture_btn.clicked.connect(self._capture_now)
        header.addWidget(capture_btn)

        folder_btn = QPushButton("📂  FOLDER")
        folder_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #22d3ee;
                border: 1px solid #0e7490; border-radius: 8px;
                padding: 6px 12px; font-size: 10px; font-weight: 700;
            }
            QPushButton:hover { background: rgba(34, 211, 238, 0.15); }
        """)
        folder_btn.clicked.connect(lambda: self.sm.open_folder())
        header.addWidget(folder_btn)

        layout.addLayout(header)

        self.count_label = QLabel("0 screenshots")
        self.count_label.setStyleSheet(
            "color: #8b6bb1; font-size: 10px; letter-spacing: 1px; "
            "border: none; background: transparent;"
        )
        layout.addWidget(self.count_label)

        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background-color: #3d2566; border: none;")
        layout.addWidget(sep)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea { background: transparent; border: none; }
            QScrollBar:vertical {
                background: #0a0218; width: 6px; border-radius: 3px;
            }
            QScrollBar::handle:vertical {
                background: #a855f7; border-radius: 3px; min-height: 20px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        """)

        self.grid_widget = QWidget()
        self.grid_widget.setStyleSheet("background: transparent;")
        self.grid_layout = QGridLayout(self.grid_widget)
        self.grid_layout.setContentsMargins(2, 6, 6, 6)
        self.grid_layout.setSpacing(10)
        scroll.setWidget(self.grid_widget)
        layout.addWidget(scroll, 1)

    def _refresh(self):
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        items = self.sm.load_index()
        items = items[::-1]

        self.count_label.setText(f"{len(items)} screenshot(s)")

        if not items:
            empty = QLabel("No screenshots yet.\nClick CAPTURE NOW or say 'take screenshot' to AETHER.")
            empty.setStyleSheet(
                "color: #6b21a8; font-size: 12px; padding: 40px; border: none;"
            )
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.grid_layout.addWidget(empty, 0, 0, 1, 3)
            return

        cols = 3
        for i, item in enumerate(items):
            thumb = ScreenshotThumb(
                item.get('path', ''),
                item.get('time', item.get('timestamp', ''))
            )
            thumb.clicked.connect(self._on_thumb_click)
            thumb.delete_clicked.connect(self._on_delete)
            row = i // cols
            col = i % cols
            self.grid_layout.addWidget(thumb, row, col)

    def _on_thumb_click(self, filepath):
        self.sm.open_screenshot(filepath)

    def _on_delete(self, filepath):
        self.sm.delete_screenshot(filepath)
        self._refresh()

    def _capture_now(self):
        """Capture screenshot — minimize BOTH windows properly."""
        # Step 1: Hide screenshots window
        self.hide()

        # Step 2: Minimize main window if available
        if self._parent_window:
            self._parent_window.showMinimized()

        # Step 3: Wait for minimize animation, THEN capture
        def do_capture():
            def on_done(result, success):
                # Step 4: After capture, restore everything
                def restore():
                    if self._parent_window:
                        self._parent_window.showNormal()
                        self._parent_window.raise_()
                        self._parent_window.activateWindow()
                    self.show()
                    self.raise_()
                    self.activateWindow()
                    self._refresh()
                    if success:
                        print(f"[Screenshot] Saved: {result}")

                QTimer.singleShot(300, restore)

            # Capture with delay so windows are fully hidden
            self.sm.capture(delay=0.5, on_done=on_done)

        # Wait 800ms for minimize animation to complete
        QTimer.singleShot(800, do_capture)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if self._drag_pos and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None