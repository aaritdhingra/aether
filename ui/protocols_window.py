"""AETHER Protocols Window — voice/startup/hotkey/schedule + chained actions."""

import os
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QLineEdit, QComboBox, QFrame,
                              QScrollArea, QGridLayout, QCheckBox)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QIcon

from core.protocols import (load_protocols, save_protocols, delete_protocol,
                             add_protocol, update_protocol, parse_time_input)
from ui.traffic_lights import TrafficLights
from ui.hotkey_recorder import HotkeyRecorder


ACTION_TYPES = [
    ("web",   "◉  Open URL"),
    ("app",   "▣  Launch App"),
    ("file",  "▤  Open File"),
    ("cmd",   "▸_  Run Command"),
    ("type",  "≡  Type Text"),
    ("speak", "♪  Speak"),
    ("wait",  "◐  Wait"),
]


class ActionRow(QFrame):
    delete_clicked = pyqtSignal(object)

    def __init__(self, action=None):
        super().__init__()
        if not isinstance(action, dict):
            action = {'type': 'web', 'value': ''}

        self.setStyleSheet("""
            QFrame { background-color: #13072e; border: 1px solid #3d2566; border-radius: 8px; }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(8)

        self.type_combo = QComboBox()
        for key, label in ACTION_TYPES:
            self.type_combo.addItem(label, key)
        for i, (key, _) in enumerate(ACTION_TYPES):
            if key == action.get('type'):
                self.type_combo.setCurrentIndex(i)
                break
        self.type_combo.setStyleSheet("""
            QComboBox {
                background: #0a0218; border: 1px solid #6b21a8;
                border-radius: 6px; padding: 4px 8px;
                color: #e9d5ff; font-size: 10px; min-width: 130px;
            }
            QComboBox:focus { border: 1px solid #a855f7; }
            QComboBox::drop-down { border: none; }
            QComboBox QAbstractItemView {
                background: #13072e; color: #e9d5ff;
                border: 1px solid #6b21a8; selection-background-color: #a855f7;
            }
        """)
        layout.addWidget(self.type_combo)

        self.value_input = QLineEdit()
        self.value_input.setText(action.get('value', ''))
        self.value_input.setPlaceholderText("URL / path / command / text...")
        self.value_input.setStyleSheet("""
            QLineEdit {
                background: #0a0218; border: 1px solid #6b21a8;
                border-radius: 6px; padding: 4px 10px;
                color: #e9d5ff; font-size: 10px;
            }
            QLineEdit:focus { border: 1px solid #a855f7; }
        """)
        layout.addWidget(self.value_input, 1)

        del_btn = QPushButton("✕")
        del_btn.setFixedSize(26, 26)
        del_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #ef4444;
                border: 1px solid #7f1d1d; border-radius: 6px;
                font-size: 11px; font-weight: bold;
            }
            QPushButton:hover {
                background: rgba(239, 68, 68, 0.2); border: 1px solid #ef4444;
            }
        """)
        del_btn.clicked.connect(lambda: self.delete_clicked.emit(self))
        layout.addWidget(del_btn)

    def get_action(self):
        return {
            'type': self.type_combo.currentData(),
            'value': self.value_input.text().strip(),
        }


class ProtocolCard(QFrame):
    edit_clicked = pyqtSignal(int)
    delete_clicked = pyqtSignal(int)
    toggle_enabled = pyqtSignal(int, bool)

    def __init__(self, index, protocol):
        super().__init__()
        self.index = index
        self.protocol = protocol

        enabled = protocol.get('enabled', True)
        name = protocol.get('name', 'Unknown')
        triggers = protocol.get('triggers', {})
        actions = protocol.get('actions', [])

        trig_parts = []
        if triggers.get('voice'):
            trig_parts.append(f"◉ {', '.join(triggers['voice'][:3])}")
        if triggers.get('startup'):
            trig_parts.append("▲ startup")
        if triggers.get('hotkey'):
            # Pretty display hotkey
            hk = triggers['hotkey']
            pretty = ' + '.join([p.upper() if len(p) == 1 else p.capitalize() for p in hk.split('+')])
            trig_parts.append(f"◈ {pretty}")
        if triggers.get('schedule'):
            trig_parts.append(f"◐ {triggers['schedule']}")
        trig_text = " · ".join(trig_parts) if trig_parts else "no triggers"

        color = "#a855f7" if enabled else "#3d2566"

        self.setStyleSheet(f"""
            QFrame {{
                background-color: #13072e;
                border: 1px solid {color};
                border-radius: 10px;
            }}
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(12)

        self.enable_cb = QCheckBox()
        self.enable_cb.setChecked(enabled)
        self.enable_cb.setStyleSheet("""
            QCheckBox::indicator {
                width: 30px; height: 16px; border-radius: 8px;
                background: #2d1657; border: 1px solid #6b21a8;
            }
            QCheckBox::indicator:checked {
                background: #a855f7; border: 1px solid #c084fc;
            }
        """)
        self.enable_cb.stateChanged.connect(
            lambda s: self.toggle_enabled.emit(self.index, bool(s))
        )
        layout.addWidget(self.enable_cb)

        info = QVBoxLayout()
        info.setSpacing(3)

        name_label = QLabel(name)
        name_label.setStyleSheet(
            f"color: {'white' if enabled else '#6b21a8'}; "
            f"font-size: 13px; font-weight: 700; letter-spacing: 1px; border: none;"
        )
        info.addWidget(name_label)

        trig_label = QLabel(trig_text)
        trig_label.setStyleSheet("color: #8b6bb1; font-size: 10px; border: none;")
        info.addWidget(trig_label)

        act_label = QLabel(f"→ {len(actions)} action(s)")
        act_label.setStyleSheet("color: #6b21a8; font-size: 9px; border: none;")
        info.addWidget(act_label)

        layout.addLayout(info, 1)

        edit_btn = QPushButton("✎")
        edit_btn.setFixedSize(30, 30)
        edit_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #c084fc;
                border: 1px solid #6b21a8; border-radius: 6px; font-size: 14px;
            }
            QPushButton:hover {
                background: rgba(168, 85, 247, 0.2); border: 1px solid #a855f7;
            }
        """)
        edit_btn.clicked.connect(lambda: self.edit_clicked.emit(self.index))
        layout.addWidget(edit_btn)

        del_btn = QPushButton("✕")
        del_btn.setFixedSize(30, 30)
        del_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #ef4444;
                border: 1px solid #7f1d1d; border-radius: 6px;
                font-size: 12px; font-weight: bold;
            }
            QPushButton:hover {
                background: rgba(239, 68, 68, 0.2); border: 1px solid #ef4444;
            }
        """)
        del_btn.clicked.connect(lambda: self.delete_clicked.emit(self.index))
        layout.addWidget(del_btn)


class ProtocolsWindow(QWidget):
    protocols_changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(None)
        self.setWindowTitle("AETHER · Protocols")
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(720, 780)

        if os.path.exists("icon.ico"):
            self.setWindowIcon(QIcon("icon.ico"))

        self._drag_pos = None
        self._editing_index = -1
        self._action_rows = []
        self._build()
        self._refresh_list()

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

        # ===== HEADER =====
        header = QHBoxLayout()
        header.setSpacing(8)
        traffic = TrafficLights(window=self, allow_minimize=True)
        header.addWidget(traffic)
        header.addSpacing(12)

        diamond = QLabel("◆")
        diamond.setStyleSheet("color: #22d3ee; font-size: 20px; border: none; background: transparent;")
        title = QLabel("PROTOCOLS")
        title.setStyleSheet(
            "color: #d8b4fe; font-size: 16px; font-weight: 700; "
            "letter-spacing: 4px; border: none; background: transparent;"
        )
        header.addWidget(diamond)
        header.addSpacing(6)
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)

        sub = QLabel("Triggers → Actions · Full automation control")
        sub.setStyleSheet("color: #8b6bb1; font-size: 10px; letter-spacing: 1px; border: none; background: transparent;")
        layout.addWidget(sub)

        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background-color: #3d2566; border: none;")
        layout.addWidget(sep)

        self.editor_label = QLabel("◆  ADD NEW PROTOCOL")
        self.editor_label.setStyleSheet(
            "color: #c084fc; font-size: 11px; font-weight: 700; "
            "letter-spacing: 2px; border: none; background: transparent;"
        )
        layout.addWidget(self.editor_label)

        name_row = QHBoxLayout()
        name_row.addWidget(self._lbl("Name"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g. Stream Setup")
        self.name_input.setStyleSheet(self._input_style())
        name_row.addWidget(self.name_input, 1)
        layout.addLayout(name_row)

        trig_title = QLabel("TRIGGERS")
        trig_title.setStyleSheet(
            "color: #8b6bb1; font-size: 9px; font-weight: 700; "
            "letter-spacing: 1.5px; border: none; background: transparent;"
        )
        layout.addWidget(trig_title)

        trig_grid = QGridLayout()
        trig_grid.setSpacing(6)

        # Voice triggers
        trig_grid.addWidget(self._lbl("◉ Voice"), 0, 0)
        self.voice_input = QLineEdit()
        self.voice_input.setPlaceholderText("comma-separated: open yt, youtube, yt")
        self.voice_input.setStyleSheet(self._input_style())
        trig_grid.addWidget(self.voice_input, 0, 1, 1, 3)

        # Hotkey (MINECRAFT-STYLE RECORDER)
        trig_grid.addWidget(self._lbl("◈ Hotkey"), 1, 0)
        self.hotkey_input = HotkeyRecorder()
        self.hotkey_input.setToolTip(
            "Click here, then press your key combination.\n\n"
            "Examples: Ctrl+Shift+Y, Ctrl+Alt+A, F12\n\n"
            "Press Escape to cancel\n"
            "Press Backspace to clear"
        )
        trig_grid.addWidget(self.hotkey_input, 1, 1)

        # Schedule
        trig_grid.addWidget(self._lbl("◐ Time"), 1, 2)
        self.schedule_input = QLineEdit()
        self.schedule_input.setPlaceholderText("14:40 or 1440 or 2:40pm")
        self.schedule_input.setStyleSheet(self._input_style())
        self.schedule_input.setToolTip(
            "Smart time input. Accepts:\n"
            "  14:40   (24-hour)\n"
            "  1440    (no colon)\n"
            "  2:40pm  (12-hour)\n"
            "  2pm     (just hour)\n"
            "  14      (just hour)"
        )
        self.schedule_input.editingFinished.connect(self._auto_format_schedule)
        trig_grid.addWidget(self.schedule_input, 1, 3)

        # Startup checkbox
        self.startup_cb = QCheckBox("▲ Run on AETHER startup")
        self.startup_cb.setStyleSheet("""
            QCheckBox {
                color: #e9d5ff; font-size: 10px; spacing: 8px;
                background: transparent; border: none;
            }
            QCheckBox::indicator {
                width: 30px; height: 16px; border-radius: 8px;
                background: #2d1657; border: 1px solid #6b21a8;
            }
            QCheckBox::indicator:checked {
                background: #a855f7; border: 1px solid #c084fc;
            }
        """)
        trig_grid.addWidget(self.startup_cb, 2, 0, 1, 4)
        layout.addLayout(trig_grid)

        # ACTIONS section
        act_title_row = QHBoxLayout()
        act_title = QLabel("ACTIONS (chain)")
        act_title.setStyleSheet(
            "color: #8b6bb1; font-size: 9px; font-weight: 700; "
            "letter-spacing: 1.5px; border: none; background: transparent;"
        )
        act_title_row.addWidget(act_title)
        act_title_row.addStretch()

        add_action_btn = QPushButton("+ ADD ACTION")
        add_action_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #22d3ee;
                border: 1px solid #0e7490; border-radius: 6px;
                padding: 4px 10px; font-size: 9px; font-weight: 700;
                letter-spacing: 1px;
            }
            QPushButton:hover {
                background: rgba(34, 211, 238, 0.15); border: 1px solid #22d3ee;
            }
        """)
        add_action_btn.clicked.connect(lambda: self._add_action_row(None))
        act_title_row.addWidget(add_action_btn)
        layout.addLayout(act_title_row)

        action_scroll = QScrollArea()
        action_scroll.setWidgetResizable(True)
        action_scroll.setFixedHeight(140)
        action_scroll.setStyleSheet("""
            QScrollArea { background: transparent; border: 1px solid #3d2566; border-radius: 8px; }
            QScrollBar:vertical {
                background: #0a0218; width: 6px; border-radius: 3px;
            }
            QScrollBar::handle:vertical {
                background: #a855f7; border-radius: 3px; min-height: 20px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        """)
        self.actions_container = QWidget()
        self.actions_container.setStyleSheet("background: transparent;")
        self.actions_layout = QVBoxLayout(self.actions_container)
        self.actions_layout.setContentsMargins(6, 6, 6, 6)
        self.actions_layout.setSpacing(5)
        self.actions_layout.addStretch()
        action_scroll.setWidget(self.actions_container)
        layout.addWidget(action_scroll)

        # Action buttons
        btn_row = QHBoxLayout()
        btn_row.addStretch()

        self.cancel_edit_btn = QPushButton("CANCEL EDIT")
        self.cancel_edit_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #ef4444;
                border: 1px solid #7f1d1d; border-radius: 8px;
                padding: 6px 14px; font-size: 10px; font-weight: 700;
            }
            QPushButton:hover { background: rgba(239, 68, 68, 0.15); }
        """)
        self.cancel_edit_btn.clicked.connect(self._cancel_edit)
        self.cancel_edit_btn.hide()
        btn_row.addWidget(self.cancel_edit_btn)

        self.save_btn = QPushButton("+ SAVE PROTOCOL")
        self.save_btn.setStyleSheet("""
            QPushButton {
                background: #a855f7; color: white; border: none;
                border-radius: 8px; padding: 6px 18px;
                font-size: 10px; font-weight: 700; letter-spacing: 1px;
            }
            QPushButton:hover { background: #c084fc; }
        """)
        self.save_btn.clicked.connect(self._save_protocol)
        btn_row.addWidget(self.save_btn)
        layout.addLayout(btn_row)

        sep2 = QFrame()
        sep2.setFixedHeight(1)
        sep2.setStyleSheet("background-color: #3d2566; border: none;")
        layout.addWidget(sep2)

        # ACTIVE PROTOCOLS list
        list_label = QLabel("◆  ACTIVE PROTOCOLS")
        list_label.setStyleSheet(
            "color: #c084fc; font-size: 11px; font-weight: 700; "
            "letter-spacing: 2px; border: none; background: transparent;"
        )
        layout.addWidget(list_label)

        list_scroll = QScrollArea()
        list_scroll.setWidgetResizable(True)
        list_scroll.setStyleSheet("""
            QScrollArea { background: transparent; border: none; }
            QScrollBar:vertical {
                background: #0a0218; width: 6px; border-radius: 3px;
            }
            QScrollBar::handle:vertical {
                background: #a855f7; border-radius: 3px; min-height: 20px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        """)

        self.cards_widget = QWidget()
        self.cards_widget.setStyleSheet("background: transparent;")
        self.cards_layout = QVBoxLayout(self.cards_widget)
        self.cards_layout.setContentsMargins(0, 0, 4, 0)
        self.cards_layout.setSpacing(6)
        list_scroll.setWidget(self.cards_widget)
        layout.addWidget(list_scroll, 1)

        # Start with one empty action row
        self._add_action_row(None)

    def _lbl(self, text):
        l = QLabel(text)
        l.setStyleSheet(
            "color: #8b6bb1; font-size: 10px; font-weight: 600; "
            "letter-spacing: 1px; border: none; background: transparent;"
        )
        l.setFixedWidth(70)
        return l

    def _input_style(self):
        return """
            QLineEdit {
                background: #13072e; border: 1px solid #6b21a8;
                border-radius: 6px; padding: 5px 10px;
                color: #e9d5ff; font-size: 10px;
            }
            QLineEdit:focus { border: 1px solid #a855f7; }
        """

    def _auto_format_schedule(self):
        """Auto-format schedule input with visual feedback."""
        raw = self.schedule_input.text().strip()
        if not raw:
            return
        parsed = parse_time_input(raw)
        if parsed:
            self.schedule_input.setText(parsed)
            self.schedule_input.setStyleSheet(
                "QLineEdit { background: #13072e; border: 1px solid #4ade80; "
                "border-radius: 6px; padding: 5px 10px; color: #4ade80; "
                "font-size: 10px; font-weight: 700; }"
            )
            QTimer.singleShot(2000, lambda: self.schedule_input.setStyleSheet(self._input_style()))
        else:
            self.schedule_input.setStyleSheet(
                "QLineEdit { background: #13072e; border: 1px solid #ef4444; "
                "border-radius: 6px; padding: 5px 10px; color: #ef4444; font-size: 10px; }"
            )
            QTimer.singleShot(2000, lambda: self.schedule_input.setStyleSheet(self._input_style()))

    def _add_action_row(self, action=None):
        if not isinstance(action, dict):
            action = None
        row = ActionRow(action)
        row.delete_clicked.connect(self._remove_action_row)
        self.actions_layout.insertWidget(self.actions_layout.count() - 1, row)
        self._action_rows.append(row)

    def _remove_action_row(self, row):
        if row in self._action_rows:
            self._action_rows.remove(row)
            row.deleteLater()

    def _clear_action_rows(self):
        for row in self._action_rows[:]:
            row.deleteLater()
        self._action_rows = []

    def _refresh_list(self):
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        protocols = load_protocols()
        if not protocols:
            empty = QLabel("No protocols yet. Add one above!")
            empty.setStyleSheet("color: #6b21a8; font-size: 11px; border: none; background: transparent;")
            self.cards_layout.addWidget(empty)
        else:
            for i, proto in enumerate(protocols):
                card = ProtocolCard(i, proto)
                card.edit_clicked.connect(self._edit_protocol)
                card.delete_clicked.connect(self._delete_protocol)
                card.toggle_enabled.connect(self._toggle_enabled)
                self.cards_layout.addWidget(card)
        self.cards_layout.addStretch()

    def _save_protocol(self):
        name = self.name_input.text().strip()
        if not name:
            return

        voice_raw = self.voice_input.text().strip()
        voice_list = [v.strip() for v in voice_raw.split(',') if v.strip()]

        actions = []
        for row in self._action_rows:
            a = row.get_action()
            if a['value'] or a['type'] == 'wait':
                actions.append(a)

        if not actions:
            return

        # Parse and validate schedule
        sched_raw = self.schedule_input.text().strip()
        sched_parsed = parse_time_input(sched_raw) if sched_raw else ''

        # Get hotkey from recorder (already normalized)
        hotkey_raw = self.hotkey_input.get_hotkey()

        proto = {
            'name': name,
            'enabled': True,
            'triggers': {
                'voice': voice_list,
                'startup': self.startup_cb.isChecked(),
                'hotkey': hotkey_raw,
                'schedule': sched_parsed,
            },
            'actions': actions,
        }

        if self._editing_index >= 0:
            existing = load_protocols()[self._editing_index]
            proto['enabled'] = existing.get('enabled', True)
            update_protocol(self._editing_index, proto)
            self._cancel_edit()
        else:
            add_protocol(proto)

        self._clear_form()
        self._refresh_list()
        self.protocols_changed.emit()

    def _edit_protocol(self, index):
        protocols = load_protocols()
        if not (0 <= index < len(protocols)):
            return
        proto = protocols[index]

        self.name_input.setText(proto.get('name', ''))
        triggers = proto.get('triggers', {})
        self.voice_input.setText(', '.join(triggers.get('voice', [])))
        self.hotkey_input.set_hotkey(triggers.get('hotkey', ''))
        self.schedule_input.setText(triggers.get('schedule', ''))
        self.startup_cb.setChecked(triggers.get('startup', False))

        self._clear_action_rows()
        for action in proto.get('actions', []):
            self._add_action_row(action)
        if not proto.get('actions'):
            self._add_action_row(None)

        self._editing_index = index
        self.editor_label.setText("◆  EDIT PROTOCOL")
        self.save_btn.setText("SAVE CHANGES")
        self.cancel_edit_btn.show()

    def _cancel_edit(self):
        self._editing_index = -1
        self.editor_label.setText("◆  ADD NEW PROTOCOL")
        self.save_btn.setText("+ SAVE PROTOCOL")
        self.cancel_edit_btn.hide()
        self._clear_form()

    def _delete_protocol(self, index):
        delete_protocol(index)
        self._refresh_list()
        self.protocols_changed.emit()

    def _toggle_enabled(self, index, enabled):
        protocols = load_protocols()
        if 0 <= index < len(protocols):
            protocols[index]['enabled'] = enabled
            save_protocols(protocols)
            self._refresh_list()
            self.protocols_changed.emit()

    def _clear_form(self):
        self.name_input.clear()
        self.voice_input.clear()
        self.hotkey_input.set_hotkey('')
        self.schedule_input.clear()
        self.startup_cb.setChecked(False)
        self._clear_action_rows()
        self._add_action_row(None)

    # ============== DRAG ==============
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if self._drag_pos and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None