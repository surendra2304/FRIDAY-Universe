"""UTP-171: separate available/exhausted/unhealthy simulated pools.

Local simulated outcomes only, fixture IDs/labels only — no live
provider, credential, socket or token. Healthy, exhausted and
temporarily unavailable are separate states; one pool recovering or
being reset never changes another; routing sends zero calls to an
unavailable pool. Failure is never counted healthy.

Identity disposition: pool_ids must be bounded (<=128 chars, <=1024
pools), exact-str, combining/zero-width/surrogate-free and
credential-free; invalid identities are refused typed, never echoed
or persisted. Case, separator, accent and homoglyph shadows of a
pool_id canonicalise to one pool. Exhaustion is sticky: only an
explicit reset clears it; later transient_failure/success signals
never downgrade an exhausted pool into auto-recovery. Call counts
are encapsulated (copies only; public mutation cannot forge the
summary).
"""

from __future__ import annotations

from typing import Any, Iterable
import math
import re
import unicodedata
import urllib.parse

MAX_POOLS = 1024
MAX_POOL_ID = 128

_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j", "ꜱ": "s", "ᴇ": "e", "ᴄ": "c", "ʀ": "r", "ᴛ": "t", "ᴀ": "a", "ᴏ": "o", "ᴋ": "k", "ᴘ": "p", "ʏ": "y", "ᴜ": "u", "ʜ": "h", "ᴠ": "v", "ᴡ": "w"})
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "sensitive", "passphrase", "passcode", "seedphrase", "otp", "totp", "mnemonic", "pin", "seed", "session", "sessions", "cookie", "cookies", "jwt", "vault", "vaults", "keystore", "keystores", "mfa", "private", "recovery", "signing", "master", "passkey", "passkeys", "bearer", "certificate", "certificates", "login", "logins")
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password", "passwd", "accesstoken", "authtoken", "bearer", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza")


def _fold(value):
    folded = unicodedata.normalize("NFKC", value).translate(_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(32):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    return unicodedata.normalize("NFKC", decoded).translate(_CONFUSABLES)


def _credential_shaped(value):
    decoded = _fold(value)
    if re.search(r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)", decoded, re.IGNORECASE):
        return True
    if re.search(r"[^\s/@:]+:[^\s/@]+@", decoded):
        return True
    if re.search(r"(?<![0-9])[a-z0-9._%+-]+:(?![0-9](?:[^0-9]|$))[^\s:]+", decoded.casefold()):
        return True
    decoded = decoded.translate(str.maketrans(
        {"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t",
         "8": "b", "@": "a", "$": "s"}))
    segments = [s for s in re.split(r"[^a-z0-9]+", decoded.casefold()) if s]
    if any(s in _WORDS or s in ("sk", "ghp", "gho", "ghu", "ghs", "ghr", "2fa")
           for s in segments):
        return True
    skeleton = "".join(segments)
    if any(m in skeleton for m in _STRONG):
        return True
    if re.match(r"^(ghp|gho|ghu|ghs|ghr|sk)[a-z0-9]", skeleton) and \
            not skeleton.startswith(("sketch", "skill", "skin")):
        return True
    if any(re.match(rf"{w}(\d|$)", skeleton) for w in _WORDS):
        return True
    scrubbed = skeleton
    for benign in ("secretary", "tokenizer", "monkey", "donkey", "turkey",
                   "hockey", "keyboard", "author", "mastermind",
                   "passport", "task", "risk", "shipping", "opinion",
                   "pineapple", "seedling"):
        scrubbed = scrubbed.replace(benign, "")
    if any(m in scrubbed for m in (
            "session", "cookie", "private", "recovery", "signing",
            "master", "mnemonic", "seedphrase", "passkey", "jwt",
            "vault", "keystore", "auth", "token", "secret",
            "credential", "totp", "password", "passwd",
            "passphrase", "passcode", "key", "otp", "pin", "seed",
            "mfa", "certificate", "login")):
        return True
    return False


def _shadow(value):
    return re.sub(r"[^a-z0-9]+", "", _fold(value).casefold())


def _clean_pool_id(value):
    if type(value) is not str:
        return None
    v = value.strip()
    if not v or len(v) > MAX_POOL_ID:
        return None
    if any(unicodedata.category(c).startswith("C") for c in v):
        return None
    if not any(unicodedata.category(c).startswith(("L", "N")) for c in v):
        return None
    if _credential_shaped(v):
        return None
    try:
        v.encode("utf-8")
    except UnicodeEncodeError:
        return None
    return v


class SimulatedProviderPools:
    def __init__(self, pool_ids: Iterable[str], *,
                 recovery_seconds: float = 60.0) -> None:
        if isinstance(recovery_seconds, bool) or not isinstance(recovery_seconds, (int, float)):
            raise ValueError("recovery_seconds must be finite and non-negative")
        try:
            valid_recovery = math.isfinite(float(recovery_seconds)) and recovery_seconds >= 0
        except OverflowError:
            valid_recovery = False
        if not valid_recovery:
            raise ValueError("recovery_seconds must be finite and non-negative")
        self._recovery_seconds = float(recovery_seconds)
        # Bare str/bytes is not a pool collection (legacy: no pools).
        if isinstance(pool_ids, (str, bytes)):
            entries = []
        elif type(pool_ids) in (list, tuple, set, frozenset):
            entries = list(pool_ids)
        else:
            # Mappings, generators and hostile iterables are refused
            # typed; dict keys are never silently used as pool_ids.
            raise ValueError("pool_ids must be a list/tuple/set of pool ids")
        if len(entries) > MAX_POOLS:
            raise ValueError("too many pools")
        self._states: dict[str, str] = {}
        self._display: dict[str, str] = {}
        for entry in entries:
            cleaned = _clean_pool_id(entry)
            if cleaned is None:
                raise ValueError("invalid pool_id")
            key = _shadow(cleaned)
            if key not in self._states:
                self._states[key] = "healthy"
                self._display[key] = cleaned
        self._recover_at: dict[str, float] = {}
        self._calls: dict[str, int] = {key: 0 for key in self._states}

    @property
    def calls(self) -> dict[str, int]:
        return {self._display[key]: count
                for key, count in self._calls.items()}

    def _pool(self, pool_id) -> str:
        cleaned = _clean_pool_id(pool_id)
        if cleaned is None:
            raise KeyError("unknown pool")
        key = _shadow(cleaned)
        if key not in self._states:
            raise KeyError("unknown pool")
        return key

    @staticmethod
    def _now(now) -> float:
        if isinstance(now, bool) or not isinstance(now, (int, float)):
            raise ValueError("now must be finite")
        try:
            if not math.isfinite(float(now)):
                raise ValueError("now must be finite")
        except OverflowError:
            raise ValueError("now must be finite")
        return float(now)

    def signal(self, pool_id: str, outcome: str, *, now: float) -> None:
        key = self._pool(pool_id)
        now = self._now(now)
        if type(outcome) is not str or outcome not in (
                "success", "hard_exhaustion", "transient_failure"):
            raise ValueError("unknown outcome")
        if self._states[key] == "exhausted" and outcome != "hard_exhaustion":
            # Exhaustion is sticky until explicit reset; a later
            # transient_failure/success never downgrades it into
            # auto-recovery.
            return
        if outcome == "success":
            self._states[key] = "healthy"
            self._recover_at.pop(key, None)
        elif outcome == "hard_exhaustion":
            self._states[key] = "exhausted"
            self._recover_at.pop(key, None)
        else:
            self._states[key] = "temporarily_unavailable"
            self._recover_at[key] = now + self._recovery_seconds

    def _refresh(self, now: float) -> None:
        for key, recover_at in list(self._recover_at.items()):
            if now >= recover_at and self._states[key] == "temporarily_unavailable":
                self._states[key] = "healthy"
                del self._recover_at[key]

    def reset(self, pool_id: str) -> None:
        key = self._pool(pool_id)
        self._states[key] = "healthy"
        self._recover_at.pop(key, None)

    def route(self, *, now: float) -> str | None:
        self._refresh(self._now(now))
        for key in sorted(self._states, key=lambda k: self._display[k]):
            if self._states[key] == "healthy":
                self._calls[key] += 1
                return self._display[key]
        return None

    def summary(self, *, now: float) -> dict[str, Any]:
        self._refresh(self._now(now))
        grouped: dict[str, list[str]] = {
            "healthy": [], "exhausted": [], "temporarily_unavailable": []}
        for key in sorted(self._states, key=lambda k: self._display[k]):
            grouped[self._states[key]].append(self._display[key])
        return {"pools": grouped, "calls": self.calls}
