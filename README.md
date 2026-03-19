# Voice AI Assistant 🎤

A full voice-to-action automation system in Python.
**Speech → STT → Claude AI → Action Router → Execute → TTS Feedback**

---

## Setup

### 1. Clone / copy the project files
```
voice_assistant/
├── main.py          # Entry point
├── stt.py           # Speech-to-text
├── intent.py        # Claude AI intent classifier
├── router.py        # Action dispatcher + executors
├── tts.py           # Text-to-speech feedback
├── requirements.txt # Dependencies
└── README.md
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

**System dependencies for PyAudio:**
- macOS:   `brew install portaudio`
- Ubuntu:  `sudo apt install portaudio19-dev`
- Windows: `pip install pipwin && pipwin install pyaudio`

### 3. Set your Anthropic API key
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```
> Without the key, the assistant uses a built-in rule-based fallback — still works for common commands.

### 4. Run
```bash
python main.py
```

---

## Supported Commands

| What you say                     | Action triggered          |
|----------------------------------|---------------------------|
| "Open LinkedIn"                  | Opens linkedin.com        |
| "Search for AI jobs"             | Google search             |
| "Open Spotify"                   | Launches Spotify app      |
| "Take a screenshot"              | Saves PNG to home folder  |
| "Turn up the volume"             | Increases system volume   |
| "Type hello world"               | Types text at cursor      |
| "Open file ~/Documents/notes.txt"| Opens the file            |
| "Exit" / "Stop" / "Quit"         | Shuts down assistant      |

---

## Architecture

```
Microphone
    ↓
[stt.py]    SpeechRecognition → raw text
    ↓
[intent.py] Claude API → { "action": "...", "target": "...", "details": "..." }
    ↓
[router.py] Dispatcher → handler function
    ↓
[tts.py]    pyttsx3 → spoken confirmation
```

## Extending

### Add a new action
1. In `intent.py` → add the action name + example to `SYSTEM_PROMPT`
2. In `router.py` → add a handler function `_my_action(target, details) -> str`
3. In `router.py` → add `"my_action": _my_action` to the `handlers` dict

### Swap STT engine
Edit `stt.py` → replace `recognizer.recognize_google(audio)` with:
- `recognize_whisper(audio)` — local Whisper model
- `recognize_azure(audio, key=..., location=...)` — Azure Speech
- `recognize_sphinx(audio)` — fully offline CMU Sphinx

### Add hotword detection
Wrap `main.py` loop with `pvporcupine` for "Hey Assistant" wake word.

---

## Troubleshooting

| Problem                          | Fix                                      |
|----------------------------------|------------------------------------------|
| No mic input detected            | Check OS microphone permissions          |
| PyAudio install fails            | Install portaudio system lib first       |
| TTS not speaking                 | Install pyttsx3; check audio output      |
| Claude API errors                | Check ANTHROPIC_API_KEY env variable     |
| App won't open                   | macOS: grant Accessibility permissions   |
