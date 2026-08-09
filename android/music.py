"""Music controls using Android media key intents where supported."""
import subprocess
from .termux import TermuxUnavailable


def _keyevent(code: str) -> str:
    try: subprocess.run(["input", "keyevent", code], check=True, capture_output=True, text=True, timeout=10)
    except (FileNotFoundError, subprocess.SubprocessError) as exc: raise TermuxUnavailable("Android input commands are unavailable") from exc
    return "Done."


def play(): return _keyevent("KEYCODE_MEDIA_PLAY")
def pause(): return _keyevent("KEYCODE_MEDIA_PAUSE")
def next_track(): return _keyevent("KEYCODE_MEDIA_NEXT")
def previous_track(): return _keyevent("KEYCODE_MEDIA_PREVIOUS")
