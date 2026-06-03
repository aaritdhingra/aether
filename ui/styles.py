# AETHER - HOLOGRAPHIC GLASS THEME
COLORS = {
    "bg_primary": "#06010d",
    "bg_secondary": "#0f0520",

    "purple": "#a855f7",
    "purple_light": "#c084fc",
    "purple_glow": "#d8b4fe",
    "purple_deep": "#7e22ce",
    "cyan": "#22d3ee",
    "cyan_glow": "#67e8f9",
    "pink": "#ec4899",
    "green": "#4ade80",
    "yellow": "#fbbf24",
    "red": "#ef4444",
    "orange": "#fb923c",

    "text": "#f3e8ff",
    "text_dim": "#a78bfa",
    "text_faded": "#9d6fd1",

    "traffic_red": "#ff5f57",
    "traffic_yellow": "#febc2e",
    "traffic_green": "#28c840",
}

MAIN_STYLE = f"""
QMainWindow {{
    background-color: {COLORS['bg_primary']};
}}
QWidget#centralWidget {{
    background-color: {COLORS['bg_primary']};
}}
QWidget {{
    background-color: transparent;
    color: {COLORS['text']};
    font-family: 'Segoe UI', 'Consolas', sans-serif;
}}

/* === HOLOGRAPHIC GLASS PANELS === */
QFrame#glassPanel {{
    background-color: rgba(30, 12, 60, 0.18);
    border: 1px solid rgba(192, 132, 252, 0.35);
    border-radius: 14px;
}}
QFrame#glassPanelTop {{
    background-color: rgba(30, 12, 60, 0.22);
    border: 1px solid rgba(192, 132, 252, 0.4);
    border-radius: 12px;
}}

QLabel#title {{
    color: {COLORS['purple_glow']};
    font-size: 22px;
    font-weight: 700;
    letter-spacing: 3px;
    background-color: transparent;
}}
QLabel#subtitle {{
    color: {COLORS['cyan']};
    font-size: 9px;
    letter-spacing: 2px;
    background-color: transparent;
}}
QLabel#sectionTitle {{
    color: {COLORS['cyan_glow']};
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 3px;
    background-color: transparent;
}}
QLabel#panelHeader {{
    color: {COLORS['purple_light']};
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 1px;
    background-color: transparent;
}}
QLabel#dimText {{
    color: {COLORS['text_faded']};
    font-size: 10px;
    background-color: transparent;
}}
QLabel#statusPill {{
    color: {COLORS['cyan_glow']};
    font-size: 10px;
    padding: 6px 16px;
    border: 1px solid rgba(34, 211, 238, 0.45);
    border-radius: 14px;
    background-color: rgba(34, 211, 238, 0.1);
    font-weight: 600;
    letter-spacing: 1px;
}}
QLabel#orbStatus {{
    color: {COLORS['cyan_glow']};
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 6px;
    background-color: transparent;
}}

/* === ICON BUTTONS === */
QPushButton#iconBtn {{
    background-color: rgba(30, 12, 60, 0.45);
    border: 1.5px solid rgba(192, 132, 252, 0.5);
    border-radius: 20px;
    min-width: 42px;
    min-height: 42px;
    max-width: 42px;
    max-height: 42px;
    color: {COLORS['cyan_glow']};
    font-size: 20px;
    font-weight: bold;
}}
QPushButton#iconBtn:hover {{
    background-color: rgba(168, 85, 247, 0.3);
    border: 1.5px solid {COLORS['purple_glow']};
    color: white;
}}
QPushButton#iconBtn:pressed {{
    background-color: rgba(168, 85, 247, 0.5);
}}
QPushButton#iconBtn:hover {{
    background-color: rgba(168, 85, 247, 0.25);
    border: 1px solid {COLORS['cyan']};
    color: white;
}}
QPushButton#iconBtn:pressed {{
    background-color: rgba(168, 85, 247, 0.5);
}}

/* === SEND BUTTON === */
QPushButton#sendBtn {{
    background-color: rgba(168, 85, 247, 0.5);
    border: 1px solid rgba(34, 211, 238, 0.5);
    border-radius: 20px;
    min-width: 80px;
    min-height: 40px;
    color: white;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
}}
QPushButton#sendBtn:hover {{
    background-color: rgba(192, 132, 252, 0.7);
    border: 1px solid {COLORS['cyan_glow']};
}}
QPushButton#sendBtn:pressed {{
    background-color: rgba(126, 34, 206, 0.9);
}}

QPushButton#clearBtn {{
    background-color: rgba(30, 12, 60, 0.3);
    border: 1px solid rgba(192, 132, 252, 0.35);
    border-radius: 8px;
    padding: 5px 14px;
    color: {COLORS['cyan_glow']};
    font-size: 10px;
    font-weight: 600;
}}
QPushButton#clearBtn:hover {{
    background-color: rgba(168, 85, 247, 0.25);
    border: 1px solid {COLORS['cyan']};
}}

/* === CHECKBOX === */
QCheckBox {{
    color: {COLORS['text']};
    font-size: 11px;
    spacing: 8px;
    background-color: transparent;
}}
QCheckBox::indicator {{
    width: 36px;
    height: 18px;
    border-radius: 9px;
    background-color: rgba(60, 30, 100, 0.4);
    border: 1px solid rgba(192, 132, 252, 0.4);
}}
QCheckBox::indicator:checked {{
    background-color: {COLORS['cyan']};
    border: 1px solid {COLORS['cyan_glow']};
}}

/* === PROGRESS BARS === */
QProgressBar {{
    background-color: rgba(30, 15, 60, 0.4);
    border: none;
    border-radius: 3px;
    max-height: 5px;
}}
QProgressBar::chunk {{
    border-radius: 3px;
}}

/* === INPUT BOX === */
QLineEdit#chatInput {{
    background-color: rgba(20, 8, 40, 0.4);
    border: 1.5px solid rgba(34, 211, 238, 0.3);
    border-radius: 20px;
    padding: 8px 22px;
    color: {COLORS['text']};
    font-size: 13px;
    font-family: 'Segoe UI', sans-serif;
    selection-background-color: {COLORS['purple']};
    min-height: 24px;
}}
QLineEdit#chatInput:focus {{
    border: 1.5px solid {COLORS['cyan_glow']};
    background-color: rgba(34, 211, 238, 0.1);
}}

/* === LOG BOX === */
QTextEdit#logBox {{
    background-color: transparent;
    border: none;
    color: {COLORS['green']};
    font-family: 'Consolas', monospace;
    font-size: 11px;
    padding: 4px;
}}

/* === SCROLLBAR === */
QScrollBar:vertical {{
    background: rgba(20, 10, 40, 0.2);
    width: 8px;
    border-radius: 4px;
    margin: 2px;
}}
QScrollBar::handle:vertical {{
    background: rgba(168, 85, 247, 0.5);
    border-radius: 4px;
    min-height: 20px;
}}
QScrollBar::handle:vertical:hover {{
    background: {COLORS['cyan']};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}

QFrame#netFrame {{
    background-color: rgba(20, 10, 40, 0.25);
    border: 1px solid rgba(34, 211, 238, 0.3);
    border-radius: 10px;
}}
"""