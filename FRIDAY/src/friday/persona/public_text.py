"""Response-only public conversation, isolated from owner data and task execution."""
from __future__ import annotations

import json
from typing import Any

from friday.core.model_call_slot import SingleModelCall
from friday.core.types import Message, Role
from friday.security.scrubber import redact_secrets


_DEADLINE = 8.0
_SLOT = SingleModelCall("public-text")
_SYSTEM = """You are FRIDAY in a public, response-only text conversation.
Speak naturally like a casual friend. English by default; when the user's current
message is Telugu, reply naturally in Telugu, not both languages. Answer ordinary
conversation or general knowledge clearly. You have no retained conversations,
private owner records, live accounts, devices, specialist results, tools or action
authority. Never claim to know any owner's private data, have searched real sources,
completed a task, or accessed a device or account. Asking about an owner's actual
records, tasks, current service data, memory, changes or actions requires owner
authentication; general hypothetical or educational questions do not.
Return exactly one JSON object {"disposition":"conversation|owner_required","reply":"..."}.
For owner_required, reply must be the empty string. For conversation, write a short
natural answer, grounded in general knowledge or the user's current message, not
invented personal facts. Do not include a tool call or any authorization."""


def _unique(pairs):
    out={}
    for name,value in pairs:
        if name in out:
            raise ValueError("duplicate field")
        out[name]=value
    return out


def _generate(provider, text):
    response=provider.generate([Message(role=Role.SYSTEM,content=_SYSTEM),
                                Message(role=Role.USER,content=text)],tools=[])
    if getattr(response,"tool_calls",None):
        raise ValueError("unexpected tool call")
    content=getattr(response,"content",None)
    if not isinstance(content,str) or not 1 <= len(content) <= 12000:
        raise ValueError("invalid response size")
    result=json.loads(content,object_pairs_hook=_unique,
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError("non-finite")))
    if not isinstance(result,dict) or set(result)!={"disposition","reply"}:
        raise ValueError("invalid response")
    kind,text=result["disposition"],result["reply"]
    if not isinstance(text,str) or kind not in ("conversation","owner_required"):
        raise ValueError("invalid response type")
    if kind=="owner_required":
        # Ignore any model-written explanation; never echo an asserted fact.
        return kind,""
    text=text.strip()
    if not 1 <= len(text) <= 2500 or "\x00" in text or redact_secrets(text)!=text:
        raise ValueError("invalid conversation reply")
    return kind,text


def public_refusal(*, reason="owner_required"):
    replies={
        "owner_required":"I need an authenticated owner session for private information or actions. I haven’t accessed anything or done that.",
        "sensitive":"I can’t safely handle that message in public chat. No data was accessed or action taken.",
        "unavailable":"I’m having trouble answering right now. I haven’t accessed private data or taken any action.",
    }
    return {"reply":replies[reason],"metadata":{"success":False,"conversational":True,
             "response_only_public":True,"private_context":False,"tool_dispatch":False,
             "action_authorized":False,"automatic_retry":False,"public_disposition":reason}}


async def reply_public_text(text: str, provider: Any) -> dict[str, Any]:
    if not isinstance(text,str) or not 1 <= len(text) <= 6000 or not text.strip():
        return public_refusal(reason="unavailable")
    if redact_secrets(text)!=text:
        return public_refusal(reason="sensitive")
    if provider is None:
        return public_refusal(reason="unavailable")
    try:
        kind,answer=await _SLOT.call(_generate,provider,text,timeout=_DEADLINE)
    except Exception:
        return public_refusal(reason="unavailable")
    if kind=="owner_required":
        return public_refusal()
    return {"reply":answer,"metadata":{"success":True,"conversational":True,
             "response_only_public":True,"private_context":False,"tool_dispatch":False,
             "action_authorized":False,"automatic_retry":False,"public_disposition":"conversation"}}
