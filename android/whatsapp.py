"""WhatsApp adapter limited to opening the app and reading permitted notifications."""
from .apps import open_app
from .notifications import list_notifications


def open_whatsapp() -> str: return open_app("whatsapp")
def whatsapp_notifications() -> list[dict]: return [n for n in list_notifications() if "whatsapp" in str(n).lower()]


def get_whatsapp_notifications() -> dict:
	try:
		notifications = whatsapp_notifications()
	except Exception:
		return {"success": False, "error": "Notification access isn't enabled."}
	return {"success": True, "message": f"You have {len(notifications)} WhatsApp notifications." if notifications else "You have no WhatsApp notifications."}
def send_message(*args, **kwargs):
	return {"success": False, "error": "Sending WhatsApp messages requires an explicit user-approved Android integration."}


def send_whatsapp_message(phone_number: str, message: str) -> dict:
	return send_message(phone_number, message)
