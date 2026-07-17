"""
system.py
---------
All "system information / utility" features:
 - Current time & date
 - Battery percentage
 - CPU usage
 - RAM usage
 - Disk usage
 - Internet connection status
 - Taking a screenshot

Uses only free libraries: psutil, pyautogui, socket (built-in), datetime (built-in)
"""

import datetime
import os
import socket

import psutil
import pyautogui

import config
from utils import log


def get_time() -> str:
    """Returns the current time as a friendly spoken string."""
    now = datetime.datetime.now().strftime("%I:%M %p")
    return f"The current time is {now}"


def get_date() -> str:
    """Returns today's date as a friendly spoken string."""
    today = datetime.datetime.now().strftime("%A, %d %B %Y")
    return f"Today's date is {today}"


def get_battery_status() -> str:
    """Returns battery percentage and charging status (laptops only)."""
    battery = psutil.sensors_battery()
    if battery is None:
        return "This device does not report battery information (likely a desktop PC)."
    plugged = "and it is currently charging" if battery.power_plugged else "and it is not charging"
    return f"Battery is at {battery.percent} percent {plugged}."


def get_cpu_usage() -> str:
    """Returns current CPU usage percentage."""
    usage = psutil.cpu_percent(interval=1)
    return f"CPU usage is currently at {usage} percent."


def get_ram_usage() -> str:
    """Returns current RAM (memory) usage."""
    memory = psutil.virtual_memory()
    return f"RAM usage is at {memory.percent} percent. {round(memory.used / (1024**3), 1)} GB used out of {round(memory.total / (1024**3), 1)} GB."


def get_disk_usage() -> str:
    """Returns disk usage of the main system drive (C: on Windows)."""
    disk = psutil.disk_usage(os.path.abspath(os.sep))
    return f"Disk usage is at {disk.percent} percent. {round(disk.used / (1024**3), 1)} GB used out of {round(disk.total / (1024**3), 1)} GB."


def check_internet_status() -> str:
    """
    Checks internet connectivity by trying to reach a well-known DNS server (Google's 8.8.8.8).
    This does not use any paid API - just a plain network socket connection.
    """
    try:
        socket.setdefaulttimeout(3)
        socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(("8.8.8.8", 53))
        return "Internet is connected and working fine."
    except OSError:
        return "No internet connection detected."


def take_screenshot() -> str:
    """Takes a screenshot and saves it in the configured screenshots folder."""
    try:
        os.makedirs(config.SCREENSHOT_FOLDER, exist_ok=True)
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        file_path = os.path.join(config.SCREENSHOT_FOLDER, f"screenshot_{timestamp}.png")

        screenshot_image = pyautogui.screenshot()
        screenshot_image.save(file_path)

        log(f"Screenshot saved to {file_path}")
        return f"Screenshot taken and saved to {file_path}"
    except Exception as error:
        return f"Could not take screenshot: {error}"
