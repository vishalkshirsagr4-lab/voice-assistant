"""Nezuko entry point: offline memory/tools plus optional Gemini voice loop."""
import argparse
import asyncio
import json
import logging
import re
from dotenv import load_dotenv
from config import Settings
from brain.ai_router import AIRouter
from brain.gemini import GeminiProvider
from brain.intent import Intent
from brain.openrouter import OpenRouterProvider
from brain.prompts import build_system_prompt
from brain.local_router import route_local
from memory.database import Database
from memory.user_memory import UserMemory
from memory.contacts import Contacts
from memory.conversation import ConversationMemory
from memory.events import Events
from memory.music_memory import MusicMemory
from memory.reminders import Reminders
from memory.timetable import Timetable
from tools.executor import ToolExecutor
from tools.registry import Tool, ToolRegistry
from tools.validator import no_arguments, required_string
from android.apps import open_app
from android.browser import search_web, open_url
from android.music import search_youtube, search_youtube_music, resume
from android.notifications import get_notifications, read_notification
from android.calls import call_contact
from android.calls import accept_call, reject_call
from android.whatsapp import open_whatsapp, get_whatsapp_notifications, send_whatsapp_message
from android.capabilities import print_capabilities
from android.device import battery, flashlight
from android.music import play, pause, next_track, previous_track
from android.termux import TermuxUnavailable
from voice.stt import SpeechToText
from voice.tts import TextToSpeech


def build_registry(database: Database | None = None) -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(Tool("OPEN_APP", "Open an allowlisted Android app", {"app": "string"}, "LOW_RISK", False, lambda a: required_string(a, "app"), open_app))
    registry.register(Tool("SEARCH_WEB", "Search Google in the browser", {"query": "string"}, "LOW_RISK", False, lambda a: required_string(a, "query"), search_web))
    registry.register(Tool("OPEN_URL", "Open a validated HTTP(S) URL", {"url": "string"}, "LOW_RISK", False, lambda a: required_string(a, "url"), open_url))
    registry.register(Tool("GET_BATTERY", "Read battery status", {}, "LOW_RISK", False, no_arguments, battery))
    registry.register(Tool("GET_NOTIFICATIONS", "Read Android notifications", {}, "LOW_RISK", False, no_arguments, get_notifications))
    registry.register(Tool("READ_NOTIFICATION", "Read the latest Android notification", {}, "LOW_RISK", False, no_arguments, read_notification))
    registry.register(Tool("GET_WHATSAPP_NOTIFICATIONS", "Read WhatsApp notifications", {}, "LOW_RISK", False, no_arguments, get_whatsapp_notifications))
    registry.register(Tool("FLASHLIGHT_ON", "Turn on the flashlight", {}, "LOW_RISK", False, no_arguments, lambda: flashlight(True)))
    registry.register(Tool("FLASHLIGHT_OFF", "Turn off the flashlight", {}, "LOW_RISK", False, no_arguments, lambda: flashlight(False)))
    registry.register(Tool("PLAY_MUSIC", "Start media playback", {}, "LOW_RISK", False, no_arguments, play))
    registry.register(Tool("PAUSE_MUSIC", "Pause media playback", {}, "LOW_RISK", False, no_arguments, pause))
    registry.register(Tool("NEXT_MUSIC", "Skip to the next track", {}, "LOW_RISK", False, no_arguments, next_track))
    registry.register(Tool("PREVIOUS_MUSIC", "Return to the previous track", {}, "LOW_RISK", False, no_arguments, previous_track))
    registry.register(Tool("RESUME_MUSIC", "Resume media playback", {}, "LOW_RISK", False, no_arguments, resume))
    registry.register(Tool("SEARCH_YOUTUBE", "Search YouTube", {"query": "string"}, "LOW_RISK", False, lambda a: required_string(a, "query"), search_youtube))
    registry.register(Tool("SEARCH_YOUTUBE_MUSIC", "Search YouTube Music", {"query": "string"}, "LOW_RISK", False, lambda a: required_string(a, "query"), search_youtube_music))
    registry.register(Tool("OPEN_WHATSAPP", "Open WhatsApp", {}, "LOW_RISK", False, no_arguments, open_whatsapp))
    registry.register(Tool("SEND_WHATSAPP_MESSAGE", "Send a WhatsApp message", {"phone_number": "string", "message": "string"}, "HIGH_RISK", True, lambda a: required_fields(a, "phone_number", "message"), send_whatsapp_message))
    registry.register(Tool("ACCEPT_CALL", "Accept an incoming call", {}, "HIGH_RISK", True, no_arguments, accept_call))
    registry.register(Tool("REJECT_CALL", "Reject an incoming call", {}, "HIGH_RISK", True, no_arguments, reject_call))
    if database is not None:
        user_memory = UserMemory(database)
        timetable = Timetable(database)
        events = Events(database)
        reminders = Reminders(database)
        music_memory = MusicMemory(database)
        contacts = Contacts(database)
        registry.register(Tool("SAVE_MEMORY", "Save an explicit user fact or preference", {"category": "string", "key": "string", "value": "string"}, "MEDIUM_RISK", False, lambda a: required_fields(a, "category", "key", "value"), lambda category, key, value: user_memory.save(category, key, value) or "Memory saved."))
        registry.register(Tool("GET_MEMORY", "Retrieve a saved user fact or preference", {"category": "string", "key": "string"}, "LOW_RISK", False, lambda a: required_fields(a, "category", "key"), lambda category, key: user_memory.get(category, key) or "I don't have that saved."))
        registry.register(Tool("DELETE_MEMORY", "Delete one saved user fact or preference", {"category": "string", "key": "string"}, "HIGH_RISK", True, lambda a: required_fields(a, "category", "key"), lambda category, key: user_memory.delete(category, key) or "Memory deleted."))
        registry.register(Tool("GET_TIMETABLE", "Look up recurring classes for a day", {"day": "string"}, "LOW_RISK", False, lambda a: required_string(a, "day"), timetable.for_day))
        registry.register(Tool("CREATE_EVENT", "Save a calendar event", {"title": "string", "event_date": "string", "event_time": "string"}, "MEDIUM_RISK", False, lambda a: required_fields(a, "title", "event_date"), lambda title, event_date, event_time=None: events.create(title, event_date, event_time) or "Event saved."))
        registry.register(Tool("GET_EVENTS", "List upcoming saved events", {}, "LOW_RISK", False, no_arguments, events.upcoming))
        registry.register(Tool("DELETE_EVENT", "Delete a saved event by title", {"title": "string"}, "HIGH_RISK", True, lambda a: required_string(a, "title"), lambda title: events.delete_by_title(title) or "Event deleted."))
        registry.register(Tool("CREATE_REMINDER", "Save a reminder for later", {"text": "string", "trigger_at": "string"}, "MEDIUM_RISK", False, lambda a: required_fields(a, "text", "trigger_at"), lambda text, trigger_at, recurrence=None: reminders.create(text, trigger_at, recurrence) or "Reminder saved."))
        registry.register(Tool("GET_REMINDERS", "List pending reminders", {}, "LOW_RISK", False, no_arguments, reminders.pending))
        registry.register(Tool("SAVE_MUSIC_PREFERENCE", "Save a favorite, alias, artist, or genre", {"kind": "string", "key": "string", "value": "string"}, "MEDIUM_RISK", False, lambda a: required_fields(a, "kind", "key", "value"), lambda kind, key, value: music_memory.save(kind, key, value) or "Music preference saved."))
        registry.register(Tool("GET_MUSIC_PREFERENCE", "Retrieve a saved music preference", {"kind": "string", "key": "string"}, "LOW_RISK", False, lambda a: required_fields(a, "kind", "key"), lambda kind, key: music_memory.get(kind, key) or "I don't have that music preference saved."))
        registry.register(Tool("SAVE_CONTACT", "Save a contact phone number", {"alias": "string", "phone_number": "string"}, "MEDIUM_RISK", False, lambda a: required_fields(a, "alias", "phone_number"), contacts.save))
        registry.register(Tool("GET_CONTACT", "Retrieve a saved contact phone number", {"alias": "string"}, "LOW_RISK", False, lambda a: required_string(a, "alias"), lambda alias: contacts.number(alias)))
        registry.register(Tool("CALL_CONTACT", "Call a saved contact", {"alias": "string"}, "HIGH_RISK", True, lambda a: required_string(a, "alias"), lambda alias: _call_saved_contact(contacts, alias, call_contact)))
    return registry


def required_fields(arguments: dict, *keys: str) -> None:
    for key in keys:
        required_string(arguments, key)


def _call_saved_contact(contacts: Contacts, alias: str, caller) -> dict:
    contact = contacts.latest() if alias.lower() in {"him", "her"} else contacts.get(alias)
    if not contact:
        return {"success": False, "error": f"I don't have a number saved for {alias}."}
    return caller(contact["phone_number"])


def parse_intent(text: str) -> Intent:
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match: return Intent("CONVERSATION")
    return Intent.from_dict(json.loads(match.group(0)))


def setup(database: Database) -> None:
    memory = UserMemory(database)
    for key, prompt in (("name", "Name"), ("college", "College"), ("course", "Course"), ("semester", "Semester"), ("section", "Section")):
        value = input(f"{prompt} (Enter to skip): ").strip()
        if value: memory.save("profile", key, value)
    print("Setup saved.")


async def chat(settings: Settings, database: Database, voice: bool = False) -> None:
    primary = GeminiProvider(settings.gemini_api_key, settings.gemini_model, timeout=settings.request_timeout)
    fallback = OpenRouterProvider(settings.openrouter_api_key, settings.openrouter_model, timeout=settings.request_timeout)
    registry = build_registry(database)
    router, executor = AIRouter(primary, fallback), ToolExecutor(registry)
    conversation = ConversationMemory(database, limit=settings.context_window)
    stt = SpeechToText() if voice else None
    tts = TextToSpeech() if voice else None
    while True:
        try:
            user_text = stt.listen() if stt else input("You: ")
            user_text = user_text.strip()
        except (EOFError, KeyboardInterrupt): break
        except TermuxUnavailable as error:
            logging.error("Voice input unavailable: %s", error)
            print(f"Nezuko voice input unavailable: {error}")
            break
        if user_text.lower() in {"exit", "quit", "goodbye"}: break
        if not user_text: continue
        response = await process_turn(user_text, router, executor, conversation, registry, settings.context_window)
        response = format_response(response)
        if tts:
            try:
                tts.speak(str(response), settings.tts_language)
            except TermuxUnavailable as error:
                logging.error("Voice output unavailable: %s", error)
                print(f"Nezuko: {response}")
        else:
            print(f"Nezuko: {response}")


async def process_turn(
    user_text: str,
    router: AIRouter,
    executor: ToolExecutor,
    conversation: ConversationMemory,
    registry: ToolRegistry,
    context_window: int = 8,
) -> str | dict | list:
    """Process one text turn while keeping model context bounded and persistent."""
    conversation.add("user", user_text)
    local_intent = route_local(user_text)
    if user_text.strip().lower() in {"yes", "yeah", "yep", "confirm"}:
        recent = conversation.recent()
        if len(recent) >= 2 and recent[-2]["role"] == "assistant" and recent[-2]["content"].startswith("Call "):
            alias = recent[-2]["content"][5:].removesuffix("?").strip().lower()
            local_intent = Intent("CALL_CONTACT", {"alias": alias}, requires_confirmation=True)
    if local_intent is not None:
        if local_intent.name == "CALL_CONTACT" and user_text.strip().lower() not in {"yes", "yeah", "yep", "confirm"}:
            alias = local_intent.arguments["alias"]
            contact = Contacts(conversation.db).latest() if alias in {"him", "her"} else Contacts(conversation.db).get(alias)
            if not contact:
                response = f"I don't have a number saved for {alias}."
            else:
                response = f"Call {contact['name']}?"
            conversation.add("assistant", response)
            return response
        try:
            response = executor.execute(local_intent)
        except Exception as error:
            logging.warning("Local command failed: %s", error)
            response = "I couldn't complete that command right now."
        conversation.add("assistant", format_response(response))
        return response
    messages = conversation.recent()[-context_window:]
    try:
        result = await router.generate(messages, build_system_prompt(registry.describe()))
        intent = parse_intent(result)
        response = executor.execute(intent) if intent.name != "CONVERSATION" else "I'm here. How can I help?" if result.lstrip().startswith("{") else result
    except (ValueError, KeyError, json.JSONDecodeError) as error:
        logging.warning("Rejected model tool request: %s", error)
        response = "I couldn't safely carry that out."
    except Exception as error:
        logging.warning("Assistant turn failed: %s", error)
        response = "I couldn't complete that right now."
    conversation.add("assistant", json.dumps(response) if isinstance(response, (dict, list)) else str(response))
    return response


def format_response(response: str | dict | list) -> str:
    if isinstance(response, dict):
        if response.get("success") is True: return str(response.get("message", "Done."))
        if response.get("success") is False: return str(response.get("error", "The operation failed."))
        return "I received an unexpected tool response."
    if isinstance(response, list): return "I received an unexpected tool response."
    return str(response)


def main() -> None:
    load_dotenv()
    settings = Settings.from_env(); settings.ensure_directories()
    print_capabilities()
    logging.basicConfig(level=settings.log_level, format="%(asctime)s %(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Nezuko Android voice assistant")
    parser.add_argument("--setup", action="store_true")
    parser.add_argument("--voice", action="store_true", help="reserved for the STT/TTS loop")
    args = parser.parse_args()
    database = Database(settings.database_path)
    try:
        if args.setup: setup(database)
        else: asyncio.run(chat(settings, database, args.voice))
    finally: database.close()


if __name__ == "__main__": main()
