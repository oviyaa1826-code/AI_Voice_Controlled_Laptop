@echo off
echo Building Nova Voice Assistant Windows executable...
pip install -r requirements.txt
pyinstaller --onefile --windowed --icon=assets/assistant_icon.png --name NovaVoiceAssistant main.py
echo Build complete! Executable is at dist\NovaVoiceAssistant.exe
pause
