"""SQLite connection and schema management."""
import sqlite3
from pathlib import Path


SCHEMA = """
CREATE TABLE IF NOT EXISTS memories (
 id INTEGER PRIMARY KEY, category TEXT NOT NULL, key TEXT NOT NULL,
 value TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, UNIQUE(category, key)
);
CREATE TABLE IF NOT EXISTS contacts (
 alias TEXT PRIMARY KEY, name TEXT NOT NULL, phone_number TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS timetable (
 id INTEGER PRIMARY KEY, day TEXT NOT NULL, subject TEXT NOT NULL,
 teacher TEXT, room TEXT, start_time TEXT NOT NULL, end_time TEXT, notes TEXT
);
CREATE TABLE IF NOT EXISTS events (
 id INTEGER PRIMARY KEY, title TEXT NOT NULL, event_date TEXT NOT NULL,
 event_time TEXT, location TEXT, description TEXT, event_type TEXT,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS reminders (
 id INTEGER PRIMARY KEY, text TEXT NOT NULL, trigger_at TEXT NOT NULL,
 recurrence TEXT, completed INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS music_preferences (
 id INTEGER PRIMARY KEY, kind TEXT NOT NULL, key TEXT NOT NULL,
 value TEXT NOT NULL, UNIQUE(kind, key)
);
CREATE TABLE IF NOT EXISTS conversations (
 id INTEGER PRIMARY KEY, role TEXT NOT NULL, content TEXT NOT NULL,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_events_date ON events(event_date);
CREATE INDEX IF NOT EXISTS idx_reminders_trigger ON reminders(trigger_at, completed);
"""


class Database:
    def __init__(self, path: str | Path):
        self.path = str(path)
        self.connection = sqlite3.connect(self.path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.connection.executescript(SCHEMA)
        self.connection.commit()

    def close(self) -> None:
        self.connection.close()

    def execute(self, query: str, parameters: tuple = ()) -> sqlite3.Cursor:
        cursor = self.connection.execute(query, parameters)
        self.connection.commit()
        return cursor

    def query(self, query: str, parameters: tuple = ()) -> list[sqlite3.Row]:
        return list(self.connection.execute(query, parameters))
