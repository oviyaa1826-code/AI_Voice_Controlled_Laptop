"""Tests for FileManager, DocumentReader, DatabaseManager, and Security helpers."""

import tempfile
import unittest
from pathlib import Path

from database.database_manager import DatabaseManager
from modules.document_reader import DocumentReader
from modules.file_manager import FileManager
from modules.system_control import SystemController
from utils.security import is_allowed_intent, validate_safe_path


class TestModules(unittest.TestCase):
    def test_file_manager_crud(self):
        with tempfile.TemporaryDirectory() as tmp:
            fm = FileManager(base_dir=Path(tmp))
            msg = fm.create_folder("Projects")
            self.assertIn("Projects", msg)
            self.assertTrue((Path(tmp) / "Projects").is_dir())

            msg = fm.create_text_file("notes", "hello world")
            self.assertIn("notes.txt", msg)
            self.assertIn("notes.txt", fm.list_files())
            self.assertIn("notes.txt", fm.search_files("note"))

            fm.delete_file("notes.txt")
            self.assertFalse((Path(tmp) / "notes.txt").exists())

    def test_document_reader_txt_and_controls(self):
        with tempfile.TemporaryDirectory() as tmp:
            doc_path = Path(tmp) / "sample.txt"
            doc_path.write_text("First paragraph.\nSecond paragraph.", encoding="utf-8")
            reader = DocumentReader()
            msg = reader.open_document(doc_path)
            self.assertIn("sample.txt", msg)
            self.assertIn("First paragraph", msg)
            self.assertIn("Paused", reader.pause_reading().title())
            self.assertIn("Resuming", reader.resume_reading())
            self.assertIn("Stopped", reader.stop_reading())

    def test_database_manager(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = DatabaseManager(db_path=Path(tmp) / "test.db")
            db.log_command("open chrome", "open_app", "Opening Chrome.", True)
            recent = db.get_recent_commands(5)
            self.assertEqual(len(recent), 1)
            self.assertEqual(recent[0]["intent"], "open_app")
            db.set_preference("rate", "180")
            self.assertEqual(db.get_preference("rate"), "180")

    def test_security_and_system_control(self):
        self.assertTrue(is_allowed_intent("open_app"))
        self.assertFalse(is_allowed_intent("run_arbitrary_shell"))
        with self.assertRaises(PermissionError):
            validate_safe_path("/etc/passwd")
        sc = SystemController()
        self.assertIn("current time", sc.get_time().lower())
        self.assertIn("today is", sc.get_date().lower())


if __name__ == "__main__":
    unittest.main()
