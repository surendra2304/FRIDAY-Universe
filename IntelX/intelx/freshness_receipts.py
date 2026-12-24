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


@dataclass
class FreshnessStore:
    """Isolated writer/store/consumer with persisted receipts."""

    _current: dict | None = field(default=None, init=False)
    _last_persisted_at: str | None = field(default=None, init=False)
    _last_delivered_at: str | None = field(default=None, init=False)
    _last_attempted_at: str | None = field(default=None, init=False)

    def write(self, *, source: str, observed_at: str, revision: str,
              attempted_at: str, fail: bool = False) -> dict:
        """Attempt a write; only success advances persisted freshness."""
        self._last_attempted_at = attempted_at
        if not all(isinstance(v, str) and v.strip() for v in
                   (source, observed_at, revision, attempted_at)):
            return {
                "status": "write_rejected",
                "reason": "empty_or_invalid_fields",
                "source": source,
                "source_observed_at": observed_at,
                "authoring_revision": revision,
                "last_attempted_processing_at": attempted_at,
                "last_successfully_persisted_at": self._last_persisted_at,
                "last_delivered_at": self._last_delivered_at,
            }
        if (self._current is not None
                and observed_at < self._current["source_observed_at"]):
            # Stale overwrite must not regress the stored current item
            # while persisted-at advances.
            return {
                "status": "write_rejected",
                "reason": "stale_observation",
                "source": source,
                "source_observed_at": observed_at,
                "authoring_revision": revision,
                "last_attempted_processing_at": attempted_at,
                "last_successfully_persisted_at": self._last_persisted_at,
                "last_delivered_at": self._last_delivered_at,
            }
        if fail:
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
