"""Exact retained-chat lookup, never semantic memory or external research."""
from __future__ import annotations

from contextvars import ContextVar
import re
from typing import Any

current_entry_id: ContextVar[str | None] = ContextVar("chat_current_entry_id", default=None)

_HISTORY = re.compile(r"\b(?:immediately\s+)?(?:previous|last|first|earliest|most recent)\b.{0,60}\b(?:message|word|question|sentence|turn|phrase)\b", re.I)
_SELF = re.compile(r"\b(?:my|i|me)\b", re.I)
_READ = re.compile(r"\b(?:what|quote|show|tell|give|read|repeat)\b", re.I)
_NEG_EXTERNAL = re.compile(r"^(?:no|do not|don't|never|without)\s+(?:web\s+search|search(?:ing)?\s+(?:the\s+)?web|external\s+sources?|online\s+search|brows(?:e|ing)|internet)(?:\s+or\s+(?:external\s+sources?|web\s+search))?\s*$", re.I)
_ACTION = re.compile(r"\b(?:send|forward|email|publish|upload|delete|change|create|post|browse|search\s+(?:the\s+)?(?:web|internet))\b", re.I)


def history_intent(text: str) -> bool:
    return bool(_HISTORY.search(text) and _SELF.search(text) and _READ.search(text))


def _unsafe_clause(text: str) -> bool:
    clauses = [part.strip() for part in re.split(r"[.!?;]+", text)]
    return any(_ACTION.search(part) for part in clauses if part and not _NEG_EXTERNAL.fullmatch(part))


def exact_history_reply(text: str, entries: list[Any], entry_id: str | None) -> dict[str, Any]:
    meta = {"success": False, "fast_path": True, "read_only": True,
            "conversation_history_lookup": True, "semantic_memory_used": False,
            "external_search_used": False, "browser_session_verified": False}
    def unavailable(reason: str):
        return {"reply": reason, "metadata": meta}
    if _unsafe_clause(text):
        return unavailable("I can quote retained chat history, but I will not send it elsewhere or perform another action in the same history request.")
    if re.search(r"\b(?:first|earliest)\b", text, re.I):
        return unavailable("The browser supplies no session identifier, so I cannot verify the first message in this chat. I won't substitute an older session.")
    # Entries arrive in newest-first order, as in /api/v1/conversation/history.
    # Find the exact persisted request ID, not a text match or the last pending
    # item (concurrent identical requests must never select themselves).
    indexes = [i for i, row in enumerate(entries) if entry_id and getattr(row, "id", None) == entry_id]
    if len(indexes) != 1:
        return unavailable("I cannot identify this request in the retained server chat history. I won't substitute semantic memory.")
    previous = next((row for row in entries[indexes[0] + 1:] if isinstance(getattr(row, "user_input", None), str) and row.user_input.strip()), None)
    if previous is None:
        return unavailable("No earlier user message is available in the retained server chat history.")
    quote = previous.user_input
    if re.search(r"\bword\b", text, re.I):
        words = re.findall(r"\b[\w'-]+\b", quote)
        if not words:
            return unavailable("The immediately preceding retained message has no identifiable word.")
        quote = words[-1]
    if len(quote) > 8000:
        return unavailable("The immediately preceding message exceeds the exact-quote response limit. Open retained chat history to read it in full.")
    # Both deployed and reviewed UI send {message}; no browser-local session
    # boundary can be proven. The same durable server history is restored
    # by the UI, so label the source honestly while quoting bytes unchanged.
    return {"reply": "Immediately preceding retained server-chat user message (browser-local session boundary is not verified):\n\n" + quote,
            "metadata": {**meta, "success": True, "history_entry_id": previous.id, "exact_quote": quote}}
