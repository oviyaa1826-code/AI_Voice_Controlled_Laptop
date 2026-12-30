"""Application control module for opening, closing, and switching Windows applications."""

import json
import platform
import subprocess
from pathlib import Path
from typing import Any, Optional

from utils.logger import get_logger

logger = get_logger("application_control")


class ApplicationController:
    """Launches, closes, and switches supported desktop applications."""

    def __init__(self, commands_config_path: Optional[Path] = None) -> None:
        if commands_config_path is None:
            commands_config_path = Path(__file__).resolve().parent.parent / "config" / "commands.json"
        if commands_config_path.exists():
            data = json.loads(commands_config_path.read_text(encoding="utf-8"))
            self.apps: dict[str, Any] = data.get("applications", {})
        else:
            self.apps = {}

    def open_app(self, app_key: str) -> str:
        """Open a supported application by key."""
        info = self.apps.get(app_key)
        if not info:
            return f"I do not know how to open {app_key}."

        system = platform.system()
        cmd = info.get("windows_cmd") if system == "Windows" else info.get("linux_cmd", info.get("windows_cmd"))
        if not cmd:
            return f"{app_key.title()} is not configured for {system}."

        try:
            subprocess.Popen(cmd, shell=True)
            return f"Opening {app_key.title()}."
        except Exception as exc:
            logger.error("Failed to open %s: %s", app_key, exc)
            return f"Sorry, I could not open {app_key.title()}."

    def close_app(self, app_key: str) -> str:
        """Close the active window or a specific supported application."""
        if app_key == "current":
            try:
                import pyautogui

                pyautogui.hotkey("alt", "f4")
                return "Closing the current application."
            except Exception as exc:
                logger.error("Failed to close current window: %s", exc)
                return "Sorry, I could not close the current window."

        info = self.apps.get(app_key)
        if not info:
            return f"I do not recognize the application {app_key}."

        if platform.system() == "Windows":
            proc = info.get("process_name", "")
            try:
                subprocess.run(["taskkill", "/F", "/IM", proc], check=False, capture_output=True)
                return f"Closed {app_key.title()}."
            except Exception as exc:
                logger.error("Failed to close %s: %s", app_key, exc)
                return f"Sorry, I could not close {app_key.title()}."

        return f"Closing {app_key.title()} is supported on Windows."

    def switch_window(self) -> str:
        """Switch to the next open window using Alt+Tab."""
        try:
            import pyautogui

            pyautogui.hotkey("alt", "tab")
            return "Switched to the next window."
        except Exception as exc:
            logger.error("Window switch failed: %s", exc)
            return "Sorry, I could not switch windows."
