"""UTP-112: synthetic agent identity scope through feed acknowledgment.

Only the matching synthetic identity (with its configured fake key)
can access and acknowledge its scoped feed event; a successful
acknowledgment advances that identity's cursor exactly once. Wrong or
missing fixture identity is explicitly denied — no silent fallback,
no retry loops, no real keys.
"""

from __future__ import annotations

from typing import Any, Mapping


class IdentityDenied(Exception):
    pass


class IdentityScopedFeed:
    def __init__(self, subscriptions: Mapping[str, Mapping[str, Any]]) -> None:
        # identity -> {"key": fake key, "events": [event, ...]}
        self._subs = {k: dict(v) for k, v in subscriptions.items()}
        self._cursors = {k: 0 for k in subscriptions}
        self._acked: set[tuple[str, str]] = set()

    def _authorize(self, identity: str | None, key: str | None) -> Mapping[str, Any]:
        if not identity or identity not in self._subs:
            raise IdentityDenied("unknown_identity")
        configured = self._subs[identity].get("key")
        if not configured:
            raise IdentityDenied("missing_configured_key")
        if not key or key != configured:
            raise IdentityDenied("identity_key_mismatch")
        return self._subs[identity]

    def access(self, identity: str | None, key: str | None, event_id: str) -> dict[str, Any]:
        sub = self._authorize(identity, key)
        for event in sub.get("events", []):
            if event.get("event_id") == event_id:
                return dict(event)
        raise IdentityDenied("event_not_in_scope")

    def acknowledge(self, identity: str | None, key: str | None, event_id: str) -> dict[str, Any]:
        self.access(identity, key, event_id)
        assert identity is not None
        if (identity, event_id) not in self._acked:
            self._acked.add((identity, event_id))
            self._cursors[identity] += 1
        return {"identity": identity, "event_id": event_id,
                "cursor": self._cursors[identity], "acknowledged": True}

    def cursor(self, identity: str) -> int:
        return self._cursors.get(identity, 0)
