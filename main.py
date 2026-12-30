"""Entry point for the AI-Based Voice-Controlled Laptop Assistant.

Supports both accessible CustomTkinter GUI mode (default) and headless voice-only mode (--headless).
"""

import argparse
import sys

from core.voice_assistant import VoiceAssistant
from utils.logger import get_logger

logger = get_logger("main")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AI-Based Voice-Controlled Laptop Assistant")
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run in voice-only mode without opening the graphical interface.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    assistant = VoiceAssistant()

    if args.headless:
        assistant.start_welcome()
        assistant.start_listening()
        try:
            print("Voice Assistant running in headless mode. Press Ctrl+C to exit.")
            while True:
                line = sys.stdin.readline()
                if not line:
                    break
                cmd = line.strip()
                if cmd.lower() in ("exit", "quit"):
                    break
                if cmd:
                    assistant.process_command(cmd)
        except KeyboardInterrupt:
            pass
        finally:
            assistant.shutdown()
        return 0

    try:
        from interface.dashboard import AssistantDashboard

        app = AssistantDashboard(assistant)
        assistant.start_welcome()
        app.mainloop()
    except Exception as exc:
        logger.warning("GUI unavailable (%s). Falling back to headless mode.", exc)
        assistant.start_welcome()
        assistant.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
