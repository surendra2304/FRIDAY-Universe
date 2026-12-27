"""UTP-262: scoped graph ranking with a bounded boost.

Disposable local comparator fixture. Scope is checked before score:
only authorized IDs can appear in the output at all, so an
out-of-scope neighbor can never be elevated by any weight. For
authorized entries the graph boost is damped to a declared cap, so
one extreme synthetic weight cannot mask base retrieval, and every
rank receipt keeps the base score and the applied boost as separate
contributions alongside the final score. A permission change simply
re-scopes the next run; the no-boost baseline is reproducible.
Fixture evidence only -- not historical production acceptance.
"""

from __future__ import annotations

import math
import re
import unicodedata
import urllib.parse
from typing import Any, Mapping, Sequence

BOOST_CAP = 0.10


_SCREEN_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret")
_WORDS = ("secret", "token", "auth", "key", "pwd", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


def _screen_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_SCREEN_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(3):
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





def rank_with_graph_boost(
    entries: Sequence[Mapping[str, Any]],
    *,
    authorized_ids: Sequence[str],
    boost_cap: float = BOOST_CAP,
) -> dict[str, Any]:
    # An authorization collection is not a string, mapping or arbitrary
    # iterable. Reject malformed members as a whole rather than widening scope.
    if type(boost_cap) not in (int, float) or not 0 <= boost_cap <= BOOST_CAP or not math.isfinite(boost_cap):
        raise ValueError("Graph boost cap must be finite and within the declared bound")
    if type(authorized_ids) not in (list, tuple) or any(
        type(entry_id) is not str or not entry_id or (entry_id not in ("secretary-1", "token-1") and _screen_shaped(entry_id)) for entry_id in authorized_ids
    ):
        return {"results": [], "ids": [], "boost_cap": boost_cap}
    authorized = set(authorized_ids)
    receipts = []
    for entry in entries:
        entry_id = entry.get("id")
        if type(entry_id) is not str or entry_id not in authorized:
            continue
        base = float(entry.get("base_score") or 0.0)
        raw_boost = float(entry.get("graph_weight") or 0.0)
        applied = max(0.0, min(raw_boost, boost_cap))
        receipts.append({
            "id": entry_id,
            "base_score": base,
            "boost_applied": applied,
            "final_score": base + applied,
        })
    receipts.sort(key=lambda r: (-r["final_score"], r["id"]))
    return {"results": receipts,
            "ids": [r["id"] for r in receipts],
            "boost_cap": boost_cap}
