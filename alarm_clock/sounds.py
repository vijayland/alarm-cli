"""Ring tone patterns — each returns a list of (wav_bytes, pause_ms) pairs."""

import io
import math
import struct
import wave


def _sine_wav(freq: float, duration_ms: int, volume: float = 0.8) -> bytes:
    rate = 44100
    n = int(rate * duration_ms / 1000)
    fade = int(rate * 0.008)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        for i in range(n):
            env = min(1.0, min(i, n - i) / max(fade, 1))
            sample = int(32767 * volume * env * math.sin(2 * math.pi * freq * i / rate))
            w.writeframes(struct.pack("<h", sample))
    return buf.getvalue()


def _sweep_wav(f_start: float, f_end: float, duration_ms: int, volume: float = 0.8) -> bytes:
    rate = 44100
    n = int(rate * duration_ms / 1000)
    fade = int(rate * 0.008)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        phase = 0.0
        for i in range(n):
            t = i / n
            freq = f_start + (f_end - f_start) * t
            env = min(1.0, min(i, n - i) / max(fade, 1))
            sample = int(32767 * volume * env * math.sin(phase))
            w.writeframes(struct.pack("<h", sample))
            phase += 2 * math.pi * freq / rate
    return buf.getvalue()


def _decay_wav(freq: float, duration_ms: int, volume: float = 0.9) -> bytes:
    """Bell-like tone with exponential decay."""
    rate = 44100
    n = int(rate * duration_ms / 1000)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        for i in range(n):
            env = math.exp(-4.0 * i / n)
            sample = int(32767 * volume * env * math.sin(2 * math.pi * freq * i / rate))
            w.writeframes(struct.pack("<h", sample))
    return buf.getvalue()


# ---------------------------------------------------------------------------
# Sound definitions — list of (wav_bytes, gap_ms_after)
# ---------------------------------------------------------------------------

def _build_classic() -> list[tuple[bytes, int]]:
    return [
        (_sine_wav(880, 280), 80),
        (_sine_wav(1100, 280), 250),
    ]


def _build_pulse() -> list[tuple[bytes, int]]:
    beep = _sine_wav(1000, 120)
    return [(beep, 80)] * 3 + [(_sine_wav(1000, 10), 500)]


def _build_siren() -> list[tuple[bytes, int]]:
    return [
        (_sweep_wav(600, 1400, 400), 50),
        (_sweep_wav(1400, 600, 400), 200),
    ]


def _build_gentle() -> list[tuple[bytes, int]]:
    return [
        (_decay_wav(523, 600), 150),   # C5
        (_decay_wav(659, 600), 150),   # E5
        (_decay_wav(784, 800), 400),   # G5
    ]


def _build_urgent() -> list[tuple[bytes, int]]:
    beep = _sine_wav(1500, 80, volume=0.9)
    return [(beep, 40)] * 5 + [(_sine_wav(1500, 10), 350)]


def _build_melody() -> list[tuple[bytes, int]]:
    notes = [262, 294, 330, 349, 392, 440, 494, 523]   # C4→C5
    return [(_sine_wav(f, 180), 40) for f in notes] + [(_sine_wav(523, 10), 500)]


SOUNDS: dict[str, tuple[str, callable]] = {
    "classic": ("Classic  — alternating two-tone beep",    _build_classic),
    "pulse":   ("Pulse    — three rapid beeps",             _build_pulse),
    "siren":   ("Siren    — sweeping up-down wail",         _build_siren),
    "gentle":  ("Gentle   — soft bell chord (C-E-G)",       _build_gentle),
    "urgent":  ("Urgent   — five rapid high beeps",         _build_urgent),
    "melody":  ("Melody   — ascending do-re-mi scale",      _build_melody),
}

DEFAULT_SOUND = "classic"


def get_pattern(name: str) -> list[tuple[bytes, int]]:
    builder = SOUNDS.get(name, SOUNDS[DEFAULT_SOUND])[1]
    return builder()
