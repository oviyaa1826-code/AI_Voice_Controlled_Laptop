"""Routes structured ParsedCommand intents to the appropriate module with safety confirmations."""

from typing import Optional

from core.ai_processor import AIProcessor, ParsedCommand
from database.database_manager import DatabaseManager
from modules.application_control import ApplicationController
from modules.browser_control import BrowserController
from modules.document_reader import DocumentReader
from modules.file_manager import FileManager
from modules.system_control import SystemController
from modules.system_information import SystemInformation
from utils.logger import get_logger
from utils.security import is_allowed_intent, requires_confirmation

logger = get_logger("command_handler")


class CommandHandler:
    """Executes allowlisted voice intents and tracks pending confirmation prompts."""

    def __init__(
        self,
        ai_processor: Optional[AIProcessor] = None,
        app_controller: Optional[ApplicationController] = None,
        file_manager: Optional[FileManager] = None,
        document_reader: Optional[DocumentReader] = None,
        browser_controller: Optional[BrowserController] = None,
        system_controller: Optional[SystemController] = None,
        system_info: Optional[SystemInformation] = None,
        db: Optional[DatabaseManager] = None,
    ) -> None:
        self.ai = ai_processor or AIProcessor()
        self.apps = app_controller or ApplicationController()
        self.files = file_manager or FileManager()
        self.reader = document_reader or DocumentReader()
        self.browser = browser_controller or BrowserController()
        self.system = system_controller or SystemController()
        self.sysinfo = system_info or SystemInformation()
        self.db = db
        self.pending_confirmation: Optional[ParsedCommand] = None

    def handle_text(self, text: str) -> tuple[str, str]:
        """Parse and execute a user utterance. Returns (intent, spoken_response)."""
        cmd = self.ai.parse(text)
        response = self.execute(cmd)
        if self.db is not None:
            try:
                self.db.log_command(text, cmd.intent, response, success=cmd.intent != "unknown")
            except Exception as exc:
                logger.debug("Could not log command: %s", exc)
        return cmd.intent, response

    def execute(self, cmd: ParsedCommand) -> str:
        """Execute a ParsedCommand safely."""
        if not is_allowed_intent(cmd.intent):
            return "Sorry, that action is not allowed for safety reasons."

        if cmd.intent == "emergency_stop":
            self.pending_confirmation = None
            return "Emergency stop activated. All actions halted and listening paused."

        # Handle pending confirmation responses
        if self.pending_confirmation is not None:
            if cmd.intent == "confirm_yes":
                pending = self.pending_confirmation
                self.pending_confirmation = None
                return self._dispatch(pending, confirmed=True)
            if cmd.intent == "confirm_no":
                self.pending_confirmation = None
                return "Cancelled. No action was taken."

        if requires_confirmation(cmd.intent):
            self.pending_confirmation = cmd
            label = cmd.intent.replace("_", " ")
            target = cmd.params.get("name", "")
            detail = f" {target}" if target else ""
            return f"Are you sure you want to {label}{detail}? Say yes to confirm or no to cancel."

        return self._dispatch(cmd, confirmed=False)

    def _dispatch(self, cmd: ParsedCommand, confirmed: bool = False) -> str:
        intent = cmd.intent
        params = cmd.params

        try:
            if intent == "wake":
                return "Hello! I am listening. How can I help you?"
            if intent == "sleep":
                return "Going to sleep. Say Wake up or Hello Assistant when you need me."
            if intent == "clarify":
                return cmd.reply_hint or "Could you clarify what you would like to do?"
            if intent == "help":
                return (
                    "You can ask me to open applications like Chrome or Notepad, manage files and folders, "
                    "read PDF or Word documents, search Google, adjust volume, check time or battery, "
                    "or say Emergency stop at any time."
                )

            # Applications
            if intent == "open_app":
                return self.apps.open_app(str(params.get("app", "")))
            if intent == "close_app":
                return self.apps.close_app(str(params.get("app", "current")))
            if intent == "switch_window":
                return self.apps.switch_window()

            # Files & folders
            if intent == "open_folder":
                return self.files.open_folder(str(params.get("folder", "documents")))
            if intent == "create_folder":
                return self.files.create_folder(str(params.get("name", "New Folder")))
            if intent == "create_text_file":
                return self.files.create_text_file(str(params.get("name", "notes")))
            if intent == "list_files":
                return self.files.list_files()
            if intent == "search_files":
                return self.files.search_files(str(params.get("query", "")))
            if intent == "delete_file" and confirmed:
                return self.files.delete_file(str(params.get("name", "")))

            # Document reader
            if intent == "open_document":
                return self.reader.open_document(str(params.get("name", "")))
            if intent == "read_next_page":
                return self.reader.read_next_page()
            if intent == "read_prev_paragraph":
                return self.reader.read_prev_paragraph()
            if intent == "pause_reading":
                return self.reader.pause_reading()
            if intent == "resume_reading":
                return self.reader.resume_reading()
            if intent == "stop_reading":
                return self.reader.stop_reading()
            if intent == "document_info":
                return self.reader.document_info()

            # Browser
            if intent == "open_website":
                return self.browser.open_website(str(params.get("url", "")), str(params.get("name", "")))
            if intent == "web_search":
                return self.browser.search_google(str(params.get("query", "")))
            if intent == "read_webpage":
                return self.browser.read_webpage(str(params.get("url", "")))
            if intent == "browser_back":
                return self.browser.go_back()
            if intent == "browser_refresh":
                return self.browser.refresh()

            # System control
            if intent == "get_time":
                return self.system.get_time()
            if intent == "get_date":
                return self.system.get_date()
            if intent == "battery_status":
                return self.system.get_battery_status()
            if intent == "system_info":
                return self.sysinfo.get_summary()
            if intent == "volume_up":
                return self.system.volume_up()
            if intent == "volume_down":
                return self.system.volume_down()
            if intent == "mute":
                return self.system.mute()
            if intent == "unmute":
                return self.system.unmute()
            if intent == "lock_computer" and confirmed:
                return self.system.lock_computer()
            if intent == "shutdown" and confirmed:
                return self.system.shutdown()
            if intent == "restart" and confirmed:
                return self.system.restart()

        except Exception as exc:
            logger.error("Error executing intent %s: %s", intent, exc)
            return f"Sorry, something went wrong while trying to {intent.replace('_', ' ')}."

        return cmd.reply_hint or "I did not understand that command. Please try again."
