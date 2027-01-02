"""UTP-124: scoped refusal with one attributable audit event.

A denied fixture produces a typed refusal and exactly one correlated
logical denial receipt in the audit output, and executes zero times.
An allowed no-op executes once under the expected identity. Audit
output retains the refusal reason without any credential marker.
Replay of the same denial does not duplicate the audit event.
"""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from urllib.parse import unquote
from typing import Any, Callable, Iterable

MAX_REASON_CHARS = 512
MAX_AUDIT_EVENTS = 1024
MAX_SEEN_CORRELATIONS = 8192


def _clean(value):
    if type(value) is not str:
        return None
    if value != value.strip():
        return None
    value = value.strip()
    if not value or len(value) > 512 or not value.isascii():
        return None
    if any(unicodedata.category(ch)[0] == "C" for ch in value):
        return None
    return value


_HOMOGLYPHS = {"\u0430":"a","\u0435":"e","\u043e":"o","\u0440":"p","\u0441":"c","\u0445":"x","\u0443":"y","\u0456":"i","\u0458":"j","\u04bb":"h","\u043c":"m","\u0442":"t","\u0432":"b","\u043a":"k","\u043d":"h","\u03b1":"a","\u03bf":"o","\u03c1":"p","\u03b5":"e","\u03b9":"i"}
_CRED_PATTERNS = (
    re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{8,}"),
    re.compile(r"\bghp_[A-Za-z0-9]{8,}"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{8,}"),
    re.compile(r"\bAKIA[0-9A-Z]{12,}"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{8,}"),
    re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{4,}\.[A-Za-z0-9_-]{4,}"),
    re.compile(r"(?i)\b(?:api[\s._-]?key|password|passwd|secret|access[\s._-]?token|auth[\s._-]?token|bearer)\b\s*[:=]\s*\S+"),
    re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._-]{12,}"),
)
_CRED_TOKENS = {"apikey","password","passwd","secret","token","bearer","akia","xoxb","ghp","sk"}


def _fold_text(value):
    folded = unicodedata.normalize("NFKC", value)
    for _ in range(16):
        decoded = unquote(folded)
        if decoded == folded:
            break
        folded = unicodedata.normalize("NFKC", decoded)
    return "".join(_HOMOGLYPHS.get(ch, ch) for ch in folded)


def _alnum_fold(value):
    return "".join(ch for ch in _fold_text(value).casefold() if ch.isalnum())


def _credential_shaped(value, strict_id=False):
    if type(value) is not str:
        return False
    folded = _fold_text(value)
    if any(p.search(folded) for p in _CRED_PATTERNS):
        return True
    tokens = [x for x in re.split(r"[^A-Za-z0-9]+", folded.casefold()) if x]
    if any(x in _CRED_TOKENS for x in tokens) and (strict_id or len(tokens) == 1):
        return True
    joined = "".join(tokens)
    if any(m in joined for m in ("apikey", "accesstoken", "authtoken")):
        return True
    compact = re.sub(r"[^A-Za-z0-9_-]", "", folded)
    return (len(compact) >= 40 and any(c.isdigit() for c in compact)
            and any(c.isalpha() for c in compact)
            and compact == folded.strip())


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





class ScopedRefusalGate:
    """Identity-scoped gate with attributable denial auditing."""

    def __init__(self, allowed_identities: Iterable[str]) -> None:
        allowed = set()
        if type(allowed_identities) in (list, tuple, set, frozenset) and len(allowed_identities) <= 10000:
            try:
                for item in allowed_identities:
                    cleaned = _clean(item)
                    if cleaned is not None and not _credential_shaped(cleaned, strict_id=True) and not _screen_shaped(cleaned):
                        allowed.add(re.sub(r"[-_.]+", "-", cleaned.casefold()))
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
        credential_marker: str | None,
        request_id: str,
        reason: str,
        action: Callable[[], Any],
    ) -> dict[str, Any]:
        marker = None
        if isinstance(credential_marker, str) and credential_marker:
            try:
                raw_marker = str.__str__(credential_marker)
                # Normalize the marker the same way values are cleaned:
                # strip controls and padding so variants still match.
                marker = "".join(
                    ch for ch in raw_marker
                    if unicodedata.category(ch)[0] != "C").strip() or None
            except Exception:
                marker = None

        def fold(text):
            # Per-character fold with an index map back to the
            # original, so length-changing folds (ß -> ss) and
            # combining marks (NFD) cannot misalign the redaction.
            shadow_chars, index_map = [], []
            for i, ch in enumerate(text):
                if unicodedata.category(ch)[0] == "C":
                    continue
                decomposed = unicodedata.normalize("NFKD", ch)
                for part in decomposed:
                    if unicodedata.category(part) == "Mn":
                        continue
                    if "\uff01" <= part <= "\uff5e":
                        part = chr(ord(part) - 0xFEE0)
                    for folded in part.casefold():
                        shadow_chars.append(folded)
                        index_map.append(i)
            return "".join(shadow_chars), index_map

        def redact(value):
            if value is None:
                return None
            value = "".join(ch for ch in value
                            if unicodedata.category(ch)[0] != "C")
            if marker:
                shadow, index_map = fold(value)
                needle, _ = fold(marker)
                if needle:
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
            # Variant shadows (percent-encoded, separator-inserted,
            # homoglyph) that span redaction cannot align: refuse the
            # whole field rather than echo a variant verbatim.
            if marker and _alnum_fold(marker) and _alnum_fold(marker) in _alnum_fold(value):
                return "[redacted]"
            return value

        raw_identity = _clean(identity)
        raw_request = _clean(request_id)
        clean_identity = redact(raw_identity)
        clean_request = redact(raw_request)
        identity_cred = _credential_shaped(raw_identity, strict_id=True) or (raw_identity is not None and _screen_shaped(raw_identity))
        if identity_cred:
            clean_identity = "[redacted]"
        if _credential_shaped(raw_request, strict_id=True):
            clean_request = "[redacted]"
        # Pre-truncate before redaction: huge reasons are bounded work.
        full_reason = reason if type(reason) is str else ""
        raw_reason = full_reason[:4096]
        if _credential_shaped(full_reason) or (
                marker and _alnum_fold(marker)
                and _alnum_fold(marker) in _alnum_fold(full_reason)):
            # Credential/marker anywhere in the full reason (including
            # beyond the 4096 pre-truncate): generic reason, no fragment.
            safe_reason = "refused"
            if marker and _alnum_fold(marker) in _alnum_fold(raw_reason):
                safe_reason = redact(raw_reason.strip()) or "refused"
                if _alnum_fold(marker) in _alnum_fold(safe_reason):
                    safe_reason = "refused"
                safe_reason = safe_reason[:MAX_REASON_CHARS]
        else:
            safe_reason = (redact(raw_reason.strip()) or "refused")[:MAX_REASON_CHARS]
        # Authorization checks the unredacted identity; redaction is
        # display-only and can never grant access.
        if (raw_identity is None or clean_request is None or identity_cred
                or re.sub(r"[-_.]+", "-", raw_identity.casefold()) not in self.__allowed):
            # Correlation hashes the unredacted cleaned values, so
            # distinct identities that redact alike stay distinct.
            correlation = hashlib.sha256(
                json.dumps([raw_request, raw_identity,
                            full_reason.strip()],
                           ensure_ascii=True).encode()
            ).hexdigest()[:16]
            event = {
                "event_type": "logical_denial",
                "correlation_id": correlation,
                "request_id": clean_request,
                "identity": clean_identity,
                "reason": safe_reason,
                "executions": 0,
            }
            if correlation in self.__seen_correlations and marker:
                # Remediate a stored event written before the marker was
                # known: redact marker/variants in place, no duplicate.
                for stored in self.__audit_events:
                    if stored["correlation_id"] == correlation:
                        for key in ("request_id", "identity", "reason"):
                            val = stored.get(key)
                            if type(val) is str and _alnum_fold(marker) in _alnum_fold(val):
                                stored[key] = redact(val)
                                if _alnum_fold(marker) in _alnum_fold(stored[key] or ""):
                                    stored[key] = "[redacted]" if key != "reason" else "refused"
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
