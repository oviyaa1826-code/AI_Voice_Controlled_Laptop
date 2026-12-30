"""AI and NLP command understanding engine with offline rules and optional OpenAI fallback."""

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

from utils.logger import get_logger
from utils.security import get_api_key, is_allowed_intent

logger = get_logger("ai_processor")


@dataclass
class ParsedCommand:
    """Structured representation of a recognized user command."""

    intent: str
    params: dict[str, Any] = field(default_factory=dict)
    raw_text: str = ""
    confidence: float = 1.0
    reply_hint: Optional[str] = None


class AIProcessor:
    """Converts natural-language voice commands into safe, structured actions."""

    def __init__(self, commands_config_path: Optional[Path] = None, model: str = "gpt-4o-mini") -> None:
        self.model = model
        self.commands_config = self._load_commands(commands_config_path)
        self.tamil_phrases: dict[str, str] = self.commands_config.get("tamil_phrases", {})
        self.applications: dict[str, Any] = self.commands_config.get("applications", {})
        self.websites: dict[str, str] = self.commands_config.get("websites", {})

    @staticmethod
    def _load_commands(path: Optional[Path]) -> dict[str, Any]:
        if path is None:
            path = Path(__file__).resolve().parent.parent / "config" / "commands.json"
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
        return {}

    def normalize(self, text: str) -> str:
        """Normalize text and translate common Tamil phrases into English equivalents."""
        cleaned = (text or "").strip().lower()
        for tamil, english in self.tamil_phrases.items():
            if tamil.lower() in cleaned:
                cleaned = cleaned.replace(tamil.lower(), english.lower())
        cleaned = re.sub(r"[?.!,]+$", "", cleaned).strip()
        return cleaned

    def parse(self, text: str, use_ai_fallback: bool = True) -> ParsedCommand:
        """Parse user text into a safe, allowlisted ParsedCommand."""
        normalized = self.normalize(text)
        if not normalized:
            return ParsedCommand(intent="unknown", raw_text=text, confidence=0.0)

        # 1. Offline deterministic rule engine (fast & works without internet)
        cmd = self._parse_rules(normalized, text)
        if cmd is not None:
            return cmd

        # 2. Optional OpenAI fallback for natural-language phrasing
        if use_ai_fallback and get_api_key("OPENAI_API_KEY"):
            ai_cmd = self._parse_with_openai(text)
            if ai_cmd is not None and is_allowed_intent(ai_cmd.intent):
                return ai_cmd

        return ParsedCommand(
            intent="unknown",
            raw_text=text,
            confidence=0.2,
            reply_hint="I did not understand that command. Please say it again or ask for help.",
        )

    def _parse_rules(self, norm: str, raw: str) -> Optional[ParsedCommand]:
        # Emergency stop / wake / sleep
        if any(p in norm for p in ("emergency stop", "stop everything", "abort now", "cancel everything")):
            return ParsedCommand("emergency_stop", raw_text=raw)
        if norm in ("yes", "yeah", "confirm", "do it", "proceed", "yes please"):
            return ParsedCommand("confirm_yes", raw_text=raw)
        if norm in ("no", "nope", "cancel", "never mind", "don't"):
            return ParsedCommand("confirm_no", raw_text=raw)
        if any(p in norm for p in ("stop listening", "go to sleep", "pause listening")):
            return ParsedCommand("sleep", raw_text=raw)
        if any(p in norm for p in ("hello assistant", "hey assistant", "wake up", "start listening", "hello nova")):
            return ParsedCommand("wake", raw_text=raw)

        # Clarification example from requirements
        if "i want to write something" in norm or "write something" in norm:
            return ParsedCommand(
                "clarify",
                raw_text=raw,
                reply_hint="Would you like me to open Notepad or Microsoft Word?",
            )

        # Help
        if norm in ("help", "what can you do", "list commands", "commands"):
            return ParsedCommand("help", raw_text=raw)

        # System time / date / battery / info
        if "time" in norm and ("what" in norm or "tell" in norm or "current" in norm):
            return ParsedCommand("get_time", raw_text=raw)
        if "date" in norm and ("what" in norm or "tell" in norm or "today" in norm):
            return ParsedCommand("get_date", raw_text=raw)
        if "battery" in norm or "charge" in norm:
            return ParsedCommand("battery_status", raw_text=raw)
        if "system info" in norm or "system status" in norm or "cpu" in norm or "memory" in norm:
            return ParsedCommand("system_info", raw_text=raw)

        # Volume
        if any(p in norm for p in ("increase volume", "volume up", "louder", "turn up volume", "raise volume")):
            return ParsedCommand("volume_up", raw_text=raw)
        if any(p in norm for p in ("decrease volume", "volume down", "quieter", "turn down volume", "lower volume")):
            return ParsedCommand("volume_down", raw_text=raw)
        if "unmute" in norm:
            return ParsedCommand("unmute", raw_text=raw)
        if "mute" in norm:
            return ParsedCommand("mute", raw_text=raw)

        # Power actions
        if "lock" in norm and ("computer" in norm or "laptop" in norm or "screen" in norm):
            return ParsedCommand("lock_computer", raw_text=raw)
        if "shut down" in norm or "shutdown" in norm:
            return ParsedCommand("shutdown", raw_text=raw)
        if "restart" in norm or "reboot" in norm:
            return ParsedCommand("restart", raw_text=raw)

        # Document reader controls
        if "next page" in norm or "skip page" in norm:
            return ParsedCommand("read_next_page", raw_text=raw)
        if "previous paragraph" in norm or "repeat paragraph" in norm:
            return ParsedCommand("read_prev_paragraph", raw_text=raw)
        if "pause reading" in norm:
            return ParsedCommand("pause_reading", raw_text=raw)
        if "resume reading" in norm or "continue reading" in norm:
            return ParsedCommand("resume_reading", raw_text=raw)
        if "stop reading" in norm:
            return ParsedCommand("stop_reading", raw_text=raw)
        if "document info" in norm:
            return ParsedCommand("document_info", raw_text=raw)
        match = re.search(r"(?:read|open)\s+(?:my\s+)?(?:pdf|document|file)\s*(.*)", norm)
        if match:
            return ParsedCommand("open_document", {"name": match.group(1).strip()}, raw_text=raw)

        # Browser controls
        if norm in ("go back", "browser back", "previous page"):
            return ParsedCommand("browser_back", raw_text=raw)
        if norm in ("refresh", "refresh page", "reload", "refresh the page"):
            return ParsedCommand("browser_refresh", raw_text=raw)
        search_match = re.search(r"(?:search google for|search for|google|search)\s+(.+)", norm)
        if search_match and "file" not in norm:
            return ParsedCommand("web_search", {"query": search_match.group(1).strip()}, raw_text=raw)
        for site_name, url in self.websites.items():
            if f"open {site_name}" in norm or f"visit {site_name}" in norm or f"go to {site_name}" in norm:
                return ParsedCommand("open_website", {"name": site_name, "url": url}, raw_text=raw)

        # File & folder management
        if "downloads folder" in norm or norm == "open downloads":
            return ParsedCommand("open_folder", {"folder": "downloads"}, raw_text=raw)
        if "documents folder" in norm or norm == "open documents":
            return ParsedCommand("open_folder", {"folder": "documents"}, raw_text=raw)
        if "desktop folder" in norm or norm == "open desktop":
            return ParsedCommand("open_folder", {"folder": "desktop"}, raw_text=raw)
        create_folder = re.search(r"create (?:a )?folder (?:called|named) (.+)", norm)
        if create_folder:
            return ParsedCommand("create_folder", {"name": create_folder.group(1).strip()}, raw_text=raw)
        create_file = re.search(r"create (?:a )?(?:text )?file (?:called|named) (.+)", norm)
        if create_file:
            return ParsedCommand("create_text_file", {"name": create_file.group(1).strip()}, raw_text=raw)
        delete_file = re.search(r"delete (?:the )?file (.+)", norm)
        if delete_file:
            return ParsedCommand("delete_file", {"name": delete_file.group(1).strip()}, raw_text=raw)
        search_files = re.search(r"find (?:file|files) (?:called|named)?\s*(.+)", norm)
        if search_files:
            return ParsedCommand("search_files", {"query": search_files.group(1).strip()}, raw_text=raw)
        if "read file names" in norm or "list files" in norm:
            return ParsedCommand("list_files", raw_text=raw)

        # Window & app control
        if "switch" in norm and "window" in norm:
            return ParsedCommand("switch_window", raw_text=raw)
        if "close" in norm and ("current application" in norm or "this app" in norm or "window" in norm):
            return ParsedCommand("close_app", {"app": "current"}, raw_text=raw)

        for app_key, app_info in self.applications.items():
            aliases = [a.lower() for a in app_info.get("aliases", [app_key])]
            for alias in aliases:
                if any(verb in norm for verb in ("open ", "launch ", "start ")):
                    if alias in norm:
                        return ParsedCommand("open_app", {"app": app_key}, raw_text=raw)
                if "close " in norm and alias in norm:
                    return ParsedCommand("close_app", {"app": app_key}, raw_text=raw)

        return None

    def _parse_with_openai(self, text: str) -> Optional[ParsedCommand]:
        """Optional OpenAI intent classification restricted to ALLOWED_INTENTS."""
        try:
            from openai import OpenAI

            client = OpenAI(api_key=get_api_key("OPENAI_API_KEY"))
            prompt = (
                "Classify this voice command for a visually impaired user's laptop assistant. "
                "Return strict JSON with keys: intent, params, reply_hint. "
                f"Command: {text}"
            )
            response = client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=150,
                temperature=0.1,
            )
            content = (response.choices[0].message.content or "").strip()
            data = json.loads(content)
            return ParsedCommand(
                intent=str(data.get("intent", "unknown")),
                params=data.get("params") or {},
                raw_text=text,
                confidence=0.85,
                reply_hint=data.get("reply_hint"),
            )
        except Exception as exc:
            logger.warning("OpenAI fallback failed: %s", exc)
            return None
