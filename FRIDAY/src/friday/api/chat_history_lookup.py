"""Exact retained-chat lookup, never semantic memory or external research."""
from __future__ import annotations

from contextvars import ContextVar
import re
from typing import Any

current_entry_id: ContextVar[str | None] = ContextVar("chat_current_entry_id", default=None)

# Only the owner-authenticated current chat request may expose a retained
# preceding message. An unauthenticated direct command or voice context
# must never inherit permission to quote a private stored record.
private_recall_authorized: ContextVar[bool] = ContextVar("private_recall_authorized", default=False)

_LEAD = r"^\s*(?:(?:please|friday|could you|can you|would you)[, :]+)*"
_TARGET = r"\b(?:my\s+(?:immediately\s+)?(?:previous|preceding|last|first|earliest|most recent|second last|third last|second|third|older)\s+(?:user\s+)?(?:message|word|question|sentence|turn|phrase)|(?:the\s+)?(?:immediately\s+)?(?:previous|preceding|last|first|earliest|most recent|second last|third last|second|third|older)\s+(?:user\s+)?(?:message|word|question|sentence|turn|phrase)\s+i\s+(?:sent|wrote|said|asked))\b"
_READ_FIRST = re.compile(_LEAD + r"(?:what\s+(?:was|is)|which\s+(?:was|is)|(?:quote|show|repeat|read|give|tell)(?:\s+me)?(?:\s+exactly)?)\s+" + _TARGET, re.I)
_TARGET_FIRST = re.compile(_LEAD + _TARGET + r"\s*[,;:—-]?\s*(?:in\s+(?:this|the current)\s+chat\s*)?[,;:—-]?\s*(?:quote|repeat|read|show|tell)\b", re.I)
_BEFORE = re.compile(_LEAD + r"what\s+did\s+i\s+(?:say|ask|write|send)\s+(?:immediately\s+)?(?:before\s+this(?:\s+message)?|last)\b", re.I)

# Only whole, explicitly negative clauses are omitted from action/scope
# checks. In particular "do not use web search or create tasks" is safe;
# positive "but/then/also send" remains visible and must be refused.
_NEG_ITEM = r"(?:use\s+web\s+search|web\s+search|search(?:ing)?\s+(?:the\s+)?web|external\s+(?:sources?|research)|online\s+search|brows(?:e|ing)(?:\s+the\s+web)?|use\s+the\s+internet|internet|create\s+(?:any\s+)?tasks?|dispatch\s+(?:any\s+)?tasks?|invoke\s+(?:any\s+)?(?:tools?|specialists?)|tools?|specialist\s+actions?|perform\s+(?:any\s+)?actions?)"
_NEG_CLAUSE = re.compile(r"^(?:no|do not|don't|never|without)\s+" + _NEG_ITEM + r"(?:\s*(?:,|or|and)\s*" + _NEG_ITEM + r")*\s*$",re.I)
_ACTION = re.compile(r"\b(?:send|forward|email|publish|upload|delete|change|create|post|browse|execute|run|store|dispatch|search\s+(?:the\s+)?(?:web|internet))\b", re.I)
_OLDER = re.compile(r"\b(?:first|earliest|second|third|older|penultimate|\d+(?:st|nd|rd|th)\s+previous|before\s+the\s+last|\d+\s+messages?\s+ago|yesterday|last\s+(?:week|month|year)|another\s+(?:chat|conversation)|other\s+(?:chat|conversation)|different\s+(?:chat|conversation)|(?:in|from)\s+(?:my\s+)?(?:email|gmail|slack|whatsapp|browser\s+history)|containing|that\s+(?:mentions|contains)|about\s+my|password|credentials?|api[- ]?key|secret|token)\b", re.I)


def history_intent(text: str) -> bool:
    return bool(isinstance(text,str) and (_READ_FIRST.search(text) or _TARGET_FIRST.search(text) or _BEFORE.search(text)))


def _positive_clauses(text: str) -> list[str]:
    clauses = [part.strip() for part in re.split(r"[.!?;]+|\b(?:but|then|also|however)\b", text, flags=re.I)]
    return [part for part in clauses if part and not _NEG_CLAUSE.fullmatch(part)]


def _unsafe_clause(text: str) -> bool:
    # The leading "message I sent" is a description, not an instruction.
    # Remove only the exact recognized read-target prefix before action check.
    positives = _positive_clauses(text)
    if positives:
        lead = _READ_FIRST.search(positives[0]) or _TARGET_FIRST.search(positives[0]) or _BEFORE.search(positives[0])
        if lead: positives[0] = positives[0][lead.end():]
    return any(_ACTION.search(part) for part in positives)


def _outside_immediate_scope(text: str) -> bool:
    return any(_OLDER.search(part) for part in _positive_clauses(text))


def exact_history_reply(text: str, entries: list[Any], entry_id: str | None) -> dict[str, Any]:
    meta = {"success": False, "fast_path": True, "read_only": True,
            "conversation_history_lookup": True, "semantic_memory_used": False,
            "external_search_used": False, "browser_session_verified": False}
    def unavailable(reason: str):
        return {"reply": reason, "metadata": meta}
    if not history_intent(text):
        return unavailable("Only an explicit immediately preceding message request can use exact retained chat history.")
    if _unsafe_clause(text):
        return unavailable("I can quote retained chat history, but I will not send it elsewhere or perform another action in the same history request.")
    if _outside_immediate_scope(text):
        return unavailable("I can only quote the immediately preceding retained message in this chat, not older, external or targeted sensitive history. I won't substitute semantic memory.")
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
