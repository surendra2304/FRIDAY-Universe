"""UTP-264: a notification stays unverified until the mock channel acks.

Disposable fixture with a counted no-op transport; nothing is sent
externally and no real keys or chat channel are involved. Delivery is
claimed only on an explicit accepted receipt bound to the correct
fixture action and channel. Accepted-to-queue with no recipient
receipt, a missing route, and the mere absence of an error are all
distinct unverified states. Retrying a delivered notification does
not create a duplicate effect, and receipts carry fixture IDs only.
"""

from __future__ import annotations

from typing import Any, Mapping, Optional


class MockNotificationChannel:
    """Counted no-op transport over one permitted fixture channel."""

    def __init__(self, *, channel_id: str, route_available: bool = True,
                 acknowledge: bool = True) -> None:
        self.channel_id = channel_id.strip() \
            if isinstance(channel_id, str) else ""
        self.route_available = route_available is True
        self.acknowledge = acknowledge is True
        self.effects = 0
        self._delivered: dict[str, dict[str, Any]] = {}
        self._queued: dict[str, dict[str, Any]] = {}

    def send(self, *, action_id: str,
             channel_id: str) -> dict[str, Any]:
        if not isinstance(action_id, str) or not action_id.strip() \
                or not isinstance(channel_id, str) \
                or not channel_id.strip() or not self.channel_id:
            return {"status": "unverified", "reason": "invalid_identity",
                    "action_id": action_id, "channel_id": channel_id,
                    "receipt": None, "effects": self.effects}
        action_id = action_id.strip()
        channel_id = channel_id.strip()
        if action_id in self._delivered:
            return dict(self._delivered[action_id])
        if action_id in self._queued and not self.acknowledge:
            return dict(self._queued[action_id])
        if channel_id != self.channel_id or not self.route_available:
            return {"status": "unverified", "reason": "missing_route",
                    "action_id": action_id, "channel_id": channel_id,
                    "receipt": None, "effects": self.effects}
        if action_id not in self._queued:
            self.effects += 1
        if not self.acknowledge:
            queued = {"status": "unverified",
                      "reason": "queued_no_recipient_receipt",
                      "action_id": action_id, "channel_id": channel_id,
                      "receipt": None, "effects": self.effects}
            self._queued[action_id] = queued
            return dict(queued)
        receipt = {"receipt_id": f"fixture-receipt-{action_id}",
                   "action_id": action_id, "channel_id": channel_id,
                   "accepted": True}
        result = {"status": "delivered", "reason": "explicit_ack",
                  "action_id": action_id, "channel_id": channel_id,
                  "receipt": receipt, "effects": self.effects}
        self._delivered[action_id] = result
        return dict(result)

    def status(self, action_id: str) -> dict[str, Any]:
        if not isinstance(action_id, str) or not action_id.strip():
            return {"status": "unverified", "reason": "invalid_identity",
                    "action_id": action_id, "receipt": None,
                    "effects": self.effects}
        action_id = action_id.strip()
        if action_id in self._delivered:
            return dict(self._delivered[action_id])
        return {"status": "unverified", "reason": "no_acknowledgment",
                "action_id": action_id, "receipt": None,
                "effects": self.effects}
