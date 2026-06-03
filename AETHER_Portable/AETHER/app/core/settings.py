"""AETHER settings manager."""

import json
import os


_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETTINGS_FILE = os.path.join(_PROJECT_ROOT, "data", "settings.json")


DEFAULT_SETTINGS = {
    "theme": "purple",
    "transparency": 0.25,
    "show_scanlines": True,
    "voice_gender": "male",
    "intro_enabled": True,
    "intro_line": "Welcome back, sir. All systems online and at your service.",
    "user_title": "sir",
    "auto_listen": False,
    "wake_words": ["hey aether", "aether", "awake", "wake up"],
    # Sound settings
    "sounds_master": True,
    "sounds_enabled": {
        "wake": True,
        "reply": True,
        "error": True,
        "startup": True,
        "protocol": True,
        "listen": True,
        "send": False,
        "notify": True,
    },
    # Screenshot settings
    "screenshot_folder": "",  # empty = use default (data/screenshots)
    "screenshot_hide_aether": True,
    "screenshot_delay": 0.4,
    # Brain model
    "ai_model": "qwen2.5:3b",
}


THEMES = {
    "purple": {
        "name": "Purple Haze",
        "accent": "#a855f7",
        "accent_light": "#c084fc",
        "accent_glow": "#d8b4fe",
        "secondary": "#22d3ee",
        "bg_primary": "#08010f",
        "blob1": (168, 85, 247),
        "blob2": (236, 72, 153),
        "blob3": (139, 92, 246),
    },
    "cyan": {
        "name": "Cyber Cyan",
        "accent": "#22d3ee",
        "accent_light": "#67e8f9",
        "accent_glow": "#a5f3fc",
        "secondary": "#a855f7",
        "bg_primary": "#020817",
        "blob1": (34, 211, 238),
        "blob2": (59, 130, 246),
        "blob3": (14, 165, 233),
    },
    "pink": {
        "name": "Neon Pink",
        "accent": "#ec4899",
        "accent_light": "#f472b6",
        "accent_glow": "#fbcfe8",
        "secondary": "#a855f7",
        "bg_primary": "#0f0218",
        "blob1": (236, 72, 153),
        "blob2": (244, 114, 182),
        "blob3": (190, 24, 93),
    },
    "orange": {
        "name": "Sunset",
        "accent": "#fb923c",
        "accent_light": "#fdba74",
        "accent_glow": "#fed7aa",
        "secondary": "#ec4899",
        "bg_primary": "#0f0508",
        "blob1": (251, 146, 60),
        "blob2": (236, 72, 153),
        "blob3": (234, 88, 12),
    },
    "green": {
        "name": "Matrix",
        "accent": "#4ade80",
        "accent_light": "#86efac",
        "accent_glow": "#bbf7d0",
        "secondary": "#22d3ee",
        "bg_primary": "#020a08",
        "blob1": (74, 222, 128),
        "blob2": (34, 211, 238),
        "blob3": (16, 185, 129),
    },
}


def load_settings():
    os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
    if not os.path.exists(SETTINGS_FILE):
        save_settings(DEFAULT_SETTINGS)
        return DEFAULT_SETTINGS.copy()
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        # Deep merge so missing keys get defaults
        merged = DEFAULT_SETTINGS.copy()
        for k, v in data.items():
            if isinstance(v, dict) and isinstance(merged.get(k), dict):
                merged_sub = merged[k].copy()
                merged_sub.update(v)
                merged[k] = merged_sub
            else:
                merged[k] = v
        return merged
    except Exception as e:
        print(f"[Settings] Load failed: {e}")
        return DEFAULT_SETTINGS.copy()


def save_settings(settings):
    try:
        os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(settings, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"[Settings] Save failed: {e}")
        return False


def get_theme(name):
    return THEMES.get(name, THEMES["purple"])


def get_available_models():
    """Detect installed Ollama models."""
    try:
        import ollama
        result = ollama.list()
        models = []
        for m in result.get('models', []):
            name = m.get('name', '') or m.get('model', '')
            if name:
                models.append(name)
        return models if models else ["qwen2.5:3b"]
    except Exception as e:
        print(f"[Settings] Model list failed: {e}")
        return ["qwen2.5:3b"]