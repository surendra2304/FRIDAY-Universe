"""UTP-124: scoped refusal with one attributable audit event.

A denied fixture produces a typed refusal and exactly one correlated
logical denial receipt in the audit output, and executes zero times.
An allowed no-op executes once under the expected identity. Audit
output retains the refusal reason without any credential marker.
Replay of the same denial does not duplicate the audit event.

Canonical semantics (stated, Muse 002 fix of PR #4784):

- Identity, request id, and allowed identities are canonicalized
  once: NFC, surrounding whitespace stripped, internal whitespace
  runs collapsed to one space. Empty, over-512-char, control /
  zero-width / surrogate-bearing, or non-exact-``str`` values are
  malformed and never authorize or execute.
- Identity matching is case-sensitive and script-sensitive after
  canonicalization: a case variant, a fullwidth variant, or a
  homoglyph (e.g. Cyrillic) variant of an allowed identity is a
  distinct identity and is refused. An NFD spelling of an allowed
  identity matches its NFC canonical form.
- The reason is canonicalized the same way (controls and zero-width
  characters removed, whitespace collapsed, NFC) before display
  and before correlation, so whitespace/control/NBSP/zero-width/NFD
  variants of one denial replay as exactly one audit event.
- ``allowed_identities`` must be an exact list/tuple/set/frozenset
  of at most 1000 entries; anything else (dict, generator, string,
  subclass, over-cap) fails closed with an empty allowlist.
  Malformed or credential-shaped entries are dropped.
- A credential-shaped identity never authorizes and a
  credential-shaped request id never executes, even if listed;
  credential-shaped substrings are redacted from every displayed
  field whether or not a marker was supplied. The marker itself is
  bounded to 1024 chars and matched through a fold that ignores
  case, fullwidth, combining marks, and common Cyrillic/Greek
  homoglyphs, so shadow spellings of the marker are redacted too.
"""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from typing import Any, Callable, Iterable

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





MAX_REASON_CHARS = 512
MAX_IDENTITY_CHARS = 512
MAX_ALLOWED_IDENTITIES = 1000
MAX_MARKER_CHARS = 1024
MAX_AUDIT_EVENTS = 1024
MAX_SEEN_CORRELATIONS = 8192

_CREDENTIAL_RE = re.compile(
    r"(sk-[A-Za-z0-9_-]{8,}|sk_live_[A-Za-z0-9_-]+|gh[pousr]_[A-Za-z0-9_-]+|"
    r"github_pat_[A-Za-z0-9_]+|AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]+|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    r"(?i:bearer)\s+[A-Za-z0-9._~+/=-]{8,}|"
    r"(?i:api[_-]?key|secret|token|password|passwd|credential)"
    r"\s*[:=]\s*\S+)"
)

# Bounded homoglyph table for the redaction fold: Cyrillic and Greek
# lookalikes of Latin letters fold to the Latin letter, so a shadow
# spelling of the credential marker cannot slip past redaction.
_CONFUSABLES = {
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y",
    "х": "x", "і": "i", "ј": "j", "ѕ": "s", "һ": "h", "ԁ": "d",
    "А": "A", "В": "B", "Е": "E", "К": "K", "М": "M", "Н": "H",
    "О": "O", "Р": "P", "С": "C", "Т": "T", "Х": "X", "І": "I",
    "Ј": "J", "Ѕ": "S",
    "α": "a", "ε": "e", "ι": "i", "ο": "o", "ρ": "p", "τ": "t",
    "υ": "u", "χ": "x", "κ": "k", "ν": "v", "ω": "w",
    "Α": "A", "Β": "B", "Ε": "E", "Η": "H", "Ι": "I", "Κ": "K",
    "Μ": "M", "Ν": "N", "Ο": "O", "Ρ": "P", "Τ": "T", "Χ": "X",
    "Ζ": "Z",
    "ı": "i", "ſ": "s", "ℓ": "l",
}


def _canonical_id(value):
    """Canonical identity/request form, or None if malformed."""
    if type(value) is not str or len(value) > MAX_IDENTITY_CHARS:
        return None
    value = unicodedata.normalize("NFC", value)
    if any(unicodedata.category(ch)[0] == "C" for ch in value):
        return None
    value = " ".join(value.split())
    if not value or len(value) > MAX_IDENTITY_CHARS:
        return None
    return re.sub(r"[-_.]+", "-", value)


def _canonical_reason(value):
    """Canonical reason form ('' if malformed/empty)."""
    if type(value) is not str:
        return ""
    # Pre-truncate before any per-character work: bounded input.
    value = value[:4096]
    kept = []
    for ch in value:
        if ch in "\t\n\r\v\f":
            kept.append(" ")
        elif unicodedata.category(ch)[0] == "C":
            continue
        else:
            kept.append(ch)
    value = unicodedata.normalize("NFC", "".join(kept))
    return " ".join(value.split())


def _canonical_marker(value):
    if not isinstance(value, str) or not value:
        return None
    try:
        raw = str.__str__(value)
    except Exception:
        return None
    marker = _canonical_reason(raw[:4096])[:MAX_MARKER_CHARS]
    return marker or None


def _fold(text):
    """Per-character fold with an index map back to the original, so
    length-changing folds (ß -> ss), combining marks (NFD), fullwidth
    forms, and homoglyphs cannot misalign the redaction."""
    shadow_chars, index_map = [], []
    for i, ch in enumerate(text):
        ch = _CONFUSABLES.get(ch, ch)
        for part in unicodedata.normalize("NFKD", ch):
            if unicodedata.category(part) == "Mn":
                continue
            part = _CONFUSABLES.get(part, part)
            if "\uff01" <= part <= "\uff5e":
                part = chr(ord(part) - 0xFEE0)
            for folded in part.casefold():
                shadow_chars.append(folded)
                index_map.append(i)
    return "".join(shadow_chars), index_map


class ScopedRefusalGate:
    """Identity-scoped gate with attributable denial auditing."""

    def __init__(self, allowed_identities: Iterable[str]) -> None:
        allowed = set()
        if (type(allowed_identities) in (list, tuple, set, frozenset)
                and len(allowed_identities) <= MAX_ALLOWED_IDENTITIES):
            try:
                for item in allowed_identities:
                    cleaned = _canonical_id(item)
                    if cleaned is not None and not _screen_shaped(cleaned) and not _CREDENTIAL_RE.search(cleaned):
                        allowed.add(cleaned)
            except Exception:
                allowed = set()
        self.__allowed = allowed
        self.__audit_events: list[dict[str, Any]] = []
        self.__seen_correlations: dict = {}  # ordered set, FIFO cap
        self.__executions = 0

    @property
    def audit_events(self):
        return [dict(event) for event in self.__audit_events]

    @property
    def executions(self):
        return self.__executions

    def run(
        self,
        *,
        identity: str | None,
        credential_marker: str | None = None,
        request_id: str,
        reason: str,
        action: Callable[[], Any],
    ) -> dict[str, Any]:
        marker = _canonical_marker(credential_marker)
        needle = _fold(marker)[0] if marker else ""

        def redact(value):
            if value is None:
                return None
            if needle:
                shadow, index_map = _fold(value)
                spans, start = [], 0
                while True:
                    j = shadow.find(needle, start)
                    if j < 0:
                        break
                    spans.append((index_map[j],
                                  index_map[j + len(needle) - 1] + 1))
                    start = j + len(needle)
                out, pos = [], 0
                for lo, hi in spans:
                    if lo < pos:
                        continue
                    out.append(value[pos:lo])
                    out.append("[redacted]")
                    pos = hi
                out.append(value[pos:])
                value = "".join(out)
            return _CREDENTIAL_RE.sub("[redacted]", value)

        raw_identity = _canonical_id(identity)
        raw_request = _canonical_id(request_id)
        clean_identity = redact(raw_identity)
        clean_request = redact(raw_request)
        canonical_reason = _canonical_reason(reason)
        redacted_reason = redact(canonical_reason)
        safe_reason = redacted_reason[:MAX_REASON_CHARS] or "refused"
        # Authorization checks the unredacted canonical identity;
        # redaction is display-only and can never grant access. A
        # credential-shaped identity or request id never proceeds.
        identity_ok = (
            raw_identity is not None
            and not _screen_shaped(raw_identity) and not _CREDENTIAL_RE.search(raw_identity)
            and raw_identity in self.__allowed
        )
        request_ok = (
            raw_request is not None
            and not _screen_shaped(raw_request) and not _CREDENTIAL_RE.search(raw_request)
        )
        if not identity_ok or not request_ok:
            # Correlation hashes the canonical request/identity and
            # the redacted canonical reason, so whitespace/control/
            # marker-shadow variants of one denial dedupe to exactly
            # one audit event while distinct identities that redact
            # alike stay distinct.
            correlation = hashlib.sha256(
                json.dumps([raw_request, raw_identity, redacted_reason],
                           ensure_ascii=True).encode()
            ).hexdigest()[:32]
            event = {
                "event_type": "logical_denial",
                "correlation_id": correlation,
                "request_id": clean_request,
                "identity": clean_identity,
                "reason": safe_reason,
                "executions": 0,
            }
            if correlation not in self.__seen_correlations:
                self.__seen_correlations[correlation] = None
                # Bounded retention (FIFO): replay of a correlation
                # evicted beyond this cap may re-audit; stated bound.
                while len(self.__seen_correlations) > MAX_SEEN_CORRELATIONS:
                    self.__seen_correlations.pop(next(iter(self.__seen_correlations)))
                self.__audit_events.append(event)
                if len(self.__audit_events) > MAX_AUDIT_EVENTS:
                    # Evict the event body only; the correlation hash
                    # is retained so replay stays exactly-one.
                    self.__audit_events.pop(0)
            return {
                "status": "refused",
                "error_type": "scoped_refusal",
                "request_id": clean_request,
                "identity": clean_identity,
                "reason": safe_reason,
                "executions": 0,
                "audit_event": dict(event),
            }
        own_base = self.__executions
        try:
            result = action()
        except BaseException as exc:
            label = (type(exc).__name__
                     if type(exc).__module__ == "builtins"
                     else "action_error")
            return {
                "status": "failed",
                "error_type": "action_failed",
                "request_id": clean_request,
                "identity": clean_identity,
                "executions": self.__executions,
                "reason": f"action_failed:{label}",
            }
        self.__executions += 1
        return {
            "status": "completed",
            "request_id": clean_request,
            "identity": clean_identity,
            # Own completion count, not inflated by reentrant runs.
            "executions": own_base + 1,
            "result": result,
        }
