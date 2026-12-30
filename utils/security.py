"""Security and safety helpers: path validation, action allowlisting, and secret handling."""

import os
from pathlib import Path
from typing import Iterable, Optional

ALLOWED_INTENTS = {
    "wake",
    "sleep",
    "emergency_stop",
    "open_app",
    "close_app",
    "switch_window",
    "open_folder",
    "search_files",
    "create_folder",
    "create_text_file",
    "list_files",
    "copy_file",
    "move_file",
    "rename_file",
    "delete_file",
    "open_document",
    "read_next_page",
    "read_prev_paragraph",
    "pause_reading",
    "resume_reading",
    "stop_reading",
    "document_info",
    "open_website",
    "web_search",
    "read_webpage",
    "browser_back",
    "browser_refresh",
    "volume_up",
    "volume_down",
    "mute",
    "unmute",
    "battery_status",
    "get_time",
    "get_date",
    "system_info",
    "lock_computer",
    "shutdown",
    "restart",
    "help",
    "clarify",
    "confirm_yes",
    "confirm_no",
    "unknown",
}

BLOCKED_PATH_PARTS = {
    "windows\\system32",
    "windows/system32",
    "/etc",
    "/usr",
    "/bin",
    "/sbin",
    "/boot",
}


def get_api_key(env_var: str = "OPENAI_API_KEY") -> Optional[str]:
    """Read sensitive API keys exclusively from environment variables."""
    value = os.environ.get(env_var, "").strip()
    return value if value else None


def is_allowed_intent(intent: str, extra_allowed: Optional[Iterable[str]] = None) -> bool:
    """Verify an intent is in the predefined safe allowlist."""
    allowed = ALLOWED_INTENTS if extra_allowed is None else ALLOWED_INTENTS.union(extra_allowed)
    return intent in allowed


def validate_safe_path(target_path: str | Path, must_exist: bool = False) -> Path:
    """Resolve and validate a file path, rejecting critical system directories."""
    resolved = Path(target_path).expanduser().resolve()
    normalized = str(resolved).lower()
    for blocked in BLOCKED_PATH_PARTS:
        if blocked in normalized:
            raise PermissionError(f"Access to protected system path is blocked: {resolved}")
    if must_exist and not resolved.exists():
        raise FileNotFoundError(f"Path does not exist: {resolved}")
    return resolved


def requires_confirmation(intent: str) -> bool:
    """Return True for destructive or disruptive actions that require spoken confirmation."""
    return intent in {"delete_file", "shutdown", "restart", "lock_computer"}
