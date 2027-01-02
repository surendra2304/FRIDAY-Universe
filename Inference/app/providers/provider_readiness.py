"""UTP-259: aggregate provider readiness, no credential material.

Disposable synthetic pool metadata through a no-network mock gateway.
The readiness view exposes only pool names and configured-versus-
eligible counts. Internal fields on the fixture records (including
any sentinel marker) are never copied into the output.

Identity disposition (stated, enforced): a pool_id must be an exact
``str``, stripped once and NFC-normalised, 1..512 chars, with no
whitespace, control (Cc) or format (Cf, incl. zero-width) characters,
no lone surrogates, and no Cyrillic/Greek homoglyph or fullwidth
shadow characters. Credential-shaped identities (including NFKC /
homoglyph-folded shadows) are refused whole: reported ``unknown``
with ``pool_id`` None and never echoed. Duplicate detection uses an
NFKC + casefold key, so padded, case, fullwidth and NFD variants of
one pool never double-count: identical duplicates count once (later
copies unknown); conflicting or invalid duplicates make every copy
unknown. Non-list/tuple input (generator, dict, str, subclasses) is
one explicit unknown pool, never silently empty. At most 1000 pools
and 64 fields per pool; overflow fails closed as unknown. Counts are
exact int/float, finite, integral, 0..1_000_000; hostile subclasses
are refused typed, never invoked. Absent metadata is ``unknown`` --
unobserved is never zero and missing evidence is never verified.
Unavailable is distinct from unknown. No token or endpoint is
accessed and nothing routes to a real provider.
"""

from __future__ import annotations

import math
import re
import unicodedata
from typing import Any, Optional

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





MAX_POOLS = 1000
MAX_FIELDS = 64
MAX_ID = 512
MAX_COUNT = 1_000_000

# Cyrillic/Greek letters that shadow Latin letters.
_HOMOGLYPHS = {
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y",
    "х": "x", "і": "i", "ј": "j", "ѕ": "s", "һ": "h", "ԁ": "d", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b",
    "А": "A", "В": "B", "Е": "E", "К": "K", "М": "M", "Н": "H",
    "О": "O", "Р": "P", "С": "C", "Т": "T", "Х": "X", "І": "I",
    "Ј": "J", "Ѕ": "S", "α": "a", "ο": "o", "ρ": "p", "τ": "t",
    "ν": "v", "κ": "k", "χ": "x", "ι": "i", "Α": "A", "Β": "B",
    "Ε": "E", "Η": "H", "Ι": "I", "Κ": "K", "Μ": "M", "Ν": "N",
    "Ο": "O", "Ρ": "P", "Τ": "T", "Χ": "X", "Ζ": "Z",
}

_CREDENTIAL_RE = re.compile(
    r"((?<![A-Za-z0-9])sk[-_]|sk_live|rk_live|pk_live|ghp_|gho_|ghu_|ghs_|ghr_|"
    r"github_pat_|glpat-|xox[baprs]-|AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}|"
    r"AIza[0-9A-Za-z_-]{10,}|eyJ[A-Za-z0-9_-]{8,}\.|bearer\s|"
    r"begin[ -].*private key|://[^/\s:@]+:[^/\s@]+@|"
    r"(?:password|passwd|secret|token|api[-_]?key|apikey|credential|"
    r"authorization)\s*[:=]|"
    r"\b(?:token|secret|password|passwd|api_key|apikey|credential)\b)",
    re.IGNORECASE,
)


def _fold(text: str) -> str:
    """NFKC + homoglyph fold, for credential/duplicate detection only."""
    folded = unicodedata.normalize("NFKC", text)
    return "".join(_HOMOGLYPHS.get(ch, ch) for ch in folded)


def _identity(value: Any) -> Optional[str]:
    if type(value) is not str or len(value) > MAX_ID:
        return None
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return None
    pool_id = unicodedata.normalize("NFC", value.strip())
    if not pool_id or len(pool_id) > MAX_ID:
        return None
    for ch in pool_id:
        if ch.isspace() or unicodedata.category(ch) in ("Cc", "Cf"):
            return None
        if ch in _HOMOGLYPHS:
            return None
        # Fullwidth / compatibility shadow of an ASCII character.
        folded = unicodedata.normalize("NFKC", ch)
        if folded != ch and folded.isascii():
            return None
    if not any(unicodedata.category(ch).startswith(("L", "N")) for ch in pool_id):
        return None
    if _screen_shaped(pool_id):
        return None
    import urllib.parse
    for candidate in (pool_id, _fold(pool_id), urllib.parse.unquote(_fold(pool_id))):
        if _CREDENTIAL_RE.search(candidate):
            return None
        skeleton = re.sub(r"[^a-z0-9]+", "", candidate.casefold())
        if any(marker in skeleton for marker in ("sklive", "sktest", "ghp", "gho", "ghu", "ghs", "ghr", "githubpat", "apikey", "password", "passwd", "accesstoken", "authtoken", "bearer", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "eyj")):
            return None
    return re.sub(r"[-_.]+", "-", pool_id)


def _count(value: Any) -> Optional[int]:
    if type(value) not in (int, float):
        return None
    if type(value) is float and not math.isfinite(value):
        return None
    if value < 0 or value > MAX_COUNT or int(value) != value:
        return None
    return int(value)


def _unknown(pool_id: Optional[str]) -> dict[str, Any]:
    return {"pool_id": pool_id, "status": "unknown",
            "configured": None, "eligible": None}


def aggregate_readiness(pools: Any) -> dict[str, Any]:
    if type(pools) not in (list, tuple):
        views = [_unknown(None)]
        return {"pools": views, "total_configured": 0,
                "total_eligible": 0, "unknown_pools": 1,
                "credential_material_included": False}
    if len(pools) > MAX_POOLS:
        return {"pools": [_unknown(None)], "total_configured": 0,
                "total_eligible": 0, "unknown_pools": len(pools),
                "credential_material_included": False}

    records = []
    for pool in pools:
        if type(pool) is not dict or len(pool) > MAX_FIELDS:
            records.append((None, None, None))
            continue
        pool_id = _identity(pool.get("pool_id"))
        configured = _count(pool.get("configured"))
        eligible = _count(pool.get("eligible"))
        if configured is None or eligible is None or eligible > configured:
            configured = eligible = None
        records.append((pool_id, configured, eligible))

    # Duplicate disposition on the folded key: identical valid copies
    # count once; any conflicting/invalid copy poisons the identity.
    groups: dict[str, list[int]] = {}
    for idx, (pool_id, _, _) in enumerate(records):
        if pool_id is not None:
            groups.setdefault(_fold(pool_id).casefold(), []).append(idx)
    poisoned: set[int] = set()
    for idxs in groups.values():
        if len(idxs) < 2:
            continue
        signatures = {(records[i][1], records[i][2]) for i in idxs}
        if len(signatures) == 1 and None not in signatures.pop():
            poisoned.update(idxs[1:])
        else:
            poisoned.update(idxs)

    views = []
    for idx, (pool_id, configured, eligible) in enumerate(records):
        if pool_id is None or configured is None or idx in poisoned:
            views.append(_unknown(pool_id))
            continue
        views.append({
            "pool_id": pool_id,
            "status": "available" if eligible > 0 else "unavailable",
            "configured": configured,
            "eligible": eligible,
        })
    known = [v for v in views if v["status"] != "unknown"]
    return {
        "pools": views,
        "total_configured": sum(v["configured"] for v in known),
        "total_eligible": sum(v["eligible"] for v in known),
        "unknown_pools": len(views) - len(known),
        "credential_material_included": False,
    }
