"""Recurring weekly timetable storage."""
from .database import Database


class Timetable:
    def __init__(self, database: Database): self.db = database

    def add(self, day: str, subject: str, start_time: str, end_time: str | None = None, teacher: str | None = None, room: str | None = None, notes: str | None = None) -> int:
        return self.db.execute("INSERT INTO timetable(day,subject,teacher,room,start_time,end_time,notes) VALUES(?,?,?,?,?,?,?)", (day.title(), subject, teacher, room, start_time, end_time, notes)).lastrowid

    def for_day(self, day: str) -> list[dict]:
        return [dict(row) for row in self.db.query("SELECT * FROM timetable WHERE day=? ORDER BY start_time", (day.title(),))]

    def clear(self) -> None: self.db.execute("DELETE FROM timetable")
