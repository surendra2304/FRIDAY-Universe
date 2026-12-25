"""Semantic planning of owner-authorized reads over FRIDAY's discovered specialists.

A model proposes a closed plan, never an execution permission. This planner
cannot create tasks, synthesize tools, change services, or accept endpoints
from the user/model. Its non-read disposition is not action authorization.
"""
from __future__ import annotations

import asyncio
import json
import re
from contextvars import ContextVar
from dataclasses import dataclass
from typing import Any

from friday.core.model_call_slot import ModelBusy, SingleModelCall

from friday.agent.specialist_read_contracts import (
    discover_read_capabilities,
    execute_discovered_read_plan,
    validate_read_plan,
    validated_explicit_fallback,
    validated_explicit_direct_plan,
    validated_signed_voice_plan,
    text_aggregate_scope_compatible,
    voice_aggregate_scope_compatible,
    signed_voice_named_peers,
    signed_voice_request_veto,
    signed_voice_scope_preflight,
    InvalidReadPlan,
)

# Set only by the authenticated HTTP ingress, reset at the end of its turn.
owner_specialist_read_authorized = ContextVar("owner_specialist_read_authorized", default=False)
_MODEL_PLAN_TIMEOUT_SECONDS = 10.0
_MODEL_SLOT = SingleModelCall("specialist-plan")


def names_discovered_specialist(request: str) -> bool:
    """Identity-only selector from the actual registered contracts.

    No question or intent patterns; the model decides read/action/conversation.
    Existing non-specialist conversational and local fast paths stay unchanged.
    """
    names = {x["capability_id"].split(".", 1)[0] for x in discover_read_capabilities()}
    return any(re.search(r"(?<![\\w])" + re.escape(name) + r"(?![\\w])", request, re.I) for name in names)


_SYSTEM = """You are the intent planner for FRIDAY's existing-result reads.
Use the user's meaning, not a fixed vocabulary or exact question wording.
You have a catalogue of read-only capabilities, not a list of actions.
Return only one JSON object: {"disposition":"read|action|conversation|clarify","operations":[]}.
For read, operations must be a nonempty list of {"capability_id":exact catalogue id,"arguments":{}}.
Choose only supported capabilities whose described evidence could answer the request.
Use explicit memory search terms only if the owner actually requested that search.
If the user requests any new task, change, trade, upload, scan, repair, or a mix of
read and change, return action with empty operations. Unsupported or ambiguous
requests for existing evidence return clarify with empty operations. Ordinary
conversation with no requested evidence returns conversation with empty operations.
Do not invent capability IDs, data, credentials, authorization, methods, or URLs.
Your output is only a proposal. Nothing here authorizes an action or a read."""

@dataclass(frozen=True)
class SpecialistReadDecision:
    disposition: str
    plan: dict[str, Any] | None = None
    reason: str = ""

    @property
    def has_valid_read(self) -> bool:
        return self.disposition == "read" and self.plan is not None


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON field")
        result[key] = value
    return result


def _invalid_constant(_value):
    raise ValueError("non-finite JSON constant")


def parse_model_plan(response: Any, *, allow_text_aggregate: bool = False, allow_voice_aggregate: bool = False) -> SpecialistReadDecision:
    """Validate the entire untrusted model response; never execute a partial plan."""
    if getattr(response, "tool_calls", None):
        return SpecialistReadDecision("clarify", reason="unexpected model tool call")
    content = getattr(response, "content", None)
    if not isinstance(content, str) or not content.strip() or len(content) > 16000:
        return SpecialistReadDecision("clarify", reason="missing or oversized model plan")
    try:
        obj = json.loads(content, object_pairs_hook=_unique_object, parse_constant=_invalid_constant)
        if not isinstance(obj, dict) or set(obj) != {"disposition", "operations"}:
            raise ValueError("invalid decision shape")
        disposition, operations = obj["disposition"], obj["operations"]
        if disposition not in ("read", "action", "conversation", "clarify"):
            raise ValueError("unknown disposition")
        if disposition != "read":
            if operations != []:
                raise ValueError("non-read plan proposed operations")
            return SpecialistReadDecision(disposition, reason="no read execution authorized")
        plan = {"operations": operations}
        validate_read_plan(plan, allow_text_aggregate=allow_text_aggregate,
                           allow_voice_aggregate=allow_voice_aggregate)
        return SpecialistReadDecision("read", plan)
    except (ValueError, TypeError, InvalidReadPlan):
        return SpecialistReadDecision("clarify", reason="invalid or unsupported plan")


class SpecialistSemanticPlanner:
    """Use the existing model provider's normal generation interface, tool-free."""

    def __init__(self, provider: Any):
        self.provider = provider

    def plan(self, request: str, *, owner_read_authorized: bool, allow_text_aggregate: bool = False, allow_voice_aggregate: bool = False) -> SpecialistReadDecision:
        # This trusted caller input is independent of the user's text/model answer.
        if owner_read_authorized is not True or (allow_voice_aggregate is True and allow_text_aggregate is True):
            return SpecialistReadDecision("denied", reason="owner read authorization missing or conflicting scope")
        if not isinstance(request, str) or not request.strip() or len(request) > 6000:
            return SpecialistReadDecision("clarify", reason="invalid request length")
        if allow_voice_aggregate is True and not signed_voice_scope_preflight(request):
            return SpecialistReadDecision("clarify", reason="explicit safe specialist identity required")
        if allow_text_aggregate is True and signed_voice_request_veto(request):
            return SpecialistReadDecision("clarify", reason="private evidence request is not safe")
        if self.provider is None:
            return SpecialistReadDecision("unavailable", reason="model provider unavailable")
        from friday.core.types import Message, Role
        from friday.security.scrubber import redact_secrets
        # Never forward recognized credentials to a provider just to classify intent.
        try:
            safe_request = redact_secrets(request)
            if safe_request != request:
                return SpecialistReadDecision("clarify", reason="sensitive request content")
            from friday.api.owner_read_session import owner_text_read_authorized
            scoped_text = allow_text_aggregate is True and owner_text_read_authorized.get() is True
            scoped_voice = allow_voice_aggregate is True
            catalogue = discover_read_capabilities(allow_text_aggregate=scoped_text, allow_voice_aggregate=scoped_voice)
            prompt = _SYSTEM
            if scoped_voice:
                names = signed_voice_named_peers(request)
                catalogue = [entry for entry in catalogue if entry["capability_id"].split(".",1)[0] in names
                             and (len(names)==1 or entry["capability_id"]!="stratex.stored_aggregate")]
                prompt += ("\nFor a signed specialist read, the explicitly named registered peer set is "
                           + json.dumps(sorted(names)) + ". Choose exactly one applicable typed operation per named peer. "
                           "Do not infer an unmentioned peer. If any named scope or explicit lexical memory term "
                           "is unsupported or ambiguous, clarify with no operations.")
            if scoped_text or scoped_voice:
                evidence_channel = "signed owner voice" if scoped_voice else "verified owner text"
                prompt += (f"\nFor this {evidence_channel} evidence turn, choose stratex.stored_aggregate only "
                           "for explicitly named Stratex headline balance/equity; clarify if the peer identity is missing. It is a single-operation "
                           "local receipt, not an attested demo wallet, positions, currency, P&L, live venue result or "
                           "reconciliation. For explicitly scoped demo wallet/positions use the separate demo_snapshot "
                           "capability. If the requested evidence is unsupported, mixed or ambiguous, clarify rather "
                           "than substitute an aggregate. Never request a trade or other action.")
            response = self.provider.generate(
                [
                    Message(role=Role.SYSTEM, content=prompt + "\n\nCatalogue:\n" + json.dumps(catalogue, ensure_ascii=False)),
                    Message(role=Role.USER, content=safe_request),
                ],
                tools=[],
            )
        except Exception:
            return SpecialistReadDecision("unavailable", reason="model planning unavailable")
        decision = parse_model_plan(response, allow_text_aggregate=scoped_text, allow_voice_aggregate=scoped_voice)
        if scoped_voice and decision.has_valid_read and not voice_aggregate_scope_compatible(request, decision.plan):
            return SpecialistReadDecision("clarify", reason="named specialist or evidence scope incompatible")
        return decision

    async def plan_and_read(self, fleet: Any, request: str, *, owner_read_authorized: bool, trusted_voice_read: bool = False, trusted_text_aggregate: bool = False) -> dict[str, Any]:
        """Read only if the plan validates and the trusted caller authorizes it.

        Non-read/ambiguous/missing model plans return an explicit disposition;
        callers must not interpret them as a generic task dispatch instruction.
        """
        from friday.api.owner_read_session import owner_text_read_authorized
        scoped_text = (trusted_text_aggregate is True and owner_text_read_authorized.get() is True
                       and trusted_voice_read is not True)
        if owner_read_authorized is not True or (trusted_text_aggregate is True and not scoped_text):
            decision = SpecialistReadDecision("denied", reason="owner read authorization missing")
        elif trusted_voice_read is True and not signed_voice_scope_preflight(request):
            decision = SpecialistReadDecision("clarify", reason="explicit safe specialist identity required")
        elif scoped_text and signed_voice_request_veto(request):
            decision = SpecialistReadDecision("clarify", reason="private evidence request is not safe")
        else:
            # Only a single explicit, typed evidence contract can skip
            # intent inference. It still passes the same authenticated
            # typed executor and GET provenance checks.
            try:
                direct = (validated_signed_voice_plan(request) if trusted_voice_read is True else
                          validated_explicit_direct_plan(request))
            except Exception:
                direct = None
            if direct is not None and (
                    (trusted_voice_read is True and not voice_aggregate_scope_compatible(request,direct))
                    or (scoped_text and not text_aggregate_scope_compatible(request,direct))):
                return {
                    "reply": "The requested evidence scope is incompatible or ambiguous. No specialist task was dispatched.",
                    "metadata": {"success": False, "read_only": True, "semantic_disposition": "clarify",
                                 "action_authorized": False, "plan_validated": False,
                                 "automatic_retry": False, "agent_results": {}},
                }
            if direct is not None:
                result = await execute_discovered_read_plan(
                    fleet, direct, owner_read_authorized=True,
                    **({"allow_voice_aggregate": True} if trusted_voice_read is True else {}),
                )
                metadata = result.get("metadata") or {}
                return {**result, "metadata": {
                    **metadata, "semantic_disposition": "read",
                    "planning_source": ("validated_signed_voice_read" if trusted_voice_read is True else
                                        "validated_explicit_direct_read"),
                    "semantic_planning_attempted": False,
                    "action_authorized": False, "automatic_retry": False,
                }}
            try:
                decision = await _MODEL_SLOT.call(
                    self.plan, request, owner_read_authorized=True, timeout=_MODEL_PLAN_TIMEOUT_SECONDS,
                    **({"allow_text_aggregate": True} if scoped_text else {}),
                    **({"allow_voice_aggregate": True} if trusted_voice_read is True else {}),
                )
            except (asyncio.TimeoutError, ModelBusy):
                decision = SpecialistReadDecision("unavailable", reason="model planning deadline")
        fallback = None
        if decision.disposition == "unavailable" and owner_read_authorized is True:
            try:
                fallback = validated_explicit_fallback(request)
            except Exception:
                # The local resolver is bounded and must not turn an
                # unavailable model into an unverified read or action.
                fallback = None
        if (scoped_text or trusted_voice_read is True) and fallback is not None and any(
                op.get("capability_id") == "stratex.demo_snapshot" for op in fallback.get("operations", [])):
            # An unqualified aggregate may not silently become a strict demo
            # snapshot on model outage. Explicit typed demo direct reads were
            # already handled by their unchanged direct contract above.
            fallback = None
        if trusted_voice_read is True and fallback is not None and not voice_aggregate_scope_compatible(request, fallback):
            fallback = None
        if scoped_text and fallback is not None and not text_aggregate_scope_compatible(request,fallback):
            fallback = None
        if fallback is not None:
            result = await execute_discovered_read_plan(
                fleet, fallback, owner_read_authorized=True,
            )
            metadata = result.get("metadata") or {}
            return {**result, "metadata": {
                **metadata, "semantic_disposition": "read",
                "planning_source": "validated_explicit_read_fallback",
                "semantic_planning_unavailable": True,
                "action_authorized": False, "automatic_retry": False,
            }}
        if scoped_text and decision.has_valid_read and not text_aggregate_scope_compatible(request, decision.plan):
            decision = SpecialistReadDecision("clarify", reason="aggregate evidence scope incompatible")
        if trusted_voice_read is True and decision.has_valid_read and not voice_aggregate_scope_compatible(request, decision.plan):
            decision = SpecialistReadDecision("clarify", reason="named specialist or evidence scope incompatible")
        if decision.has_valid_read:
            result = await execute_discovered_read_plan(
                fleet, decision.plan, owner_read_authorized=owner_read_authorized,
                **({"allow_text_aggregate": True} if scoped_text else {}),
                **({"allow_voice_aggregate": True} if trusted_voice_read is True else {}),
            )
            metadata = result.get("metadata") or {}
            return {**result, "metadata": {**metadata, "semantic_disposition": "read", "action_authorized": False}}
        return {
            "reply": {
                "action": "This request needs a separate action plan and authorization; no task was dispatched.",
                "conversation": "No specialist read is required for this request.",
                "clarify": "I could not identify a supported, unambiguous read. No specialist task was dispatched.",
                "denied": "Owner authorization is required for specialist evidence reads.",
                "unavailable": "Semantic planning is unavailable. No specialist task was dispatched.",
            }[decision.disposition],
            "metadata": {
                "success": False, "read_only": True,
                "semantic_disposition": decision.disposition, "action_authorized": False,
                "plan_validated": False, "automatic_retry": False, "agent_results": {},
            },
        }
