"""
main.py
-------
Entry point of the Jarvis AI Desktop Assistant.

Run this file to start the application:
    python main.py

This file simply creates the GUI window and starts the tkinter event loop.
All the real logic lives in the other modules (speech.py, commands.py,
automation.py, system.py, gui.py) to keep things clean and modular.
"""

from gui import JarvisGUI
from utils import log


def main():
    log("Starting Jarvis AI Desktop Assistant...")
    app = JarvisGUI()
    app.mainloop()
    log("Jarvis has closed.")


if __name__ == "__main__":
    main()
