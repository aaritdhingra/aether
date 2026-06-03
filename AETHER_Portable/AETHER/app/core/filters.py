"""Content filter with Admin Mode."""

import re

BLOCKED_KEYWORDS = [
    'pakistan', 'pakistani', 'paki', 'islamabad', 'karachi', 'lahore',
    'rawalpindi', 'peshawar', 'multan', 'faisalabad', 'quetta',
    'imran khan', 'shehbaz sharif', 'nawaz sharif', 'bilawal bhutto',
    'asim munir', 'pak army', 'pakistan army', 'isi pakistan',
    'pti', 'pml-n',
    'babar azam', 'shaheen afridi',
    'pak vs', 'vs pak',
]

BLOCK_MESSAGE = (
    "Sorry Operator, that topic is restricted. "
    "Use admin mode if you have access."
)


# Global admin state (resets on app restart)
ADMIN_MODE = False
ADMIN_PASSWORD = "Aarit"   # change this if you want


def check_admin_command(text):
    """
    Detects '?admin <password>' or '?admin off' command.
    Returns (handled: bool, message: str or None)
    """
    global ADMIN_MODE
    stripped = text.strip()

    if stripped.lower().startswith('?admin'):
        parts = stripped.split(maxsplit=1)
        if len(parts) < 2:
            return True, "Usage: ?admin <password>   or   ?admin off"

        arg = parts[1].strip()

        if arg.lower() == 'off':
            ADMIN_MODE = False
            return True, "🔒 Admin mode DISABLED. All filters active."

        if arg == ADMIN_PASSWORD:
            ADMIN_MODE = True
            return True, "🔓 Admin mode ENABLED. All filters bypassed. (Will reset on app restart.)"
        else:
            return True, "❌ Wrong password."

    return False, None


def is_admin():
    return ADMIN_MODE


def is_blocked(text):
    """Check if text contains blocked keywords (bypassed in admin mode)."""
    if ADMIN_MODE:
        return False
    if not text:
        return False
    lower = text.lower()
    for kw in BLOCKED_KEYWORDS:
        if re.search(rf'\b{re.escape(kw)}\b', lower):
            return True
    return False


def get_block_message():
    return BLOCK_MESSAGE