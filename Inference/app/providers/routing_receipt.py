"""UTP-003: report actual model routing and bounded failure.

Offline fixture only; no production providers or credentials. Every
receipt names the provider and model that actually served (or the
typed failure), a delayed primary never overwrites a successful
fallback, total routing stays within the configured deadline, and a
primary error never leaks its raw details to the caller: only a
stable error code crosses the boundary.

Identity hardening: provider/model identities must be exact, bounded,
UTF-8-encodable, control/secret-free strings before they may appear
in a receipt. Surrogate, oversized, or credential-shaped identities
are rejected and never echoed. Identities are snapshotted before an
attempt, so mutating a provider mid-call cannot rewrite the receipt.
Any exception from a provider (including subclasses raising
non-ProviderError errors) becomes a typed provider_error; raw text
never crosses the boundary. A non-string, empty, or unencodable
answer is a provider error, never a completion.
"""

from __future__ import annotations

import math
import re
import unicodedata
from typing import Any, Optional, Sequence

_MAX_IDENTITY = 256
_MAX_ANSWER = 100_000
_MAX_PROMPT = 100_000

_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j", "Ѕ": "S", "А": "A", "Е": "E", "О": "O", "Р": "P", "С": "C", "У": "Y", "Х": "X", "К": "K", "М": "M", "Н": "H", "Т": "T", "В": "B", "І": "I", "Ј": "J"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds", "refreshtoken", "passkey", "masterkey", "sshkey", "gpgkey", "licensekey", "productkey", "encryptionkey", "secretvalue", "tokenvalue", "mysecret", "topsecret")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


def _credential_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(16):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    decoded = unicodedata.normalize("NFKC", decoded).translate(_CONFUSABLES)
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




class ProviderError(Exception):
    """Raw provider failure; its text must never reach the caller."""


def _clean_id(value: Any) -> Optional[str]:
    """Return a receipt-safe identity, or None if it must not echo.

    Exact ``str`` only: subclasses (whose ``strip``/``__eq__`` may be
    hostile) are rejected without invoking their methods.
    """
    if type(value) is not str:
        return None
    cleaned = value.strip()
    if not cleaned or len(cleaned) > _MAX_IDENTITY:
        return None
    if not any(c.isalnum() for c in cleaned):
        return None
    if any(ord(ch) < 32 or ord(ch) == 127 or ord(ch) in
           (0x200B, 0x200C, 0x200D, 0xFEFF) for ch in cleaned):
        return None
    try:
        cleaned.encode("utf-8")
    except UnicodeEncodeError:
        return None
    if _credential_shaped(cleaned):
        return None
    return re.sub(r"[-_.]+", "-", unicodedata.normalize("NFKC", cleaned).casefold())


def _valid_answer(value: Any) -> bool:
    if type(value) is not str or not value.strip():
        return False
    if len(value) > _MAX_ANSWER:
        return False
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return False
    if _credential_shaped(value):
        return False
    return True


class FakeProvider:
    """Deterministic provider double with a simulated latency."""

    def __init__(self, provider: str, model: str,
                 answer: Optional[str] = None, *, latency: float = 0.0,
                 error: Optional[str] = None) -> None:
        # Store raw values; route() validates/snapshots before echo.
        self.provider = provider
        self.model = model
        self.answer = answer
        self.latency = latency
        self.error = error
        self.calls: list[str] = []

    def complete(self, prompt: str) -> str:
        self.calls.append(prompt)
        if self.error is not None:
            raise ProviderError(self.error)
        return self.answer


def _valid_deadline(value: Any) -> bool:
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(float(value)) and value > 0
    except OverflowError:
        return False


def _invalid() -> dict:
    return {"status": "invalid_request", "complete": False,
            "provider": None, "model": None, "attempted": [],
            "error_code": "invalid_request", "elapsed": 0.0}


def route(prompt: Any, *, providers: Sequence[FakeProvider],
          deadline_seconds: Any, attempt_deadline_seconds: Any = None) -> dict:
    """Route in preference order within one total deadline.

    Simulated elapsed time advances by each attempted provider's
    latency (capped at the deadline for a timed-out attempt). A
    provider whose latency would exceed the remaining budget is a
    typed timeout attempt, never a late success, and routing moves
    to the fallback with whatever budget remains.
    """
    if attempt_deadline_seconds is None:
        attempt_deadline_seconds = deadline_seconds
    if type(prompt) is not str or not prompt.strip() \
            or len(prompt) > _MAX_PROMPT \
            or not _valid_deadline(deadline_seconds) \
            or not _valid_deadline(attempt_deadline_seconds) \
            or attempt_deadline_seconds > deadline_seconds \
            or type(providers) not in (list, tuple) or not providers \
            or not all(isinstance(pr, FakeProvider) for pr in providers):
        return _invalid()
    try:
        prompt.encode("utf-8")
    except UnicodeEncodeError:
        return _invalid()
    attempted: list[dict] = []
    elapsed = 0.0
    for provider in providers:
        remaining = float(deadline_seconds) - elapsed
        if remaining <= 0:
            break
        # Snapshot identity/latency before the attempt; hostile
        # attribute access or mid-call mutation cannot rewrite it.
        try:
            raw_provider, raw_model = provider.provider, provider.model
            latency = provider.latency
        except BaseException:
            attempted.append({"provider": None, "model": None,
                              "outcome": "provider_error"})
            continue
        name = _clean_id(raw_provider)
        model = _clean_id(raw_model)
        if name is None or model is None:
            attempted.append({"provider": name, "model": model,
                              "outcome": "provider_error"})
            continue
        if type(latency) not in (int, float) or (not _valid_deadline(latency) and latency != 0):
            attempted.append({"provider": name, "model": model,
                              "outcome": "provider_error"})
            continue
        if latency > min(remaining, float(attempt_deadline_seconds)):
            attempted.append({"provider": name, "model": model,
                              "outcome": "timeout"})
            elapsed += min(remaining, float(attempt_deadline_seconds))
            continue
        elapsed += latency
        try:
            answer = provider.complete(prompt)
        except BaseException:
            # ProviderError and any subclass/raw error alike: only the
            # typed outcome crosses the boundary, never raw text.
            attempted.append({"provider": name, "model": model,
                              "outcome": "provider_error"})
            continue
        if not _valid_answer(answer):
            attempted.append({"provider": name, "model": model,
                              "outcome": "provider_error"})
            continue
        attempted.append({"provider": name, "model": model,
                          "outcome": "served"})
        return {"status": "completed", "complete": True,
                "provider": name, "model": model,
                "answer": answer, "attempted": attempted,
                "error_code": None, "elapsed": elapsed}
    timed_out = any(a["outcome"] == "timeout" for a in attempted)
    return {"status": "timeout" if timed_out else "provider_unavailable",
            "complete": False, "provider": None, "model": None,
            "attempted": attempted,
            "error_code": "routing_timeout" if timed_out
            else "provider_unavailable",
            "elapsed": elapsed}
