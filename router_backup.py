"""
Action Router — dispatches intent JSON to the right executor function
"""

import webbrowser
import subprocess
import sys
import platform
import os
import urllib.parse
from datetime import datetime


OS = platform.system()  # "Windows", "Darwin", "Linux"


def route_action(intent: dict) -> str:
    """
    Receives an intent dict, calls the right handler.
    Returns a human-readable result string (spoken as feedback).
    """
    action = intent.get("action", "unknown")
    target = intent.get("target", "")
    details = intent.get("details", "")

    handlers = {
        "open_website":    _open_website,
        "search":          _search,
        "open_app":        _open_app,
        "close_app":       _close_app,
        "type_text":       _type_text,
        "take_screenshot": _take_screenshot,
        "set_volume":      _set_volume,
        "open_file":       _open_file,
        "run_command":     _run_command,
        "download":        _download,
        "play":            _play,
        "unknown":         _unknown,
    }

    handler = handlers.get(action, _unknown)
    return handler(target, details)


# ── Handlers ────────────────────────────────────────────────────

def _open_website(target: str, details: str) -> str:
    if not target.startswith("http"):
        url = f"https://{target}"
    else:
        url = target
    webbrowser.open(url)
    return f"Opening {target}"


def _search(target: str, details: str) -> str:
    query = urllib.parse.quote_plus(target)
    webbrowser.open(f"https://www.google.com/search?q={query}")
    return f"Searching for {target}"


def _open_app(target: str, details: str) -> str:
    try:
        if OS == "Darwin":
            subprocess.Popen(["open", "-a", target])
        elif OS == "Windows":
            os.startfile(target)
        else:
            subprocess.Popen([target.lower()])
        return f"Opening {target}"
    except Exception as e:
        return f"Could not open {target}: {e}"


def _close_app(target: str, details: str) -> str:
    try:
        if OS == "Darwin":
            subprocess.run(["pkill", "-f", target])
        elif OS == "Windows":
            subprocess.run(["taskkill", "/f", "/im", f"{target}.exe"])
        else:
            subprocess.run(["pkill", "-f", target])
        return f"Closing {target}"
    except Exception as e:
        return f"Could not close {target}: {e}"


def _type_text(target: str, details: str) -> str:
    text_to_type = details or target
    try:
        import pyautogui
        pyautogui.typewrite(text_to_type, interval=0.05)
        return f"Typed: {text_to_type}"
    except ImportError:
        return "pyautogui not installed. Run: pip install pyautogui"


def _take_screenshot(target: str, details: str) -> str:
    try:
        import pyautogui
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(os.path.expanduser("~"), f"screenshot_{ts}.png")
        pyautogui.screenshot(filename)
        return f"Screenshot saved to {filename}"
    except ImportError:
        return "pyautogui not installed. Run: pip install pyautogui"


def _set_volume(target: str, details: str) -> str:
    direction = target.lower()
    try:
        if OS == "Darwin":
            if direction == "up":
                subprocess.run(["osascript", "-e", "set volume output volume (output volume of (get volume settings) + 10)"])
            elif direction == "down":
                subprocess.run(["osascript", "-e", "set volume output volume (output volume of (get volume settings) - 10)"])
            elif direction == "mute":
                subprocess.run(["osascript", "-e", "set volume with output muted"])
        elif OS == "Linux":
            if direction == "up":
                subprocess.run(["amixer", "-D", "pulse", "sset", "Master", "10%+"])
            elif direction == "down":
                subprocess.run(["amixer", "-D", "pulse", "sset", "Master", "10%-"])
            elif direction == "mute":
                subprocess.run(["amixer", "-D", "pulse", "sset", "Master", "toggle"])
        elif OS == "Windows":
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    from ctypes import cast, POINTER
    from comtypes import CLSCTX_ALL
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    vol = cast(interface, POINTER(IAudioEndpointVolume))
    if direction == "up":
        current = vol.GetMasterVolumeLevelScalar()
        vol.SetMasterVolumeLevelScalar(min(1.0, current + 0.1), None)
    elif direction == "down":
        current = vol.GetMasterVolumeLevelScalar()
        vol.SetMasterVolumeLevelScalar(max(0.0, current - 0.1), None)
    elif direction == "mute":
        vol.SetMute(1, None)
            from ctypes import cast, POINTER
            from comtypes import CLSCTX_ALL
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            vol = cast(interface, POINTER(IAudioEndpointVolume))
            if direction == "up":
                current = vol.GetMasterVolumeLevelScalar()
                vol.SetMasterVolumeLevelScalar(min(1.0, current + 0.1), None)
            elif direction == "down":
                current = vol.GetMasterVolumeLevelScalar()
                vol.SetMasterVolumeLevelScalar(max(0.0, current - 0.1), None)
            elif direction == "mute":
                vol.SetMute(1, None)
        return f"Volume {direction}"
    except Exception as e:
        return f"Volume control failed: {e}"


def _open_file(target: str, details: str) -> str:
    path = os.path.expanduser(target)
    try:
        if OS == "Darwin":
            subprocess.Popen(["open", path])
        elif OS == "Windows":
            os.startfile(path)
        else:
            subprocess.Popen(["xdg-open", path])
        return f"Opening file: {target}"
    except Exception as e:
        return f"Could not open file: {e}"


def _run_command(target: str, details: str) -> str:
    cmd = details or target
    if not cmd:
        return "No command provided."
    # Safety: block obviously dangerous patterns
    blocked = ["rm -rf", "format", "del /f", "shutdown", "reboot", ":(){"]
    if any(b in cmd.lower() for b in blocked):
        return f"Blocked unsafe command: {cmd}"
    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, timeout=10
        )
        output = result.stdout.strip() or result.stderr.strip() or "Done."
        return output[:200]  # truncate long outputs
    except subprocess.TimeoutExpired:
        return "Command timed out."
    except Exception as e:
        return f"Command failed: {e}"




def _play(target: str, details: str) -> str:
    platform = details.lower() if details else "youtube"
    query = urllib.parse.quote_plus(target)
    if platform == "spotify":
        webbrowser.open(f"https://open.spotify.com/search/{query}")
        return f"Searching Spotify for {target}"
    else:
        webbrowser.open(f"https://www.youtube.com/results?search_query={query}")
        return f"Playing {target} on YouTube"


def _download(target: str, details: str) -> str:
    url = target or details
    if not url:
        return "Please provide a URL to download."
    from downloader import download_and_extract
    return download_and_extract(url)


def _unknown(target: str, details: str) -> str:
    text = details or target or "unknown command"
    return f"I didn't understand: {text}. Please try again."
