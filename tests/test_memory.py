from memory.database import Database
from memory.user_memory import UserMemory
from memory.music_memory import MusicMemory
from memory.conversation import ConversationMemory


def test_user_memory_save_get_delete(tmp_path):
    db = Database(tmp_path / "test.db"); memory = UserMemory(db)
    memory.save("profile", "name", "Vishal")
    assert memory.get("profile", "name") == "Vishal"
    memory.delete("profile", "name")
    assert memory.get("profile", "name") is None
    db.close()


def test_music_and_bounded_conversation(tmp_path):
    db = Database(tmp_path / "test.db"); music = MusicMemory(db); conversation = ConversationMemory(db, limit=2)
    music.save("alias", "study music", "lo-fi"); assert music.get("alias", "study music") == "lo-fi"
    conversation.add("user", "one"); conversation.add("assistant", "two"); conversation.add("user", "three")
    assert [item["content"] for item in conversation.recent()] == ["two", "three"]
    db.close()
