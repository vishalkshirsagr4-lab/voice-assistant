"""Structured contact aliases stored in SQLite."""
from .database import Database


class Contacts:
    def __init__(self, database: Database): self.db = database

    def save(self, alias: str, phone_number: str, name: str | None = None) -> str:
        alias = alias.strip().lower()
        name = name or alias.title()
        self.db.execute("""INSERT INTO contacts(alias,name,phone_number) VALUES(?,?,?)
            ON CONFLICT(alias) DO UPDATE SET name=excluded.name, phone_number=excluded.phone_number""", (alias, name, phone_number.strip()))
        return f"Saved {name}'s number."

    def get(self, alias: str) -> dict | None:
        rows = self.db.query("SELECT alias,name,phone_number FROM contacts WHERE lower(alias)=lower(?)", (alias.strip(),))
        return dict(rows[0]) if rows else None

    def latest(self) -> dict | None:
        rows = self.db.query("SELECT alias,name,phone_number FROM contacts ORDER BY rowid DESC LIMIT 1")
        return dict(rows[0]) if rows else None

    def number(self, alias: str) -> str:
        contact = self.get(alias)
        return contact["phone_number"] if contact else f"I don't have a number saved for {alias}."
