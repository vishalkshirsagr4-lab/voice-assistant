"""WhatsApp adapter limited to opening the app and reading permitted notifications."""
from .apps import open_app
from .notifications import list_notifications


def open_whatsapp() -> str: return open_app("whatsapp")
def whatsapp_notifications() -> list[dict]: return [n for n in list_notifications() if "whatsapp" in str(n).lower()]
def send_message(*args, **kwargs): raise NotImplementedError("Sending requires an explicit user-approved Android automation integration")
