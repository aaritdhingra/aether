"""AETHER Sound Effects — uses pre-generated WAV files for richer sound."""

import os
import threading
import sys


class SoundManager:
    """Plays WAV sound effects with individual on/off control."""

    SOUND_TYPES = {
        'wake':     {'desc': 'Wake word detected'},
        'reply':    {'desc': 'AETHER replied'},
        'error':    {'desc': 'Error occurred'},
        'startup':  {'desc': 'App startup'},
        'protocol': {'desc': 'Protocol executed'},
        'listen':   {'desc': 'Listening started'},
        'send':     {'desc': 'Message sent'},
        'notify':   {'desc': 'Notification'},
    }

    def __init__(self, enabled_sounds=None, master_volume=True):
        if enabled_sounds is None:
            enabled_sounds = {k: True for k in self.SOUND_TYPES}
        self.enabled = enabled_sounds
        self.master = master_volume

        # Ensure sounds are generated
        self._ensure_sounds()

        # Check playsound availability
        self._available = self._check_available()

    def _ensure_sounds(self):
        """Generate WAV files if missing."""
        try:
            from core.sound_generator import generate_all_sounds, SOUNDS_DIR
            # Check if files exist
            sample = os.path.join(SOUNDS_DIR, 'wake.wav')
            if not os.path.exists(sample):
                generate_all_sounds()
        except Exception as e:
            print(f"[Sound] Generator failed: {e}")

    def _check_available(self):
        """Check if we can play sounds (winsound on Windows)."""
        try:
            import winsound
            return True
        except ImportError:
            return False

    def play(self, sound_type):
        """Play sound in background thread (non-blocking)."""
        if not self.master or not self._available:
            return
        if not self.enabled.get(sound_type, True):
            return
        if sound_type not in self.SOUND_TYPES:
            return

        def _play():
            try:
                from core.sound_generator import get_sound_path
                import winsound
                path = get_sound_path(sound_type)
                if path and os.path.exists(path):
                    # SND_ASYNC = play asynchronously, SND_FILENAME = use file
                    winsound.PlaySound(
                        path,
                        winsound.SND_FILENAME | winsound.SND_ASYNC
                    )
            except Exception as e:
                print(f"[Sound] Play failed for {sound_type}: {e}")

        threading.Thread(target=_play, daemon=True).start()

    def play_chime(self, sound_type):
        """Same as play() — kept for backward compat."""
        self.play(sound_type)

    def update_settings(self, enabled_sounds=None, master_volume=None):
        if enabled_sounds is not None:
            self.enabled = enabled_sounds
        if master_volume is not None:
            self.master = master_volume

    def get_all_types(self):
        return [(k, v['desc']) for k, v in self.SOUND_TYPES.items()]

    def regenerate(self):
        """Force regenerate all sound files."""
        try:
            from core.sound_generator import generate_all_sounds
            generate_all_sounds()
        except Exception as e:
            print(f"[Sound] Regenerate failed: {e}")