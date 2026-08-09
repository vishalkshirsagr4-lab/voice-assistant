"""Reminder storage; notification delivery is handled by Android adapters."""
from .database import Database


class Reminders:
    def __init__(self, database: Database): self.db = database

    def create(self, text: str, trigger_at: str, recurrence: str | None = None) -> int:
        return self.db.execute("INSERT INTO reminders(text,trigger_at,recurrence) VALUES(?,?,?)", (text, trigger_at, recurrence)).lastrowid

    def pending(self) -> list[dict]:
        return [dict(row) for row in self.db.query("SELECT * FROM reminders WHERE completed=0 ORDER BY trigger_at")]

    def complete(self, reminder_id: int) -> None:
        self.db.execute("UPDATE reminders SET completed=1 WHERE id=?", (reminder_id,))
