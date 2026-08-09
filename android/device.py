"""Termux:API device capabilities."""
from .termux import TermuxUnavailable, run_api


def battery() -> dict:
    try:
        data = run_api("termux-battery-status", capture_json=True)
    except TermuxUnavailable:
        return {"success": False, "error": "Battery status isn't available from this Termux environment."}
    percentage = data.get("percentage")
    if percentage is None: return {"success": False, "error": "I couldn't read the battery percentage."}
    charging = str(data.get("status", "")).lower() in {"charging", "full"}
    return {"success": True, "message": f"Your battery is {percentage} percent" + (" and charging." if charging else ".")}
def flashlight(on: bool) -> str: return run_api("termux-torch", ["on" if on else "off"])
def vibrate(milliseconds: int = 300) -> str:
    if not 1 <= milliseconds <= 10000: raise ValueError("vibration duration is out of range")
    return run_api("termux-vibrate", ["-d", str(milliseconds)])
