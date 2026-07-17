"""
commands.py
-----------
This is the "brain" of Jarvis.
It takes the text the user spoke (already converted from speech) and:
 1. Checks it against known command patterns (keywords).
 2. Calls the right function in automation.py / system.py.
 3. Handles simple conversation (remembering the user's name, greetings).
 4. If nothing matches, asks the user to repeat the command.

Keeping this separate from speech.py and automation.py keeps the
project modular and easy to extend - just add a new "elif" block
to teach Jarvis a new command.
"""

import re

import automation
import system
from utils import session, log
import config


def _extract_after_keyword(text: str, keywords: list) -> str:
    """
    Helper: given a sentence and a list of trigger keywords (e.g. ["search google for", "google"]),
    returns whatever text comes AFTER the first keyword found.
    Example: text="search google for cute cats", keywords=["search google for"]
             -> returns "cute cats"
    """
    for keyword in keywords:
        if keyword in text:
            return text.split(keyword, 1)[1].strip()
    return ""


def process_command(raw_text: str) -> str:
    """
    Main entry point: takes raw recognized speech text and returns
    Jarvis's spoken/text response after performing the requested action.
    """
    text = raw_text.lower().strip()

    if not text:
        return "I didn't catch that. Could you please repeat that?"

    # -------------------------------------------------
    # CONVERSATION: remembering the user's name
    # -------------------------------------------------
    name_match = re.search(r"my name is (\w+)", text)
    if name_match:
        session.set_name(name_match.group(1))
        return f"Nice to meet you, {session.user_name}! I'll remember your name for this session."

    if "what is my name" in text or "what's my name" in text:
        if session.user_name:
            return f"Your name is {session.user_name}."
        return "You haven't told me your name yet. Try saying 'my name is ...'."

    if text in ("hello", "hi", "hey", "hello jarvis", "hi jarvis"):
        return f"Hello {session.get_greeting_name()}! How can I help you?"

    if "how are you" in text:
        return "I'm running perfectly, thank you for asking! How can I help you today?"

    if "thank you" in text or "thanks" in text:
        return "You're welcome!"

    if any(word in text for word in ["exit", "quit", "stop listening", "goodbye", "bye"]):
        return "__EXIT__"  # special signal handled by gui.py / main.py to stop listening

    # -------------------------------------------------
    # OPEN APPLICATIONS
    # -------------------------------------------------
    if text.startswith("open "):
        target = text.replace("open ", "", 1).strip()

        # Check special/known targets first, then fall back to generic app opening
        if "whatsapp" in target:
            return automation.open_whatsapp()
        if "instagram" in target:
            return automation.open_instagram()
        if target in config.WEBSITES:
            return automation.open_website(target)
        if "current project" in target:
            return automation.open_current_project()
        if "terminal" in target:
            return automation.open_terminal()
        if "vs code in current folder" in target or "vscode in current folder" in target:
            return automation.open_vscode_in_current_folder()
        if "settings" in target:
            page = target.replace("settings", "").strip()
            return automation.open_settings_page(page or "settings")
        if target in config.SETTINGS_PAGES:
            return automation.open_settings_page(target)
        if target in config.APP_PATHS:
            return automation.open_application(target)
        if target.startswith("folder "):
            return automation.open_folder(target.replace("folder ", "", 1).strip())

        # Generic fallback: try opening it as an installed application
        return automation.open_application(target)

    # -------------------------------------------------
    # SEARCH COMMANDS
    # -------------------------------------------------
    if "search google for" in text or "google search for" in text:
        query = _extract_after_keyword(text, ["search google for", "google search for"])
        return automation.search_google(query)

    if "search youtube for" in text or "youtube search for" in text:
        query = _extract_after_keyword(text, ["search youtube for", "youtube search for"])
        return automation.search_youtube(query)

    if "search wikipedia for" in text or "wikipedia search for" in text or "who is" in text or "what is" in text:
        query = _extract_after_keyword(
            text, ["search wikipedia for", "wikipedia search for", "who is", "what is"]
        )
        return automation.search_wikipedia(query)

    if text.startswith("search for") or text.startswith("search "):
        query = _extract_after_keyword(text, ["search for", "search"])
        return automation.search_google(query)

    # -------------------------------------------------
    # DEVELOPER COMMANDS
    # -------------------------------------------------
    if "git status" in text:
        return automation.git_status()
    if "git pull" in text:
        return automation.git_pull()
    if "git push" in text:
        return automation.git_push()

    if "create python project" in text:
        name = _extract_after_keyword(text, ["create python project called", "create python project named",
                                              "create python project"])
        return automation.create_python_project(name.strip() or "new_python_project")

    if "create react project" in text:
        name = _extract_after_keyword(text, ["create react project called", "create react project named",
                                              "create react project"])
        return automation.create_react_project(name.strip() or "new-react-project")

    # -------------------------------------------------
    # UTILITIES
    # -------------------------------------------------
    if "time" in text:
        return system.get_time()
    if "date" in text:
        return system.get_date()
    if "battery" in text:
        return system.get_battery_status()
    if "cpu" in text:
        return system.get_cpu_usage()
    if "ram" in text or "memory" in text:
        return system.get_ram_usage()
    if "disk" in text or "storage" in text:
        return system.get_disk_usage()
    if "internet" in text:
        return system.check_internet_status()
    if "screenshot" in text:
        return system.take_screenshot()

    # -------------------------------------------------
    # AUTOMATION
    # -------------------------------------------------
    if text.startswith("type "):
        content = text.replace("type ", "", 1)
        return automation.type_text(content)

    if "copy" in text:
        return automation.copy_selected_text()
    if "paste" in text:
        return automation.paste_text()
    if "minimize" in text:
        return automation.minimize_window()
    if "maximize" in text:
        return automation.maximize_window()
    if "volume up" in text or "increase volume" in text:
        return automation.volume_up()
    if "volume down" in text or "decrease volume" in text:
        return automation.volume_down()
    if "mute" in text:
        return automation.mute_system()

    # -------------------------------------------------
    # POWER CONTROLS
    # -------------------------------------------------
    if "cancel shutdown" in text or "cancel restart" in text:
        return automation.cancel_shutdown()
    if "shut down" in text or "shutdown" in text:
        return automation.shutdown_laptop()
    if "restart" in text and "laptop" in text or "restart the pc" in text or "restart computer" in text:
        return automation.restart_laptop()
    if "sleep" in text and ("laptop" in text or "pc" in text or "computer" in text):
        return automation.sleep_laptop()
    if "lock" in text and ("laptop" in text or "pc" in text or "computer" in text or "screen" in text):
        return automation.lock_laptop()

    # -------------------------------------------------
    # NOTHING MATCHED
    # -------------------------------------------------
    log(f"Unrecognized command: {text}")
    return "Sorry, I didn't understand that command. Could you please repeat it?"
