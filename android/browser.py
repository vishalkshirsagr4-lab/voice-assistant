"""Validated browser intents."""
from urllib.parse import quote, urlparse
import subprocess
from .termux import TermuxUnavailable


def open_url(url: str) -> str:
    parsed = urlparse(url if "://" in url else f"https://{url}")
    if parsed.scheme not in {"http", "https"} or not parsed.netloc: raise ValueError("only valid HTTP(S) URLs are supported")
    target = parsed.geturl()
    try: subprocess.run(["am", "start", "-a", "android.intent.action.VIEW", "-d", target], check=True, capture_output=True, text=True, timeout=10)
    except (FileNotFoundError, subprocess.SubprocessError) as exc: raise TermuxUnavailable("Android intents are unavailable") from exc
    return f"Opened {target}."


def search_web(query: str) -> str:
    if not query.strip(): raise ValueError("search query cannot be empty")
    return open_url("https://www.google.com/search?q=" + quote(query.strip()))
