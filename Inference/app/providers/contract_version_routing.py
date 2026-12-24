"""UTP-213: hold requested response contract version stable across fallback.

Offline fixture only; no production providers or credentials. Two
registered contract versions share a display name but require different
payload fields. A response is complete only if it validates against the
originally requested contract identity; routing continues past a
wrong-contract reply to later providers, and a typed mismatch is
returned only when no provider validates. Malformed inputs are typed
invalid_request/provider_error, never raised. Matching cache evidence
carries the same contract identity, is copy-isolated from receipts,
and the successful fallback provider is named.
"""

from __future__ import annotations

import copy
from typing import Any, Mapping, Optional, Sequence


class ProviderDown(Exception):
    """Fake provider failure signal for the offline fixture."""


def _nonblank(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


class Contract:
    """Registered response contract: identity plus required fields."""

    def __init__(self, contract_id: str, display_name: str,
                 required_fields: Sequence[str]) -> None:
        self.contract_id = contract_id
        self.display_name = display_name
        if isinstance(required_fields, (str, bytes)) \
                or required_fields is None:
            self.required_fields = ()
        else:
            try:
                self.required_fields = tuple(required_fields)
            except TypeError:
                self.required_fields = ()

    def is_valid(self) -> bool:
        return _nonblank(self.contract_id) \
            and _nonblank(self.display_name) \
            and bool(self.required_fields) \
            and all(_nonblank(field) for field in self.required_fields)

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
    providers: Any,
    cache: Any,
) -> dict:
    """Route in preference order; only requested-contract replies complete."""
    contract_id = getattr(contract, "contract_id", None)

    def invalid() -> dict:
        return {"status": "invalid_request", "complete": False,
                "contract_id": contract_id if _nonblank(contract_id)
                else None,
                "provider": None, "attempted": []}

    if not _nonblank(prompt) or not isinstance(contract, Contract) \
            or not contract.is_valid() \
            or not isinstance(cache, dict) \
            or isinstance(providers, (str, bytes)) or providers is None:
        return invalid()
    try:
        provider_list = list(providers)
    except TypeError:
        return invalid()
    if not provider_list or not all(
            isinstance(p, FakeProvider) and _nonblank(p.model_id)
            for p in provider_list):
        return invalid()

    attempted: list[str] = []
    saw_mismatch = False
    saw_error = False
    for provider in provider_list:
        attempted.append(provider.model_id)
        try:
            payload = provider.complete(prompt)
        except ProviderDown:
            continue
        except Exception:
            saw_error = True
            continue
        if not contract.validates(payload):
            # Wrong-contract reply: keep routing; a later provider may
            # still validate against the requested contract.
            saw_mismatch = True
            continue
        cache[contract.contract_id] = {
            "contract_id": contract.contract_id,
            "display_name": contract.display_name,
            "provider": provider.model_id,
            "payload": copy.deepcopy(payload),
        }
        return {"status": "completed", "complete": True,
                "contract_id": contract.contract_id,
                "provider": provider.model_id,
                "attempted": attempted,
                "payload": copy.deepcopy(payload)}
    if saw_mismatch:
        return {"status": "contract_mismatch", "complete": False,
                "contract_id": contract.contract_id, "provider": None,
                "attempted": attempted,
                "reason": "reply_valid_only_under_other_contract"}
    if saw_error:
        return {"status": "provider_error", "complete": False,
                "contract_id": contract.contract_id, "provider": None,
                "attempted": attempted}
    return {"status": "missing_fallback", "complete": False,
            "contract_id": contract.contract_id, "provider": None,
            "attempted": attempted}
