"""Music controls using Termux media commands when available."""
import subprocess
from urllib.parse import quote
from .capabilities import get_capabilities
from .browser import open_url


def _media(command: str) -> dict:
    if not get_capabilities().media_player:
        return {"success": False, "error": "Direct media control isn't available from this Termux environment."}
    try: subprocess.run(["termux-media-player", command], check=True, capture_output=True, text=True, timeout=10)
    except (FileNotFoundError, subprocess.SubprocessError): return {"success": False, "error": "Direct media control isn't available from this Termux environment."}
    return {"success": True, "message": f"Music command {command} completed."}


def play(): return _media("play")
def pause(): return _media("pause")
def resume(): return _media("play")
def next_track(): return _media("next")
def previous_track(): return _media("previous")
def open_youtube_music() -> dict: return open_url("https://music.youtube.com")


def search_youtube_music(query: str) -> dict:
    if not query.strip(): raise ValueError("search query cannot be empty")
    return open_url("https://music.youtube.com/search?q=" + quote(query.strip()))


def search_youtube(query: str) -> dict:
    if not query.strip(): raise ValueError("search query cannot be empty")
    return open_url("https://www.youtube.com/results?search_query=" + quote(query.strip()))
