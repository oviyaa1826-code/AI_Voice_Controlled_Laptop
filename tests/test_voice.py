"""Tests for voice assistant TTS, accessibility formatting, and emergency stop."""

import unittest

from core.accessibility import AccessibilityManager
from core.text_to_speech import TextToSpeechEngine


class TestVoiceComponents(unittest.TestCase):
    def test_tts_rate_and_volume_clamping(self):
        tts = TextToSpeechEngine(rate=165, volume=0.8)
        tts.set_rate(50)
        self.assertEqual(tts.rate, 80)
        tts.set_rate(400)
        self.assertEqual(tts.rate, 320)
        tts.set_volume(1.5)
        self.assertEqual(tts.volume, 1.0)
        tts.set_volume(-0.2)
        self.assertEqual(tts.volume, 0.0)

    def test_tts_speak_fallback_and_repeat_suppression(self):
        events = []
        tts = TextToSpeechEngine(on_state_change=events.append)
        tts.speak("Hello user")
        self.assertEqual(events, ["Speaking", "Idle"])
        events.clear()
        tts.speak("Hello user", avoid_repeat=True)
        self.assertEqual(events, [])

    def test_accessibility_list_formatting(self):
        self.assertEqual(AccessibilityManager.format_list_for_speech([]), "There are no items to read.")
        items = [f"file{i}.txt" for i in range(10)]
        summary = AccessibilityManager.format_list_for_speech(items, max_items=3)
        self.assertIn("file0.txt, file1.txt, file2.txt", summary)
        self.assertIn("7 more items", summary)


if __name__ == "__main__":
    unittest.main()
