"""Accessibility helpers for screen-reader friendly announcements and keyboard navigation."""

from utils.audio_utils import play_chime


class AccessibilityManager:
    """Centralizes accessible cues, high-contrast status text, and announcement formatting."""

    STATUS_LABELS = {
        "Idle": "Assistant is ready and idle.",
        "Listening": "Microphone active. Listening for your command.",
        "Processing": "Understanding your request.",
        "Speaking": "Speaking response.",
        "Paused": "Listening is paused. Say Wake up or Hello Assistant to resume.",
        "Error": "An error occurred. Please try again.",
    }

    def __init__(self, audio_chimes: bool = True, high_contrast: bool = True) -> None:
        self.audio_chimes = audio_chimes
        self.high_contrast = high_contrast

    def announce_state(self, state: str) -> str:
        """Play an optional chime and return an explicit status description."""
        if self.audio_chimes:
            chime_map = {
                "Listening": "listening",
                "Idle": "ready",
                "Error": "error",
                "Paused": "stop",
            }
            if state in chime_map:
                play_chime(chime_map[state])
        return self.STATUS_LABELS.get(state, f"Status: {state}")

    @staticmethod
    def format_list_for_speech(items: list[str], max_items: int = 8) -> str:
        """Format a list of names concisely so speech output stays pleasant to listen to."""
        if not items:
            return "There are no items to read."
        shown = items[:max_items]
        extra = len(items) - len(shown)
        summary = ", ".join(shown)
        if extra > 0:
            summary += f", and {extra} more items."
        return summary
