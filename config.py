"""Application configuration loaded from environment variables."""
from dataclasses import dataclass
import os
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str = ""
    openrouter_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"
    openrouter_model: str = ""
    wake_word: str = "nezuko"
    wake_word_enabled: bool = False
    tts_language: str = "hi"
    log_level: str = "INFO"
    context_window: int = 8
    database_path: Path = Path("data/nezuko.db")
    request_timeout: float = 20.0

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            gemini_api_key=os.getenv("GEMINI_API_KEY", ""),
            openrouter_api_key=os.getenv("OPENROUTER_API_KEY", ""),
            gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
            openrouter_model=os.getenv("OPENROUTER_MODEL", ""),
            wake_word=os.getenv("WAKE_WORD", "nezuko"),
            wake_word_enabled=os.getenv("WAKE_WORD_ENABLED", "false").lower() == "true",
            tts_language=os.getenv("TTS_LANGUAGE", "hi"),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            context_window=int(os.getenv("CONTEXT_WINDOW", "8")),
            database_path=Path(os.getenv("DATABASE_PATH", "data/nezuko.db")),
            request_timeout=float(os.getenv("REQUEST_TIMEOUT", "20")),
        )

    def ensure_directories(self) -> None:
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        Path("logs").mkdir(exist_ok=True)
