"""UTP-112: synthetic agent identity scope through feed acknowledgment."""
from __future__ import annotations
import copy, hmac, unicodedata
from typing import Any, Mapping

class IdentityDenied(Exception):
    pass

def _clean(v):
    if type(v) is not str:
        return None
    if not v.strip() or v != v.strip() or len(v) > 512:
        return None
    if unicodedata.normalize("NFKC", v) != v:
        return None
    if any(unicodedata.category(ch)[0] == "C" for ch in v):
        return None
    _low = v.lower().replace(" ", "").replace("_", "").replace("-", "")
    if any(t in _low for t in ("apikey", "password", "secret", "token", "sk", "ghp", "bearer", "akia", "xoxb")):
        return None
    return v

class IdentityScopedFeed:
    def __init__(self, subscriptions: Mapping[str, Mapping[str, Any]]) -> None:
        self.__subs = {}
        if isinstance(subscriptions, Mapping):
            try:
                items = list(subscriptions.items())
            except Exception:
                raise ValueError("invalid subscriptions") from None
            if len(items) > 1000:
                raise ValueError("too many subscriptions")
            _seen_names = set()
            for k, v in items:
                if type(k) is str and k.strip():
                    if k.strip() in _seen_names:
                        raise ValueError("duplicate identity")
                    _seen_names.add(k.strip())
                ident = _clean(k)
                if not ident:
                    continue
                if ident in self.__subs:
                    raise ValueError("duplicate identity")
                if not isinstance(v, Mapping):
                    continue
                try:
                    sub = dict(v.items())
                except Exception:
                    raise ValueError("invalid subscription") from None
                events = sub.get("events", [])
                if events is None:
                    events = []
                if not isinstance(events, (list, tuple)):
                    raise ValueError("events must be a list")
                if len(events) > 1000:
                    raise ValueError("too many events")
                clean_events = []
                seen = set()
                for e in events:
                    if not isinstance(e, Mapping):
                        raise ValueError("event must be a mapping")
                    try:
                        ev_raw = dict(e.items())
                    except Exception:
                        raise ValueError("invalid event") from None
                    eid = _clean(ev_raw.get("event_id"))
                    if not eid or eid in seen:
                        continue
                    seen.add(eid)
                    ev = {kk: vv for kk, vv in ev_raw.items() if type(kk) is str and not any(t in kk.lower() for t in ("secret", "token", "password", "apikey")) and type(vv) in (str, int, float, bool, type(None)) and len(str(vv)) <= 512}
                    ev["event_id"] = eid
                    clean_events.append(ev)
                key = sub.get("key")
                self.__subs[ident] = {
                    "key": key if type(key) is str and key else None,
                    "events": clean_events}
        self.__cursors = {k: 0 for k in self.__subs}
        self.__acked: set[tuple[str, str]] = set()

    def _authorize(self, identity, key):
        ident = _clean(identity)
        if not ident or ident not in self.__subs:
            raise IdentityDenied("unknown_identity")
        configured = self.__subs[ident].get("key")
        if type(configured) is not str or len(configured) > 512:
            raise IdentityDenied("invalid_configured_key")
        if not configured:
            raise IdentityDenied("missing_configured_key")
        # Exact key match: a padded key is a different credential.
        if type(key) is not str or not key.isascii() or not configured.isascii() or not hmac.compare_digest(key, configured):
            raise IdentityDenied("identity_key_mismatch")
        return ident, self.__subs[ident]

    def access(self, identity, key, event_id):
        ident, sub = self._authorize(identity, key)
        eid = _clean(event_id)
        if not eid:
            raise IdentityDenied("event_not_in_scope")
        for event in sub.get("events", []):
            if event.get("event_id") == eid:
                return copy.deepcopy(event)
        raise IdentityDenied("event_not_in_scope")

    def acknowledge(self, identity, key, event_id):
        ident, sub = self._authorize(identity, key)
        eid = _clean(event_id)
        self.access(ident, key, eid)
        if (ident, eid) not in self.__acked:
            self.__acked.add((ident, eid))
            self.__cursors[ident] += 1
        return {"identity": ident, "event_id": eid, "cursor": self.__cursors[ident], "acknowledged": True}

    def cursor(self, identity, key=None):
        ident, _sub = self._authorize(identity, key)
        return self.__cursors.get(ident, 0)
