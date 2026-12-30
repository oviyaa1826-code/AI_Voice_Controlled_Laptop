"""Text-to-Speech engine using pyttsx3 with interruption, rate, and volume controls."""

import threading
from typing import Callable, Optional

from utils.logger import get_logger

logger = get_logger("text_to_speech")


class TextToSpeechEngine:
    """Thread-safe TTS engine with graceful fallback when audio drivers are unavailable."""

    def __init__(
        self,
        rate: int = 165,
        volume: float = 0.9,
        on_state_change: Optional[Callable[[str], None]] = None,
    ) -> None:
        self.rate = rate
        self.volume = max(0.0, min(1.0, volume))
        self.on_state_change = on_state_change
        self._engine = None
        self._lock = threading.Lock()
        self._stop_flag = threading.Event()
        self._last_spoken = ""
        self._init_engine()

    def _init_engine(self) -> None:
        try:
            import pyttsx3

            self._engine = pyttsx3.init()
            self._engine.setProperty("rate", self.rate)
            self._engine.setProperty("volume", self.volume)
            logger.info("pyttsx3 TTS engine initialized (rate=%d, volume=%.2f).", self.rate, self.volume)
        except Exception as exc:
            self._engine = None
            logger.warning("TTS audio engine unavailable; using text fallback (%s).", exc)

    def set_rate(self, rate: int) -> None:
        self.rate = max(80, min(320, int(rate)))
        if self._engine:
            try:
                self._engine.setProperty("rate", self.rate)
            except Exception as exc:
                logger.debug("Failed to set TTS rate: %s", exc)

    def set_volume(self, volume: float) -> None:
        self.volume = max(0.0, min(1.0, float(volume)))
        if self._engine:
            try:
                self._engine.setProperty("volume", self.volume)
            except Exception as exc:
                logger.debug("Failed to set TTS volume: %s", exc)

    def stop(self) -> None:
        """Interrupt active speech immediately."""
        self._stop_flag.set()
        if self._engine:
            try:
                self._engine.stop()
            except Exception as exc:
                logger.debug("Failed to stop TTS engine: %s", exc)

    def speak(self, text: str, avoid_repeat: bool = False) -> None:
        """Speak text aloud; optionally suppress exact back-to-back repeats."""
        cleaned = (text or "").strip()
        if not cleaned:
            return
        if avoid_repeat and cleaned == self._last_spoken:
            return

        self._last_spoken = cleaned
        self._stop_flag.clear()
        logger.info("ASSISTANT: %s", cleaned)

        if self.on_state_change:
            self.on_state_change("Speaking")

        with self._lock:
            if self._engine is not None and not self._stop_flag.is_set():
                try:
                    self._engine.say(cleaned)
                    self._engine.runAndWait()
                except Exception as exc:
                    logger.warning("TTS playback error: %s", exc)
        if self.on_state_change:
            self.on_state_change("Idle")
