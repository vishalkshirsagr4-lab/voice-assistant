"""Call adapter. Contact resolution and call execution require explicit local integration."""
from .termux import TermuxUnavailable


def call_contact(contact: str) -> str:
    raise TermuxUnavailable("Calling requires a configured Android contact/telephony integration and confirmation")

def accept_call() -> str: raise TermuxUnavailable("Call acceptance is not available through the basic Termux bridge")
def reject_call() -> str: raise TermuxUnavailable("Call rejection is not available through the basic Termux bridge")
