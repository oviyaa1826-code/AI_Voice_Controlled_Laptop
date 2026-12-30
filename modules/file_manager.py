"""Voice-controlled file and folder management module with path safety validation."""

import os
import platform
import shutil
import subprocess
from pathlib import Path
from typing import Optional

from core.accessibility import AccessibilityManager
from utils.logger import get_logger
from utils.security import validate_safe_path

logger = get_logger("file_manager")


class FileManager:
    """Handles safe voice-driven file and folder operations."""

    def __init__(self, base_dir: Optional[Path] = None) -> None:
        self.base_dir = Path(base_dir) if base_dir else Path.home() / "Documents"
        self.current_dir = self.base_dir

    def _resolve_known_folder(self, folder_name: str) -> Path:
        home = Path.home()
        mapping = {
            "downloads": home / "Downloads",
            "documents": home / "Documents",
            "desktop": home / "Desktop",
            "pictures": home / "Pictures",
            "music": home / "Music",
            "videos": home / "Videos",
        }
        return mapping.get(folder_name.lower(), self.current_dir / folder_name)

    def open_folder(self, folder_name: str) -> str:
        target = validate_safe_path(self._resolve_known_folder(folder_name))
        target.mkdir(parents=True, exist_ok=True)
        self.current_dir = target
        try:
            if platform.system() == "Windows":
                os.startfile(str(target))  # type: ignore[attr-defined]
            elif platform.system() == "Linux":
                subprocess.Popen(["xdg-open", str(target)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception as exc:
            logger.debug("Could not launch file explorer GUI: %s", exc)
        return f"Opening your {target.name} folder."

    def create_folder(self, name: str, parent: Optional[Path] = None) -> str:
        root = parent or self.current_dir
        target = validate_safe_path(root / name.strip())
        target.mkdir(parents=True, exist_ok=True)
        return f"The {target.name} folder has been created."

    def create_text_file(self, name: str, content: str = "", parent: Optional[Path] = None) -> str:
        root = parent or self.current_dir
        filename = name.strip()
        if not filename.endswith(".txt"):
            filename += ".txt"
        target = validate_safe_path(root / filename)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return f"Created text file {target.name}."

    def list_files(self, directory: Optional[Path] = None, max_items: int = 10) -> str:
        target = validate_safe_path(directory or self.current_dir)
        if not target.exists():
            return f"The folder {target.name} does not exist."
        items = sorted(p.name for p in target.iterdir())
        if not items:
            return f"The {target.name} folder is empty."
        return f"Files in {target.name}: {AccessibilityManager.format_list_for_speech(items, max_items)}"

    def search_files(self, query: str, root: Optional[Path] = None, max_results: int = 8) -> str:
        search_root = validate_safe_path(root or self.current_dir)
        q = query.strip().lower()
        matches: list[str] = []
        for path in search_root.rglob("*"):
            if q in path.name.lower():
                matches.append(path.name)
                if len(matches) >= max_results:
                    break
        if not matches:
            return f"I could not find any files matching {query}."
        return f"Found: {AccessibilityManager.format_list_for_speech(matches, max_results)}"

    def copy_file(self, source: str | Path, destination: str | Path) -> str:
        src = validate_safe_path(source, must_exist=True)
        dst = validate_safe_path(destination)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(src), str(dst))
        return f"Copied {src.name} to {dst.name}."

    def move_file(self, source: str | Path, destination: str | Path) -> str:
        src = validate_safe_path(source, must_exist=True)
        dst = validate_safe_path(destination)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
        return f"Moved {src.name} to {dst.name}."

    def rename_file(self, source: str | Path, new_name: str) -> str:
        src = validate_safe_path(source, must_exist=True)
        dst = validate_safe_path(src.parent / new_name.strip())
        src.rename(dst)
        return f"Renamed {src.name} to {dst.name}."

    def delete_file(self, target_name: str | Path) -> str:
        candidate = Path(target_name)
        if not candidate.is_absolute():
            candidate = self.current_dir / candidate
        target = validate_safe_path(candidate, must_exist=True)
        if target.is_dir():
            shutil.rmtree(str(target))
        else:
            target.unlink()
        return f"Deleted {target.name}."
