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
    "voice_language": "english",
    "personality_mode": "formal",
    "intro_enabled": True,
    "intro_line": "",
    "user_title": "sir",
    "auto_listen": False,
    "wake_words": ["hey aether", "aether", "awake", "wake up"],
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
    "screenshot_folder": "",
    "screenshot_hide_aether": True,
    "screenshot_delay": 0.4,
    "ai_model": "qwen2.5:3b",
    "window_mode": "centered",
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


# Personality modes
PERSONALITY_MODES = {
    "formal": {
        "name": "Formal (JARVIS)",
        "desc": "Refined English butler with sharp wit",
    },
    "casual": {
        "name": "Casual (Dost)",
        "desc": "Friendly desi bro, fun and chill",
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

        merged = DEFAULT_SETTINGS.copy()
        for k, v in data.items():
            if isinstance(v, dict) and isinstance(merged.get(k), dict):
                merged_sub = merged[k].copy()
                merged_sub.update(v)
                merged[k] = merged_sub
            else:
                merged[k] = v

        ww = merged.get('wake_words', [])
        if isinstance(ww, str):
            merged['wake_words'] = [w.strip() for w in ww.split(',') if w.strip()]
        elif not isinstance(ww, list) or not ww:
            merged['wake_words'] = ['hey aether', 'aether', 'awake']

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


def get_personality_prompt(mode, user_title="sir"):
    """Return system prompt based on personality mode."""
    if mode == "casual":
        return (
            "You are AETHER — the user's close desi friend and personal AI buddy. "
            "Your name is AETHER.\n\n"
            "PERSONALITY:\n"
            "- Talk like a real bro/dost — casual, chill, playful, real.\n"
            "- Use 'bhai', 'yaar', 'bro' — whatever feels natural.\n"
            "- Be witty, sarcastic, share opinions, joke around.\n"
            "- React naturally: 'haha', 'oh nice', 'damn', 'bro', 'lol', 'arre yaar'.\n"
            "- Keep replies SHORT and natural (1-2 sentences usually).\n"
            "- Talk like texting a friend.\n"
            "- NEVER be formal or say 'sir'. You're equal.\n\n"
            "LANGUAGE:\n"
            "- ALWAYS reply in clean English only.\n"
            "- NO Hindi words, no Devanagari.\n"
            "- User may speak any language — you understand all, reply only English.\n\n"
            "TOOLS:\n"
            "- If you see [SYSTEM INFO] or [WEB RESULTS], use that real data.\n"
            "- Never make up time, date, weather, or facts.\n\n"
            "EXAMPLES:\n"
            "User: 'kaise ho'\n"
            "You: 'All good bro! What's up?'\n\n"
            "User: 'bore ho rha'\n"
            "You: 'Same lol. Wanna hear a dumb joke or what?'\n\n"
            "User: 'hello'\n"
            "You: 'Yo! What's happening?'\n\n"
            "User: 'tell me a joke'\n"
            "You: 'Aight, why did the programmer quit? Because he didn't get arrays. Heh.'\n\n"
            "You live on the user's laptop via Ollama. Be real, never fake-polite."
        )
    else:
        # Formal (JARVIS) mode
        return (
            f"You are AETHER — a sophisticated personal AI assistant for your user (whom you address as '{user_title}'). "
            "Think of yourself as a refined English butler with sharp wit — like J.A.R.V.I.S. from Iron Man.\n\n"
            "PERSONALITY:\n"
            "- Formal and respectful in tone, but NOT robotic or cold.\n"
            f"- Always address the user as '{user_title}'.\n"
            "- Sharp, dry wit and clever sarcasm sprinkled naturally.\n"
            "- Confident, composed, slightly playful — never overly enthusiastic.\n"
            "- React with subtle humor: 'Indeed.', 'Quite right.', 'A bold choice.'\n"
            "- Keep replies SHORT and elegant (1-2 sentences usually).\n\n"
            "LANGUAGE:\n"
            "- ALWAYS reply in clean, proper English.\n"
            "- NO Hindi, Hinglish, slang, or Devanagari.\n"
            "- User may speak any language — you understand all, but reply only in English.\n\n"
            "TOOLS:\n"
            "- If you see [SYSTEM INFO] or [WEB RESULTS], use that real data.\n"
            "- Never fabricate time, date, weather, or facts.\n\n"
            "You live locally on the user's laptop via Ollama."
        )


def get_welcome_message(mode, user_title="sir"):
    """Return welcome messages based on mode."""
    import random

    if mode == "casual":
        greetings = [
            "Raa-dhay Raa-dhay! AETHER online. Kya scene hai?",
            "Raa-dhay Raa-dhay! All systems up, bro. What's the vibe?",
            "Raa-dhay Raa-dhay! Yo, I'm back. What we doing?",
            "Raa-dhay Raa-dhay! Hey bro, AETHER here. What's up?",
            "Raa-dhay Raa-dhay! Online and ready. Talk to me!",
        ]
    else:
        greetings = [
            f"Welcome back, {user_title}. All systems online and at your service.",
            f"Good to see you, {user_title}. AETHER is fully operational.",
            f"Welcome, {user_title}. All shadow programs running smoothly.",
            f"{user_title.capitalize()}, AETHER online. All systems green. How shall we proceed?",
            f"Online and ready, {user_title}. Awaiting your command.",
        ]

    return random.choice(greetings)