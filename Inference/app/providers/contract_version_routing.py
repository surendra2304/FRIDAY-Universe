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
import re, unicodedata, urllib.parse as _up
from typing import Any, Mapping, Optional, Sequence


class ProviderDown(Exception):
    """Fake provider failure signal for the offline fixture."""


def _credential_shaped(v):
    if type(v) is not str: return False
    try: v.encode("utf-8")
    except UnicodeEncodeError: return True
    skeleton = re.sub(r"[^a-z0-9]+", "", _up.unquote(unicodedata.normalize("NFKC", v)).casefold())
    if any(marker in skeleton for marker in ("sklive","sktest","ghp","gho","githubpat","apikey","password","passwd","accesstoken","authtoken","bearer","xoxb","xoxa","xoxp","eyj","token","secret","credential")): return True
    if skeleton in ("key","auth","pwd"): return True
    return not any(unicodedata.category(ch).startswith(("L","N")) for ch in v)

def _nonblank(value: Any) -> bool:
    if type(value) is not str or not value.strip() or len(value) > 4096:
        return False
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return value.isascii() and not _credential_shaped(value)


class Contract:
    """Registered response contract: identity plus required fields."""

    def __init__(self, contract_id: str, display_name: str,
                 required_fields: Sequence[str]) -> None:
        self.contract_id = contract_id
        self.display_name = display_name
        if isinstance(required_fields, (list, tuple)):
            self.required_fields = tuple(required_fields)[:100]
        else:
            self.required_fields = ()

    def is_valid(self) -> bool:
        return _nonblank(self.contract_id) \
            and _nonblank(self.display_name) \
            and bool(self.required_fields) \
            and all(_nonblank(field) for field in self.required_fields)

    def validates(self, payload: Any) -> bool:
        return type(payload) is dict and all(
            _nonblank(payload.get(field))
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
    if type(contract_id) is str:
        contract_id = contract_id.strip()

    def invalid() -> dict:
        return {"status": "invalid_request", "complete": False,
                "contract_id": contract_id if _nonblank(contract_id)
                else None,
                "provider": None, "attempted": []}

    if not _nonblank(prompt) or not isinstance(contract, Contract) \
            or not contract.is_valid() \
            or type(cache) is not dict \
            or isinstance(providers, (str, bytes)) or providers is None:
        return invalid()
    if not isinstance(providers, (list, tuple)):
        return invalid()
    provider_list = list(providers)[:100]
    if not provider_list or not all(
            isinstance(p, FakeProvider) and _nonblank(p.model_id)
            for p in provider_list):
        return invalid()

    # snapshot identity so mutation during complete() cannot rewrite it
    _cid = contract.contract_id.strip()
    _dname = contract.display_name.strip()
    attempted: list[str] = []
    saw_mismatch = False
    saw_error = False
    for provider in provider_list:
        _mid = provider.model_id.strip()
        attempted.append(_mid)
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
        cache[_cid] = {
            "contract_id": _cid,
            "display_name": _dname,
            "provider": _mid,
            "payload": copy.deepcopy(payload),
        }
        return {"status": "completed", "complete": True,
                "contract_id": _cid,
                "provider": _mid,
                "attempted": attempted,
                "payload": copy.deepcopy(payload)}
    if saw_mismatch:
        return {"status": "contract_mismatch", "complete": False,
                "contract_id": _cid, "provider": None,
                "attempted": attempted,
                "reason": "reply_valid_only_under_other_contract"}
    if saw_error:
        return {"status": "provider_error", "complete": False,
                "contract_id": _cid, "provider": None,
                "attempted": attempted}
    return {"status": "missing_fallback", "complete": False,
            "contract_id": _cid, "provider": None,
            "attempted": attempted}
