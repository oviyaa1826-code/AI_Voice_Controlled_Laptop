"""Audio utility helpers for accessibility chimes and microphone diagnostics."""

import platform
from utils.logger import get_logger

logger = get_logger("audio_utils")


def play_chime(kind: str = "ready") -> None:
    """Play a brief accessible audio cue on Windows (no-op fallback elsewhere)."""
    if platform.system() != "Windows":
        return
    try:
        import winsound

        tones = {
            "ready": (880, 120),
            "listening": (660, 100),
            "success": (1046, 120),
            "error": (330, 220),
            "stop": (440, 180),
        }
        freq, duration = tones.get(kind, (660, 100))
        winsound.Beep(freq, duration)
    except Exception as exc:
        logger.debug("Audio chime skipped: %s", exc)


def list_microphones() -> list[str]:
    """Return available microphone device names, or empty list if unavailable."""
    try:
        import speech_recognition as sr

        return list(sr.Microphone.list_microphone_names())
    except Exception as exc:
        logger.warning("Could not enumerate microphones: %s", exc)
        return []
