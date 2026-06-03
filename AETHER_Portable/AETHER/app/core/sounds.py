"""AETHER Sound Effects Manager — generates beeps programmatically."""

import threading
import os
import sys


class SoundManager:
    """Manages all sound effects with individual on/off control."""

    SOUND_TYPES = {
        'wake':     {'freq': 880, 'dur': 100, 'desc': 'Wake word detected'},
        'reply':    {'freq': 660, 'dur': 80,  'desc': 'AETHER replied'},
        'error':    {'freq': 220, 'dur': 200, 'desc': 'Error occurred'},
        'startup':  {'freq': 523, 'dur': 150, 'desc': 'App startup'},
        'protocol': {'freq': 784, 'dur': 100, 'desc': 'Protocol executed'},
        'listen':   {'freq': 1046, 'dur': 60, 'desc': 'Listening started'},
        'send':     {'freq': 587, 'dur': 70,  'desc': 'Message sent'},
        'notify':   {'freq': 698, 'dur': 120, 'desc': 'Notification'},
    }

    def __init__(self, enabled_sounds=None, master_volume=True):
        """
        enabled_sounds: dict like {'wake': True, 'reply': False, ...}
        master_volume: master on/off
        """
        if enabled_sounds is None:
            enabled_sounds = {k: True for k in self.SOUND_TYPES}
        self.enabled = enabled_sounds
        self.master = master_volume
        self._available = self._check_available()

    def _check_available(self):
        """Check if winsound is available."""
        try:
            import winsound
            return True
        except ImportError:
            return False

    def play(self, sound_type):
        """Play sound in background thread."""
        if not self.master:
            return
        if not self._available:
            return
        if not self.enabled.get(sound_type, True):
            return
        if sound_type not in self.SOUND_TYPES:
            return

        cfg = self.SOUND_TYPES[sound_type]

        def _play():
            try:
                import winsound
                winsound.Beep(cfg['freq'], cfg['dur'])
            except Exception as e:
                print(f"[Sound] Play failed: {e}")

        threading.Thread(target=_play, daemon=True).start()

    def play_chime(self, sound_type):
        """Multi-tone chime for special events."""
        if not self.master or not self._available:
            return
        if not self.enabled.get(sound_type, True):
            return

        def _chime():
            try:
                import winsound
                if sound_type == 'startup':
                    # Rising chime
                    for freq in [523, 659, 784, 1046]:
                        winsound.Beep(freq, 80)
                elif sound_type == 'error':
                    # Low double beep
                    winsound.Beep(220, 150)
                    winsound.Beep(180, 200)
                else:
                    cfg = self.SOUND_TYPES[sound_type]
                    winsound.Beep(cfg['freq'], cfg['dur'])
            except Exception as e:
                print(f"[Sound] Chime failed: {e}")

        threading.Thread(target=_chime, daemon=True).start()

    def update_settings(self, enabled_sounds=None, master_volume=None):
        if enabled_sounds is not None:
            self.enabled = enabled_sounds
        if master_volume is not None:
            self.master = master_volume

    def get_all_types(self):
        """Return list of all sound types with descriptions."""
        return [(k, v['desc']) for k, v in self.SOUND_TYPES.items()]