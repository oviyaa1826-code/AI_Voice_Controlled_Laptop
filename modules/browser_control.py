"""Browser and internet control module for opening sites, searching Google, and reading pages."""

import urllib.parse
import webbrowser

from utils.logger import get_logger

logger = get_logger("browser_control")


class BrowserController:
    """Opens URLs, performs web searches, navigates history, and extracts readable text."""

    def open_website(self, url: str, name: str = "") -> str:
        target = url if url.startswith(("http://", "https://")) else f"https://{url}"
        try:
            webbrowser.open(target)
            label = name.title() if name else target
            return f"Opening {label}."
        except Exception as exc:
            logger.error("Failed to open website %s: %s", target, exc)
            return "Sorry, I could not open that website."

    def search_google(self, query: str) -> str:
        encoded = urllib.parse.quote_plus(query.strip())
        url = f"https://www.google.com/search?q={encoded}"
        try:
            webbrowser.open(url)
            return f"Searching Google for {query}."
        except Exception as exc:
            logger.error("Search failed: %s", exc)
            return "Sorry, I could not open Google search."

    def read_webpage(self, url: str, max_chars: int = 600) -> str:
        """Fetch a webpage and return accessible plain-text summary."""
        try:
            import requests
            from bs4 import BeautifulSoup

            resp = requests.get(url, timeout=8, headers={"User-Agent": "NovaVoiceAssistant/1.0"})
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            for tag in soup(["script", "style", "noscript"]):
                tag.decompose()
            text = " ".join(soup.get_text(separator=" ").split())
            return text[:max_chars] if text else "The page contains no readable text."
        except Exception as exc:
            logger.warning("Could not read webpage %s: %s", url, exc)
            return "Sorry, I could not read that webpage. Please check your internet connection."

    def go_back(self) -> str:
        try:
            import pyautogui

            pyautogui.hotkey("alt", "left")
            return "Going back to the previous page."
        except Exception:
            return "Browser navigation requires a desktop session."

    def refresh(self) -> str:
        try:
            import pyautogui

            pyautogui.press("f5")
            return "Refreshing the page."
        except Exception:
            return "Browser refresh requires a desktop session."
