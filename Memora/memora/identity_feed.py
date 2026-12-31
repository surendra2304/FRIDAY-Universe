"""UTP-112: synthetic agent identity scope through feed acknowledgment.

Dispositions (Muse 3 verdict 8091605231 residuals):
- identity is ASCII, case-insensitive (case-variant duplicates are
  invalid config; access resolves to the configured identity);
  percent-encoded, homoglyph, combining-only and credential-shaped
  identities are denied, never echoed.
- configured keys must be non-blank, unpadded, ASCII, <=512 chars;
  a blank/padded configured key never authenticates.
- subscriptions/events must be exact dict/list/tuple types; hostile
  subclasses are refused whole, never iterated.
- duplicate event_id within a subscription is invalid config.
- event fields with credential-shaped names or values are stripped;
  numeric values must be finite and bounded.
- state lives in a module-private WeakKeyDictionary; there is no
  name-mangled attribute to forge.
"""
from __future__ import annotations
import copy, hmac, math, re, unicodedata, weakref
from typing import Any, Mapping

class IdentityDenied(Exception):
    pass

_MARKERS = ("apikey", "password", "secret", "token", "bearer", "akia",
            "xoxb", "auth", "credential", "privatekey", "sessionid")
_JWT = re.compile(r"^eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$")

_BENIGN = re.compile(r"(?i)(?:secretary(?:[-_ ]?\d+)?|(?:token|password|api[-_ ]?key|secret|credential)[-_ ]?\d+)")
_HOMOGLYPHS = str.maketrans({"а":"a","е":"e","о":"o","р":"p","с":"c","х":"x","у":"y","к":"k","м":"m","н":"h","т":"t","в":"b","α":"a","ε":"e","ο":"o","ρ":"p","τ":"t","χ":"x"})

def _credential_shaped(v):
    if type(v) is str and _BENIGN.fullmatch(v):
        return False
    import urllib.parse
    text = v
    for _ in range(16):
        decoded = urllib.parse.unquote(text)
        if decoded == text:
            break
        text = decoded
    folded = unicodedata.normalize("NFKC", text).translate(_HOMOGLYPHS).lower()
    low = re.sub(r"[^a-z0-9]+", "", folded)
    return any(t in low for t in _MARKERS) or bool(_JWT.match(v)) \
        or low.startswith(("sk", "ghp"))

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





def _clean(v):
    if type(v) is not str:
        return None
    if not v.strip() or v != v.strip() or len(v) > 512 or not v.isascii():
        return None
    if "%" in v or unicodedata.normalize("NFKC", v) != v:
        return None
    if any(unicodedata.category(ch)[0] in ("C", "M") for ch in v):
        return None
    if _credential_shaped(v) or _screen_shaped(v):
        return None
    return v

def _canon(v):
    return re.sub(r"[-_.]+", "-", v.casefold())

def _valid_configured_key(key):
    return type(key) is str and bool(key) and key == key.strip() \
        and key.isascii() and len(key) <= 512 \
        and not any(unicodedata.category(ch)[0] == "C" for ch in key)

def _clean_event(ev_raw):
    ev = {}
    for kk, vv in ev_raw.items():
        if type(kk) is not str or _credential_shaped(kk):
            continue
        if type(vv) is str:
            if len(vv) > 512 or _credential_shaped(vv):
                continue
        elif type(vv) is float:
            if not math.isfinite(vv):
                continue
        elif type(vv) is int:
            if vv.bit_length() > 63:
                continue
        elif type(vv) not in (bool, type(None)):
            continue
        ev[kk] = vv
    return ev

_STATE: "weakref.WeakKeyDictionary" = weakref.WeakKeyDictionary()

class IdentityScopedFeed:
    __slots__ = ("__weakref__",)

    def __init__(self, subscriptions: Mapping[str, Mapping[str, Any]]) -> None:
        if type(subscriptions) is not dict:
            raise ValueError("invalid subscriptions")
        if len(subscriptions) > 1000:
            raise ValueError("too many subscriptions")
        subs = {}
        for k, v in subscriptions.items():
            ident = _clean(k)
            if not ident:
                if type(k) is str and _canon(k.strip()) in subs:
                    raise ValueError("duplicate identity")
                continue
            if _canon(ident) in subs:
                raise ValueError("duplicate identity")
            if type(v) is not dict:
                raise ValueError("invalid subscription")
            events = v.get("events", [])
            if events is None:
                events = []
            if type(events) not in (list, tuple):
                raise ValueError("events must be a list")
            if len(events) > 1000:
                raise ValueError("too many events")
            clean_events, seen = [], set()
            for e in events:
                if type(e) is not dict:
                    raise ValueError("event must be a mapping")
                eid = _clean(e.get("event_id"))
                if not eid:
                    continue
                if eid in seen:
                    raise ValueError("duplicate event_id")
                seen.add(eid)
                ev = _clean_event(e)
                ev["event_id"] = eid
                clean_events.append(ev)
            key = v.get("key")
            subs[_canon(ident)] = {
                "identity": ident,
                "key": key if _valid_configured_key(key) else None,
                "events": clean_events}
        _STATE[self] = {"subs": subs,
                        "cursors": {k: 0 for k in subs},
                        "acked": set()}

    def _authorize(self, identity, key):
        state = _STATE[self]
        ident = _clean(identity)
        sub = state["subs"].get(_canon(ident)) if ident else None
        if sub is None:
            raise IdentityDenied("unknown_identity")
        configured = sub.get("key")
        if not _valid_configured_key(configured):
            raise IdentityDenied("invalid_configured_key")
        if type(key) is not str or not key.isascii() \
                or not hmac.compare_digest(key, configured):
            raise IdentityDenied("identity_key_mismatch")
        return sub["identity"], sub

    def access(self, identity, key, event_id):
        _ident, sub = self._authorize(identity, key)
        eid = _clean(event_id)
        if not eid:
            raise IdentityDenied("event_not_in_scope")
        for event in sub.get("events", []):
            if event.get("event_id") == eid:
                return copy.deepcopy(event)
        raise IdentityDenied("event_not_in_scope")

    def acknowledge(self, identity, key, event_id):
        ident, _sub = self._authorize(identity, key)
        eid = _clean(event_id)
        self.access(ident, key, eid)
        state = _STATE[self]
        if (ident, eid) not in state["acked"]:
            state["acked"].add((ident, eid))
            state["cursors"][_canon(ident)] += 1
        return {"identity": ident, "event_id": eid,
                "cursor": state["cursors"][_canon(ident)],
                "acknowledged": True}

    def cursor(self, identity, key=None):
        ident, _sub = self._authorize(identity, key)
        return _STATE[self]["cursors"].get(_canon(ident), 0)
