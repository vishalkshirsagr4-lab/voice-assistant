"""Bounded short-term conversation context."""
from .database import Database


class ConversationMemory:
    def __init__(self, database: Database, limit: int = 8): self.db, self.limit = database, limit

    def add(self, role: str, content: str) -> None:
        self.db.execute("INSERT INTO conversations(role,content) VALUES(?,?)", (role, content))
        self.db.execute("DELETE FROM conversations WHERE id NOT IN (SELECT id FROM conversations ORDER BY id DESC LIMIT ?)", (self.limit,))

    def recent(self) -> list[dict[str, str]]:
        rows = self.db.query("SELECT role,content FROM conversations ORDER BY id")
        return [dict(row) for row in rows]
