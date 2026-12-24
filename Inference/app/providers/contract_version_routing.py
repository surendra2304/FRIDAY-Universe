"""UTP-213: hold requested response contract version stable across fallback.

Offline fixture only; no production providers or credentials. Two
registered contract versions share a display name but require different
payload fields. A response is complete only if it validates against the
originally requested contract identity; a fallback reply valid only
under another version is a typed mismatch, never cached and never
labeled complete. Matching cache evidence carries the same contract
identity, and the successful fallback provider is named.
"""

from __future__ import annotations

from typing import Any, Mapping, Optional, Sequence


class ProviderDown(Exception):
    """Fake provider failure signal for the offline fixture."""


class Contract:
    """Registered response contract: identity plus required fields."""

    def __init__(self, contract_id: str, display_name: str,
                 required_fields: Sequence[str]) -> None:
        self.contract_id = contract_id
        self.display_name = display_name
        self.required_fields = tuple(required_fields)

    def validates(self, payload: Any) -> bool:
        return isinstance(payload, Mapping) and all(
            isinstance(payload.get(field), str) and payload[field].strip()
            for field in self.required_fields)


class FakeProvider:
    """Deterministic provider double recording every call."""

    def __init__(self, model_id: str, payload: Optional[dict] = None,
                 *, down: bool = False) -> None:
        self.model_id = model_id
        self.payload = payload
        self.down = down
        self.calls: list[str] = []

    def complete(self, prompt: str) -> dict:
        self.calls.append(prompt)
        if self.down:
            raise ProviderDown(self.model_id)
        return dict(self.payload or {})


def route_with_contract(
    prompt: Any,
    *,
    contract: Any,
    providers: Sequence[FakeProvider],
    cache: dict,
) -> dict:
    """Route in preference order; only requested-contract replies complete."""
    if not isinstance(prompt, str) or not prompt.strip() \
            or not isinstance(contract, Contract):
        return {"status": "invalid_request", "complete": False,
                "contract_id": getattr(contract, "contract_id", None),
                "provider": None, "attempted": []}
    attempted: list[str] = []
    for provider in providers:
        attempted.append(provider.model_id)
        try:
            payload = provider.complete(prompt)
        except ProviderDown:
            continue
        if not contract.validates(payload):
            return {"status": "contract_mismatch", "complete": False,
                    "contract_id": contract.contract_id,
                    "provider": provider.model_id,
                    "attempted": attempted,
                    "reason": "reply_valid_only_under_other_contract"}
        cache[contract.contract_id] = {
            "contract_id": contract.contract_id,
            "display_name": contract.display_name,
            "provider": provider.model_id,
            "payload": payload,
        }
        return {"status": "completed", "complete": True,
                "contract_id": contract.contract_id,
                "provider": provider.model_id,
                "attempted": attempted, "payload": payload}
    return {"status": "missing_fallback", "complete": False,
            "contract_id": contract.contract_id, "provider": None,
            "attempted": attempted}
