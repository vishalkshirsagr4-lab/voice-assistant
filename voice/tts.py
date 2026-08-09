"""Text-to-speech adapter for Termux:API."""
import subprocess
from android.termux import TermuxUnavailable


class TextToSpeech:
    def speak(self, text: str, language: str = "en") -> None:
        if not text.strip(): return
        try: subprocess.run(["termux-tts-speak", "-l", language, text], check=True, timeout=20)
        except (FileNotFoundError, subprocess.SubprocessError) as exc: raise TermuxUnavailable("Install Termux:API for text-to-speech") from exc
