# 🤖 JARVIS — AI Desktop Assistant (100% Free & Offline-Friendly)

A voice-controlled desktop assistant for Windows 10/11 built entirely with **free and open-source Python libraries**.
No paid APIs, no subscriptions, no API keys required.

![Python](https://img.shields.io/badge/Python-3.13-blue)
![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11-brightgreen)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

---

## ✨ Features

| Category | Capabilities |
|---|---|
| 🎤 Voice | Continuous listening, wake word **"Jarvis"**, offline text-to-speech (pyttsx3) |
| 🖥️ Apps | VS Code, Chrome, Edge, Notepad, Calculator, Paint, CMD, PowerShell, File Explorer, Spotify, Discord, Telegram, Zoom, Teams, Office apps, and more (generic fallback opens almost any installed app by name) |
| 🌐 Websites | YouTube, Google, Gmail, GitHub, Stack Overflow, ChatGPT, Instagram, Facebook, LinkedIn, Netflix, Amazon |
| 💬 Social | Open WhatsApp (desktop app or WhatsApp Web), open Instagram |
| ⚙️ Windows Settings | Navigate straight to Wi-Fi, Bluetooth, Display, Sound, Battery, Update, Apps, Privacy, Accounts settings pages by voice |
| 🔌 Power Control | Shut down, restart, sleep, or lock the laptop by voice — with a cancel window before shutdown/restart actually happens |
| 🔍 Search | Google search, YouTube search, Wikipedia summary |
| 👨‍💻 Developer | Open terminal, open current project, `git status/pull/push`, create Python/React project, open VS Code in current folder |
| 🛠️ Utilities | Time, date, battery %, CPU %, RAM %, disk %, internet check, screenshot |
| 🤖 Automation | Open folders, type text, copy/paste, minimize/maximize window, volume up/down/mute |
| 💬 Conversation | Remembers your name for the session, natural replies, asks you to repeat unclear commands |
| 🎨 GUI | **Animated Iron-Man style arc-reactor HUD** — rotating glowing rings, pulsing core, black/cyan hacker theme, glowing "JARVIS" title, live status, scrollable chat, click-the-reactor-to-talk |

---

## 📁 Project Structure

```
Jarvis/
│── main.py           # Entry point — run this file
│── speech.py          # Text-to-speech & speech recognition
│── commands.py         # Natural language command parser ("the brain")
│── gui.py             # customtkinter dark-themed GUI
│── automation.py       # Opens apps/sites, search, git, keyboard/mouse automation
│── system.py           # Time, date, battery, CPU, RAM, disk, internet, screenshot
│── config.py           # All settings, colors, app paths, website links
│── utils.py            # Session memory (user's name) + helper functions
│── requirements.txt     # Python dependencies
│── README.md           # This file
```

---

## ⚙️ Requirements

- **Python 3.13** (Windows 10 or 11)
- A working **microphone** and **speakers**
- An **internet connection** (only needed for Google speech recognition, Wikipedia, and search — TTS works fully offline)
- **VS Code** installed and available in PATH as `code` (only needed for developer commands)
- **Git** installed (only needed for git commands)
- **Node.js + npx** installed (only needed for "create react project")

---

## 🚀 Installation Steps

### 1. Clone or download this project
```bash
git clone https://github.com/<your-username>/Jarvis.git
cd Jarvis
```

### 2. (Recommended) Create a virtual environment
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

> ⚠️ **PyAudio install issues on Windows:**
> If `pip install pyaudio` fails, install it from a prebuilt wheel instead:
> ```bash
> pip install pipwin
> pipwin install pyaudio
> ```
> or download the correct `.whl` for Python 3.13 from
> https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio and run:
> ```bash
> pip install path\to\downloaded_file.whl
> ```

### 4. (Optional) Adjust settings
Open `config.py` and edit:
- `PROJECTS_FOLDER` — where new Python/React projects get created
- `SCREENSHOT_FOLDER` — where screenshots get saved
- `DEFAULT_CURRENT_PROJECT` — default project folder for git/VS Code commands

---

## ▶️ How to Run

### Option A — Run from VS Code
1. Open the `Jarvis` folder in VS Code (`File → Open Folder...`)
2. Open `main.py`
3. Press **Run ▶ (F5)** or use the terminal:
```bash
python main.py
```

### Option B — Run from terminal
```bash
cd Jarvis
python main.py
```

The Jarvis window will open. Click **"Start Listening"**, then say:
> "**Jarvis**, open notepad"
> "**Jarvis**, what's the time"
> "**Jarvis**, search Google for python tutorials"

---

## 🗣️ Example Voice Commands

- "Jarvis, open Chrome"
- "Jarvis, open YouTube"
- "Jarvis, open WhatsApp"
- "Jarvis, open Instagram"
- "Jarvis, open wifi settings"
- "Jarvis, open bluetooth settings"
- "Jarvis, search Wikipedia for Albert Einstein"
- "Jarvis, git status"
- "Jarvis, create Python project called my_app"
- "Jarvis, battery"
- "Jarvis, take a screenshot"
- "Jarvis, volume up"
- "Jarvis, my name is Pondurai"
- "Jarvis, what is my name"
- "Jarvis, minimize"
- "Jarvis, lock the laptop"
- "Jarvis, shut down the laptop" (10-second grace period — say "Jarvis, cancel shutdown" to abort)
- "Jarvis, exit" (stops listening)

> ⚠️ **Shutdown/restart safety:** these commands always give you a 10-second window
> before they actually execute. If Jarvis misheard you, immediately say
> **"Jarvis, cancel shutdown"** to stop it.

---

## 📤 Push This Project to GitHub

```bash
cd Jarvis
git init
git add .
git commit -m "Initial commit - Jarvis AI Desktop Assistant"
git branch -M main
git remote add origin https://github.com/<your-username>/Jarvis.git
git push -u origin main
```

---

## 🧩 Extending Jarvis

Adding a new command is easy:
1. Write the action function in `automation.py` or `system.py`.
2. Add an `if`/`elif` check for the trigger phrase in `commands.py` → `process_command()`.
3. That's it — no changes needed in `gui.py` or `speech.py`.

---

## 🆓 Libraries Used (All Free & Open-Source)

`speechrecognition`, `pyttsx3`, `pyaudio`, `pyautogui`, `psutil`, `customtkinter`,
`pillow`, `wikipedia`, `pywhatkit`, `keyboard`, `pyperclip`

No OpenAI API, no paid services, no subscriptions.

---

## ⚠️ Notes & Limitations

- Speech-to-text uses Google's **free** web recognizer through the `speechrecognition` library — it needs internet, but no API key or payment is required.
- Text-to-speech (`pyttsx3`) works **fully offline**.
- Some automation features (`keyboard`, volume control) may need the app to run **as Administrator** on some Windows setups.
- Application paths in `config.py` assume default Windows installations. Edit `APP_PATHS` if your app is installed elsewhere.

---

## 📄 License

This project is free to use, modify, and distribute for personal and educational purposes.
