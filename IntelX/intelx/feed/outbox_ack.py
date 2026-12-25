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
import copy
import math
import tempfile
import unicodedata
from pathlib import Path
from typing import Callable, Mapping, Optional


def _clean(value):
    if not isinstance(value, str):
        return None
    value = value.strip()
    if not value or len(value) > 512:
        return None
    if any(unicodedata.category(ch)[0] == "C" for ch in value):
        return None
    return value


class OutboxUnavailableError(RuntimeError):
    """Persisted outbox state cannot be read or written safely."""


class DurableOutbox:
    def __init__(self, path, clock: Optional[Callable[[], float]] = None):
        self._path = Path(path)
        self._clock = clock or (lambda: 0.0)
        self._events: dict = {}
        self._reload()

    def _reload(self) -> None:
        """Reload validated disk state (two instances must not lose updates)."""
        if not self._path.exists():
            return
        try:
            raw = json.loads(self._path.read_text(encoding="utf-8"))
            events = raw["events"]
            if not isinstance(events, dict) or set(raw) != {"events"}:
                raise ValueError("events not a mapping")
            for k, e in events.items():
                if not isinstance(e, dict):
                    raise ValueError("stored event shape invalid")
                if set(e) != {"source_id", "payload", "consumer", "status",
                              "attempts", "created_at", "acked_at",
                              "receipt_id"}:
                    raise ValueError("stored event shape invalid")
                if _clean(k) != k or e.get("source_id") != k:
                    raise ValueError("stored event shape invalid")
                if _clean(e.get("consumer")) != e.get("consumer"):
                    raise ValueError("stored event shape invalid")
                if not isinstance(e.get("payload"), dict):
                    raise ValueError("stored event shape invalid")
                json.dumps(e["payload"], allow_nan=False)
                if isinstance(e.get("attempts"), bool) or not isinstance(e.get("attempts"), int) or e["attempts"] < 0:
                    raise ValueError("stored event shape invalid")
                for stamp in (e.get("created_at"),):
                    if isinstance(stamp, bool) or not isinstance(stamp, (int, float)) or not math.isfinite(float(stamp)):
                        raise ValueError("stored event shape invalid")
                if e.get("status") == "acked":
                    if e.get("receipt_id") != f"receipt:{e['consumer']}:{k}":
                        raise ValueError("stored event shape invalid")
                    stamp = e.get("acked_at")
                    if isinstance(stamp, bool) or not isinstance(stamp, (int, float)) or not math.isfinite(float(stamp)):
                        raise ValueError("stored event shape invalid")
                elif e.get("status") == "pending":
                    if e.get("acked_at") is not None or e.get("receipt_id") is not None:
                        raise ValueError("stored event shape invalid")
                else:
                    raise ValueError("stored event shape invalid")
            self._events = copy.deepcopy(events)
        except OutboxUnavailableError:
            raise
        except Exception as exc:
            raise OutboxUnavailableError(
                f"outbox reload failed: {type(exc).__name__}") from exc

    def _now(self) -> float:
        value = self._clock()
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("clock must return a finite number")
        try:
            value = float(value)
        except OverflowError as exc:
            raise ValueError("clock must return a finite number") from exc
        if not math.isfinite(value):
            raise ValueError("clock must return a finite number")
        return value

    def _persist(self, events: dict) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=str(self._path.parent),
                                   prefix=".outbox-", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump({"events": events}, fh, sort_keys=True, allow_nan=False)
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
        source_id, consumer = _clean(source_id), _clean(consumer)
        if source_id is None or consumer is None:
            raise ValueError("source_id and consumer are required")
        self._reload()
        if not isinstance(payload, Mapping):
            raise ValueError("payload must be a mapping")
        try:
            json.dumps(dict(payload), allow_nan=False)
        except Exception as exc:
            raise ValueError("payload must be strict JSON") from exc
        existing = self._events.get(source_id)
        if existing is not None:
            if existing["consumer"] != consumer or existing["payload"] != dict(payload):
                raise ValueError("conflicting replay for source_id")
            return copy.deepcopy(existing)
        event = {
            "source_id": source_id,
            "payload": copy.deepcopy(dict(payload)),
            "consumer": consumer,
            "status": "pending",
            "attempts": 0,
            "created_at": self._now(),
            "acked_at": None,
            "receipt_id": None,
        }
        new_events = dict(self._events)
        new_events[source_id] = event
        self._persist(new_events)  # durable before acknowledgement
        self._events = new_events
        return copy.deepcopy(event)

    def pending(self) -> list:
        self._reload()
        return [copy.deepcopy(e) for e in self._events.values()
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
        self._reload()
        results = []
        for source_id in sorted(self._events):
            event = self._events[source_id]
            if event["status"] != "pending":
                continue
            attempt = copy.deepcopy(event)
            attempt["attempts"] = event["attempts"] + 1
            valid_ack = False
            try:
                ack = sink(copy.deepcopy(attempt))
            except Exception as exc:
                ack = None
                reason = f"sink_failed:{type(exc).__name__}"
            else:
                valid_ack = ack is True or ack == f"receipt:{event['consumer']}:{source_id}"
                reason = "acknowledged" if valid_ack else "not_acknowledged"
            if valid_ack:
                try:
                    acked_at = self._now()
                except Exception:
                    # Clock failure must not lose the attempt: persist
                    # it pending with the incremented attempt count.
                    reason = "clock_failed"
                else:
                    attempt["status"] = "acked"
                    attempt["acked_at"] = acked_at
                    attempt["receipt_id"] = f"receipt:{event['consumer']}:{source_id}"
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
        name = _clean(name)
        if name is None:
            raise ValueError("consumer name required")
        self.name = name
        self.accepted: dict = {}

    def accept(self, event: Mapping) -> str:
        if not isinstance(event, Mapping):
            raise ValueError("source_id required")
        source_id = _clean(event.get("source_id"))
        if source_id is None:
            raise ValueError("source_id required")
        if source_id not in self.accepted:
            self.accepted[source_id] = f"receipt:{self.name}:{source_id}"
        return self.accepted[source_id]

    @property
    def logical_count(self) -> int:
        return len(self.accepted)
