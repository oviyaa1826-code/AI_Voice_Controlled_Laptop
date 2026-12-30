"""Document reader module supporting PDF (PyMuPDF), DOCX (python-docx), and TXT files."""

from pathlib import Path
from typing import Optional

from utils.logger import get_logger
from utils.security import validate_safe_path

logger = get_logger("document_reader")


class DocumentReader:
    """Extracts and navigates pages/paragraphs of PDF, DOCX, and TXT documents."""

    def __init__(self) -> None:
        self.current_path: Optional[Path] = None
        self.pages: list[str] = []
        self.page_index: int = 0
        self.paragraph_index: int = 0
        self.is_paused: bool = False

    def open_document(self, path_or_name: str | Path) -> str:
        """Open a PDF, DOCX, or TXT file and extract its text page by page."""
        candidate = Path(path_or_name)
        if not candidate.is_absolute():
            for folder in (Path.home() / "Documents", Path.home() / "Downloads", Path.home() / "Desktop"):
                maybe = folder / str(path_or_name)
                if maybe.exists():
                    candidate = maybe
                    break
        target = validate_safe_path(candidate, must_exist=True)
        suffix = target.suffix.lower()

        if suffix == ".pdf":
            pages = self._read_pdf(target)
        elif suffix == ".docx":
            pages = self._read_docx(target)
        elif suffix in (".txt", ".md"):
            pages = [target.read_text(encoding="utf-8", errors="replace")]
        else:
            return f"Unsupported document format: {suffix}. Please use PDF, DOCX, or TXT."

        self.current_path = target
        self.pages = [p.strip() for p in pages if p.strip()] or ["(This document has no readable text.)"]
        self.page_index = 0
        self.paragraph_index = 0
        self.is_paused = False
        return f"Opened {target.name}. It has {len(self.pages)} page(s). {self.pages[0][:500]}"

    @staticmethod
    def _read_pdf(path: Path) -> list[str]:
        import fitz  # PyMuPDF

        doc = fitz.open(str(path))
        try:
            return [page.get_text() for page in doc]
        finally:
            doc.close()

    @staticmethod
    def _read_docx(path: Path) -> list[str]:
        from docx import Document

        doc = Document(str(path))
        text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
        return [text] if text else [""]

    def read_next_page(self) -> str:
        if not self.pages:
            return "No document is currently open."
        if self.page_index + 1 >= len(self.pages):
            return "You are already on the last page."
        self.page_index += 1
        self.paragraph_index = 0
        self.is_paused = False
        return f"Page {self.page_index + 1} of {len(self.pages)}: {self.pages[self.page_index][:600]}"

    def read_prev_paragraph(self) -> str:
        if not self.pages:
            return "No document is currently open."
        paragraphs = [p.strip() for p in self.pages[self.page_index].splitlines() if p.strip()]
        if not paragraphs:
            return "No paragraphs found on this page."
        self.paragraph_index = max(0, self.paragraph_index - 1)
        return paragraphs[self.paragraph_index]

    def pause_reading(self) -> str:
        self.is_paused = True
        return "Reading paused."

    def resume_reading(self) -> str:
        if not self.pages:
            return "No document is currently open."
        self.is_paused = False
        return f"Resuming {self.current_path.name if self.current_path else 'document'}: {self.pages[self.page_index][:400]}"

    def stop_reading(self) -> str:
        self.is_paused = False
        self.current_path = None
        self.pages = []
        self.page_index = 0
        self.paragraph_index = 0
        return "Stopped reading the document."

    def document_info(self) -> str:
        if not self.current_path:
            return "No document is currently open."
        return (
            f"Document: {self.current_path.name}. "
            f"Currently on page {self.page_index + 1} of {len(self.pages)}."
        )
