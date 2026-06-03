"""AETHER Memory & Actions tracker."""

import json
import os
from datetime import datetime


_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEMORY_FILE = os.path.join(_root, "data", "memory.json")
ACTIONS_FILE = os.path.join(_root, "data", "actions.json")


# ============================================================
#  MEMORY (key facts AETHER remembers)
# ============================================================
def load_memory():
    if not os.path.exists(MEMORY_FILE):
        save_memory({})
        return {}
    try:
        with open(MEMORY_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except:
        return {}


def save_memory(memory):
    try:
        os.makedirs(os.path.dirname(MEMORY_FILE), exist_ok=True)
        with open(MEMORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(memory, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"[Memory] Save failed: {e}")
        return False


def remember(key, value):
    """Save a key fact."""
    memory = load_memory()
    memory[key] = {
        'value': value,
        'time': datetime.now().isoformat()
    }
    save_memory(memory)


def get_memory_summary(limit=5):
    """Return list of recent memories for display."""
    memory = load_memory()
    if not memory:
        return []
    # Sort by time, most recent first
    items = sorted(
        memory.items(),
        key=lambda x: x[1].get('time', ''),
        reverse=True
    )[:limit]
    return [(k, v.get('value', '')) for k, v in items]


# ============================================================
#  ACTIONS LOG (what AETHER has done recently)
# ============================================================
def load_actions():
    if not os.path.exists(ACTIONS_FILE):
        save_actions([])
        return []
    try:
        with open(ACTIONS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except:
        return []


def save_actions(actions):
    try:
        os.makedirs(os.path.dirname(ACTIONS_FILE), exist_ok=True)
        with open(ACTIONS_FILE, 'w', encoding='utf-8') as f:
            json.dump(actions, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"[Actions] Save failed: {e}")
        return False


def log_action(action_text):
    """Add an action to the log."""
    actions = load_actions()
    actions.append({
        'text': action_text,
        'time': datetime.now().isoformat()
    })
    # Keep last 50
    if len(actions) > 50:
        actions = actions[-50:]
    save_actions(actions)


def get_recent_actions(limit=5):
    """Return recent actions for display."""
    actions = load_actions()
    return actions[-limit:][::-1]  # newest first
# ============================================================
#  NEURAL ACTIVITY LOG (translations + brain thinking)
# ============================================================
NEURAL_FILE = os.path.join(_root, "data", "neural.json")


def load_neural():
    if not os.path.exists(NEURAL_FILE):
        save_neural([])
        return []
    try:
        with open(NEURAL_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except:
        return []


def save_neural(data):
    try:
        os.makedirs(os.path.dirname(NEURAL_FILE), exist_ok=True)
        with open(NEURAL_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"[Neural] Save failed: {e}")
        return False


def log_neural(activity_type, text):
    """Log a neural activity (translation, thinking, etc)."""
    data = load_neural()
    data.append({
        'type': activity_type,
        'text': text,
        'time': datetime.now().isoformat()
    })
    if len(data) > 30:
        data = data[-30:]
    save_neural(data)


def get_recent_neural(limit=6):
    data = load_neural()
    return data[-limit:][::-1]