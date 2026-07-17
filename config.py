"""
config.py
----------
This file stores all the FIXED settings (configuration) for Jarvis.
Keeping settings in one place makes the project easy to edit later.
No logic/functions here -> only constants (fixed values).
"""

# ---------------------------------------------------------
# GENERAL ASSISTANT SETTINGS
# ---------------------------------------------------------
ASSISTANT_NAME = "Jarvis"          # Name Jarvis calls itself
WAKE_WORD = "jarvis"               # Word user must say before giving a command
VOICE_RATE = 175                   # Speed of Jarvis's voice (words per minute)
VOICE_VOLUME = 1.0                 # Volume of Jarvis's voice (0.0 to 1.0)
VOICE_INDEX = 0                    # 0 = first available system voice (usually male), 1 = second (often female)

# How many seconds the mic will listen for a wake word / command before timing out
WAKE_WORD_TIMEOUT = 8
COMMAND_TIMEOUT = 8
PHRASE_TIME_LIMIT = 10

# Which microphone device to use.
# None = use the system default microphone.
# If Jarvis isn't hearing you, run this in a terminal to list all mics:
#   python -c "import speech_recognition as sr; print(list(enumerate(sr.Microphone.list_microphone_names())))"
# Then set MIC_DEVICE_INDEX to the number (index) shown next to your correct mic.
MIC_DEVICE_INDEX = None

# Lower this if Jarvis doesn't pick up your voice at all (e.g. try 150).
# Raise this if Jarvis keeps triggering on background noise/silence.
ENERGY_THRESHOLD = 300

# ---------------------------------------------------------
# GUI SETTINGS (Iron-Man / Hacker HUD Theme)
# ---------------------------------------------------------
APP_TITLE = "J.A.R.V.I.S — AI Desktop Assistant"
APP_WIDTH = 1100
APP_HEIGHT = 720

COLOR_BG = "#01050a"            # near-pure black background
COLOR_PANEL = "#0a1826"         # dark blue panel
COLOR_ACCENT = "#00e5ff"        # cyan accent (Jarvis glow color)
COLOR_ACCENT_2 = "#3d7bff"      # secondary blue accent
COLOR_ACCENT_DARK = "#0097a7"
COLOR_TEXT = "#d6f6ff"
COLOR_SUBTEXT = "#5f97a8"
COLOR_MIC_IDLE = "#00c8a0"      # teal-green = idle/ready
COLOR_MIC_LISTENING = "#00e5ff" # cyan = actively listening
COLOR_MIC_STOPPED = "#ff3b5c"   # red = stopped
COLOR_GRID = "#062233"          # faint background grid lines

# Arc-reactor / HUD animation tuning
HUD_FPS_MS = 40                 # ~25 frames per second (lower = smoother, more CPU)
HUD_RING_COLORS = ["#00e5ff", "#3d7bff", "#00c8a0", "#66f6ff"]

# ---------------------------------------------------------
# WINDOWS APPLICATION COMMANDS
# ---------------------------------------------------------
# These are the commands used to open each application on Windows.
# "os.startfile" or "subprocess" will use these strings.
APP_PATHS = {
    "vs code": "code",
    "visual studio code": "code",
    "chrome": "chrome",
    "google chrome": "chrome",
    "edge": "msedge",
    "microsoft edge": "msedge",
    "notepad": "notepad",
    "calculator": "calc",
    "paint": "mspaint",
    "command prompt": "cmd",
    "cmd": "cmd",
    "powershell": "powershell",
    "file explorer": "explorer",
    "explorer": "explorer",
    "task manager": "taskmgr",
    "control panel": "control",
    "word": "winword",
    "excel": "excel",
    "powerpoint": "powerpnt",
    "outlook": "outlook",
    "spotify": "spotify",
    "discord": "discord",
    "telegram": "telegram",
    "zoom": "zoom",
    "teams": "teams",
    "whatsapp": "whatsapp",
}

# ---------------------------------------------------------
# WEBSITES (opened using the default web browser)
# ---------------------------------------------------------
WEBSITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "gmail": "https://mail.google.com",
    "github": "https://github.com",
    "stack overflow": "https://stackoverflow.com",
    "stackoverflow": "https://stackoverflow.com",
    "chatgpt": "https://chat.openai.com",
    "whatsapp web": "https://web.whatsapp.com",
    "instagram": "https://www.instagram.com",
    "facebook": "https://www.facebook.com",
    "twitter": "https://www.twitter.com",
    "x": "https://www.twitter.com",
    "linkedin": "https://www.linkedin.com",
    "netflix": "https://www.netflix.com",
    "amazon": "https://www.amazon.in",
}

# ---------------------------------------------------------
# WINDOWS SETTINGS PAGES (ms-settings: URIs — built into Windows, 100% free)
# ---------------------------------------------------------
SETTINGS_PAGES = {
    "settings": "ms-settings:",
    "wifi": "ms-settings:network-wifi",
    "wi-fi": "ms-settings:network-wifi",
    "bluetooth": "ms-settings:bluetooth",
    "display": "ms-settings:display",
    "sound": "ms-settings:sound",
    "volume": "ms-settings:sound",
    "battery": "ms-settings:batterysaver",
    "update": "ms-settings:windowsupdate",
    "windows update": "ms-settings:windowsupdate",
    "apps": "ms-settings:appsfeatures",
    "storage": "ms-settings:storagesense",
    "network": "ms-settings:network-status",
    "personalization": "ms-settings:personalization",
    "accounts": "ms-settings:yourinfo",
    "privacy": "ms-settings:privacy",
}

# ---------------------------------------------------------
# PROJECT / DEVELOPER SETTINGS
# ---------------------------------------------------------
# Folder where Jarvis will create new Python/React projects.
# Change this path to any folder you like.
PROJECTS_FOLDER = "C:\\JarvisProjects"

# Folder that Jarvis treats as "current project" for git commands / open in VS Code.
# You can change this at runtime too (see commands.py -> set current project).
DEFAULT_CURRENT_PROJECT = "C:\\JarvisProjects"

# Where screenshots get saved
SCREENSHOT_FOLDER = "C:\\JarvisScreenshots"
