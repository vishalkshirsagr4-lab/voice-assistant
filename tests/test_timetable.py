from memory.database import Database
from memory.timetable import Timetable
from memory.events import Events
from memory.reminders import Reminders


def test_schedule_events_reminders(tmp_path):
    db = Database(tmp_path / "test.db")
    timetable = Timetable(db); timetable.add("monday", "DBMS", "09:00", "10:00")
    assert timetable.for_day("Monday")[0]["subject"] == "DBMS"
    events = Events(db); events.create("Hackathon", "2026-08-20", "10:00")
    assert events.upcoming("2026-08-01")[0]["title"] == "Hackathon"
    reminders = Reminders(db); reminder_id = reminders.create("Study", "2026-08-09T19:00")
    assert reminders.pending()[0]["id"] == reminder_id
    reminders.complete(reminder_id); assert reminders.pending() == []
    db.close()
