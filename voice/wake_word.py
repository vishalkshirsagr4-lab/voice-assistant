"""Wake-word policy; always-on detection is intentionally opt-in."""
class WakeWord:
    def __init__(self, word: str = "nezuko", enabled: bool = False): self.word, self.enabled = word.lower(), enabled
    def matches(self, text: str) -> bool: return not self.enabled or self.word in text.lower()
