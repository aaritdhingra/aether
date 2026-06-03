"""Generates sci-fi sound effects programmatically as WAV files."""

import os
import wave
import struct
import math


_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOUNDS_DIR = os.path.join(_root, "data", "sounds")
os.makedirs(SOUNDS_DIR, exist_ok=True)

SAMPLE_RATE = 44100


def _envelope(t, total, attack=0.05, decay=0.1, sustain=0.7, release=0.2):
    if t < attack * total:
        return t / (attack * total)
    elif t < (attack + decay) * total:
        return 1.0 - (1.0 - sustain) * ((t - attack * total) / (decay * total))
    elif t < (1 - release) * total:
        return sustain
    else:
        return sustain * (1.0 - (t - (1 - release) * total) / (release * total))


def _write_wav(filename, samples, sample_rate=SAMPLE_RATE):
    filepath = os.path.join(SOUNDS_DIR, filename)
    with wave.open(filepath, 'w') as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        for sample in samples:
            s = max(-1.0, min(1.0, sample))
            wav.writeframes(struct.pack('<h', int(s * 32767)))
    return filepath


def gen_wake_sound():
    duration = 0.3
    samples = []
    n = int(SAMPLE_RATE * duration)
    for i in range(n):
        t = i / SAMPLE_RATE
        freq1 = 800 + 200 * (t / duration)
        freq2 = 1200 + 300 * (t / duration)
        val = (math.sin(2 * math.pi * freq1 * t) * 0.4 +
               math.sin(2 * math.pi * freq2 * t) * 0.3)
        env = _envelope(i, n, attack=0.1, decay=0.2, sustain=0.6, release=0.3)
        samples.append(val * env * 0.5)
    return _write_wav('wake.wav', samples)


def gen_reply_sound():
    duration = 0.15
    samples = []
    n = int(SAMPLE_RATE * duration)
    for i in range(n):
        t = i / SAMPLE_RATE
        freq = 1000
        val = math.sin(2 * math.pi * freq * t) * 0.3
        env = _envelope(i, n, attack=0.05, decay=0.15, sustain=0.5, release=0.4)
        samples.append(val * env * 0.4)
    return _write_wav('reply.wav', samples)


def gen_error_sound():
    duration = 0.4
    samples = []
    n = int(SAMPLE_RATE * duration)
    for i in range(n):
        t = i / SAMPLE_RATE
        freq = 400 - 150 * (t / duration)
        val = math.sin(2 * math.pi * freq * t) * 0.4
        env = _envelope(i, n, attack=0.05, decay=0.2, sustain=0.6, release=0.3)
        samples.append(val * env * 0.5)
    return _write_wav('error.wav', samples)


def gen_startup_sound():
    duration = 1.2
    samples = []
    n = int(SAMPLE_RATE * duration)
    notes = [523, 659, 784, 1047]
    note_dur = duration / len(notes)

    for i in range(n):
        t = i / SAMPLE_RATE
        note_idx = min(int(t / note_dur), len(notes) - 1)
        freq = notes[note_idx]
        local_t = (t - note_idx * note_dur) / note_dur

        val = (math.sin(2 * math.pi * freq * t) * 0.4 +
               math.sin(2 * math.pi * freq * 2 * t) * 0.15)
        env = _envelope(local_t, 1.0, attack=0.05, decay=0.2, sustain=0.6, release=0.3)
        samples.append(val * env * 0.5)
    return _write_wav('startup.wav', samples)


def gen_protocol_sound():
    duration = 0.25
    samples = []
    n = int(SAMPLE_RATE * duration)
    for i in range(n):
        t = i / SAMPLE_RATE
        freq1 = 600
        freq2 = 900
        if t < duration / 2:
            val = math.sin(2 * math.pi * freq1 * t) * 0.4
        else:
            val = math.sin(2 * math.pi * freq2 * t) * 0.4
        env = _envelope(i, n, attack=0.05, decay=0.1, sustain=0.7, release=0.3)
        samples.append(val * env * 0.45)
    return _write_wav('protocol.wav', samples)


def gen_listen_sound():
    duration = 0.12
    samples = []
    n = int(SAMPLE_RATE * duration)
    for i in range(n):
        t = i / SAMPLE_RATE
        freq = 1400
        val = math.sin(2 * math.pi * freq * t) * 0.25
        env = _envelope(i, n, attack=0.02, decay=0.1, sustain=0.4, release=0.5)
        samples.append(val * env * 0.35)
    return _write_wav('listen.wav', samples)


def gen_send_sound():
    duration = 0.18
    samples = []
    n = int(SAMPLE_RATE * duration)
    for i in range(n):
        t = i / SAMPLE_RATE
        freq = 600 + 800 * (t / duration)
        val = math.sin(2 * math.pi * freq * t) * 0.3
        env = _envelope(i, n, attack=0.05, decay=0.2, sustain=0.5, release=0.5)
        samples.append(val * env * 0.3)
    return _write_wav('send.wav', samples)


def gen_notify_sound():
    duration = 0.4
    samples = []
    n = int(SAMPLE_RATE * duration)
    notes = [880, 1108]

    for i in range(n):
        t = i / SAMPLE_RATE
        if t < duration / 2:
            freq = notes[0]
            local_t = t / (duration / 2)
        else:
            freq = notes[1]
            local_t = (t - duration / 2) / (duration / 2)

        val = math.sin(2 * math.pi * freq * t) * 0.35
        env = _envelope(local_t, 1.0, attack=0.05, decay=0.2, sustain=0.6, release=0.3)
        samples.append(val * env * 0.45)
    return _write_wav('notify.wav', samples)


def generate_all_sounds():
    """Generate all sound files. Call once at first run."""
    print("[Sounds] Generating sound files...")
    files = [
        ('wake', gen_wake_sound),
        ('reply', gen_reply_sound),
        ('error', gen_error_sound),
        ('startup', gen_startup_sound),
        ('protocol', gen_protocol_sound),
        ('listen', gen_listen_sound),
        ('send', gen_send_sound),
        ('notify', gen_notify_sound),
    ]
    for name, fn in files:
        try:
            path = fn()
            print(f"  ✓ Generated {name}.wav")
        except Exception as e:
            print(f"  ✗ Failed {name}: {e}")
    print(f"[Sounds] All files in: {SOUNDS_DIR}")


def get_sound_path(sound_type):
    """Get path to a sound file. Generate if missing."""
    filename = f"{sound_type}.wav"
    filepath = os.path.join(SOUNDS_DIR, filename)
    if not os.path.exists(filepath):
        # Generate on demand
        generators = {
            'wake': gen_wake_sound,
            'reply': gen_reply_sound,
            'error': gen_error_sound,
            'startup': gen_startup_sound,
            'protocol': gen_protocol_sound,
            'listen': gen_listen_sound,
            'send': gen_send_sound,
            'notify': gen_notify_sound,
        }
        gen = generators.get(sound_type)
        if gen:
            try:
                gen()
            except Exception as e:
                print(f"[Sounds] Generate failed for {sound_type}: {e}")
                return None
    return filepath if os.path.exists(filepath) else None


if __name__ == "__main__":
    generate_all_sounds()