"""Accessible CustomTkinter dashboard for the AI Voice-Controlled Laptop Assistant."""

import customtkinter as ctk

from interface.settings import SettingsFrame
from interface.theme import COLORS, FONTS


class AssistantDashboard(ctk.CTk):
    """High-contrast, large-target desktop GUI designed for visually impaired users."""

    def __init__(self, assistant) -> None:
        super().__init__()
        self.assistant = assistant
        self.assistant.on_event = self._handle_event

        ctk.set_appearance_mode("light")
        self.title("Nova Voice Assistant — Accessible AI Control")
        self.geometry("1120x740")
        self.minsize(920, 620)
        self.configure(fg_color=COLORS["surface"])

        self._build_sidebar()
        self._build_main_area()
        self._bind_keyboard_shortcuts()
        self.protocol("WM_DELETE_WINDOW", self._on_exit)

    def _build_sidebar(self) -> None:
        self.sidebar = ctk.CTkFrame(self, width=280, fg_color=COLORS["primary"], corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text="Nova Voice",
            font=FONTS["title"],
            text_color=COLORS["on_primary"],
        ).pack(anchor="w", padx=24, pady=(28, 4))

        ctk.CTkLabel(
            self.sidebar,
            text="Accessible AI Assistant",
            font=FONTS["body"],
            text_color=COLORS["cyan_tint"],
        ).pack(anchor="w", padx=24, pady=(0, 28))

        self.status_badge = ctk.CTkLabel(
            self.sidebar,
            text="●  Status: Idle",
            font=FONTS["badge"],
            fg_color=COLORS["navy_elevated"],
            text_color=COLORS["on_navy_elevated"],
            corner_radius=10,
            height=42,
        )
        self.status_badge.pack(fill="x", padx=20, pady=(0, 12))

        self.mic_badge = ctk.CTkLabel(
            self.sidebar,
            text="Mic: Ready",
            font=FONTS["body"],
            text_color=COLORS["cyan_tint"],
        )
        self.mic_badge.pack(anchor="w", padx=24, pady=(0, 24))

        ctk.CTkButton(
            self.sidebar,
            text="Dashboard",
            font=FONTS["button"],
            height=48,
            fg_color=COLORS["navy_elevated"],
            hover_color=COLORS["secondary"],
            text_color=COLORS["on_primary"],
            command=self._show_dashboard,
        ).pack(fill="x", padx=20, pady=6)

        ctk.CTkButton(
            self.sidebar,
            text="Settings",
            font=FONTS["button"],
            height=48,
            fg_color=COLORS["navy_elevated"],
            hover_color=COLORS["secondary"],
            text_color=COLORS["on_primary"],
            command=self._show_settings,
        ).pack(fill="x", padx=20, pady=6)

        ctk.CTkButton(
            self.sidebar,
            text="Exit Application",
            font=FONTS["button"],
            height=48,
            fg_color=COLORS["error"],
            hover_color="#B91C1C",
            text_color=COLORS["on_primary"],
            command=self._on_exit,
        ).pack(side="bottom", fill="x", padx=20, pady=24)

    def _build_main_area(self) -> None:
        self.content = ctk.CTkFrame(self, fg_color=COLORS["surface"], corner_radius=0)
        self.content.pack(side="right", fill="both", expand=True, padx=24, pady=24)

        self.dashboard_frame = ctk.CTkFrame(self.content, fg_color=COLORS["surface"])
        self.dashboard_frame.pack(fill="both", expand=True)

        # Control buttons row
        controls = ctk.CTkFrame(self.dashboard_frame, fg_color=COLORS["surface_container"], corner_radius=16)
        controls.pack(fill="x", pady=(0, 20))

        self.start_btn = ctk.CTkButton(
            controls,
            text="Start Listening (F5)",
            font=FONTS["button"],
            height=56,
            fg_color=COLORS["secondary"],
            hover_color="#1D4ED8",
            text_color=COLORS["on_secondary"],
            command=self.assistant.start_listening,
        )
        self.start_btn.pack(side="left", expand=True, fill="x", padx=(20, 10), pady=20)

        self.stop_btn = ctk.CTkButton(
            controls,
            text="Stop Listening (F6)",
            font=FONTS["button"],
            height=56,
            fg_color=COLORS["primary"],
            hover_color=COLORS["navy_elevated"],
            text_color=COLORS["on_primary"],
            command=self.assistant.stop_listening,
        )
        self.stop_btn.pack(side="left", expand=True, fill="x", padx=(10, 20), pady=20)

        # Voice command display
        cmd_card = ctk.CTkFrame(self.dashboard_frame, fg_color=COLORS["surface_container"], corner_radius=16)
        cmd_card.pack(fill="x", pady=(0, 16))
        ctk.CTkLabel(cmd_card, text="Last Voice Command", font=FONTS["heading"], text_color=COLORS["on_surface"]).pack(
            anchor="w", padx=22, pady=(18, 6)
        )
        self.command_label = ctk.CTkLabel(
            cmd_card,
            text="Waiting for your command...",
            font=FONTS["body"],
            text_color=COLORS["outline"],
            wraplength=720,
            justify="left",
        )
        self.command_label.pack(anchor="w", padx=22, pady=(0, 18))

        # Assistant response display
        resp_card = ctk.CTkFrame(self.dashboard_frame, fg_color=COLORS["navy_panel"], corner_radius=16)
        resp_card.pack(fill="both", expand=True, pady=(0, 16))
        ctk.CTkLabel(resp_card, text="Assistant Response", font=FONTS["heading"], text_color=COLORS["cyan_tint"]).pack(
            anchor="w", padx=22, pady=(18, 6)
        )
        self.response_label = ctk.CTkLabel(
            resp_card,
            text="Welcome! Your voice assistant is ready. How can I help you?",
            font=FONTS["body"],
            text_color=COLORS["on_primary"],
            wraplength=720,
            justify="left",
        )
        self.response_label.pack(anchor="w", padx=22, pady=(0, 18))

        # Accessible keyboard command bar (optional alternative to voice)
        input_row = ctk.CTkFrame(self.dashboard_frame, fg_color=COLORS["surface_container"], corner_radius=16)
        input_row.pack(fill="x")
        self.text_entry = ctk.CTkEntry(
            input_row,
            placeholder_text="Type a command (optional) and press Enter...",
            font=FONTS["body"],
            height=48,
        )
        self.text_entry.pack(side="left", fill="x", expand=True, padx=(16, 10), pady=14)
        self.text_entry.bind("<Return>", self._submit_text)
        ctk.CTkButton(
            input_row,
            text="Run Command",
            font=FONTS["button"],
            height=48,
            fg_color=COLORS["secondary"],
            text_color=COLORS["on_secondary"],
            command=self._submit_text,
        ).pack(side="right", padx=(0, 16), pady=14)

        self.settings_frame = SettingsFrame(self.content, self.assistant, on_close=self._show_dashboard)

    def _bind_keyboard_shortcuts(self) -> None:
        self.bind("<F5>", lambda _e: self.assistant.start_listening())
        self.bind("<F6>", lambda _e: self.assistant.stop_listening())
        self.bind("<Escape>", lambda _e: self.assistant.stop_listening())

    def _submit_text(self, _event=None) -> None:
        text = self.text_entry.get().strip()
        if not text:
            return
        self.text_entry.delete(0, "end")
        self.assistant.process_command(text)

    def _show_dashboard(self) -> None:
        self.settings_frame.pack_forget()
        self.dashboard_frame.pack(fill="both", expand=True)

    def _show_settings(self) -> None:
        self.dashboard_frame.pack_forget()
        self.settings_frame.pack(fill="both", expand=True)

    def _handle_event(self, event: str, payload: str) -> None:
        def _update():
            if event == "status":
                self.status_badge.configure(text=f"●  Status: {payload}")
                mic_text = "Mic: Active" if payload == "Listening" else "Mic: Standby"
                self.mic_badge.configure(text=mic_text)
            elif event == "command":
                self.command_label.configure(text=payload, text_color=COLORS["on_surface"])
            elif event == "response":
                self.response_label.configure(text=payload)

        try:
            self.after(0, _update)
        except Exception:
            pass

    def _on_exit(self) -> None:
        self.assistant.shutdown()
        self.destroy()
