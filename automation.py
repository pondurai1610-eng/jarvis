"""
automation.py
-------------
All "action" features that control the computer:
 - Opening applications (Notepad, Chrome, VS Code, etc.)
 - Opening websites (YouTube, GitHub, etc.)
 - Searching (Google / YouTube / Wikipedia)
 - Developer commands (git status/pull/push, create project, open in VS Code)
 - Automation (open folder, type text, copy/paste, minimize/maximize window, volume control)

Uses only free libraries: os, subprocess, webbrowser (built-in),
pyautogui, pyperclip, keyboard, wikipedia, pywhatkit
"""

import os
import subprocess
import webbrowser

import pyautogui
import pyperclip
import keyboard
import wikipedia
import pywhatkit

import config
from utils import log, session


# ---------------------------------------------------------
# OPEN APPLICATIONS
# ---------------------------------------------------------
def open_application(app_name: str) -> str:
    """
    Opens a Windows application.
    1. First checks the mapping in config.APP_PATHS (known apps).
    2. If not found, tries a generic 'start' with the raw name -
       this works for many apps that register themselves in Windows
       "App Paths" (Spotify, Discord, Telegram, WhatsApp, Zoom, etc.).
    """
    app_name = app_name.lower().strip()
    command = config.APP_PATHS.get(app_name, app_name.replace(" ", ""))

    try:
        # 'start' lets Windows resolve apps like chrome/msedge/code/spotify correctly
        subprocess.Popen(f'start "" {command}', shell=True)
        return f"Opening {app_name}."
    except Exception as error:
        return f"Could not open {app_name}: {error}"


# ---------------------------------------------------------
# OPEN WEBSITES
# ---------------------------------------------------------
def open_website(site_name: str) -> str:
    """Opens a website in the user's default web browser."""
    site_name = site_name.lower().strip()
    url = config.WEBSITES.get(site_name)

    if not url:
        return f"I don't have a saved link for '{site_name}'."

    webbrowser.open(url)
    return f"Opening {site_name}."


# ---------------------------------------------------------
# SEARCH COMMANDS
# ---------------------------------------------------------
def search_google(query: str) -> str:
    """Searches Google for the given query in the default browser."""
    if not query:
        return "What would you like me to search on Google?"
    pywhatkit.search(query)
    return f"Searching Google for {query}."


def search_youtube(query: str) -> str:
    """Opens YouTube and searches for the given query."""
    if not query:
        return "What would you like me to search on YouTube?"
    webbrowser.open(f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}")
    return f"Searching YouTube for {query}."


def search_wikipedia(query: str) -> str:
    """Searches Wikipedia and returns a short summary (2 sentences)."""
    if not query:
        return "What would you like me to look up on Wikipedia?"
    try:
        summary = wikipedia.summary(query, sentences=2)
        return f"According to Wikipedia: {summary}"
    except wikipedia.exceptions.DisambiguationError:
        return f"That topic is ambiguous. Please be more specific about '{query}'."
    except wikipedia.exceptions.PageError:
        return f"I couldn't find a Wikipedia page for '{query}'."
    except Exception as error:
        return f"Wikipedia search failed: {error}"


# ---------------------------------------------------------
# DEVELOPER COMMANDS
# ---------------------------------------------------------
def get_current_project_path() -> str:
    """Returns the folder currently set as the 'active project'."""
    return session.current_project_path or config.DEFAULT_CURRENT_PROJECT


def set_current_project_path(path: str) -> str:
    """Lets the user change which folder is treated as the current project."""
    session.current_project_path = path
    return f"Current project folder set to {path}"


def open_current_project() -> str:
    """Opens the current project's folder in VS Code."""
    path = get_current_project_path()
    if not os.path.isdir(path):
        return f"Project folder does not exist: {path}"
    subprocess.Popen(f'code "{path}"', shell=True)
    return f"Opening current project in VS Code: {path}"


def open_vscode_in_current_folder() -> str:
    """Opens VS Code in the current project folder (same as above, kept separate for clarity)."""
    return open_current_project()


def run_git_command(git_args: str) -> str:
    """
    Runs a git command (status / pull / push) inside the current project folder.
    Returns the command's console output as spoken/printed text.
    """
    path = get_current_project_path()
    if not os.path.isdir(path):
        return f"Project folder does not exist: {path}"

    try:
        result = subprocess.run(
            f"git {git_args}",
            cwd=path,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30,
        )
        output = result.stdout.strip() or result.stderr.strip() or "Command finished with no output."
        return f"Git {git_args} result: {output}"
    except Exception as error:
        return f"Git command failed: {error}"


def git_status() -> str:
    return run_git_command("status")


def git_pull() -> str:
    return run_git_command("pull")


def git_push() -> str:
    return run_git_command("push")


def create_python_project(project_name: str) -> str:
    """Creates a new folder with a basic main.py starter file for a Python project."""
    if not project_name:
        return "Please tell me a name for the Python project."

    project_path = os.path.join(config.PROJECTS_FOLDER, project_name)
    try:
        os.makedirs(project_path, exist_ok=True)
        main_file = os.path.join(project_path, "main.py")
        if not os.path.exists(main_file):
            with open(main_file, "w") as f:
                f.write('print("Hello from your new Python project!")\n')

        set_current_project_path(project_path)
        subprocess.Popen(f'code "{project_path}"', shell=True)
        return f"Created Python project '{project_name}' and opened it in VS Code."
    except Exception as error:
        return f"Could not create Python project: {error}"


def create_react_project(project_name: str) -> str:
    """
    Creates a new React project using 'npx create-react-app' (requires Node.js installed).
    This uses the FREE, official React tooling - no paid service involved.
    """
    if not project_name:
        return "Please tell me a name for the React project."

    try:
        os.makedirs(config.PROJECTS_FOLDER, exist_ok=True)
        # Runs in a new terminal window so the user can see progress (it can take a while)
        subprocess.Popen(
            f'start cmd /k "cd /d {config.PROJECTS_FOLDER} && npx create-react-app {project_name}"',
            shell=True,
        )
        return f"Creating React project '{project_name}' in a new terminal window. This may take a few minutes."
    except Exception as error:
        return f"Could not create React project: {error}"


def open_terminal() -> str:
    """Opens Command Prompt in the current project folder."""
    path = get_current_project_path()
    subprocess.Popen(f'start cmd /k "cd /d {path}"', shell=True)
    return "Opening terminal."


# ---------------------------------------------------------
# AUTOMATION: folders, typing, clipboard, windows, volume
# ---------------------------------------------------------
def open_folder(folder_path: str) -> str:
    """Opens any folder path in File Explorer."""
    if not folder_path or not os.path.isdir(folder_path):
        return f"Folder not found: {folder_path}"
    os.startfile(folder_path)
    return f"Opening folder {folder_path}"


def type_text(text: str) -> str:
    """Types the given text at the current cursor position (like a virtual keyboard)."""
    if not text:
        return "What should I type?"
    pyautogui.write(text, interval=0.03)
    return f"Typed: {text}"


def copy_selected_text() -> str:
    """Simulates Ctrl+C to copy the currently selected text."""
    keyboard.send("ctrl+c")
    return "Copied to clipboard."


def paste_text() -> str:
    """Simulates Ctrl+V to paste whatever is on the clipboard."""
    keyboard.send("ctrl+v")
    return "Pasted from clipboard."


def get_clipboard_text() -> str:
    """Returns whatever text is currently on the clipboard."""
    return pyperclip.paste()


def minimize_window() -> str:
    """Minimizes the currently active window (Windows + Down Arrow)."""
    pyautogui.hotkey("win", "down")
    return "Window minimized."


def maximize_window() -> str:
    """Maximizes the currently active window (Windows + Up Arrow)."""
    pyautogui.hotkey("win", "up")
    return "Window maximized."


def volume_up() -> str:
    """Increases system volume using the media 'volume up' key."""
    for _ in range(5):
        keyboard.send("volume up")
    return "Volume increased."


def volume_down() -> str:
    """Decreases system volume using the media 'volume down' key."""
    for _ in range(5):
        keyboard.send("volume down")
    return "Volume decreased."


def mute_system() -> str:
    """Mutes/unmutes system audio using the media 'volume mute' key."""
    keyboard.send("volume mute")
    return "Toggled system mute."


# ---------------------------------------------------------
# WINDOWS SETTINGS NAVIGATION
# ---------------------------------------------------------
def open_settings_page(page_name: str) -> str:
    """
    Opens a specific page inside the Windows Settings app using the
    built-in 'ms-settings:' URI scheme. 100% free, no third-party tool needed.
    Example page_name: 'wifi', 'bluetooth', 'display', 'sound', 'battery'.
    """
    page_name = page_name.lower().strip()
    uri = config.SETTINGS_PAGES.get(page_name, "ms-settings:")
    try:
        os.startfile(uri)
        return f"Opening {page_name if page_name else 'Windows'} settings."
    except Exception as error:
        return f"Could not open settings: {error}"


# ---------------------------------------------------------
# SOCIAL / MESSAGING APPS
# ---------------------------------------------------------
def open_whatsapp() -> str:
    """
    Opens WhatsApp. Tries the installed desktop app first (Microsoft Store
    version registers the 'whatsapp:' protocol); falls back to WhatsApp Web
    in the browser if the desktop app isn't installed.
    """
    try:
        os.startfile("whatsapp:")
        return "Opening WhatsApp."
    except Exception:
        webbrowser.open("https://web.whatsapp.com")
        return "Opening WhatsApp Web in your browser."


def open_instagram() -> str:
    """Opens Instagram in the default web browser (no official free Windows desktop app)."""
    webbrowser.open("https://www.instagram.com")
    return "Opening Instagram."


# ---------------------------------------------------------
# POWER CONTROLS (shutdown / restart / sleep / lock)
# ---------------------------------------------------------
def shutdown_laptop(delay_seconds: int = 10) -> str:
    """
    Shuts down the computer after a short delay, giving the user time to
    cancel by saying 'cancel shutdown' if this was triggered by mistake.
    """
    subprocess.run(f"shutdown /s /t {delay_seconds}", shell=True)
    return f"Shutting down in {delay_seconds} seconds. Say 'cancel shutdown' to stop it."


def cancel_shutdown() -> str:
    """Cancels a pending shutdown/restart that was scheduled with a delay."""
    subprocess.run("shutdown /a", shell=True)
    return "Shutdown cancelled."


def restart_laptop(delay_seconds: int = 10) -> str:
    """Restarts the computer after a short delay."""
    subprocess.run(f"shutdown /r /t {delay_seconds}", shell=True)
    return f"Restarting in {delay_seconds} seconds. Say 'cancel shutdown' to stop it."


def sleep_laptop() -> str:
    """Puts the computer to sleep."""
    subprocess.run("rundll32.exe powrprof.dll,SetSuspendState 0,1,0", shell=True)
    return "Putting the laptop to sleep."


def lock_laptop() -> str:
    """Locks the computer (Windows + L equivalent)."""
    subprocess.run("rundll32.exe user32.dll,LockWorkStation", shell=True)
    return "Locking the laptop."
