"""UTP-114: keep a persisted outbox event until the consumer acks it.

An event is durable before any delivery attempt, stays ``pending``
across a restart while acknowledgment is blocked or the sink fails,
and becomes terminal only when the named consumer acknowledges it.
Replaying the same source event never creates a second logical item
or a second receipt.  A send attempt alone is never reported as
successful delivery.  Pure stdlib, local file only: no external
messaging, deployment or credential is touched here.
"""
from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Callable, Mapping, Optional


class OutboxUnavailableError(RuntimeError):
    """Persisted outbox state cannot be read or written safely."""


class DurableOutbox:
    def __init__(self, path, clock: Optional[Callable[[], float]] = None):
        self._path = Path(path)
        self._clock = clock or (lambda: 0.0)
        self._events: dict = {}
        if self._path.exists():
            try:
                raw = json.loads(self._path.read_text(encoding="utf-8"))
                events = raw["events"]
                if not isinstance(events, dict):
                    raise ValueError("events not a mapping")
                self._events = events
            except Exception as exc:
                # A corrupt store must never reload as empty: pending
                # events would silently vanish.
                raise OutboxUnavailableError(
                    f"outbox reload failed: {type(exc).__name__}") from exc

    def _persist(self, events: dict) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=str(self._path.parent),
                                   prefix=".outbox-", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump({"events": events}, fh, sort_keys=True)
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp, self._path)
        except Exception as exc:
            try:
                os.unlink(tmp)
            except OSError:
                pass
            raise OutboxUnavailableError(
                f"outbox persist failed: {type(exc).__name__}") from exc

    def enqueue(self, source_id: str, payload: Mapping, consumer: str) -> dict:
        """Persist before returning; replay of a source id is a no-op."""
        if not str(source_id).strip() or not str(consumer).strip():
            raise ValueError("source_id and consumer are required")
        existing = self._events.get(source_id)
        if existing is not None:
            return dict(existing)
        event = {
            "source_id": source_id,
            "payload": dict(payload),
            "consumer": consumer,
            "status": "pending",
            "attempts": 0,
            "created_at": self._clock(),
            "acked_at": None,
            "receipt_id": None,
        }
        new_events = dict(self._events)
        new_events[source_id] = event
        self._persist(new_events)  # durable before acknowledgement
        self._events = new_events
        return dict(event)

    def pending(self) -> list:
        return [dict(e) for e in self._events.values()
                if e["status"] == "pending"]

    def trace(self) -> list:
        return [{
            "source_id": e["source_id"],
            "consumer": e["consumer"],
            "status": e["status"],
            "attempts": e["attempts"],
            "receipt_id": e["receipt_id"],
        } for e in sorted(self._events.values(),
                          key=lambda x: x["source_id"])]

    def deliver(self, sink: Callable[[dict], object]) -> list:
        """Attempt pending events; only a consumer ack is terminal.

        ``sink(event)`` returns a receipt id (str) or True on ack;
        False/None or an exception leaves the event pending.
        """
        results = []
        for source_id in sorted(self._events):
            event = self._events[source_id]
            if event["status"] != "pending":
                continue
            attempt = dict(event)
            attempt["attempts"] = event["attempts"] + 1
            try:
                ack = sink(dict(attempt))
            except Exception as exc:
                ack = None
                reason = f"sink_failed:{type(exc).__name__}"
            else:
                reason = "acknowledged" if ack else "not_acknowledged"
            if ack:
                attempt["status"] = "acked"
                attempt["acked_at"] = self._clock()
                attempt["receipt_id"] = ack if isinstance(ack, str) \
                    else f"receipt:{source_id}"
            new_events = dict(self._events)
            new_events[source_id] = attempt
            self._persist(new_events)
            self._events = new_events
            results.append({
                "source_id": source_id,
                "consumer": attempt["consumer"],
                "status": attempt["status"],
                "attempts": attempt["attempts"],
                "receipt_id": attempt["receipt_id"],
                "reason": reason,
            })
        return results


class IdempotentConsumer:
    """Consumer-side dedupe: one logical accept per source id."""

    def __init__(self, name: str):
        self.name = name
        self.accepted: dict = {}

    def accept(self, event: Mapping) -> str:
        source_id = event["source_id"]
        if source_id not in self.accepted:
            self.accepted[source_id] = f"receipt:{self.name}:{source_id}"
        return self.accepted[source_id]

    @property
    def logical_count(self) -> int:
        return len(self.accepted)
