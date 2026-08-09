"""Safe wrapper for fixed Termux:API commands.

Only literal commands in this module may be invoked; model input never becomes a shell command.
"""
import json
import subprocess


class TermuxUnavailable(RuntimeError): pass


def run_api(command: str, args: list[str] | None = None, *, capture_json: bool = False) -> str | dict:
    allowed = {"termux-battery-status", "termux-notification", "termux-torch", "termux-vibrate", "termux-volume", "termux-clipboard-get", "termux-notification-list"}
    if command not in allowed: raise ValueError("Termux command is not allowlisted")
    try:
        result = subprocess.run([command, *(args or [])], check=True, capture_output=True, text=True, timeout=10)
    except (FileNotFoundError, subprocess.SubprocessError) as exc:
        raise TermuxUnavailable(f"{command} is unavailable; install/configure Termux:API") from exc
    output = result.stdout.strip()
    return json.loads(output) if capture_json else output
