"""UTP-171: separate available/exhausted/unhealthy simulated pools.

Local simulated outcomes only, fixture IDs/labels only — no live
provider, credential, socket or token. Healthy, exhausted and
temporarily unavailable are separate states; one pool recovering or
being reset never changes another; routing sends zero calls to an
unavailable pool. Failure is never counted healthy.

Trust boundary: this is a simulated, in-process fixture. ``reset``
and a ``success`` signal that resurrects an exhausted pool are
explicit operator dispositions. When ``operator_token`` is configured
at construction, those dispositions require the matching
``authority`` value; without one configured, any in-process caller is
trusted (simulated-only). Hard exhaustion is sticky: a transient
failure never downgrades an exhausted pool, and the clock alone
never resurrects it.
"""

from __future__ import annotations

import hashlib
import hmac
import math
import re
import unicodedata
from typing import Any

_MAX_POOLS = 256
_MAX_ID_LEN = 128
_MAX_RECOVERY_SECONDS = 7 * 24 * 3600.0
_MAX_NOW = 4102444800.0  # 2100-01-01 UTC; deadlines stay finite.
_OUTCOMES = ("success", "hard_exhaustion", "transient_failure")
_CREDENTIAL_RE = re.compile(
    r"(?i)(sk-[A-Za-z0-9_-]{8,}|gh[pousr]_[A-Za-z0-9]{8,}|github_pat_[A-Za-z0-9_]{8,}"
    r"|AKIA[A-Z0-9]{12,}|xox[baprs]-[A-Za-z0-9-]{8,}|bearer\s+\S+"
    r"|(?:password|passwd|secret|api[_-]?key|access[_-]?token)\s*[:=]\s*\S+)"
)
_LONG_TOKEN_RE = re.compile(r"^[A-Za-z0-9+/=_-]{40,}$")


def _canonical_id(value: Any) -> str:
    """Return a bounded canonical fixture ID or raise ValueError.

    The offending value is never echoed in the error.
    """
    if type(value) is not str:
        raise ValueError("pool id must be exact text")
    cleaned = unicodedata.normalize("NFKC", value.strip())
    if not cleaned or len(cleaned) > _MAX_ID_LEN:
        raise ValueError("pool id must be non-empty and bounded")
    if any(unicodedata.category(ch) in ("Cc", "Cf", "Cs") for ch in cleaned):
        raise ValueError("pool id contains forbidden characters")
    if all(unicodedata.combining(ch) for ch in cleaned):
        raise ValueError("pool id must contain a base character")
    try:
        cleaned.encode("utf-8", "strict")
    except UnicodeEncodeError:
        raise ValueError("pool id must be valid UTF-8 text") from None
    _skel = re.sub(r"[^a-z0-9]+", "", cleaned.casefold()).replace("secretary", "x").replace("tokenizer", "x")
    _segs = [seg for seg in re.split(r"[^a-z0-9]+", cleaned.casefold()) if seg]
    if _CREDENTIAL_RE.search(cleaned) or _LONG_TOKEN_RE.match(cleaned) or \
            any(seg in ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "credentials", "password", "passwords") for seg in _segs) or \
            any(m in _skel for m in ("secret", "secrets", "token", "tokens", "credential", "credentials", "authkey", "passkey", "masterkey", "sshkey", "gpgkey", "licensekey", "productkey", "encryptionkey", "signingkey", "akia", "aiza")) or \
            re.match(r"^(sk|ghp|gho|ghu|ghs|ghr|xox)[a-z0-9]", _skel):
        raise ValueError("pool id must be a fixture label, not a credential")
    return cleaned


def _finite_number(value: Any, *, label: str, maximum: float,
                   minimum: float | None = None) -> float:
    if type(value) not in (int, float):
        raise ValueError(f"{label} must be a finite number")
    try:
        number = float(value)
    except (OverflowError, ValueError):
        raise ValueError(f"{label} must be a finite number") from None
    if not math.isfinite(number) or number > maximum:
        raise ValueError(f"{label} must be finite and bounded")
    if minimum is not None and number < minimum:
        raise ValueError(f"{label} must be finite and bounded")
    return number


class SimulatedProviderPools:
    def __init__(self, pool_ids: list[str] | tuple[str, ...], *,
                 recovery_seconds: float = 60.0,
                 operator_token: str | None = None) -> None:
        if type(pool_ids) not in (list, tuple):
            raise ValueError("pool_ids must be an exact list or tuple")
        if len(pool_ids) > _MAX_POOLS:
            raise ValueError("too many pools")
        states: dict[str, str] = {}
        for pool_id in pool_ids:
            cleaned = _canonical_id(pool_id)
            if cleaned in states:
                raise ValueError("duplicate pool id")
            states[cleaned] = "healthy"
        self._states = states
        self._recover_at: dict[str, float] = {}
        self._recovery_seconds = _finite_number(
            recovery_seconds, label="recovery_seconds",
            maximum=_MAX_RECOVERY_SECONDS, minimum=0.0)
        self._calls: dict[str, int] = {pool_id: 0 for pool_id in states}
        self._route_cursor = 0
        if operator_token is None:
            self._operator_digest: bytes | None = None
        else:
            token = _canonical_id(operator_token)
            self._operator_digest = hashlib.sha256(token.encode()).digest()

    @property
    def calls(self) -> dict[str, int]:
        """A copy of routing counts; external writes cannot forge them."""
        return dict(self._calls)

    def _pool(self, pool_id: Any) -> str:
        try:
            cleaned = _canonical_id(pool_id)
        except ValueError:
            raise KeyError("unknown pool") from None
        if cleaned not in self._states:
            raise KeyError("unknown pool")
        return cleaned

    @staticmethod
    def _now(now: Any) -> float:
        return _finite_number(now, label="now", maximum=_MAX_NOW,
                              minimum=-_MAX_NOW)

    def _require_authority(self, authority: Any) -> None:
        if self._operator_digest is None:
            return
        if type(authority) is not str:
            raise PermissionError("operator authority required")
        try:
            candidate = _canonical_id(authority)
        except ValueError:
            raise PermissionError("operator authority required") from None
        digest = hashlib.sha256(candidate.encode()).digest()
        if not hmac.compare_digest(digest, self._operator_digest):
            raise PermissionError("operator authority required")

    def signal(self, pool_id: str, outcome: str, *, now: float,
               authority: str | None = None) -> None:
        pool_id = self._pool(pool_id)
        now = self._now(now)
        if type(outcome) is not str or outcome not in _OUTCOMES:
            raise ValueError("unknown outcome")
        if outcome == "success":
            if self._states[pool_id] == "exhausted":
                # Resurrecting a hard-exhausted pool is an explicit
                # operator disposition, not a routine signal.
                self._require_authority(authority)
            self._states[pool_id] = "healthy"
            self._recover_at.pop(pool_id, None)
        elif outcome == "hard_exhaustion":
            self._states[pool_id] = "exhausted"
            self._recover_at.pop(pool_id, None)
        else:  # transient_failure
            if self._states[pool_id] == "exhausted":
                # Sticky: never downgrade hard exhaustion to a
                # clock-recoverable state.
                return
            deadline = now + self._recovery_seconds
            if not math.isfinite(deadline):
                raise ValueError("recovery deadline must be finite")
            self._states[pool_id] = "temporarily_unavailable"
            self._recover_at[pool_id] = deadline

    def _refresh(self, now: float) -> None:
        for pool_id, recover_at in list(self._recover_at.items()):
            if now >= recover_at and self._states[pool_id] == "temporarily_unavailable":
                self._states[pool_id] = "healthy"
                del self._recover_at[pool_id]

    def reset(self, pool_id: str, *, authority: str | None = None) -> None:
        pool_id = self._pool(pool_id)
        self._require_authority(authority)
        self._states[pool_id] = "healthy"
        self._recover_at.pop(pool_id, None)

    def route(self, *, now: float) -> str | None:
        self._refresh(self._now(now))
        ordered = sorted(self._states)
        if not ordered:
            return None
        # Round-robin spread across healthy pools instead of always
        # picking the sorted-first one.
        for offset in range(len(ordered)):
            pool_id = ordered[(self._route_cursor + offset) % len(ordered)]
            if self._states[pool_id] == "healthy":
                self._route_cursor = (self._route_cursor + offset + 1) % len(ordered)
                self._calls[pool_id] += 1
                return pool_id
        return None

    def summary(self, *, now: float) -> dict[str, Any]:
        self._refresh(self._now(now))
        grouped: dict[str, list[str]] = {
            "healthy": [], "exhausted": [], "temporarily_unavailable": []}
        for pool_id in sorted(self._states):
            grouped[self._states[pool_id]].append(pool_id)
        return {"pools": grouped, "calls": dict(self._calls)}
