# Test Cases & Verification Results

## Automated Unit Tests (`python3 -m unittest discover -s tests -v`)

| ID | Test Module | Test Case | Expected Result | Status |
|---|---|---|---|---|
| TC-01 | `test_voice.py` | TTS rate & volume clamping | Values clamped to `[80, 320]` WPM and `[0.0, 1.0]` volume | PASS |
| TC-02 | `test_voice.py` | TTS fallback & repeat suppression | State transitions `Speaking -> Idle`; repeat suppressed | PASS |
| TC-03 | `test_voice.py` | Accessibility list formatting | Concise spoken summary with remaining count | PASS |
| TC-04 | `test_commands.py` | App & browser intent parsing | Chrome, Calculator, YouTube, Google search matched | PASS |
| TC-05 | `test_commands.py` | Clarification & Tamil mapping | "write something" asks clarification; Tamil opens Chrome | PASS |
| TC-06 | `test_commands.py` | Shutdown confirmation flow | Prompts "Are you sure", cancels on "no" | PASS |
| TC-07 | `test_commands.py` | Emergency stop | Halts and clears pending confirmation | PASS |
| TC-08 | `test_modules.py` | File manager CRUD | Folder/file create, list, search, delete work safely | PASS |
| TC-09 | `test_modules.py` | Document reader controls | Opens TXT, pauses, resumes, stops | PASS |
| TC-10 | `test_modules.py` | SQLite database manager | Logs command history and persists preferences | PASS |
| TC-11 | `test_modules.py` | Security & system info | Blocks unsafe intents & `/etc/passwd`; returns time/date | PASS |

**Summary:** 11 / 11 automated tests passed.

## Manual Acceptance Tests (Windows 10/11 Target)
- Microphone recognition in quiet and noisy rooms.
- Spoken feedback clarity with `pyttsx3` at 140–200 WPM.
- Opening and closing Chrome, Notepad, Calculator, Word, Excel, Explorer, Settings, VLC.
- PDF/DOCX multi-page reading and page navigation.
- Complete operation without mouse or keyboard.
