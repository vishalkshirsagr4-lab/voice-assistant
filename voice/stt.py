"""Speech-to-text adapter for Termux:API."""
import subprocess
from android.termux import TermuxUnavailable


class SpeechToText:
    def listen(self, timeout: int = 10) -> str:
        try:
            result = subprocess.run(["termux-speech-to-text"], check=True, capture_output=True, text=True, timeout=timeout)
        except (FileNotFoundError, subprocess.SubprocessError) as exc:
            raise TermuxUnavailable("Install Termux:API and grant microphone permission") from exc
        return result.stdout.strip()

    def transcribe(self, audio) -> str: raise NotImplementedError("Termux speech-to-text returns text directly")
    def stop_listening(self) -> None: return None
