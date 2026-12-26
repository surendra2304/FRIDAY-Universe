"""Narrow, tool-free contact conversation for the text command ingress.

This is not an intent planner. Only complete conventional contact turns
are recognized; every composite request stays on its existing route.
"""
from __future__ import annotations

import asyncio
import random
import re
import unicodedata
from dataclasses import dataclass
from typing import Any

from friday.core.types import Message, Role

_REPLY_DEADLINE = 1.8
_pending_generation: asyncio.Task | None = None

_ADDRESSES = {"friday", "ఫ్రైడే"}
_TIME_SALUTATIONS = frozenset({"morning", "afternoon", "evening", "day"})
# These are whole-turn conversational forms, not specialist query patterns.
_GREETINGS = {
    ("hi",): "english", ("hey",): "english", ("hello",): "english",
    ("sup",): "english",
    ("namaste",): "telugu", ("namaskaram",): "telugu",
    ("హాయ్",): "telugu", ("హలో",): "telugu",
    ("నమస్తే",): "telugu", ("నమస్కారం",): "telugu",
}
_CONTACTS = {
    ("are", "you", "there"): ("english", "presence"),
    ("you", "there"): ("english", "presence"),
    ("are", "you", "around"): ("english", "presence"),
    ("can", "you", "hear", "me"): ("english", "presence"),
    ("are", "you", "listening"): ("english", "presence"),
    ("how", "are", "you"): ("english", "greeting"),
    ("how", "are", "you", "doing"): ("english", "greeting"),
    ("how", "are", "you", "today"): ("english", "greeting"),
    ("how", "are", "you", "doing", "today"): ("english", "greeting"),
    ("how", "is", "it", "going"): ("english", "greeting"),
    ("what", "is", "up"): ("english", "greeting"),
    ("how\'s", "your", "day", "going"): ("english", "greeting"),
    ("what's", "up"): ("english", "greeting"),
    ("how's", "it", "going"): ("english", "greeting"),
    ("unnava",): ("telugu", "presence"),
    ("unnavaa",): ("telugu", "presence"),
    ("ela", "unnav"): ("telugu", "greeting"),
    ("ela", "unnavu"): ("telugu", "greeting"),
    ("bagunnava",): ("telugu", "greeting"),
    ("vintunnava",): ("telugu", "presence"),
    ("ఉన్నావా",): ("telugu", "presence"),
    ("ఎలా", "ఉన్నావు"): ("telugu", "greeting"),
    ("బాగున్నావా",): ("telugu", "greeting"),
    ("వింటున్నావా",): ("telugu", "presence"),
}

# Compositional whole-turn social grammar. Optional conversational modifiers
# are accepted only in these complete question shapes, not as general
# action classifiers. The actual reply is generated from the current text.
_SOCIAL_GRAMMAR = (
    ("english", "presence", re.compile(
        r"(?:are you (?:still )?(?:here|there|around|with me|listening|available|online)"
        r"|you (?:still )?(?:here|there|around)|did you get (?:this|my message))"
    )),
    ("english", "greeting", re.compile(
        r"(?:how (?:are you|are things|is everything)(?: doing| going)?(?: today| lately| this morning| this evening)?"
        r"|how have you been(?: lately)?"
        r"|how(?:'s| is) (?:it|everything|your (?:day|morning|evening|week)) (?:going|been)"
        r"|what(?:'s| is) (?:up|new)(?: today| lately)?)"
    )),
    ("telugu", "presence", re.compile(
        r"(?:(?:inka )?(?:unnav|unnavu|unnava|unnavaa|vintunnava)|(?:ఇంకా )?(?:ఉన్నావు|ఉన్నావా|వింటున్నావా))"
    )),
    ("telugu", "greeting", re.compile(
        r"(?:(?:ee roju |ivala )?(?:ela|elaa|yela) (?:unnav|unnavu|unnaav|unnara)(?: today)?"
        r"|(?:ఈ రోజు |ఇవాళ )?ఎలా (?:ఉన్నావు|ఉన్నావ్|ఉన్నారు)|ఏంటి సంగతి|enti sangathi)"
    )),
)


@dataclass(frozen=True)
class ContactTurn:
    language: str
    kind: str


def match_contact_turn(text: str) -> ContactTurn | None:
    """Recognize only an entire greeting/presence exchange, never a substring."""
    if not isinstance(text, str) or not 1 <= len(text) <= 160 or any(c in text for c in ("\n", "\r", "\x00")):
        return None
    normalized = unicodedata.normalize("NFKC", text).casefold().replace("’", "'")
    for punctuation in ",.!?":
        normalized = normalized.replace(punctuation, " ")
    words = normalized.split()
    if words and words[0] in _ADDRESSES:
        words = words[1:]
    if words and words[-1] in _ADDRESSES:
        words = words[:-1]
    greeting_language = None
    # Time-of-day salutation syntax is compositional: an optional "good"
    # before morning/afternoon/evening, with "good day" only (bare "day"
    # is not a greeting). A full trailing contact form is still required.
    # Do not let a salutation prefix absorb an action-bearing sentence.
    if words and words[0] in _TIME_SALUTATIONS - {"day"}:
        greeting_language, words = "english", words[1:]
    elif len(words) >= 2 and words[0] == "good" and words[1] in _TIME_SALUTATIONS:
        greeting_language, words = "english", words[2:]
    for prefix in sorted(_GREETINGS, key=len, reverse=True) if greeting_language is None else ():
        if tuple(words[:len(prefix)]) == prefix:
            greeting_language = _GREETINGS[prefix]
            words = words[len(prefix):]
            break
    if greeting_language and words and words[0] in _ADDRESSES:
        words = words[1:]
    if greeting_language and (not words or words == ["there"]):
        return ContactTurn(greeting_language, "greeting")
    matched = _CONTACTS.get(tuple(words))
    if matched is None:
        form = " ".join(words)
        matched = next(((language, kind) for language, kind, pattern in _SOCIAL_GRAMMAR
                        if pattern.fullmatch(form)), None)
        if matched is None:
            return None
    language, kind = matched
    if greeting_language == "telugu":
        language = "telugu"
    return ContactTurn(language, kind)


def _fallback(turn: ContactTurn, user_name: str) -> str:
    # A local persona fallback is deliberately small and truthful. No
    # memory, mission count, fleet presence, microphone or device claims.
    if turn.language == "telugu":
        return random.choice(
            ("ఉన్నాను! చెప్పు, ఏమైంది?", "ఇక్కడే ఉన్నాను. చెప్పు!") if turn.kind == "presence"
            else ("హాయ్! ఎలా ఉన్నావు?", "హేయ్! చెప్పు, ఏమి చేద్దాం?")
        )
    if turn.kind == "presence":
        return random.choice(("I'm here! What's up?", "Yep, got your message. What's on your mind?"))
    from friday.persona.friday import compose_greeting
    return compose_greeting(user_name)


def _telugu(text: str) -> bool:
    return any("\u0c00" <= ch <= "\u0c7f" for ch in text)


def _generate(provider: Any, text: str, turn: ContactTurn) -> str | None:
    """One ordinary model completion, tool-free, no retained context or keys."""
    language = "Telugu script, casual conversational Telugu, no English translation" if turn.language == "telugu" else "English only"
    response = provider.generate([
        Message(role=Role.SYSTEM, content=(
            "You are FRIDAY replying to a simple contact turn in a text chat. "
            "Talk like a casual friend, not a product or assistant introduction. "
            "Answer in " + language + ". One short natural sentence or two. "
            "If checking presence, acknowledge the text message; never claim you heard audio. "
            "No identity expansion, fleet status, memory, device, action, tools, or private facts. "
            "Do not repeat the user's message; do not provide a bilingual answer."
        )),
        Message(role=Role.USER, content=text),
    ], tools=[])
    if getattr(response, "tool_calls", None):
        return None
    answer = getattr(response, "content", None)
    if not isinstance(answer, str):
        return None
    answer = answer.strip()
    if not answer or len(answer) > 180 or "\n" in answer or "https://" in answer.lower() or "http://" in answer.lower():
        return None
    if any(phrase in answer.casefold() for phrase in (
        "fully responsive", "specialist agent", "i remember", "i can hear you", "i heard you",
    )):
        return None
    if turn.language == "english" and _telugu(answer):
        return None
    if turn.language == "telugu" and (not _telugu(answer) or any("a" <= ch.casefold() <= "z" for ch in answer)):
        return None
    return answer


def _finished(task: asyncio.Task) -> None:
    # Always consume late errors without retaining or reusing their result.
    if not task.cancelled():
        task.exception()


async def reply_contact(text: str, turn: ContactTurn, provider: Any, user_name: str) -> dict[str, Any]:
    global _pending_generation
    answer = None
    # Bound thread-backed calls to one outstanding contact request. A wait
    # timeout neither pretends the underlying thread stopped nor queues a retry.
    if provider is not None and (_pending_generation is None or _pending_generation.done()):
        task = asyncio.create_task(asyncio.to_thread(_generate, provider, text, turn))
        _pending_generation = task
        task.add_done_callback(_finished)
        done, _ = await asyncio.wait({task}, timeout=_REPLY_DEADLINE)
        if task in done:
            try:
                answer = task.result()
            except Exception:
                pass
    generated = answer is not None
    return {
        "reply": answer or _fallback(turn, user_name),
        "metadata": {"success": True, "fast_path": True, "conversational": True,
                     "response_only_greeting": True, "contact_kind": turn.kind,
                     "reply_language": turn.language, "tool_dispatch": False,
                     "action_authorized": False, "peer_health_checked": False,
                     "proactive_memory": False, "automatic_retry": False,
                     "greeting_source": "model" if generated else "local_persona_fallback"},
    }
