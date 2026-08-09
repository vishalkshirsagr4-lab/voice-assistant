"""Event storage."""
from .database import Database


class Events:
    def __init__(self, database: Database): self.db = database

    def create(self, title: str, event_date: str, event_time: str | None = None, location: str | None = None, description: str | None = None, event_type: str | None = None) -> int:
        return self.db.execute("INSERT INTO events(title,event_date,event_time,location,description,event_type) VALUES(?,?,?,?,?,?)", (title, event_date, event_time, location, description, event_type)).lastrowid

    def upcoming(self, from_date: str | None = None) -> list[dict]:
        if from_date:
            rows = self.db.query("SELECT * FROM events WHERE event_date>=? ORDER BY event_date,event_time", (from_date,))
        else:
            rows = self.db.query("SELECT * FROM events ORDER BY event_date,event_time")
        return [dict(row) for row in rows]

    def delete_by_title(self, title: str) -> int:
        cursor = self.db.execute("DELETE FROM events WHERE lower(title)=lower(?)", (title,))
        return cursor.rowcount
