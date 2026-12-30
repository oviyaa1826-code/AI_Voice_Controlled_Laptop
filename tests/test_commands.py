"""Tests for AIProcessor NLP rules, Tamil mappings, and CommandHandler confirmations."""

import unittest

from core.ai_processor import AIProcessor
from core.command_handler import CommandHandler


class TestCommands(unittest.TestCase):
    def setUp(self):
        self.ai = AIProcessor()
        self.handler = CommandHandler(ai_processor=self.ai)

    def test_app_and_browser_intents(self):
        self.assertEqual(self.ai.parse("Open Chrome", use_ai_fallback=False).intent, "open_app")
        self.assertEqual(self.ai.parse("Launch Calculator", use_ai_fallback=False).params["app"], "calculator")
        self.assertEqual(self.ai.parse("Search for Python programming", use_ai_fallback=False).intent, "web_search")
        self.assertEqual(self.ai.parse("Open YouTube", use_ai_fallback=False).intent, "open_website")

    def test_clarification_and_tamil(self):
        cmd = self.ai.parse("I want to write something", use_ai_fallback=False)
        self.assertEqual(cmd.intent, "clarify")
        self.assertIn("Notepad", cmd.reply_hint)
        tamil_cmd = self.ai.parse("குரோம் திற", use_ai_fallback=False)
        self.assertEqual(tamil_cmd.intent, "open_app")

    def test_confirmation_flow_for_shutdown(self):
        intent, reply = self.handler.handle_text("shut down the computer")
        self.assertEqual(intent, "shutdown")
        self.assertIn("Are you sure", reply)
        self.assertIsNotNone(self.handler.pending_confirmation)

        _, cancel_reply = self.handler.handle_text("no")
        self.assertIn("Cancelled", cancel_reply)
        self.assertIsNone(self.handler.pending_confirmation)

    def test_emergency_stop_clears_pending_confirmation(self):
        self.handler.handle_text("shut down the computer")
        intent, reply = self.handler.handle_text("emergency stop")
        self.assertEqual(intent, "emergency_stop")
        self.assertIn("Emergency stop", reply)
        self.assertIsNone(self.handler.pending_confirmation)


if __name__ == "__main__":
    unittest.main()
