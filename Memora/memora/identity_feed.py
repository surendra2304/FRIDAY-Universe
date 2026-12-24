"""UTP-112: synthetic agent identity scope through feed acknowledgment."""
from __future__ import annotations
import copy
from typing import Any, Mapping

class IdentityDenied(Exception):
    pass

def _clean(v):
    return v.strip() if isinstance(v, str) and v.strip() else None

class IdentityScopedFeed:
    def __init__(self, subscriptions: Mapping[str, Mapping[str, Any]]) -> None:
        self._subs = {}
        if isinstance(subscriptions, Mapping):
            for k, v in subscriptions.items():
                ident = _clean(k)
                if not ident or not isinstance(v, Mapping):
                    continue
                events = v.get("events", [])
                clean_events = []
                seen = set()
                if isinstance(events, (list, tuple)):
                    for e in events:
                        if not isinstance(e, Mapping):
                            continue
                        eid = _clean(e.get("event_id"))
                        if not eid or eid in seen:
                            continue
                        seen.add(eid)
                        ev = copy.deepcopy(dict(e)); ev["event_id"] = eid
                        clean_events.append(ev)
                self._subs[ident] = {"key": _clean(v.get("key")), "events": clean_events}
        self._cursors = {k: 0 for k in self._subs}
        self._acked: set[tuple[str, str]] = set()

    def _authorize(self, identity, key):
        ident = _clean(identity)
        if not ident or ident not in self._subs:
            raise IdentityDenied("unknown_identity")
        configured = self._subs[ident].get("key")
        if not configured:
            raise IdentityDenied("missing_configured_key")
        if _clean(key) != configured:
            raise IdentityDenied("identity_key_mismatch")
        return ident, self._subs[ident]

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
        if (ident, eid) not in self._acked:
            self._acked.add((ident, eid))
            self._cursors[ident] += 1
        return {"identity": ident, "event_id": eid, "cursor": self._cursors[ident], "acknowledged": True}

    def cursor(self, identity):
        ident = _clean(identity)
        return self._cursors.get(ident, 0) if ident else 0
