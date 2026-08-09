"""Allowlisted Android app launching through available Termux mechanisms."""
from .capabilities import get_capabilities
import subprocess

APP_ALIASES = {
    "youtube": "com.google.android.youtube",
    "youtube music": "com.google.android.apps.youtube.music",
    "whatsapp": "com.whatsapp",
    "telegram": "org.telegram.messenger",
    "chrome": "com.android.chrome",
    "google": "com.google.android.googlequicksearchbox",
    "instagram": "com.instagram.android",
    "settings": "com.android.settings",
    "termux": "com.termux",
}


def open_app(app: str) -> dict:
    package = APP_ALIASES.get(app.lower().strip())
    if not package: raise ValueError("app is not in the allowlist")
    capabilities = get_capabilities()
    try:
        if capabilities.activity_manager:
            command = ["am", "start", "-a", "android.intent.action.MAIN", "-c", "android.intent.category.LAUNCHER", package]
        elif capabilities.termux_open:
            command = ["termux-open", f"intent://launch#Intent;action=android.intent.action.MAIN;category=android.intent.category.LAUNCHER;package={package};end"]
        else:
            return {"success": False, "error": "Android app launching isn't available from this Termux environment."}
        subprocess.run(command, check=True, capture_output=True, text=True, timeout=10)
    except (FileNotFoundError, subprocess.SubprocessError) as exc:
        return {"success": False, "error": f"I couldn't open {app}: Android app launching isn't available from this Termux environment."}
    return {"success": True, "message": f"Opened {app}."}
