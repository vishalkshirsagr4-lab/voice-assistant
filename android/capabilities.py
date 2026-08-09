"""Detect the Android and Termux commands available to this process."""
from dataclasses import dataclass
import shutil


@dataclass(frozen=True)
class Capabilities:
    termux_open: bool
    termux_open_url: bool
    tts_speak: bool
    battery_status: bool
    notification_list: bool
    media_player: bool
    volume: bool
    activity_manager: bool
    input_commands: bool
    telephony_call: bool

    @classmethod
    def detect(cls) -> "Capabilities":
        command_names = {
            "termux_open": "termux-open",
            "termux_open_url": "termux-open-url",
            "tts_speak": "termux-tts-speak",
            "battery_status": "termux-battery-status",
            "notification_list": "termux-notification-list",
            "media_player": "termux-media-player",
            "volume": "termux-volume",
            "activity_manager": "am",
            "input_commands": "input",
            "telephony_call": "termux-telephony-call",
        }
        return cls(**{field: shutil.which(command) is not None for field, command in command_names.items()})

    def status_lines(self) -> list[str]:
        return [f"{field}: {'available' if value else 'unavailable'}" for field, value in self.__dict__.items()]


def get_capabilities() -> Capabilities:
    return Capabilities.detect()


def print_capabilities() -> Capabilities:
    capabilities = get_capabilities()
    print("Android capabilities:")
    for line in capabilities.status_lines():
        print(f"- {line}")
    return capabilities
