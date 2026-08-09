"""Music preferences and aliases."""
from .database import Database


class MusicMemory:
    def __init__(self, database: Database): self.db = database

    def save(self, kind: str, key: str, value: str) -> None:
        self.db.execute("""INSERT INTO music_preferences(kind,key,value) VALUES(?,?,?)
            ON CONFLICT(kind,key) DO UPDATE SET value=excluded.value""", (kind, key.lower(), value))

    def get(self, kind: str, key: str) -> str | None:
        rows = self.db.query("SELECT value FROM music_preferences WHERE kind=? AND key=?", (kind, key.lower()))
        return rows[0]["value"] if rows else None

    def clear(self) -> None: self.db.execute("DELETE FROM music_preferences")
