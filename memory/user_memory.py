"""Explicit user facts and preferences."""
from .database import Database


class UserMemory:
    def __init__(self, database: Database):
        self.db = database

    def save(self, category: str, key: str, value: str) -> None:
        self.db.execute("""INSERT INTO memories(category,key,value) VALUES(?,?,?)
            ON CONFLICT(category,key) DO UPDATE SET value=excluded.value, updated_at=CURRENT_TIMESTAMP""", (category, key, value))

    def get(self, category: str, key: str) -> str | None:
        rows = self.db.query("SELECT value FROM memories WHERE category=? AND key=?", (category, key))
        return rows[0]["value"] if rows else None

    def search(self, category: str | None = None, query: str | None = None) -> list[dict]:
        sql = "SELECT category,key,value FROM memories WHERE 1=1"
        params: list[str] = []
        if category:
            sql += " AND category=?"; params.append(category)
        if query:
            sql += " AND (key LIKE ? OR value LIKE ?)"; pattern = f"%{query}%"; params.extend([pattern, pattern])
        return [dict(row) for row in self.db.query(sql, tuple(params))]

    def delete(self, category: str, key: str) -> None:
        self.db.execute("DELETE FROM memories WHERE category=? AND key=?", (category, key))

    def clear(self, category: str | None = None) -> None:
        if category:
            self.db.execute("DELETE FROM memories WHERE category=?", (category,))
        else:
            self.db.execute("DELETE FROM memories")
