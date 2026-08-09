"""Validated browser intents."""
from urllib.parse import quote, urlparse
import subprocess
from .capabilities import get_capabilities


def open_url(url: str) -> dict:
    parsed = urlparse(url if "://" in url else f"https://{url}")
    if parsed.scheme not in {"http", "https"} or not parsed.netloc: raise ValueError("only valid HTTP(S) URLs are supported")
    target = parsed.geturl()
    capabilities = get_capabilities()
    try:
        command = ["am", "start", "-a", "android.intent.action.VIEW", "-d", target] if capabilities.activity_manager else ["termux-open-url", target]
        if not capabilities.activity_manager and not capabilities.termux_open_url:
            return {"success": False, "error": "Opening links isn't available from this Termux environment."}
        subprocess.run(command, check=True, capture_output=True, text=True, timeout=10)
    except (FileNotFoundError, subprocess.SubprocessError):
        return {"success": False, "error": "I couldn't open that link from this Termux environment."}
    return {"success": True, "message": f"Opened {target}."}


def search_web(query: str) -> dict:
    if not query.strip(): raise ValueError("search query cannot be empty")
    return open_url("https://www.google.com/search?q=" + quote(query.strip()))
