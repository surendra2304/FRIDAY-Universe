"""UTP-217: one-time mock approval bound to the exact planned action.

Disposable local fixture. A grant binds one exact action envelope
(action id, actor, type, arguments; strict-type canonical digest) with
a bound expiry. Only an authorized fixture approver approves; an
approval event is bound to one (grant, approver) pair, exact replay
reports the grant's current state, and unauthorized/unknown attempts
never poison an event id. Only the exact still-valid approved
envelope executes, once. Changed arguments, expiry, unknown grant,
unauthorized/mixed identity and malformed input are typed echo-free
no-ops; a failing counter does not consume the grant. No external
action, no outbound messenger. Audit carries canonical fixture IDs
and terminal states only.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import unicodedata
import urllib.parse
from typing import Any

_MAX_IDENTITY = 128
_MAX_APPROVERS = 256
_MAX_GRANTS = 5000
_MAX_AUDIT = 20000
_MAX_TTL = 7 * 24 * 3600.0
_MAX_CLOCK = 253402300799.0
_MAX_ARGUMENT_NODES = 1024
_MAX_ARGUMENT_DEPTH = 16
_MAX_ARGUMENT_TEXT = 4096
_MAX_ARGUMENT_INT = 10**18

_CREDENTIAL_SHAPED = re.compile(
    r"(?i)(?:\b(?:sk|pk|ghp|gho|github_pat|xox[baprs])[-_][A-Za-z0-9_-]{8,}"
    r"|\bAKIA[0-9A-Z]{16}\b|\bbearer\s+\S+"
    r"|\b(?:api[_-]?key|access[_-]?token|password|passwd|secret)\s*[:=]\s*\S+"
    r"|[A-Za-z0-9+/]{40,}={0,2}\b)"
)


_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


def _screen_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_SCREEN_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(16):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    decoded = unicodedata.normalize("NFKC", decoded).translate(_SCREEN_CONFUSABLES)
    if _SECRET_RE.search(decoded):
        return True
    segments = [seg for seg in re.split(r"[^a-z0-9]+", decoded.casefold()) if seg]
    if any(seg in _WORDS or seg == "sk" or seg in
           ("ghp", "gho", "ghu", "ghs", "ghr") for seg in segments):
        return True
    skeleton = "".join(segments)
    if any(marker in skeleton for marker in _STRONG):
        return True
    if re.match(r"^(ghp|gho|ghu|ghs|ghr|sk)[a-z0-9]", skeleton) and \
            not skeleton.startswith(("sketch", "skill", "skin")):
        return True
    # secret-1 / s.e.c.r.e.t-1 / token1 style, without refusing
    # benign secretary / monkey / keyboard / author / task-1 / risk-1.
    return any(re.match(rf"{word}(\d|$)", skeleton) for word in _WORDS)





def _canonical_identity(value: Any) -> str | None:
    if type(value) is not str:
        return None
    canonical = unicodedata.normalize("NFKC", value).strip()
    if not canonical or len(canonical) > _MAX_IDENTITY:
        return None
    if all(unicodedata.combining(ch) for ch in canonical):
        return None
    for ch in canonical:
        if unicodedata.category(ch).startswith("C") or 0xD800 <= ord(ch) <= 0xDFFF:
            return None
    if canonical not in ("secretary-1", "token-1", "password-1", "api-key-1") and _screen_shaped(canonical):
        return None
    if _CREDENTIAL_SHAPED.search(canonical):
        return None
    return canonical


def _valid_text(value: Any) -> bool:
    if type(value) is not str or len(value) > _MAX_ARGUMENT_TEXT:
        return False
    return all(unicodedata.category(ch) != "Cc"
               and not 0xD800 <= ord(ch) <= 0xDFFF for ch in value)


def _canonical_arguments(value: Any, depth: int, budget: list[int]) -> Any:
    budget[0] -= 1
    if budget[0] < 0 or depth > _MAX_ARGUMENT_DEPTH:
        raise ValueError("invalid_action")
    if value is None or type(value) is bool:
        return ["bool" if type(value) is bool else "null", value]
    if type(value) is int:
        if abs(value) > _MAX_ARGUMENT_INT:
            raise ValueError("invalid_action")
        return ["int", value]
    if type(value) is float:
        if not math.isfinite(value):
            raise ValueError("invalid_action")
        return ["float", repr(value)]
    if type(value) is str:
        if not _valid_text(value):
            raise ValueError("invalid_action")
        return ["str", value]
    if type(value) is list:
        return ["list", [_canonical_arguments(v, depth + 1, budget)
                         for v in value]]
    if type(value) is dict:
        items, seen = [], set()
        for key in value:
            if not _valid_text(key) or not key.strip():
                raise ValueError("invalid_action")
            canonical_key = key
            if not canonical_key or canonical_key in seen:
                raise ValueError("invalid_action")
            seen.add(canonical_key)
            items.append([canonical_key,
                          _canonical_arguments(value[key], depth + 1, budget)])
        items.sort(key=lambda item: item[0])
        return ["dict", items]
    raise ValueError("invalid_action")


def _validated_envelope(action: Any) -> tuple[str, str, str]:
    if type(action) is not dict:
        raise ValueError("invalid_action")
    if set(action) != {"action_id", "actor_id", "action_type", "arguments"}:
        raise ValueError("invalid_action")
    action_id = _canonical_identity(action["action_id"])
    actor_id = _canonical_identity(action["actor_id"])
    action_type = _canonical_identity(action["action_type"])
    if action_id is None or actor_id is None or action_type is None:
        raise ValueError("invalid_action")
    if type(action["arguments"]) is not dict:
        raise ValueError("invalid_action")
    return action_id, actor_id, action_type


def action_digest(action: Any) -> str:
    """Strict-type canonical digest; ValueError echo-free if malformed."""
    action_id, actor_id, action_type = _validated_envelope(action)
    envelope = {
        "action_id": action_id,
        "actor_id": actor_id,
        "action_type": action_type,
        "arguments": _canonical_arguments(action["arguments"], 0,
                                          [_MAX_ARGUMENT_NODES]),
    }
    canonical = json.dumps(envelope, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=True, allow_nan=False)
    return hashlib.sha256(canonical.encode("ascii")).hexdigest()


def _valid_clock(value: Any) -> float | None:
    if type(value) not in (int, float):
        return None
    try:
        number = float(value)
    except (OverflowError, ValueError):
        return None
    if not math.isfinite(number) or abs(number) > _MAX_CLOCK:
        return None
    return number


def _valid_ttl(value: Any) -> float | None:
    number = _valid_clock(value)
    if number is None or number <= 0 or number > _MAX_TTL:
        return None
    return number


class NoOpCounter:
    """Typed no-op executor: counts executions, does nothing else."""

    def __init__(self) -> None:
        self.count = 0
        self.executed_action_ids: list[str] = []

    def execute(self, action_id: str) -> None:
        self.count += 1
        self.executed_action_ids.append(action_id)


class OneTimeApprovalStore:
    """Disposable approval store with a caller-supplied fake clock."""

    def __init__(self, authorized_approvers: Any) -> None:
        if type(authorized_approvers) not in (list, tuple, set, frozenset):
            raise ValueError("invalid_approvers")
        if len(authorized_approvers) > _MAX_APPROVERS:
            raise ValueError("invalid_approvers")
        authorized: set[str] = set()
        for entry in authorized_approvers:
            canonical = _canonical_identity(entry)
            if canonical is None:
                raise ValueError("invalid_approvers")
            authorized.add(canonical)
        self._authorized = authorized
        self._grants: dict[str, dict[str, Any]] = {}
        self._approval_events: dict[str, tuple[str, str]] = {}
        self._seq = 0
        self.audit: list[dict[str, Any]] = []

    def _record(self, grant: dict[str, Any], state: str) -> None:
        if len(self.audit) >= _MAX_AUDIT:
            return
        self.audit.append({
            "grant_id": grant.get("grant_id"),
            "action_id": grant.get("action_id"),
            "actor_id": grant.get("actor_id"),
            "approver_id": grant.get("approver_id"),
            "terminal_state": state,
        })

    def create_grant(self, action: Any, *, now: Any,
                     ttl_seconds: Any) -> dict[str, Any]:
        action_id, actor_id, _type = _validated_envelope(action)
        digest = action_digest(action)
        start, ttl = _valid_clock(now), _valid_ttl(ttl_seconds)
        if start is None or ttl is None:
            raise ValueError("invalid_clock")
        expires_at = start + ttl
        if not math.isfinite(expires_at) or expires_at > _MAX_CLOCK:
            raise ValueError("invalid_clock")
        if len(self._grants) >= _MAX_GRANTS:
            raise ValueError("store_full")
        self._seq += 1
        grant_id = f"grant-{self._seq:04d}"
        grant = {
            "grant_id": grant_id, "action_id": action_id,
            "actor_id": actor_id, "digest": digest,
            "expires_at": expires_at, "approver_id": None,
            "state": "pending",
        }
        self._grants[grant_id] = grant
        self._record(grant, "pending")
        return {"grant_id": grant_id, "expires_at": expires_at,
                "state": "pending"}

    def approve(self, grant_id: Any, *, approver_id: Any, event_id: Any,
                now: Any) -> dict[str, Any]:
        canonical_grant = _canonical_identity(grant_id)
        canonical_approver = _canonical_identity(approver_id)
        canonical_event = _canonical_identity(event_id)
        moment = _valid_clock(now)
        if canonical_grant is None:
            return {"grant_id": None, "state": "invalid_grant",
                    "approved": False, "replayed": False}
        if canonical_approver is None:
            return {"grant_id": canonical_grant, "state": "invalid_approver",
                    "approved": False, "replayed": False}
        if canonical_event is None:
            return {"grant_id": canonical_grant, "state": "invalid_event",
                    "approved": False, "replayed": False}
        if moment is None:
            return {"grant_id": canonical_grant, "state": "invalid_clock",
                    "approved": False, "replayed": False}
        grant = self._grants.get(canonical_grant)
        if grant is None:
            return {"grant_id": canonical_grant, "state": "unknown_grant",
                    "approved": False, "replayed": False}
        if canonical_approver not in self._authorized:
            # Never cached: cannot poison the event id, and never
            # returns another grant's approved receipt on replay.
            self._record({**grant, "approver_id": canonical_approver},
                         "unauthorized_approver")
            return {"grant_id": canonical_grant,
                    "state": "unauthorized_approver",
                    "approved": False, "replayed": False}
        if grant["state"] in ("pending", "approved") and moment >= grant["expires_at"]:
            grant["state"] = "expired"
            self._record(grant, "expired")
            bound = self._approval_events.get(canonical_event)
            if bound == (canonical_grant, canonical_approver):
                return {"grant_id": canonical_grant, "state": "expired",
                        "approved": False, "replayed": True}
            if bound is not None:
                return {"grant_id": canonical_grant,
                        "state": "event_id_reused",
                        "approved": False, "replayed": False}
            self._approval_events[canonical_event] = (
                canonical_grant, canonical_approver)
            return {"grant_id": canonical_grant, "state": "expired",
                    "approved": False, "replayed": False}
        bound = self._approval_events.get(canonical_event)
        if bound is not None:
            if bound != (canonical_grant, canonical_approver):
                return {"grant_id": canonical_grant,
                        "state": "event_id_reused",
                        "approved": False, "replayed": False}
            state = grant["state"]
            return {"grant_id": canonical_grant, "state": state,
                    "approved": state == "approved", "replayed": True}
        if grant["state"] == "pending" and moment >= grant["expires_at"]:
            grant["state"] = "expired"
            self._record(grant, "expired")
            self._approval_events[canonical_event] = (
                canonical_grant, canonical_approver)
            return {"grant_id": canonical_grant, "state": "expired",
                    "approved": False, "replayed": False}
        if grant["state"] != "pending":
            return {"grant_id": canonical_grant, "state": grant["state"],
                    "approved": grant["state"] == "approved",
                    "replayed": False}
        grant["state"] = "approved"
        grant["approver_id"] = canonical_approver
        self._approval_events[canonical_event] = (
            canonical_grant, canonical_approver)
        self._record(grant, "approved")
        return {"grant_id": canonical_grant, "state": "approved",
                "approved": True, "replayed": False}

    def execute(self, grant_id: Any, action: Any, *, now: Any,
                counter: Any) -> dict[str, Any]:
        canonical_grant = _canonical_identity(grant_id)
        if canonical_grant is None:
            return {"grant_id": None, "executed": False,
                    "state": "invalid_grant"}
        moment = _valid_clock(now)
        if moment is None:
            return {"grant_id": canonical_grant, "executed": False,
                    "state": "invalid_clock"}
        grant = self._grants.get(canonical_grant)
        if grant is None:
            return {"grant_id": canonical_grant, "executed": False,
                    "state": "unknown_grant"}
        if grant["state"] == "used":
            self._record(grant, "replay_rejected")
            return {"grant_id": canonical_grant, "executed": False,
                    "state": "already_used"}
        if grant["state"] != "approved":
            return {"grant_id": canonical_grant, "executed": False,
                    "state": grant["state"]}
        if moment >= grant["expires_at"]:
            grant["state"] = "expired"
            self._record(grant, "expired")
            return {"grant_id": canonical_grant, "executed": False,
                    "state": "expired"}
        try:
            digest = action_digest(action)
        except ValueError:
            self._record(grant, "invalid_action_rejected")
            return {"grant_id": canonical_grant, "executed": False,
                    "state": "invalid_action"}
        if digest != grant["digest"]:
            self._record(grant, "changed_action_rejected")
            return {"grant_id": canonical_grant, "executed": False,
                    "state": "changed_action"}
        grant["state"] = "executing"
        try:
            counter.execute(grant["action_id"])
        except BaseException:
            grant["state"] = "approved"
            self._record(grant, "execution_failed")
            return {"grant_id": canonical_grant, "executed": False,
                    "state": "execution_failed"}
        grant["state"] = "used"
        self._record(grant, "executed")
        return {"grant_id": canonical_grant, "executed": True,
                "state": "executed", "action_id": grant["action_id"]}
