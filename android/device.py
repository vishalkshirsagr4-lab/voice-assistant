"""Termux:API device capabilities."""
from .termux import run_api


def battery() -> dict: return run_api("termux-battery-status", capture_json=True)
def flashlight(on: bool) -> str: return run_api("termux-torch", ["on" if on else "off"])
def vibrate(milliseconds: int = 300) -> str:
    if not 1 <= milliseconds <= 10000: raise ValueError("vibration duration is out of range")
    return run_api("termux-vibrate", ["-d", str(milliseconds)])
