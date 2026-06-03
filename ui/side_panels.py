from PyQt6.QtWidgets import (QFrame, QVBoxLayout, QLabel, QProgressBar,
                              QHBoxLayout, QWidget)
from PyQt6.QtCore import Qt
from datetime import datetime
from ui.styles import COLORS
from ui.corner_dots import CornerDots
from ui.holo_panel import HoloFrame


class StatBar(QWidget):
    def __init__(self, name, color):
        super().__init__()
        self.color = color
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        top = QHBoxLayout()
        top.setContentsMargins(0, 0, 0, 0)
        self.name_label = QLabel(name)
        self.name_label.setStyleSheet(
            f"color: {COLORS['text']}; font-size: 10px; "
            f"font-weight: 600; letter-spacing: 1px;"
        )
        self.value_label = QLabel("0%")
        self.value_label.setStyleSheet(
            f"color: {color}; font-size: 11px; font-weight: 700;"
        )
        self.value_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        top.addWidget(self.name_label)
        top.addWidget(self.value_label)

        self.bar = QProgressBar()
        self.bar.setTextVisible(False)
        self.bar.setStyleSheet(f"""
            QProgressBar {{
                background-color: rgba(20, 10, 40, 0.6);
                border: none; border-radius: 3px; max-height: 5px;
            }}
            QProgressBar::chunk {{
                background-color: {color}; border-radius: 3px;
            }}
        """)
        layout.addLayout(top)
        layout.addWidget(self.bar)

    def update_value(self, val, text=None):
        self.bar.setValue(int(val))
        self.value_label.setText(text if text else f"{int(val)}%")


def _panel_header_row(title_text):
    row = QHBoxLayout()
    row.setContentsMargins(0, 0, 0, 0)
    t = QLabel(title_text)
    t.setObjectName("sectionTitle")
    row.addWidget(t)
    row.addStretch()
    row.addWidget(CornerDots())
    return row


# Activity type → color + icon
ACTIVITY_STYLES = {
    'translate': {'color': '#22d3ee', 'icon': '⇄'},   # cyan
    'wake':      {'color': '#4ade80', 'icon': '◉'},   # green
    'think':     {'color': '#fbbf24', 'icon': '◆'},   # yellow
    'tools':     {'color': '#c084fc', 'icon': '⚙'},   # purple
    'filter':    {'color': '#ef4444', 'icon': '⊘'},   # red
}


class LeftPanel(HoloFrame):
    def __init__(self):
        super().__init__(accent="purple")
        self.setObjectName("glassPanel")
        self.setFixedWidth(280)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 20)
        layout.setSpacing(10)

        layout.addLayout(_panel_header_row("NEURAL CONTEXT"))
        layout.addSpacing(4)

        # ========== NEURAL ACTIVITY (translations + thinking) ==========
        act_header = QHBoxLayout()
        d1 = QLabel("◆")
        d1.setStyleSheet(f"color: {COLORS['cyan']}; font-size: 11px;")
        at = QLabel("NEURAL ACTIVITY")
        at.setObjectName("panelHeader")
        act_header.addWidget(d1)
        act_header.addWidget(at)
        act_header.addStretch()
        layout.addLayout(act_header)

        self.neural_box = QVBoxLayout()
        self.neural_box.setSpacing(3)
        layout.addLayout(self.neural_box)

        empty_n = QLabel("Waiting for activity...")
        empty_n.setStyleSheet(f"color: {COLORS['text_faded']}; font-size: 10px;")
        self.neural_box.addWidget(empty_n)

        layout.addStretch(1)

        # Separator
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background-color: rgba(168, 85, 247, 0.2); border: none;")
        layout.addWidget(sep)
        layout.addSpacing(4)

        # ========== RECENT ACTIONS ==========
        act_header2 = QHBoxLayout()
        d2 = QLabel("◆")
        d2.setStyleSheet(f"color: {COLORS['pink']}; font-size: 11px;")
        at2 = QLabel("RECENT ACTIONS")
        at2.setObjectName("panelHeader")
        act_header2.addWidget(d2)
        act_header2.addWidget(at2)
        act_header2.addStretch()
        layout.addLayout(act_header2)

        self.actions_box = QVBoxLayout()
        self.actions_box.setSpacing(3)
        layout.addLayout(self.actions_box)

        empty_a = QLabel("No actions yet.")
        empty_a.setStyleSheet(f"color: {COLORS['text_faded']}; font-size: 10px;")
        self.actions_box.addWidget(empty_a)

        layout.addStretch(1)

    def refresh(self):
        """Reload neural activity + actions from JSON."""
        try:
            from core.memory import get_recent_actions, get_recent_neural
        except Exception as e:
            print(f"[Panel] Memory module fail: {e}")
            return

        # Clear
        self._clear_layout(self.neural_box)
        self._clear_layout(self.actions_box)

        # ---- NEURAL ACTIVITY ----
        neural = get_recent_neural(limit=6)
        if not neural:
            empty = QLabel("Waiting for activity...")
            empty.setStyleSheet(f"color: {COLORS['text_faded']}; font-size: 10px;")
            self.neural_box.addWidget(empty)
        else:
            for item in neural:
                a_type = item.get('type', 'think')
                text = item.get('text', '')
                time_str = item.get('time', '')

                style = ACTIVITY_STYLES.get(a_type, ACTIVITY_STYLES['think'])
                color = style['color']
                icon = style['icon']

                try:
                    dt = datetime.fromisoformat(time_str)
                    time_short = dt.strftime("%H:%M:%S")
                except:
                    time_short = ""

                container = QWidget()
                container.setStyleSheet("background: transparent; border: none;")
                row = QHBoxLayout(container)
                row.setContentsMargins(0, 0, 0, 0)
                row.setSpacing(5)

                icon_label = QLabel(icon)
                icon_label.setStyleSheet(
                    f"color: {color}; font-size: 11px; font-weight: bold; "
                    f"min-width: 14px; border: none;"
                )
                icon_label.setFixedWidth(14)

                text_label = QLabel(text)
                text_label.setStyleSheet(
                    f"color: {COLORS['text_dim']}; font-size: 10px; "
                    f"border: none;"
                )
                text_label.setWordWrap(True)

                row.addWidget(icon_label)
                row.addWidget(text_label, 1)
                self.neural_box.addWidget(container)

        # ---- ACTIONS ----
        actions = get_recent_actions(limit=5)
        if not actions:
            empty = QLabel("No actions yet.")
            empty.setStyleSheet(f"color: {COLORS['text_faded']}; font-size: 10px;")
            self.actions_box.addWidget(empty)
        else:
            for a in actions:
                text = a.get('text', '')[:40]
                time_str = a.get('time', '')
                try:
                    dt = datetime.fromisoformat(time_str)
                    time_short = dt.strftime("%H:%M")
                except:
                    time_short = ""

                container = QWidget()
                container.setStyleSheet("background: transparent; border: none;")
                row = QHBoxLayout(container)
                row.setContentsMargins(0, 0, 0, 0)
                row.setSpacing(6)

                t_label = QLabel(time_short)
                t_label.setStyleSheet(
                    f"color: {COLORS['cyan']}; font-size: 9px; "
                    f"min-width: 38px; border: none;"
                )
                txt_label = QLabel(f"› {text}")
                txt_label.setStyleSheet(
                    f"color: {COLORS['text_dim']}; font-size: 10px; "
                    f"border: none;"
                )
                txt_label.setWordWrap(True)

                row.addWidget(t_label)
                row.addWidget(txt_label, 1)
                self.actions_box.addWidget(container)

    def _clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

    def update_memory(self, text):
        pass

    def update_actions(self, text):
        pass


class RightPanel(HoloFrame):
    def __init__(self):
        super().__init__(accent="cyan")
        self.setObjectName("glassPanel")
        self.setFixedWidth(260)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 20)
        layout.setSpacing(14)

        layout.addLayout(_panel_header_row("SYSTEM MONITOR"))
        layout.addSpacing(4)

        self.cpu = StatBar("CPU", COLORS['cyan'])
        self.ram = StatBar("RAM", COLORS['purple'])
        self.gpu = StatBar("GPU", COLORS['pink'])
        self.battery = StatBar("BATTERY", COLORS['orange'])

        layout.addWidget(self.cpu)
        layout.addWidget(self.ram)
        layout.addWidget(self.gpu)
        layout.addWidget(self.battery)

        layout.addSpacing(4)

        net_frame = QFrame()
        net_frame.setObjectName("netFrame")
        nl = QVBoxLayout(net_frame)
        nl.setContentsMargins(14, 10, 14, 10)
        nl.setSpacing(4)
        nt = QLabel("NETWORK")
        nt.setStyleSheet(
            f"color: {COLORS['purple_light']}; font-size: 10px; "
            f"font-weight: 600; letter-spacing: 1px; border: none;"
        )
        self.net_label = QLabel("↑ 0    ↓ 0 KB/s")
        self.net_label.setStyleSheet(
            f"color: {COLORS['cyan']}; font-size: 11px; "
            f"font-weight: 600; border: none;"
        )
        nl.addWidget(nt)
        nl.addWidget(self.net_label)
        layout.addWidget(net_frame)

        layout.addStretch()

        self.model_label = QLabel("CORE  ◇  qwen2.5  ●  LIVE")
        self.model_label.setStyleSheet(
            f"color: {COLORS['text_faded']}; font-size: 9px; "
            f"letter-spacing: 1px;"
        )
        layout.addWidget(self.model_label)

    def update_stats(self, cpu, ram_pct, ram_text, gpu, battery, net_up, net_down):
        self.cpu.update_value(cpu)
        self.ram.update_value(ram_pct, ram_text)
        self.gpu.update_value(gpu)
        self.battery.update_value(battery, f"{int(battery)}% ⚡")
        self.net_label.setText(f"↑ {net_up}    ↓ {net_down} KB/s")