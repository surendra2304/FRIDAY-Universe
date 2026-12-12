"""Offline-safe consumer delivery for verified Universe intel findings.

This module is the consumer edge of the broadcast feed. It applies declared
subscriptions, preserves source/correlation evidence, and deduplicates each
entry independently for every sink. Sinks are injected; this module does not
open a network connection or contact an account.
"""

from __future__ import annotations

import inspect
from collections.abc import Awaitable, Callable, Mapping
from typing import Any

from intelx.feed.entries import IntelFeedEntry
from intelx.feed.subscriptions import accepts

ConsumerSink = Callable[[dict[str, Any]], dict[str, Any] | Awaitable[dict[str, Any]]]


class FeedConsumerRouter:
    """Route verified findings once to the subscribed injected sinks."""

    _SUCCESS = frozenset({"accepted", "delivered"})

    def __init__(
        self,
        sinks: Mapping[str, ConsumerSink],
        *,
        subscription_env: dict[str, str] | None = None,
    ) -> None:
        self._sinks = dict(sinks)
        self._subscription_env = subscription_env
        self._in_flight: set[tuple[str, str]] = set()
        self._delivered: set[tuple[str, str]] = set()
        self._items: dict[str, list[IntelFeedEntry]] = {
            agent: [] for agent in self._sinks
        }

    @staticmethod
    def _verification_error(entry: IntelFeedEntry) -> str | None:
        if entry.verification_status != "verified":
            return f"source status is {entry.verification_status!r}"
        if not entry.entry_id.strip():
            return "entry_id is required"
        if not entry.observed_at:
            return "observation time is required"
        if not entry.sources:
            return "at least one source is required"
        if any(not str(source.get("url", "")).strip() for source in entry.sources):
            return "every source requires a URL"
        return None

    @staticmethod
    def _payload(entry: IntelFeedEntry) -> dict[str, Any]:
        return {
            "entry_id": entry.entry_id,
            "correlation_id": entry.correlation_id or entry.entry_id,
            "headline": entry.headline,
            "summary": entry.summary,
            "domain": entry.domain,
            "category": entry.category,
            "confidence": entry.confidence,
            "topics": list(entry.topics),
            "sources": [dict(source) for source in entry.sources],
            "observed_at": entry.observed_at,
            "verification_status": entry.verification_status,
        }

    async def deliver(self, entry: IntelFeedEntry) -> dict[str, Any]:
        """Deliver to relevant sinks and return explicit receipt accounting."""
        error = self._verification_error(entry)
        correlation_id = entry.correlation_id or entry.entry_id
        if error is not None:
            return {
                "status": "unverified",
                "entry_id": entry.entry_id,
                "correlation_id": correlation_id,
                "reason": error,
                "receipts": [],
                "failures": [],
                "duplicates": [],
                "in_flight": [],
            }

        payload = self._payload(entry)
        receipts: list[dict[str, Any]] = []
        failures: list[dict[str, str]] = []
        duplicates: list[str] = []
        in_flight: list[str] = []
        subscribed = 0

        for agent, sink in self._sinks.items():
            if not accepts(agent, entry.domain, env=self._subscription_env):
                continue
            subscribed += 1
            delivery_key = (agent, entry.entry_id)
            if delivery_key in self._delivered:
                duplicates.append(agent)
                continue

            if delivery_key in self._in_flight:
                in_flight.append(agent)
                continue
            # Claim before yielding to the sink. This only coordinates coroutines
            # on the same router/event loop; it is not a durable dispatch ledger.
            self._in_flight.add(delivery_key)
            try:
                outcome = sink(dict(payload))
                if inspect.isawaitable(outcome):
                    outcome = await outcome
                if not isinstance(outcome, dict):
                    failures.append({"agent": agent, "status": "missing_acknowledgment"})
                    continue
                sink_status = outcome.get("status")
                if not isinstance(sink_status, str) or sink_status not in self._SUCCESS:
                    failures.append({"agent": agent, "status": "sink_not_confirmed"})
                    continue
                receipt_id = outcome.get("receipt_id")
                if (
                    not isinstance(receipt_id, str)
                    or not receipt_id.strip()
                    or outcome.get("entry_id") != entry.entry_id
                ):
                    failures.append({"agent": agent, "status": "invalid_acknowledgment"})
                    continue
            except Exception as err:
                failures.append({"agent": agent, "status": type(err).__name__})
                continue
            finally:
                self._in_flight.discard(delivery_key)

            self._delivered.add(delivery_key)
            self._items[agent].append(entry)
            receipts.append(
                {
                    "agent": agent,
                    "entry_id": entry.entry_id,
                    "correlation_id": correlation_id,
                    "observed_at": entry.observed_at,
                    "source_urls": [source["url"] for source in entry.sources],
                    "sink_status": sink_status,
                    "sink_receipt_id": receipt_id,
                }
            )

        if failures:
            status = "partial_failure" if receipts else "failed"
        elif in_flight:
            status = "in_flight"
        elif receipts:
            status = "delivered"
        elif duplicates:
            status = "duplicate"
        else:
            status = "not_subscribed"

        return {
            "status": status,
            "entry_id": entry.entry_id,
            "correlation_id": correlation_id,
            "subscribed": subscribed,
            "receipts": receipts,
            "failures": failures,
            "duplicates": duplicates,
            "in_flight": in_flight,
        }

    def entries_for(
        self, agent: str, *, domain: str | None = None
    ) -> tuple[IntelFeedEntry, ...]:
        """Read delivered findings for a consumer, optionally by domain."""
        items = self._items.get(agent, [])
        if domain is None:
            return tuple(items)
        return tuple(item for item in items if item.domain == domain)

    def trace_for(
        self, agent: str, correlation_id: str
    ) -> tuple[IntelFeedEntry, ...]:
        """Read a consumer's findings for one end-to-end correlation."""
        return tuple(
            item
            for item in self._items.get(agent, [])
            if (item.correlation_id or item.entry_id) == correlation_id
        )
