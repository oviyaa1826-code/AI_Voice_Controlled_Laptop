"""Speech Recognition engine supporting Google SR, ambient noise calibration, and Tamil."""

from typing import Optional

from utils.logger import get_logger

logger = get_logger("speech_recognition")


class SpeechRecognizer:
    """Captures microphone audio and converts speech to text with error recovery."""

    def __init__(
        self,
        language: str = "en-IN",
        energy_threshold: int = 300,
        dynamic_energy_threshold: bool = True,
        pause_threshold: float = 0.8,
        timeout: int = 6,
        phrase_time_limit: int = 10,
    ) -> None:
        self.language = language
        self.timeout = timeout
        self.phrase_time_limit = phrase_time_limit
        self._sr = None
        self._recognizer = None
        self._init_recognizer(energy_threshold, dynamic_energy_threshold, pause_threshold)

    def _init_recognizer(self, energy_threshold: int, dynamic_energy: bool, pause_threshold: float) -> None:
        try:
            import speech_recognition as sr

            self._sr = sr
            self._recognizer = sr.Recognizer()
            self._recognizer.energy_threshold = energy_threshold
            self._recognizer.dynamic_energy_threshold = dynamic_energy
            self._recognizer.pause_threshold = pause_threshold
            logger.info("SpeechRecognizer initialized (language=%s).", self.language)
        except Exception as exc:
            logger.warning("SpeechRecognition package unavailable: %s", exc)

    def set_language(self, language: str) -> None:
        self.language = language
        logger.info("Speech recognition language set to %s.", language)

    def listen_once(self) -> Optional[str]:
        """Capture a single utterance from the default microphone and return recognized text."""
        if self._sr is None or self._recognizer is None:
            logger.error("SpeechRecognition is not available.")
            return None

        try:
            with self._sr.Microphone() as source:
                self._recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self._recognizer.listen(
                    source,
                    timeout=self.timeout,
                    phrase_time_limit=self.phrase_time_limit,
                )
        except self._sr.WaitTimeoutError:
            return None
        except Exception as exc:
            logger.error("Microphone capture error: %s", exc)
            return None

        try:
            text = self._recognizer.recognize_google(audio, language=self.language)
            logger.info("USER: %s", text)
            return text.strip()
        except self._sr.UnknownValueError:
            logger.debug("Could not understand audio.")
            return ""
        except self._sr.RequestError as exc:
            logger.warning("Speech recognition service unavailable (offline?): %s", exc)
            return None
