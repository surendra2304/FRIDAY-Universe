"""Response-only public conversation, isolated from owner data and task execution."""
from __future__ import annotations

import json
from collections import deque
from threading import Lock
import time
from typing import Any

from friday.core.model_call_slot import SingleModelCall
from friday.core.types import Message, Role
from friday.security.scrubber import redact_secrets


_DEADLINE = 8.0
_SLOT = SingleModelCall("public-text")
_OWNER_REPLY_SLOT = SingleModelCall("owner-response-only")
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


class PublicBudget:
    """Process-local guest-only quota; never use the owner retry queue."""
    def __init__(self, clock=time.monotonic):
        self._clock=clock
        self._lock=Lock()
        self._recent=deque()

    def reserve(self):
        with self._lock:
            now=self._clock()
            while self._recent and now-self._recent[0]>=86400:self._recent.popleft()
            if (len(self._recent)>=48 or
                    sum(now-t<3600 for t in self._recent)>=24 or
                    sum(now-t<60 for t in self._recent)>=4):
                raise RuntimeError("public response budget unavailable")
            self._recent.append(now)


_PUBLIC_BUDGET=PublicBudget()


def _public_primary_provider(provider):
    """Reuse only the configured Gemini primary, never the escalation/retry chain."""
    from friday.core.config import get_settings
    from friday.llm.gemini_provider import GeminiLLMProvider
    from friday.llm.escalation import EscalatingLLMProvider
    from friday.llm.fallback_chain_provider import ExhaustionFailoverProvider, FallbackChainLLMProvider
    primary=provider
    for _ in range(6):
        if isinstance(primary, EscalatingLLMProvider):primary=primary.own
        elif isinstance(primary, ExhaustionFailoverProvider):primary=primary.primary
        elif isinstance(primary, FallbackChainLLMProvider):primary=primary.providers[0]
        else:break
    if not isinstance(primary,GeminiLLMProvider) or primary.cost_mode!="free_first":
        raise RuntimeError("public model policy unavailable")
    settings=get_settings()
    configured=settings.gemini_model or settings.llm_model
    if settings.llm_provider.lower().strip()!="gemini" or primary.model!=configured:
        raise RuntimeError("configured public primary unavailable")
    # The existing credential policy selects one key internally. No key value,
    # pool, model or client is retained by this response-only path. With no pool
    # and zero retries, Gemini cannot rotate model/credential or escalate.
    return GeminiLLMProvider(
        api_key=primary._get_active_api_key(), credential_pool=None,
        model=configured, temperature=primary.temperature,
        max_tokens=min(primary.max_tokens,512), timeout=min(primary.timeout,8.0),
        max_retries=0, cost_mode=primary.cost_mode, thinking_level="low",
    )


def _invoke(fn,provider,*args,trusted_owner=False):
    if trusted_owner:
        return fn(provider,*args)
    _PUBLIC_BUDGET.reserve()
    return fn(_public_primary_provider(provider),*args)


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


async def reply_public_text(text: str, provider: Any, *, trusted_owner: bool = False) -> dict[str, Any]:
    if not isinstance(text,str) or not 1 <= len(text) <= 6000 or not text.strip():
        return public_refusal(reason="unavailable")
    if redact_secrets(text)!=text:
        return public_refusal(reason="sensitive")
    if provider is None:
        return public_refusal(reason="unavailable")
    try:
        slot=_OWNER_REPLY_SLOT if trusted_owner else _SLOT
        kind,answer=await slot.call(_invoke,_generate,provider,text,trusted_owner=trusted_owner,timeout=_DEADLINE)
    except Exception:
        return public_refusal(reason="unavailable")
    if kind=="owner_required":
        return public_refusal()
    return {"reply":answer,"metadata":{"success":True,"conversational":True,
             "response_only_public":True,"private_context":False,"tool_dispatch":False,
             "action_authorized":False,"automatic_retry":False,"public_disposition":"conversation"}}


async def reply_public_contact(text, turn, provider, *, trusted_owner=False):
    """Dynamic simple contact without entering the shared owner contact slot."""
    from friday.persona.contact import _generate as contact_generate, reply_contact
    answer=None
    if provider is not None:
        try:
            slot=_OWNER_REPLY_SLOT if trusted_owner else _SLOT
            answer=await slot.call(_invoke,contact_generate,provider,text,turn,
                                   trusted_owner=trusted_owner,timeout=1.8)
        except Exception:
            pass
    # Existing truthful local contact fallback; no model, no memory or queue.
    result=await reply_contact(text,turn,None,"there")
    if answer is not None:
        result["reply"]=answer
        result["metadata"]["greeting_source"]="model"
    result["metadata"].update(response_only_public=True,private_context=False)
    return result
