"""UTP-110: synthesis prompt budget enforced without losing provenance.

Every accepted prompt is within the explicitly supplied, bounded
configured limit and retains required provenance (source links /
citations). Oversized, malformed, credential-shaped, or missing-policy
cases report a typed limited result instead of silently dropping
evidence or echoing unsafe input. No real provider is contacted and no
historical budget number is treated as configuration.

Identity disposition: a source/citation is an exact, unpadded,
NFKC-canonical string with no whitespace, brackets, control,
zero-width, or surrogate characters. URL userinfo and credential-shaped
text or sources are refused whole and never echoed. Identical excerpt
rows are de-duplicated and flagged; a repeated source with different
text is retained in the prompt, listed once in provenance, and flagged.
Receipts are HMAC-bound to the builder-issued result, so a forged or
mutated mapping cannot produce a complete receipt.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import re
import secrets
import unicodedata
from typing import Any, Iterable, Mapping, Optional
from urllib.parse import unquote, urlsplit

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





MAX_LIMIT = 200_000
MAX_EXCERPTS = 100
MAX_TEXT_CHARS = 200_000
MAX_SOURCE_CHARS = 2_048

_BINDING_SECRET = secrets.token_bytes(32)
_LIMITED_REASONS = frozenset({
    "no_evidence_excerpts", "malformed_excerpts", "too_many_excerpts",
    "malformed_excerpt_row", "missing_text_or_provenance",
    "invalid_text_or_provenance", "input_too_large",
    "unknown_or_invalid_limit", "required_citation_missing",
    "oversized_for_limit",
})
_CREDENTIAL_RE = re.compile(
    r"(?:sk|ghp|gho|ghu|ghs|ghr|github_pat|xox[baprs])[-_][a-z0-9][a-z0-9_-]{7,}"
    r"|akia[0-9a-z]{16}"
    r"|bearer\s+[a-z0-9._-]{12,}"
    r"|(?:api[_-]?key|access[_-]?token|auth[_-]?token|password|passwd|"
    r"client[_-]?secret|private[_-]?key)\s*[:=]\s*\S+"
    r"|-----begin [a-z ]*private key-----"
)
_COMPACT_CREDENTIAL_RE = re.compile(
    r"(?:sk|ghp|githubpat|xox[baprs])[a-z0-9]{20,}|akia[0-9a-z]{16}"
)
_LONG_BLOB_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{47,}")


def _limited(reason: str, *, limit: Optional[int], length: int) -> dict[str, Any]:
    return {
        "status": "limited", "reason": reason, "prompt": None,
        "length": length, "limit": limit, "provenance": [],
        "supported_claims_linked": False, "duplicates_removed": 0,
        "duplicate_sources": [],
    }


def _has_bad_chars(value: str, *, allow_newline_tab: bool = False) -> bool:
    for ch in value:
        if allow_newline_tab and ch in "\n\t":
            continue
        if unicodedata.category(ch) in ("Cc", "Cf", "Cs"):
            return True
    return False


_HOMOGLYPHS = {"\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p", "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u0456": "i", "\u0458": "j", "\u04bb": "h", "\u0455": "s", "\u043a": "k", "\u043c": "m", "\u043d": "h", "\u0442": "t", "\u0432": "b", "\u03b1": "a", "\u03b5": "e", "\u03bf": "o", "\u03c1": "p", "\u03c4": "t", "\u03bd": "v", "\u03ba": "k", "\u03c7": "x"}


def _credential_shaped(value: str) -> bool:
    if _screen_shaped(value):
        return True
    folded = unicodedata.normalize("NFKC", unquote(value)).casefold()
    folded = "".join(_HOMOGLYPHS.get(ch, ch) for ch in folded)
    folded = "".join(ch for ch in unicodedata.normalize("NFD", folded) if unicodedata.category(ch) != "Mn")
    if _CREDENTIAL_RE.search(folded):
        return True
    compact = re.sub(r"[^a-z0-9]", "", folded)
    for benign in ("secretary", "secretariat", "secretaries"):
        compact = compact.replace(benign, "")
    if any(marker in compact for marker in ("sklive","sktest","apikey","password","passwd","accesstoken","authtoken","bearer","xoxb","xoxa","xoxp","eyj","token","secret","credential")):
        return True
    if re.search(r"(?<![a-z])(auth|key|pwd)[-_. /]?\d", folded) or re.match(r"(auth|key|pwd)(\d|$)", compact):
        return True
    if _COMPACT_CREDENTIAL_RE.search(compact):
        return True
    for match in _LONG_BLOB_RE.finditer(value):
        blob = match.group(0)
        if any(c.isdigit() for c in blob) and any(c.isalpha() for c in blob) \
                and ("-" in blob or "_" in blob):
            return True
    return False


def _valid_source(source: Any) -> bool:
    if type(source) is not str or not source or len(source) > MAX_SOURCE_CHARS:
        return False
    if source != source.strip() or unicodedata.normalize("NFKC", source) != source:
        return False
    if any(ch.isspace() or ch in "[]" for ch in source):
        return False
    if _has_bad_chars(source) or _credential_shaped(source):
        return False
    if "://" in source:
        try:
            parsed = urlsplit(source)
        except ValueError:
            return False
        if parsed.username is not None or parsed.password is not None:
            return False
        query = parsed.query.casefold()
        if any(key in query for key in (
                "api_key=", "apikey=", "access_token=", "auth_token=",
                "password=", "secret=", "token=")):
            return False
    return True


def _valid_text(text: Any) -> Optional[str]:
    if type(text) is not str:
        return None
    if len(text) > MAX_TEXT_CHARS:
        return None
    stripped = text.strip()
    if not stripped or _has_bad_chars(stripped, allow_newline_tab=True):
        return None
    if _credential_shaped(stripped):
        return None
    return stripped


def _binding(result: Mapping[str, Any]) -> str:
    core = {key: result.get(key) for key in (
        "status", "reason", "prompt", "length", "limit", "provenance",
        "supported_claims_linked", "duplicates_removed", "duplicate_sources")}
    payload = json.dumps(core, sort_keys=True, separators=(",", ":"),
                         ensure_ascii=False).encode("utf-8")
    return hmac.new(_BINDING_SECRET, payload, hashlib.sha256).hexdigest()


def build_synthesis_prompt(
    excerpts: Iterable[Mapping[str, Any]],
    *,
    configured_limit: Optional[int],
    required_citation: Optional[str] = None,
) -> dict[str, Any]:
    """Build a prompt from permitted excerpts under an explicit limit.

    Each excerpt is exactly {"text": str, "source": str}. The serialized
    prompt carries each retained excerpt with its source. If the whole
    serialized prompt exceeds the limit, or the required citation is
    absent, a typed limited result is returned and no evidence is
    silently dropped to make it fit.
    """
    if type(configured_limit) is not int or not 1 <= configured_limit <= MAX_LIMIT:
        return _limited("unknown_or_invalid_limit", limit=None, length=0)
    if required_citation is not None and not _valid_source(required_citation):
        return _limited("required_citation_missing",
                        limit=configured_limit, length=0)
    if excerpts is None or isinstance(excerpts, (str, bytes, Mapping)):
        return _limited("no_evidence_excerpts",
                        limit=configured_limit, length=0)
    rows: list[Any] = []
    try:
        if type(excerpts) in (list, tuple):
            if len(excerpts) > MAX_EXCERPTS:
                return _limited("too_many_excerpts",
                                limit=configured_limit, length=0)
            rows = list(excerpts)
        else:
            iterator = iter(excerpts)
            for _ in range(MAX_EXCERPTS + 1):
                try:
                    rows.append(next(iterator))
                except StopIteration:
                    break
            if len(rows) > MAX_EXCERPTS:
                return _limited("too_many_excerpts",
                                limit=configured_limit, length=0)
    except BaseException:
        return _limited("malformed_excerpts",
                        limit=configured_limit, length=0)
    if not rows:
        return _limited("no_evidence_excerpts",
                        limit=configured_limit, length=0)

    parts: list[str] = []
    provenance: list[str] = []
    seen_rows: set[tuple[str, str]] = set()
    seen_sources: set[str] = set()
    duplicate_sources: list[str] = []
    duplicates_removed = 0
    for row in rows:
        if type(row) is not dict or set(row) != {"text", "source"}:
            return _limited("malformed_excerpt_row",
                            limit=configured_limit, length=0)
        raw_text, raw_source = row["text"], row["source"]
        if type(raw_text) is str and len(raw_text) > MAX_TEXT_CHARS:
            return _limited("input_too_large",
                            limit=configured_limit, length=0)
        text = _valid_text(raw_text)
        if text is None or not _valid_source(raw_source):
            reason = ("missing_text_or_provenance"
                      if (type(raw_text) is str and not raw_text.strip())
                      or (type(raw_source) is str and not raw_source.strip())
                      else "invalid_text_or_provenance")
            return _limited(reason, limit=configured_limit, length=0)
        source = raw_source
        if (text, source) in seen_rows:
            duplicates_removed += 1
            if source not in duplicate_sources:
                duplicate_sources.append(source)
            continue
        seen_rows.add((text, source))
        if source in seen_sources and source not in duplicate_sources:
            duplicate_sources.append(source)
        seen_sources.add(source)
        if source not in provenance:
            provenance.append(source)
        parts.append(f"{text} [{source}]")

    prompt = "\n".join(parts)
    length = len(prompt)
    if required_citation is not None and required_citation not in provenance:
        return _limited("required_citation_missing",
                        limit=configured_limit, length=length)
    if length > configured_limit:
        return _limited("oversized_for_limit",
                        limit=configured_limit, length=length)
    result: dict[str, Any] = {
        "status": "accepted",
        "reason": "within_limit_provenance_retained",
        "prompt": prompt,
        "length": length,
        "limit": configured_limit,
        "provenance": provenance,
        "supported_claims_linked": bool(provenance) and all(
            f"[{src}]" in prompt for src in provenance),
        "duplicates_removed": duplicates_removed,
        "duplicate_sources": duplicate_sources,
    }
    result["binding"] = _binding(result)
    return result


def synthesis_receipt(result: Mapping[str, Any], *,
                      synthesis_ok: bool) -> dict[str, Any]:
    """Answer receipt: only a builder-bound accepted result can complete."""
    if type(result) is not dict:
        return {"status": "limited", "reason": "malformed_result",
                "provenance": [], "supported_claims_linked": False}
    if result.get("status") == "limited":
        reason = result.get("reason")
        return {"status": "limited",
                "reason": reason if reason in _LIMITED_REASONS else "malformed_result",
                "provenance": [], "supported_claims_linked": False}
    binding = result.get("binding")
    try:
        bound = type(binding) is str and hmac.compare_digest(
            binding, _binding(result))
    except Exception:
        bound = False
    if result.get("status") != "accepted" or not bound:
        return {"status": "limited", "reason": "unbound_result",
                "provenance": [], "supported_claims_linked": False}
    if type(synthesis_ok) is not bool:
        return {"status": "limited", "reason": "invalid_synthesis_ok",
                "provenance": [], "supported_claims_linked": False}
    provenance = list(result["provenance"])
    if not synthesis_ok:
        return {"status": "synthesis_failed", "reason": "synthesis_failed",
                "provenance": provenance, "supported_claims_linked": False}
    return {"status": "complete", "reason": "synthesis_complete",
            "provenance": provenance, "supported_claims_linked": True}
