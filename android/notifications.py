"""Notification access adapter using Termux:API."""
from .termux import TermuxUnavailable, run_api


def list_notifications() -> list[dict]: return run_api("termux-notification-list", capture_json=True)
def latest_notification() -> dict | None:
    notifications = list_notifications()
    return notifications[-1] if notifications else None


def get_notifications() -> dict:
    try: notifications = list_notifications()
    except TermuxUnavailable: return {"success": False, "error": "Notification access isn't enabled."}
    return {"success": True, "message": f"You have {len(notifications)} notifications." if notifications else "You have no notifications."}


def read_notification() -> dict:
    try: notification = latest_notification()
    except TermuxUnavailable: return {"success": False, "error": "Notification access isn't enabled."}
    if not notification: return {"success": True, "message": "You have no notifications."}
    title = notification.get("title") or notification.get("app") or "Notification"
    text = notification.get("content") or notification.get("text") or ""
    return {"success": True, "message": f"{title}: {text}".rstrip(": ")}
