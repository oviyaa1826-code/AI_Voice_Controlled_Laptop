"""Main Voice Assistant orchestrator connecting STT, NLP/AI, command handler, and TTS."""

import json
import threading
from pathlib import Path
from typing import Callable, Optional

from core.accessibility import AccessibilityManager
from core.command_handler import CommandHandler
from core.speech_recognition import SpeechRecognizer
from core.text_to_speech import TextToSpeechEngine
from database.database_manager import DatabaseManager
from utils.logger import get_logger

logger = get_logger("voice_assistant")


class VoiceAssistant:
    """Continuous listening voice assistant suitable for headless or GUI operation."""

    def __init__(
        self,
        settings_path: Optional[Path] = None,
        on_event: Optional[Callable[[str, str], None]] = None,
    ) -> None:
        self.settings_path = settings_path or (
            Path(__file__).resolve().parent.parent / "config" / "settings.json"
        )
        self.settings = self._load_settings()
        self.on_event = on_event

        self.db = DatabaseManager()
        self.accessibility = AccessibilityManager(
            audio_chimes=self.settings.get("accessibility", {}).get("audio_chimes", True),
            high_contrast=self.settings.get("accessibility", {}).get("high_contrast", True),
        )
        self.tts = TextToSpeechEngine(
            rate=self.settings.get("tts", {}).get("rate", 165),
            volume=self.settings.get("tts", {}).get("volume", 0.9),
            on_state_change=lambda st: self._emit("status", st),
        )
        sr_cfg = self.settings.get("speech_recognition", {})
        self.recognizer = SpeechRecognizer(
            language=self.settings.get("language", "en-IN"),
            energy_threshold=sr_cfg.get("energy_threshold", 300),
            dynamic_energy_threshold=sr_cfg.get("dynamic_energy_threshold", True),
            pause_threshold=sr_cfg.get("pause_threshold", 0.8),
            timeout=sr_cfg.get("timeout", 6),
            phrase_time_limit=sr_cfg.get("phrase_time_limit", 10),
        )
        self.handler = CommandHandler(db=self.db)

        self.is_running = False
        self.is_listening = False
        self._thread: Optional[threading.Thread] = None

    def _load_settings(self) -> dict:
        if self.settings_path.exists():
            return json.loads(self.settings_path.read_text(encoding="utf-8"))
        return {}

    def save_settings(self) -> None:
        self.settings_path.parent.mkdir(parents=True, exist_ok=True)
        self.settings_path.write_text(json.dumps(self.settings, indent=2), encoding="utf-8")

    def _emit(self, event: str, payload: str) -> None:
        if self.on_event:
            try:
                self.on_event(event, payload)
            except Exception:
                pass

    def start_welcome(self) -> None:
        welcome = "Welcome! Your voice assistant is ready. How can I help you?"
        self._emit("response", welcome)
        self.tts.speak(welcome)

    def start_listening(self) -> None:
        if self.is_listening:
            return
        self.is_running = True
        self.is_listening = True
        self.accessibility.announce_state("Listening")
        self._emit("status", "Listening")
        self._thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._thread.start()

    def stop_listening(self) -> None:
        self.is_listening = False
        self.tts.stop()
        self.accessibility.announce_state("Paused")
        self._emit("status", "Paused")

    def shutdown(self) -> None:
        self.is_running = False
        self.is_listening = False
        self.tts.stop()
        self._emit("status", "Idle")

    def process_command(self, text: str) -> str:
        """Process a single text or transcribed voice command and speak the response."""
        self._emit("command", text)
        self._emit("status", "Processing")
        intent, response = self.handler.handle_text(text)
        if intent == "emergency_stop":
            self.stop_listening()
        elif intent == "sleep":
            self.is_listening = False
            self._emit("status", "Paused")
        self._emit("response", response)
        self.tts.speak(response)
        return response

    def _listen_loop(self) -> None:
        if self.recognizer._recognizer is None:
            logger.warning("Microphone speech recognition unavailable; staying in text/command mode.")
            self.is_listening = False
            self._emit("status", "Paused")
            return
        while self.is_running and self.is_listening:
            text = self.recognizer.listen_once()
            if text is None:
                continue
            if text == "":
                self.tts.speak("Sorry, I did not catch that. Please repeat.", avoid_repeat=True)
                continue
            self.process_command(text)
            if self.is_listening:
                self._emit("status", "Listening")
