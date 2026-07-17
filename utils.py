"""
utils.py
--------
Small helper utilities used across the whole project:
 - SessionState  -> remembers the user's name during the current run
 - safe_run      -> wraps a function call with try/except so one error
                    never crashes the whole assistant
 - log           -> simple console logger with timestamps
"""

import datetime


class SessionState:
    """
    Keeps track of information that should be remembered ONLY
    while the app is running (it resets every time you restart Jarvis).
    Example: the user's name.
    """

    def __init__(self):
        self.user_name = None          # Will be filled in when user tells Jarvis their name
        self.current_project_path = None  # Folder path of the "current project"
        self.is_listening = False      # True while the mic is actively capturing speech

    def set_name(self, name: str):
        """Save the user's name for this session."""
        self.user_name = name.strip().title()

    def get_greeting_name(self) -> str:
        """Return the name to use in greetings, or a generic word if unknown."""
        return self.user_name if self.user_name else "there"


# One single shared session object used by the whole app (simple & beginner friendly)
session = SessionState()


def safe_run(func, *args, **kwargs):
    """
    Runs any function safely.
    If the function raises an error, we catch it, print it,
    and return a friendly error message instead of crashing Jarvis.

    Usage: result = safe_run(some_function, arg1, arg2)
    """
    try:
        return func(*args, **kwargs)
    except Exception as error:
        log(f"ERROR while running {func.__name__}: {error}")
        return f"Sorry, something went wrong while doing that: {error}"


def log(message: str):
    """Prints a message to the terminal with a timestamp. Useful for debugging."""
    timestamp = datetime.datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] {message}")
