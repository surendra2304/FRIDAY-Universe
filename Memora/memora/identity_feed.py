"""UTP-112: synthetic agent identity scope through feed acknowledgment."""
from __future__ import annotations
import copy, unicodedata
from typing import Any, Mapping

class IdentityDenied(Exception):
    pass

def _clean(v):
    if type(v) is not str:
        return None
    v = v.strip()
    if not v or len(v) > 512:
        return None
    if any(unicodedata.category(ch)[0] == "C" for ch in v):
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
            for k, v in items:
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
                    ev = copy.deepcopy(ev_raw); ev["event_id"] = eid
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
        if not configured:
            raise IdentityDenied("missing_configured_key")
        # Exact key match: a padded key is a different credential.
        if type(key) is not str or key != configured:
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
