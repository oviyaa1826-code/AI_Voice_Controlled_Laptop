# Final-Year Project Report
## AI-Based Voice-Controlled Laptop for Visually Impaired People

### Abstract
This project presents an accessible, AI-powered, voice-controlled desktop assistant for Windows 10 and 11 designed to help blind and visually impaired users operate a laptop independently without relying on a keyboard, mouse, or visual navigation. The system combines speech recognition, natural-language intent classification (with offline rules, Tamil phrase support, and optional OpenAI fallback), safe automation modules, PDF/DOCX/TXT document reading, browser control, system utilities, SQLite logging, and an optional high-contrast CustomTkinter interface.

### 1. Problem Statement
Conventional laptop usage depends heavily on visual elements, mouse pointing, and keyboard shortcuts. While screen readers assist experienced users, beginners often face steep learning curves. A natural-language voice assistant lowers this barrier by allowing users to state goals in plain English or Tamil.

### 2. Objectives
- Enable independent laptop control entirely through voice.
- Support natural-language phrasing and clarification questions.
- Provide immediate, clear spoken feedback via Text-to-Speech.
- Enforce strict safety via allowlisted intents, path validation, spoken confirmations for destructive actions, and an emergency stop command.
- Keep essential commands functional offline.

### 3. Methodology & Architecture
The modular Python architecture separates voice I/O (`core/`), automation modules (`modules/`), accessible UI (`interface/`), SQLite persistence (`database/`), configuration (`config/`), and security/logging utilities (`utils/`). All commands pass through `utils/security.py` so arbitrary AI-generated code or shell commands are never executed.

### 4. Implementation Summary
All 13 development phases are implemented, including core voice loop, NLP/AI processing, application control, file management, document reading, browser control, system control, accessible GUI, SQLite storage, unit tests (11/11 passing), documentation, and PyInstaller packaging script (`build_exe.bat`).

### 5. Future Scope
- Offline Whisper model integration for fully local speech recognition.
- Voice-controlled email management (`modules/email_manager.py` stub reserved).
- OCR support for scanned PDFs and images.
