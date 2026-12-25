"""Research freshness from persisted receipts only (UTP-070).

Gap this closes: freshness metadata could be read as "recent" from an
attempted write or a health signal, with no persisted writer/consumer
receipt tying the public timestamp to the stored current item.

Here freshness is derived only from successful persistence: a failed
write attempt records ``last_attempted_processing_at`` separately and
never advances ``last_successfully_persisted_at`` or the delivered
timestamp. Source observation time, authoring revision and consumer
correlation read back from the one stored record. Isolated/synthetic
only; no production writer is inferred and no service state changes.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class FreshnessStore:
    """Isolated writer/store/consumer with persisted receipts."""

    _current: dict | None = field(default=None, init=False)
    _last_persisted_at: str | None = field(default=None, init=False)
    _last_delivered_at: str | None = field(default=None, init=False)
    _last_attempted_at: str | None = field(default=None, init=False)

    @staticmethod
    def _parse_ts(value: str) -> datetime:
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            raise ValueError("timestamp must be ISO")
        if parsed.tzinfo is None:
            raise ValueError("timestamp must be timezone-aware")
        if parsed.year > 2100:
            raise ValueError("timestamp implausibly in future")
        return parsed

    def write(self, *, source: str, observed_at: str, revision: str,
              attempted_at: str, fail: bool = False) -> dict:
        """Attempt a write; only success advances persisted freshness."""
        if not isinstance(fail, bool):
            raise ValueError("fail must be bool")
        for v in (source,observed_at,revision,attempted_at):
            if not isinstance(v,str) or not v.strip():
                raise ValueError("fields must be non-empty")
            try:
                v.encode("utf-8")
            except UnicodeEncodeError:
                raise ValueError("fields must not contain lone surrogates")
        source,observed_at,revision,attempted_at=[v.strip() for v in (source,observed_at,revision,attempted_at)]
        observed_dt = self._parse_ts(observed_at)
        attempted_dt = self._parse_ts(attempted_at)
        if attempted_dt < observed_dt:
            raise ValueError("attempted_at before observed_at")
        if self._last_persisted_at is not None and attempted_dt < self._parse_ts(self._last_persisted_at):
            raise ValueError("stale write would regress persisted freshness")
        if self._current is not None and observed_dt < self._parse_ts(self._current["source_observed_at"]):
            raise ValueError("stale write would regress observed freshness")
        self._last_attempted_at = attempted_at
        if fail is True:
            return {
                "status": "write_failed",
                "source": source,
                "source_observed_at": observed_at,
                "authoring_revision": revision,
                "last_attempted_processing_at": attempted_at,
                "last_successfully_persisted_at": self._last_persisted_at,
                "last_delivered_at": self._last_delivered_at,
            }
        self._current = {
            "source": source,
            "source_observed_at": observed_at,
            "authoring_revision": revision,
        }
        self._last_persisted_at = attempted_at
        return {
            "status": "persisted",
            **self._current,
            "last_attempted_processing_at": attempted_at,
            "last_successfully_persisted_at": self._last_persisted_at,
            "last_delivered_at": self._last_delivered_at,
        }

    def consume(self, *, consumer: str, delivered_at: str) -> dict:
        """Consumer readback correlated to the stored current item."""
        if not isinstance(consumer,str) or not consumer.strip() or not isinstance(delivered_at,str) or not delivered_at.strip():
            raise ValueError("consumer fields must be non-empty")
        consumer,delivered_at=consumer.strip(),delivered_at.strip()
        delivered_dt = self._parse_ts(delivered_at)
        if self._last_persisted_at is not None and delivered_dt < self._parse_ts(self._last_persisted_at):
            raise ValueError("delivered_at before persisted_at")
        if self._last_delivered_at is not None and delivered_dt < self._parse_ts(self._last_delivered_at):
            raise ValueError("delivered_at would regress")
        if self._current is None:
            return {
                "status": "missing_evidence",
                "consumer": consumer,
                "record": None,
                "last_successfully_persisted_at": None,
                "last_delivered_at": self._last_delivered_at,
                "last_attempted_processing_at": self._last_attempted_at,
            }
        self._last_delivered_at = delivered_at
        return {
            "status": "delivered",
            "consumer": consumer,
            "record": dict(self._current),
            "consumer_correlation": (
                f"{consumer}:{self._current['source']}:"
                f"{self._current['authoring_revision']}"
            ),
            "source_observed_at": self._current["source_observed_at"],
            "last_successfully_persisted_at": self._last_persisted_at,
            "last_delivered_at": self._last_delivered_at,
            "last_attempted_processing_at": self._last_attempted_at,
        }

    def freshness(self) -> dict:
        """Public freshness metadata, observation vs attempt separate."""
        return {
            "record": dict(self._current) if self._current else None,
            "source_observed_at": (
                self._current["source_observed_at"] if self._current else None
            ),
            "last_successfully_persisted_at": self._last_persisted_at,
            "last_delivered_at": self._last_delivered_at,
            "last_attempted_processing_at": self._last_attempted_at,
        }
