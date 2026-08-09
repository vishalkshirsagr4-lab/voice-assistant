"""Notification access adapter using Termux:API when notification permission is granted."""
from .termux import run_api


def list_notifications() -> list[dict]: return run_api("termux-notification-list", capture_json=True)
def latest_notification() -> dict | None:
    notifications = list_notifications()
    return notifications[-1] if notifications else None
