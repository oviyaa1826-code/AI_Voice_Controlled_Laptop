# AI-Based Voice-Controlled Laptop for Visually Impaired People

An intelligent, accessible, voice-first Windows desktop assistant built with Python 3, SpeechRecognition, pyttsx3, CustomTkinter, PyMuPDF, python-docx, PyAutoGUI, SQLite, and optional OpenAI intent classification.

## System Architecture

```mermaid
flowchart TD
    A[User Voice Input] --> B[Microphone Audio Capture]
    B --> C[Speech Recognition Engine]
    C --> D[Speech-to-Text Conversion]
    D --> E[AI & NLP Command Processor]
    E --> F[Intent Identification & Allowlist Check]
    F --> G[Command Execution Engine]
    G --> H[Apps / Files / Documents / Browser / System]
    H --> I[Text-to-Speech Engine]
    I --> J[Spoken Response to User]
```

## Features

- **Voice Activation & Continuous Listening:** Wake phrases (`Hello assistant`, `Wake up`, `Start listening`), sleep phrases (`Stop listening`, `Go to sleep`), and immediate `Emergency stop`.
- **Speech Recognition:** Ambient noise calibration, English (`en-IN`, `en-US`) and Tamil (`ta-IN`) support.
- **AI & NLP Understanding:** Fast offline rule engine + optional OpenAI API fallback restricted strictly to allowlisted safe intents.
- **Application Control:** Open/close Chrome, Edge, Notepad, Calculator, Word, Excel, File Explorer, Settings, VLC, and window switching.
- **File & Folder Management:** Open Downloads/Documents/Desktop, create folders/files, list/search/copy/move/rename/delete (with confirmation).
- **Document Reader:** Open PDF (PyMuPDF), DOCX (python-docx), and TXT files; read page by page, pause, resume, stop, repeat paragraph, and announce document info.
- **Browser Control:** Open websites, search Google, go back, refresh, and read accessible webpage text.
- **System Control:** Volume up/down/mute/unmute, battery, time, date, system info, lock/shutdown/restart (with spoken confirmation).
- **Accessible GUI:** High-contrast Dark Navy (`#101827`), Electric Blue (`#2563EB`), and Cyan (`#06B6D4`) CustomTkinter interface with large buttons, keyboard shortcuts (`F5` start, `F6`/`Esc` stop), and optional headless voice-only mode.

## Installation (Windows 10 / 11)

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Optional: enable OpenAI natural-language fallback by setting an environment variable (never stored in code):

```cmd
set OPENAI_API_KEY=your_api_key_here
```

## Running the Application

**Accessible GUI mode:**

```bash
python main.py
```

**Voice-only (headless) mode:**

```bash
python main.py --headless
```

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## Building a Windows Executable (PyInstaller)

```bash
pyinstaller --onefile --windowed --icon=assets/assistant_icon.png --name NovaVoiceAssistant main.py
```

The generated executable will be located at `dist/NovaVoiceAssistant.exe`.
