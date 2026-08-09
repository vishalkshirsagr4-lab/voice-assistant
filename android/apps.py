"""Allowlisted Android app launching."""
from .termux import TermuxUnavailable
import subprocess

APP_ALIASES = {
    "youtube": "com.google.android.youtube",
    "youtube music": "com.google.android.apps.youtube.music",
    "whatsapp": "com.whatsapp",
    "chrome": "com.android.chrome",
    "instagram": "com.instagram.android",
    "settings": "com.android.settings",
    "termux": "com.termux",
}


def open_app(app: str) -> str:
    package = APP_ALIASES.get(app.lower().strip())
    if not package: raise ValueError("app is not in the allowlist")
    try:
        subprocess.run(["am", "start", "-a", "android.intent.action.MAIN", "-c", "android.intent.category.LAUNCHER", package], check=True, capture_output=True, text=True, timeout=10)
    except (FileNotFoundError, subprocess.SubprocessError) as exc:
        raise TermuxUnavailable("Android activity manager is unavailable in this environment") from exc
    return f"Opened {app}."
