"""System control module for volume, time, date, battery, lock, shutdown, and restart."""

import platform
import subprocess
from datetime import datetime

from utils.logger import get_logger

logger = get_logger("system_control")


class SystemController:
    """Executes safe Windows system operations with cross-platform fallbacks for testing."""

    def get_time(self) -> str:
        return f"The current time is {datetime.now().strftime('%I:%M %p')}."

    def get_date(self) -> str:
        return f"Today is {datetime.now().strftime('%A, %B %d, %Y')}."

    def get_battery_status(self) -> str:
        try:
            import psutil

            battery = psutil.sensors_battery()
            if battery is None:
                return "Battery information is not available on this device."
            status = "charging" if battery.power_plugged else "discharging"
            return f"Battery is at {int(battery.percent)} percent and {status}."
        except Exception as exc:
            logger.warning("Battery check failed: %s", exc)
            return "Could not read battery status."

    def volume_up(self, steps: int = 5) -> str:
        try:
            import pyautogui

            for _ in range(steps):
                pyautogui.press("volumeup")
            return "Volume increased."
        except Exception as exc:
            logger.debug("Volume up fallback: %s", exc)
            return "Volume increase requested."

    def volume_down(self, steps: int = 5) -> str:
        try:
            import pyautogui

            for _ in range(steps):
                pyautogui.press("volumedown")
            return "Volume decreased."
        except Exception as exc:
            logger.debug("Volume down fallback: %s", exc)
            return "Volume decrease requested."

    def mute(self) -> str:
        try:
            import pyautogui

            pyautogui.press("volumemute")
            return "Sound muted."
        except Exception as exc:
            logger.debug("Mute fallback: %s", exc)
            return "Mute requested."

    def unmute(self) -> str:
        return self.mute().replace("muted", "unmuted").replace("Mute", "Unmute")

    def lock_computer(self) -> str:
        if platform.system() == "Windows":
            subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"], check=False)
            return "Locking the computer."
        return "Screen lock is supported on Windows."

    def shutdown(self) -> str:
        if platform.system() == "Windows":
            subprocess.run(["shutdown", "/s", "/t", "5"], check=False)
            return "Shutting down the computer in 5 seconds."
        return "Shutdown is disabled in non-Windows test environments."

    def restart(self) -> str:
        if platform.system() == "Windows":
            subprocess.run(["shutdown", "/r", "/t", "5"], check=False)
            return "Restarting the computer in 5 seconds."
        return "Restart is disabled in non-Windows test environments."
