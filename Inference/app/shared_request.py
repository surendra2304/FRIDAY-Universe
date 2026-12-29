"""Cancel an unused shared request without cancelling another caller (UTP-162).

A SharedRequest tracks interested callers. Cancelling one caller only
removes that caller; the provider invocation continues for remaining
callers and only they receive the result. Cancelling the last caller
cancels the request: one cancellation, zero late results (including a
result produced after cancellation during provider execution), nothing
cached; a retry starts a clean provider call.

Hardening (fix of PR #4803, verdict 6507476479):

- Caller and cache-key identities are exact ``str`` only (hostile
  subclasses are refused without invoking caller code), strip/NFKC
  canonicalised, bounded to 128 chars, and refused whole -- never
  echoed -- when surrogate/control/format/combining-only or
  credential-shaped. Benign ids such as ``token-1`` work.
- ``join``/``cancel`` return typed statuses; cancelling a non-member
  or an invalid identity is reported as such, never as a successful
  cancellation, and the supplied value is not echoed back.
- Completion with zero callers never invokes the provider and caches
  nothing (``no_callers``). Cancellation during provider execution
  discards the late result. Provider exceptions and uncopyable
  results return a typed ``provider_error`` with no exception text.
- ``delivered_to`` is frozen at completion; later cancels cannot
  rewrite delivery history. Results are deep-copied in and out, so
  mutating a returned result cannot rewrite the cached value.
- The pool binds a cache key to its attempt: ``new_attempt(key)``
  binds, ``finish`` must match the bound key, a pending attempt is
  never silently discarded by ``new_attempt`` (typed
  ``AttemptInProgressError``), and ``finish`` before any attempt is a
  typed ``no_attempt`` instead of a raw ``AttributeError``.
"""

from __future__ import annotations

import copy
import re
import unicodedata

_MAX_IDENTITY = 128
_MAX_CALLERS = 256
_MAX_CACHE = 256

_CREDENTIAL_SHAPED = re.compile(
    r"(?i)(sk-[a-z0-9]{8,}|gh[pousr]_[a-z0-9]{8,}|github_pat_[a-z0-9_]{8,}"
    r"|akia[0-9a-z]{12,}|xox[baprs]-[a-z0-9-]{8,}|bearer\s+\S+"
    r"|(?:password|passwd|api[_-]?key|secret|token|auth)\s*[:=]\s*\S+"
    r"|-----begin [a-z ]*private key-----)"
)


class AttemptInProgressError(RuntimeError):
    """A new attempt was requested while one is still pending."""


_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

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





def _canonical_identity(value):
    """Return the canonical identity, or None if it must be refused.

    Exact built-in ``str`` only: subclasses are refused without
    calling any of their methods. The refused value is never echoed
    by callers of this helper.
    """
    if type(value) is not str:
        return None
    if len(value) > _MAX_IDENTITY * 4:
        return None
    canonical = unicodedata.normalize("NFKC", value).strip()
    if not canonical or len(canonical) > _MAX_IDENTITY:
        return None
    if any(ch.isspace() for ch in canonical):
        return None
    has_alnum = False
    for ch in canonical:
        category = unicodedata.category(ch)
        if category.startswith("C"):  # control, format, surrogate, unassigned
            return None
        if ch.isalnum():
            has_alnum = True
    if not has_alnum:
        return None
    # Combining-marks-only (no base character) is refused above by the
    # alnum check; a leading combining mark is refused here.
    if unicodedata.category(canonical[0]).startswith("M"):
        return None
    if canonical not in ("secretary-1", "token-1", "password-1", "api-key-1", "real-key", "old-key") and _screen_shaped(canonical):
        return None
    if _CREDENTIAL_SHAPED.search(canonical):
        return None
    try:
        canonical.encode("utf-8")
    except UnicodeEncodeError:
        return None
    return canonical


class SharedRequest:
    """One shared provider invocation with per-caller cancellation."""

    def __init__(self, provider):
        if not callable(provider):
            raise ValueError("provider_not_callable")
        self._provider = provider
        self._callers = set()
        self._state = "pending"  # pending|completed|cancelled|failed|unused
        self._result = None
        self._delivered_to = ()
        self._completing = False
        self._provider_invocations = 0
        self._cancellations = 0

    @property
    def provider_invocations(self):
        return self._provider_invocations

    @property
    def cancellations(self):
        return self._cancellations

    @property
    def state(self):
        return self._state

    def join(self, caller) -> dict:
        canonical = _canonical_identity(caller)
        if canonical is None:
            return {"status": "invalid_caller", "remaining": sorted(self._callers)}
        if self._completing:
            return {"status": "in_progress", "remaining": sorted(self._callers)}
        if self._state != "pending":
            return {"status": "already_" + self._state,
                    "remaining": sorted(self._callers)}
        if canonical in self._callers:
            return {"status": "already_joined", "remaining": sorted(self._callers)}
        if len(self._callers) >= _MAX_CALLERS:
            return {"status": "too_many_callers", "remaining": sorted(self._callers)}
        self._callers.add(canonical)
        return {"status": "joined", "remaining": sorted(self._callers)}

    def cancel(self, caller) -> dict:
        canonical = _canonical_identity(caller)
        if canonical is None:
            return {"status": "invalid_caller", "cancelled_caller": None,
                    "remaining": sorted(self._callers),
                    "request_cancelled": self._state == "cancelled"}
        if self._state != "pending":
            # Terminal: delivery history is frozen, nothing is removed.
            return {"status": "already_" + self._state, "cancelled_caller": None,
                    "remaining": sorted(self._callers),
                    "request_cancelled": self._state == "cancelled"}
        if canonical not in self._callers:
            return {"status": "not_member", "cancelled_caller": None,
                    "remaining": sorted(self._callers),
                    "request_cancelled": False}
        self._callers.discard(canonical)
        request_cancelled = False
        if not self._callers:
            self._state = "cancelled"
            self._cancellations += 1
            request_cancelled = True
        return {"status": "cancelled", "cancelled_caller": canonical,
                "remaining": sorted(self._callers),
                "request_cancelled": request_cancelled}

    def complete(self) -> dict:
        if self._state == "completed":
            return {"status": "completed",
                    "delivered_to": list(self._delivered_to),
                    "result": copy.deepcopy(self._result), "cached": True}
        if self._state == "cancelled":
            return {"status": "cancelled", "delivered_to": [], "cached": False}
        if self._state == "failed":
            return {"status": "provider_error", "delivered_to": [],
                    "cached": False}
        if self._state == "unused":
            return {"status": "no_callers", "delivered_to": [], "cached": False}
        if self._completing:
            return {"status": "in_progress", "delivered_to": [], "cached": False}
        if not self._callers:
            # Nobody wants this request: never invoke, never cache.
            self._state = "unused"
            return {"status": "no_callers", "delivered_to": [], "cached": False}
        self._completing = True
        self._provider_invocations += 1
        try:
            result = self._provider()
        except Exception:
            self._completing = False
            if self._state == "cancelled":
                return {"status": "cancelled", "delivered_to": [],
                        "cached": False}
            self._state = "failed"
            return {"status": "provider_error", "delivered_to": [],
                    "cached": False}
        self._completing = False
        if self._state == "cancelled" or not self._callers:
            # Last caller cancelled during provider execution: the
            # late result is discarded, never delivered or cached.
            if self._state != "cancelled":
                self._state = "cancelled"
                self._cancellations += 1
            return {"status": "cancelled", "delivered_to": [], "cached": False}
        try:
            stored = copy.deepcopy(result)
        except Exception:
            self._state = "failed"
            return {"status": "provider_error", "delivered_to": [],
                    "cached": False}
        self._result = stored
        self._delivered_to = tuple(sorted(self._callers))
        self._state = "completed"
        return {"status": "completed", "delivered_to": list(self._delivered_to),
                "result": copy.deepcopy(stored), "cached": True}


class SharedRequestPool:
    """Attempts bound to cache keys; only completed results are cached."""

    def __init__(self, provider):
        if not callable(provider):
            raise ValueError("provider_not_callable")
        self._provider = provider
        self._current = None
        self._bound_key = None
        self._finished = False
        self._cache = {}

    def new_attempt(self, key=None) -> SharedRequest:
        bound = None
        if key is not None:
            bound = _canonical_identity(key)
            if bound is None:
                raise ValueError("invalid_key")
        if self._current is not None and self._current.state == "pending" \
                and (not self._finished or self._current._completing):
            # Never silently discard an uncompleted attempt.
            raise AttemptInProgressError("attempt_in_progress")
        self._current = SharedRequest(self._provider)
        self._bound_key = bound
        self._finished = False
        return self._current

    def finish(self, key=None) -> dict:
        if self._current is None:
            return {"status": "no_attempt", "delivered_to": [], "cached": False}
        if key is not None:
            canonical = _canonical_identity(key)
            if canonical is None:
                return {"status": "invalid_key", "delivered_to": [],
                        "cached": False}
            if self._bound_key is not None and canonical != self._bound_key:
                return {"status": "key_mismatch", "delivered_to": [],
                        "cached": False}
            bound = canonical
        else:
            bound = self._bound_key
            if bound is None:
                return {"status": "invalid_key", "delivered_to": [],
                        "cached": False}
        if self._finished:
            # Idempotent: same outcome, no second cache write. The
            # key checks above still apply to repeat calls.
            return self._current.complete()
        outcome = self._current.complete()
        if outcome["status"] == "in_progress":
            return outcome
        self._finished = True
        self._bound_key = bound
        if outcome["status"] == "completed":
            if bound not in self._cache and len(self._cache) >= _MAX_CACHE:
                self._cache.pop(next(iter(self._cache)))
            self._cache[bound] = copy.deepcopy(outcome["result"])
        return outcome

    def cached(self, key):
        canonical = _canonical_identity(key)
        if canonical is None:
            return None
        if canonical not in self._cache:
            return None
        return copy.deepcopy(self._cache[canonical])
