# System Architecture, Flowchart & UML Diagrams

## 1. System Architecture Diagram

```mermaid
flowchart TD
    User[Visually Impaired User] --> Mic[Laptop Microphone]
    Mic --> SR[SpeechRecognizer]
    SR --> AI[AIProcessor: Rules + Tamil + Optional OpenAI]
    AI --> SEC[Security Allowlist & Path Validation]
    SEC --> CH[CommandHandler]
    CH --> APPS[ApplicationController]
    CH --> FILES[FileManager]
    CH --> DOCS[DocumentReader: PDF/DOCX/TXT]
    CH --> WEB[BrowserController]
    CH --> SYS[SystemController & SystemInfo]
    CH --> DB[(SQLite DatabaseManager)]
    CH --> TTS[TextToSpeechEngine: pyttsx3]
    TTS --> User
```

## 2. Voice Processing Flowchart

```mermaid
flowchart TD
    Start([Start Assistant]) --> Welcome[Speak Welcome Message]
    Welcome --> Listen[Listen for Voice Input]
    Listen --> Recognized{Speech Understood?}
    Recognized -- No --> Repeat[Ask User to Repeat]
    Repeat --> Listen
    Recognized -- Yes --> Parse[Parse Intent via AIProcessor]
    Parse --> Emergency{Emergency Stop?}
    Emergency -- Yes --> Pause[Stop Speech & Pause Listening]
    Emergency -- No --> Confirm{Destructive Action?}
    Confirm -- Yes --> Ask[Ask Spoken Confirmation]
    Ask --> YesNo{User Says Yes?}
    YesNo -- No --> Cancel[Cancel Action]
    YesNo -- Yes --> Exec[Execute Module]
    Confirm -- No --> Exec
    Exec --> Speak[Speak Result via TTS]
    Cancel --> Speak
    Speak --> Listen
```

## 3. Sequence Diagram (Command Execution)

```mermaid
sequenceDiagram
    actor User
    participant VA as VoiceAssistant
    participant SR as SpeechRecognizer
    participant AI as AIProcessor
    participant CH as CommandHandler
    participant Mod as Control Module
    participant TTS as TextToSpeechEngine

    User->>SR: "Open my Downloads folder"
    SR->>VA: text = "open my downloads folder"
    VA->>CH: handle_text(text)
    CH->>AI: parse(text)
    AI-->>CH: ParsedCommand("open_folder", {"folder": "downloads"})
    CH->>Mod: open_folder("downloads")
    Mod-->>CH: "Opening your Downloads folder."
    CH-->>VA: response
    VA->>TTS: speak(response)
    TTS-->>User: Spoken confirmation
```

## 4. Class Diagram

```mermaid
classDiagram
    class VoiceAssistant {
        +start_welcome()
        +start_listening()
        +stop_listening()
        +process_command(text)
    }
    class SpeechRecognizer {
        +listen_once()
        +set_language(lang)
    }
    class TextToSpeechEngine {
        +speak(text)
        +stop()
        +set_rate(rate)
        +set_volume(volume)
    }
    class AIProcessor {
        +normalize(text)
        +parse(text)
    }
    class CommandHandler {
        +handle_text(text)
        +execute(cmd)
    }
    class DatabaseManager {
        +log_command()
        +get_recent_commands()
        +set_preference()
        +get_preference()
    }
    VoiceAssistant --> SpeechRecognizer
    VoiceAssistant --> TextToSpeechEngine
    VoiceAssistant --> CommandHandler
    VoiceAssistant --> DatabaseManager
    CommandHandler --> AIProcessor
```
