# User Manual — Nova Voice Assistant

## 1. Getting Started
1. Install Python 3.10+ on Windows 10 or Windows 11.
2. Open a terminal in `AI_Voice_Controlled_Laptop` and run:
   ```cmd
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Launch the assistant:
   - **With Accessible GUI:** `python main.py`
   - **Voice-Only (Headless):** `python main.py --headless`

## 2. Keyboard Shortcuts (Optional)
- `F5` — Start listening
- `F6` or `Esc` — Stop / pause listening and interrupt speech

## 3. Voice Command Reference

| Category | Example Voice Commands |
|---|---|
| Activation & Safety | "Hello assistant", "Wake up", "Stop listening", "Go to sleep", "Emergency stop" |
| Applications | "Open Chrome", "Launch Calculator", "Open Notepad", "Close the current application", "Switch to the next window" |
| Files & Folders | "Open my Downloads folder", "Open Documents folder", "Create a folder called Projects", "Create a text file called notes", "List files", "Delete the file notes.txt" (asks confirmation) |
| Document Reader | "Read my PDF", "Read the next page", "Pause reading", "Continue reading", "Stop reading", "Document info" |
| Browser | "Open YouTube", "Visit Google", "Search for Python programming", "Go back", "Refresh the page" |
| System Control | "Increase volume", "Decrease volume", "Mute sound", "Unmute sound", "Battery status", "What time is it", "What is the date", "Lock computer", "Shut down", "Restart" |
| Tamil Support | "குரோம் திற" (Open Chrome), "நேரம் என்ன" (Time), "தேதி என்ன" (Date), "ஒலி கூட்டு" (Volume up), "ஒலி குறை" (Volume down), "அமைதி" (Mute), "நிறுத்து" (Stop) |
| Clarification | "I want to write something" → Assistant asks whether to open Notepad or Microsoft Word |
