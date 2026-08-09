"""Call adapter using the explicit Termux telephony command when available."""
import subprocess
from .capabilities import get_capabilities


def call_contact(phone_number: str) -> dict:
    if not get_capabilities().telephony_call:
        return {"success": False, "error": "Calling isn't available from this Termux environment."}
    try:
        subprocess.run(["termux-telephony-call", phone_number], check=True, capture_output=True, text=True, timeout=10)
    except (FileNotFoundError, subprocess.SubprocessError):
        return {"success": False, "error": "Calling isn't available from this Termux environment."}
    return {"success": True, "message": "Call initiated."}

def accept_call() -> dict: return {"success": False, "error": "Accepting calls isn't available from this Termux environment."}
def reject_call() -> dict: return {"success": False, "error": "Rejecting calls isn't available from this Termux environment."}
