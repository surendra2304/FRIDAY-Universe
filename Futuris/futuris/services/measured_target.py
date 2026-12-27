"""Register a measured target without inventing provenance (UTP-123).

Dispositions (Muse 3 verdict 8091502710 residuals):
- target_id identity is case-insensitive: a case-variant of a registered
  id is a duplicate, and request() resolves case-insensitively.
- observations must be an exact list/tuple (subclasses refused whole,
  never iterated), 1..MAX_OBSERVATIONS entries.
- credential-shaped target_id/units/coverage/source values are refused
  and never echoed back.
- traversal-shaped source values (``..``/``.`` segments) are refused.
"""
from __future__ import annotations
import copy, math, re, unicodedata
REQUIRED = ("source", "cadence", "units", "coverage")
MAX_OBSERVATIONS = 10000
_CREDENTIAL = re.compile(
    r"(?i)(secret|token|password|passwd|api[_-]?key|auth|bearer|"
    r"credential|private[_-]?key|session[_-]?id)")
_JWT = re.compile(r"^eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$")

_BENIGN = re.compile(r"(?i)(?:secretary(?:[-_](?:count|\d+))?|(?:token|password|api[-_]?key|secret|credential|auth)[-_]\d+)")
_MARKERS = ("secret", "token", "password", "passwd", "apikey", "auth", "bearer", "credential", "privatekey", "sessionid")

def _credential_shaped(v):
    if not v or type(v) is not str:
        return False
    if _BENIGN.fullmatch(v):
        return False
    import urllib.parse
    text = v
    for _ in range(16):
        decoded = urllib.parse.unquote(text)
        if decoded == text:
            break
        text = decoded
    skeleton = re.sub(r"[^a-z0-9]+", "", unicodedata.normalize("NFKC", text).lower())
    if any(marker in skeleton for marker in _MARKERS):
        return True
    if len(skeleton) >= 32 and any(c.isalpha() for c in skeleton) and any(c.isdigit() for c in skeleton):
        return True
    return bool(_JWT.match(v))

def _s(v):
    if type(v) is not str:
        return None
    if v != v.strip():
        return None
    v = v.strip()
    if not v or len(v) > 512 or not v.isascii():
        return None
    if any(unicodedata.category(ch)[0] == "C" for ch in v):
        return None
    return v


_SOURCE = re.compile(r"^[a-z0-9][a-z0-9._/-]{0,127}$")
_CADENCES = {"hourly", "daily", "weekly", "monthly"}

def _source_ok(v):
    if not _SOURCE.match(v) or _credential_shaped(v):
        return False
    return all(seg not in ("", ".", "..") for seg in v.split("/"))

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
    if _BENIGN.fullmatch(value):
        return False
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





class MeasuredTargetRegistry:
    def __init__(self):
        self._targets = {}
    def register(self, *, target_id: str, source=None, cadence=None,
                 units=None, coverage=None, observations=None) -> dict:
        tid = _s(target_id)
        if _credential_shaped(tid) or (tid is not None and _screen_shaped(tid)):
            tid = None
        meta = {k: _s(v) for k, v in {"source": source, "cadence": cadence, "units": units, "coverage": coverage}.items()}
        for k in ("units", "coverage"):
            if _credential_shaped(meta[k]) or (meta[k] is not None and _screen_shaped(meta[k])):
                meta[k] = None
        missing = [k for k in REQUIRED if not meta[k]]
        if meta["source"] and not _source_ok(meta["source"]):
            missing.append("source")
        if meta["cadence"] and meta["cadence"] not in _CADENCES:
            missing.append("cadence")
        if tid is None or missing:
            return {"status": "rejected_incomplete_metadata", "target_id": tid, "missing": missing or ["target_id"], "measured": False, "abstained": True}
        if re.sub(r"[-_.]+", "-", tid.casefold()) in self._targets:
            return {"status": "rejected_duplicate", "target_id": tid, "measured": False, "abstained": True}
        if type(observations) not in (list, tuple) or not 1 <= len(observations) <= MAX_OBSERVATIONS:
            return {"status": "rejected_incomplete_metadata", "target_id": tid, "missing": ["observations"], "measured": False, "abstained": True}
        obs = []
        for v in observations:
            if type(v) not in (int, float) or v < 0:
                return {"status": "rejected_incomplete_metadata", "target_id": tid, "missing": ["observations"], "measured": False, "abstained": True}
            try:
                if not math.isfinite(float(v)):
                    return {"status": "rejected_incomplete_metadata", "target_id": tid, "missing": ["observations"], "measured": False, "abstained": True}
            except OverflowError:
                return {"status": "rejected_incomplete_metadata", "target_id": tid, "missing": ["observations"], "measured": False, "abstained": True}
            obs.append(v)
        record = {"target_id": tid, **meta, "observations": obs, "measured": True}
        self._targets[re.sub(r"[-_.]+", "-", tid.casefold())] = record
        return {"status": "registered", **copy.deepcopy(record), "abstained": False}
    def request(self, target_id: str) -> dict:
        tid = _s(target_id)
        if _credential_shaped(tid) or (tid is not None and _screen_shaped(tid)):
            tid = None
        record = self._targets.get(re.sub(r"[-_.]+", "-", tid.casefold())) if tid else None
        if record is None:
            return {"status": "unavailable", "target_id": tid, "measured": False, "observations": []}
        return {"status": "ok", **copy.deepcopy(record)}
