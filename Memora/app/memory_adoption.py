"""UTP-068: show an authorized agent actually adopts a shared memory.

Adoption means downstream use with a consumer receipt referencing the
exact retrieved item — a search hit alone is not adoption. Private
records and records not shared with the requesting agent are invisible
(decoys never surface); a removed/absent fact yields missing_evidence,
never an invented value.

Identity semantics (stated): memory_id, owner, key and agent identities
are exact strings, stripped and NFKC-canonicalised, case-sensitive,
bounded, and free of surrogate/control/format characters. Shadow
spellings (padding, NFD vs NFC, fullwidth) are the same identity.

Precedence for one key (stated): the requesting agent's own records
first (PRIVATE, then SHARED, then UNIVERSAL), then a SHARED grant to
the agent, then UNIVERSAL. Within one tier the earliest inserted
record wins. So an owner adopts their own private record over a
SHARED grant for the same key, a grantee adopts the SHARED record
over UNIVERSAL, and everyone else sees missing_evidence.

Removal is owner-checked: ``remove(memory_id, owner=...)`` (alias
``requester=...``) strips/canonicalises the identity, refuses invalid
identities with a typed ``ValueError`` that never echoes caller text,
refuses a non-owner with ``AdoptionPermissionError``, returns
``False`` for an absent record and ``True`` when a record was removed.
"""
from __future__ import annotations

import math
import re
import types
import unicodedata
from urllib.parse import unquote
from typing import Any

_MAX_IDENTITY = 256
_MAX_AGENTS = 256
_MAX_RECORDS = 10_000
_MAX_VALUE_STRING = 65_536
_MAX_VALUE_NODES = 10_000
_MAX_VALUE_DEPTH = 32
_SCOPES = ("PRIVATE", "SHARED", "UNIVERSAL")

# Credential-shaped text is refused whole and never echoed. Token-boundary
# aware: benign identities such as "secretary-1", "tokenizer-1",
# "token-1", "api-key-1" and "password-1" are not credentials.
_CREDENTIAL_PATTERNS = (
    re.compile(r"\bsk-[A-Za-z0-9_-]{8,}"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{8,}"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{8,}"),
    re.compile(r"\bAKIA[A-Z0-9]{12,}"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{8,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._-]{8,}"),
    re.compile(r"(?i)\b(?:api[_-]?key|access[_-]?token|auth[_-]?token|"
               r"client[_-]?secret|password|passwd|secret)\s*[:=]\s*\S+"),
)


class AdoptionPermissionError(PermissionError, ValueError):
    """A non-owner attempted to remove a memory record."""


def _folded(text: str) -> str:
    return unicodedata.normalize("NFKC", text)


def _credential_shaped(text: str) -> bool:
    folded = _folded(text)
    # Separator- and percent-encoded credential assignments must not
    # slip past: s.e.c.r.e.t=, %73ecret= and %2573ecret= are refused,
    # while benign secretary-1 / tokenizer-1 / token-1 keep working
    # (no assignment marker, no compact credential compound).
    variants = [folded]
    current = folded
    for _ in range(3):
        decoded = unquote(current)
        if decoded == current:
            break
        variants.append(decoded)
        current = decoded
    for variant in variants:
        if any(pattern.search(variant) for pattern in _CREDENTIAL_PATTERNS):
            return True
        compact = re.sub(r"[^A-Za-z0-9:=]", "", variant)
        if re.search(
                r"(?i)(?:apikey|accesstoken|authtoken|clientsecret|"
                r"password|passwd|secret|privatekey)\s*[:=]\S", compact):
            return True
    return False


def _clean_identity(value: Any) -> str | None:
    """Canonical identity or None; never invokes caller code."""
    if type(value) is not str:
        return None
    cleaned = _folded(value).strip()
    if not cleaned or len(cleaned) > _MAX_IDENTITY:
        return None
    try:
        cleaned.encode("utf-8")
    except UnicodeEncodeError:
        return None
    if any(unicodedata.category(ch) in ("Cc", "Cf", "Cs") for ch in cleaned):
        return None
    if all(unicodedata.combining(ch) for ch in cleaned):
        return None
    if _credential_shaped(cleaned):
        return None
    return cleaned


def _clean_value(value: Any, depth: int = 0, budget: list[int] | None = None) -> Any:
    """Validate and hand-copy a bounded JSON-like value.

    Exact types only, so hostile subclasses/deepcopy hooks never run.
    Raises ValueError (never echoing caller text) on anything else.
    """
    if budget is None:
        budget = [_MAX_VALUE_NODES]
    budget[0] -= 1
    if budget[0] < 0 or depth > _MAX_VALUE_DEPTH:
        raise ValueError("value is too large")
    kind = type(value)
    if value is None or kind is bool:
        return value
    if kind is int:
        if abs(value) > 10**18:
            raise ValueError("value number is out of range")
        return value
    if kind is float:
        if not math.isfinite(value):
            raise ValueError("value number must be finite")
        return value
    if kind is str:
        if len(value) > _MAX_VALUE_STRING:
            raise ValueError("value string is too large")
        try:
            value.encode("utf-8")
        except UnicodeEncodeError:
            raise ValueError("value string is not valid text") from None
        if any(unicodedata.category(ch) in ("Cf", "Cs")
               or (unicodedata.category(ch) == "Cc" and ch not in "\n\t\r")
               for ch in value):
            raise ValueError("value string is not valid text")
        if _credential_shaped(value):
            raise ValueError("value must not carry credentials")
        return value
    if kind in (list, tuple):
        if len(value) > _MAX_VALUE_NODES:
            raise ValueError("value is too large")
        copied = [_clean_value(item, depth + 1, budget) for item in value]
        return copied if kind is list else tuple(copied)
    if kind is dict:
        if len(value) > _MAX_VALUE_NODES:
            raise ValueError("value is too large")
        copied_dict: dict[str, Any] = {}
        for raw_key, item in value.items():
            key = _clean_identity(raw_key)
            if key is None or key in copied_dict:
                raise ValueError("value keys must be bounded clean strings")
            copied_dict[key] = _clean_value(item, depth + 1, budget)
        return copied_dict
    raise ValueError("value must be bounded JSON-like data")


def _validated_agents(allowed_agents: Any) -> frozenset[str]:
    if allowed_agents is None:
        return frozenset()
    kind = type(allowed_agents)
    if kind in (str, bytes, dict) or kind not in (
            set, frozenset, list, tuple, types.GeneratorType):
        raise ValueError("allowed_agents must be a collection of strings")
    agents: set[str] = set()
    pulls = 0
    try:
        for entry in allowed_agents:
            pulls += 1
            # Bound total pulls, not just distinct agents: an infinite
            # duplicate generator must terminate with a typed refusal
            # instead of hanging put().
            if pulls > _MAX_AGENTS * 16 or len(agents) >= _MAX_AGENTS \
                    and _clean_identity(entry) not in agents:
                raise ValueError("allowed_agents is too large")
            cleaned = _clean_identity(entry)
            if cleaned is None:
                raise ValueError("allowed_agents must be non-blank strings")
            agents.add(cleaned)
    except ValueError:
        raise
    except Exception:
        raise ValueError("allowed_agents could not be read") from None
    # BaseException from a generator (KeyboardInterrupt/SystemExit)
    # propagates unchanged; validation runs before any record is
    # stored, so the store is left exactly as it was.
    return frozenset(agents)


class MemoryAdoptionStore:
    def __init__(self) -> None:
        self.__records: dict[str, dict[str, Any]] = {}
        self.__sequence = 0

    def _records(self) -> dict[str, dict[str, Any]]:
        """Re-validate state on every use; tampered state fails closed."""
        records = self.__records
        if type(records) is not dict or len(records) > _MAX_RECORDS:
            raise ValueError("store state is invalid")
        for memory_id, record in records.items():
            if type(record) is not dict or _clean_identity(memory_id) != memory_id:
                raise ValueError("store state is invalid")
            if (record.get("memory_id") != memory_id
                    or _clean_identity(record.get("owner")) != record.get("owner")
                    or _clean_identity(record.get("key")) != record.get("key")
                    or record.get("scope") not in _SCOPES
                    or type(record.get("allowed_agents")) is not frozenset
                    or type(record.get("sequence")) is not int):
                raise ValueError("store state is invalid")
            _clean_value(record.get("value"))
        return records

    def put(self, memory_id: str, *, owner: str, scope: str, key: str,
            value: Any, allowed_agents: Any = None) -> None:
        clean_id = _clean_identity(memory_id)
        clean_owner = _clean_identity(owner)
        clean_key = _clean_identity(key)
        clean_scope = (_folded(scope).strip().upper()
                       if type(scope) is str else None)
        if (clean_id is None or clean_owner is None or clean_key is None
                or clean_scope not in _SCOPES):
            raise ValueError("invalid memory record")
        agents = _validated_agents(allowed_agents)
        clean_value = _clean_value(value)
        records = self._records()
        if clean_id in records:
            raise ValueError("memory_id already exists")
        if len(records) >= _MAX_RECORDS:
            raise ValueError("store is full")
        self.__sequence += 1
        records[clean_id] = {
            "memory_id": clean_id, "owner": clean_owner,
            "scope": clean_scope, "key": clean_key, "value": clean_value,
            # Grants only apply to SHARED; validated above, then ignored
            # for PRIVATE/UNIVERSAL exactly as before.
            "allowed_agents": agents if clean_scope == "SHARED" else frozenset(),
            "sequence": self.__sequence}

    def remove(self, memory_id: str, *, owner: str | None = None,
               requester: str | None = None) -> bool:
        clean_id = _clean_identity(memory_id)
        if clean_id is None:
            raise ValueError("memory_id must be a bounded clean string")
        if owner is not None and requester is not None:
            clean_owner = _clean_identity(owner)
            clean_requester = _clean_identity(requester)
            if clean_owner is None or clean_owner != clean_requester:
                raise ValueError("owner and requester must agree")
            actor = clean_owner
        else:
            actor = _clean_identity(owner if owner is not None else requester)
        if actor is None:
            raise ValueError("removal requires the record owner")
        records = self._records()
        record = records.get(clean_id)
        if record is None:
            return False
        if record["owner"] != actor:
            raise AdoptionPermissionError(
                "only the record owner may remove it")
        del records[clean_id]
        return True

    def adopt(self, *, agent_id: str, key: str) -> dict[str, Any]:
        clean_agent = _clean_identity(agent_id)
        clean_key = _clean_identity(key)
        if clean_agent is None or clean_key is None:
            return {"status": "missing_evidence", "value": None,
                    "receipt": {"consumer": clean_agent, "key": clean_key,
                                "memory_id": None}}

        def tier(record: dict[str, Any]) -> int | None:
            if record["owner"] == clean_agent:
                return _SCOPES.index(record["scope"])
            if (record["scope"] == "SHARED"
                    and clean_agent in record["allowed_agents"]):
                return 3
            if record["scope"] == "UNIVERSAL":
                return 4
            return None

        candidates = []
        for record in self._records().values():
            if record["key"] != clean_key:
                continue
            record_tier = tier(record)
            if record_tier is not None:
                candidates.append((record_tier, record["sequence"], record))
        if not candidates:
            return {"status": "missing_evidence", "value": None,
                    "receipt": {"consumer": clean_agent, "key": clean_key,
                                "memory_id": None}}
        candidates.sort(key=lambda item: (item[0], item[1]))
        record = candidates[0][2]
        return {
            "status": "adopted",
            "value": _clean_value(record["value"]),
            "receipt": {"memory_id": record["memory_id"],
                        "consumer": clean_agent, "key": clean_key,
                        "scope": record["scope"]},
        }
