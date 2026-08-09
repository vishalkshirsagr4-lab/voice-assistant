"""Deterministic commands that should not consume an AI request."""
import re
from brain.intent import Intent


APP_ALIASES = {"youtube", "youtube music", "whatsapp", "telegram", "chrome", "google", "instagram", "settings", "termux"}
CONTACT_ALIASES = {"papa", "dad", "father", "mom", "mother"}


def route_local(text: str) -> Intent | None:
    original = text.strip()
    normalized = re.sub(r"\s+", " ", original.lower())
    if not normalized:
        return None
    match = re.fullmatch(r"(?:remember|save|don't forget) (?:my )?(papa|dad|father|mom|mother)(?:'s|s) number is (.+)", normalized)
    if match:
        original_match = re.fullmatch(r"(?:remember|save|don't forget) (?:my )?(papa|dad|father|mom|mother)(?:'s|s) number is (.+)", original, re.IGNORECASE)
        return Intent("SAVE_CONTACT", {"alias": match.group(1), "phone_number": original_match.group(2).strip()})
    match = re.fullmatch(r"(?:what is|what's|tell me) (?:my )?(papa|dad|father|mom|mother)(?:'s|s) number", normalized)
    if match:
        return Intent("GET_CONTACT", {"alias": match.group(1)})
    match = re.fullmatch(r"call (papa|dad|father|mom|mother|him|her)", normalized)
    if match:
        return Intent("CALL_CONTACT", {"alias": match.group(1)})
    match = re.fullmatch(r"(?:open|launch|start) (.+?)(?: app)?", normalized)
    if match and match.group(1) in APP_ALIASES:
        return Intent("OPEN_APP", {"app": match.group(1)})
    if normalized in {"battery", "battery percentage", "check battery", "what is my battery"}:
        return Intent("GET_BATTERY")
    if normalized in {"notification", "notifications", "check notifications", "read notifications", "show notifications"} or "whatsapp messages" in normalized:
        return Intent("GET_NOTIFICATIONS")
    if normalized in {"pause music", "pause song"}:
        return Intent("PAUSE_MUSIC")
    if normalized in {"resume music", "resume song", "continue music"}:
        return Intent("RESUME_MUSIC")
    if normalized in {"next song", "next track", "skip song"}:
        return Intent("NEXT_MUSIC")
    if normalized in {"previous song", "previous track", "last song"}:
        return Intent("PREVIOUS_MUSIC")
    if normalized in {"flashlight on", "turn flashlight on"}:
        return Intent("FLASHLIGHT_ON")
    if normalized in {"flashlight off", "turn flashlight off"}:
        return Intent("FLASHLIGHT_OFF")
    match = re.fullmatch(r"search (.+?) on youtube music", normalized)
    if match:
        return Intent("SEARCH_YOUTUBE_MUSIC", {"query": match.group(1).strip()})
    match = re.fullmatch(r"search (.+?) on youtube", normalized)
    if match:
        return Intent("SEARCH_YOUTUBE", {"query": match.group(1).strip()})
    match = re.fullmatch(r"search (.+)", normalized)
    if match:
        return Intent("SEARCH_WEB", {"query": match.group(1).strip()})
    match = re.fullmatch(r"play (.+?) in youtube", normalized)
    if match:
        return Intent("SEARCH_YOUTUBE", {"query": match.group(1).strip()})
    return None
