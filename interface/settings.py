"""Accessible settings panel for voice speed, volume, and language selection."""

from typing import Callable

import customtkinter as ctk

from interface.theme import COLORS, FONTS


class SettingsFrame(ctk.CTkFrame):
    """High-contrast settings panel allowing keyboard and mouse adjustments."""

    def __init__(
        self,
        master,
        assistant,
        on_close: Callable[[], None],
    ) -> None:
        super().__init__(master, fg_color=COLORS["surface_container"], corner_radius=16)
        self.assistant = assistant
        self.on_close = on_close

        ctk.CTkLabel(
            self,
            text="Assistant Settings",
            font=FONTS["title"],
            text_color=COLORS["on_surface"],
        ).pack(anchor="w", padx=28, pady=(24, 12))

        # Voice speed
        ctk.CTkLabel(
            self,
            text="Voice Speaking Speed (words per minute)",
            font=FONTS["body_bold"],
            text_color=COLORS["on_surface"],
        ).pack(anchor="w", padx=28, pady=(12, 4))

        self.rate_slider = ctk.CTkSlider(
            self,
            from_=100,
            to=260,
            number_of_steps=16,
            button_color=COLORS["secondary"],
            progress_color=COLORS["secondary"],
            command=self._on_rate_change,
        )
        self.rate_slider.set(assistant.tts.rate)
        self.rate_slider.pack(fill="x", padx=28, pady=(0, 8))

        self.rate_value_label = ctk.CTkLabel(
            self,
            text=f"Current speed: {assistant.tts.rate} WPM",
            font=FONTS["body"],
            text_color=COLORS["outline"],
        )
        self.rate_value_label.pack(anchor="w", padx=28, pady=(0, 12))

        # Language selection
        ctk.CTkLabel(
            self,
            text="Speech Recognition Language",
            font=FONTS["body_bold"],
            text_color=COLORS["on_surface"],
        ).pack(anchor="w", padx=28, pady=(12, 4))

        self.lang_var = ctk.StringVar(value=assistant.recognizer.language)
        self.lang_menu = ctk.CTkOptionMenu(
            self,
            values=["en-IN", "en-US", "ta-IN"],
            variable=self.lang_var,
            font=FONTS["body"],
            fg_color=COLORS["primary"],
            button_color=COLORS["secondary"],
            command=self._on_language_change,
        )
        self.lang_menu.pack(anchor="w", padx=28, pady=(0, 20))

        # Save & close
        ctk.CTkButton(
            self,
            text="Save & Back to Dashboard",
            font=FONTS["button"],
            height=48,
            fg_color=COLORS["secondary"],
            hover_color="#1D4ED8",
            text_color=COLORS["on_secondary"],
            command=self._save_and_close,
        ).pack(anchor="w", padx=28, pady=(12, 28))

    def _on_rate_change(self, value: float) -> None:
        rate = int(value)
        self.assistant.tts.set_rate(rate)
        self.assistant.settings.setdefault("tts", {})["rate"] = rate
        self.rate_value_label.configure(text=f"Current speed: {rate} WPM")

    def _on_language_change(self, lang: str) -> None:
        self.assistant.recognizer.set_language(lang)
        self.assistant.settings["language"] = lang

    def _save_and_close(self) -> None:
        self.assistant.save_settings()
        self.assistant.tts.speak("Settings saved.")
        self.on_close()
