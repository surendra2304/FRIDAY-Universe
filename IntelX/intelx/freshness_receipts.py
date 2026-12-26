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
import re
import unicodedata
from datetime import datetime, timezone


def _credential_shaped(value: str) -> bool:
    import urllib.parse
    skeleton = re.sub(r"[^a-z0-9]+", "", urllib.parse.unquote(value).lower())
    if any(marker in skeleton for marker in ("sklive", "sktest", "ghp", "gho", "ghu", "ghs", "ghr", "githubpat", "apikey", "password", "passwd", "accesstoken", "authtoken", "bearer", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "eyj")):
        return True
    if skeleton in ("token", "key", "auth", "pwd"):
        return True
    if not any(unicodedata.category(ch).startswith(("L", "N")) for ch in value):
        return True
    return False


@dataclass
class FreshnessStore:
    """Isolated writer/store/consumer with persisted receipts."""

    _current: dict | None = field(default=None, init=False)
    _last_persisted_at: str | None = field(default=None, init=False)
    _last_delivered_at: str | None = field(default=None, init=False)
    _last_attempted_at: str | None = field(default=None, init=False)

    @staticmethod
    def _parse_ts(value: str) -> datetime:
        if type(value) is not str or value != value.strip() or len(value) > 64:
            raise ValueError("state invalid")
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            raise ValueError("timestamp must be ISO")
        if parsed.tzinfo is None:
            raise ValueError("timestamp must be timezone-aware")
        if parsed > datetime(2027,1,1,tzinfo=timezone.utc) or parsed < datetime(2020,1,1,tzinfo=timezone.utc):
            raise ValueError("timestamp implausibly in future")
        return parsed

    def write(self, *, source: str, observed_at: str, revision: str,
              attempted_at: str, fail: bool = False) -> dict:
        """Attempt a write; only success advances persisted freshness."""
        if type(fail) is not bool:
            raise ValueError("fail must be bool")
        for idx, v in enumerate((source,observed_at,revision,attempted_at)):
            if type(v) is not str or not v.strip() or (idx in (0, 2) and (v != v.lower() or unicodedata.normalize("NFKC", v) != v or not v.isascii())) or len(v) > 256 or (":" in v and idx in (0, 2)):
                raise ValueError("fields invalid")
            if any(unicodedata.category(ch).startswith("C") for ch in v):
                raise ValueError("fields invalid")
            try:
                v.encode("utf-8")
            except UnicodeEncodeError:
                raise ValueError("fields must not contain lone surrogates")
        if any(re.search(r"(sk_live_|eyj|secret|token|password|api[ _./\\-]?key|s[ ._/\\-]e[ ._/\\-]c[ ._/\\-]r[ ._/\\-]e[ ._/\\-]t|a[ ._/\\-]p[ ._/\\-]i[ ._/\\-]k[ ._/\\-]e[ ._/\\-]y|pass[ ._/\\-]word|tok[ ._/\\-]en)", unicodedata.normalize("NFKC", v), re.I) for v in (source, revision)):
            raise ValueError("fields invalid")
        if any(_credential_shaped(v) for v in (source, revision)):
            raise ValueError("fields invalid")
        if any(v != v.strip() for v in (source,observed_at,revision,attempted_at)):
            raise ValueError("write fields must be exact")
        observed_dt = self._parse_ts(observed_at)
        attempted_dt = self._parse_ts(attempted_at)
        if attempted_dt < observed_dt:
            raise ValueError("attempted_at before observed_at")
        if self._last_persisted_at is not None and attempted_dt < self._parse_ts(self._last_persisted_at):
            raise ValueError("stale write would regress persisted freshness")
        if self._last_attempted_at is not None and attempted_dt < self._parse_ts(self._last_attempted_at):
            raise ValueError("attempted_at would regress")
        if self._last_delivered_at is not None and attempted_dt < self._parse_ts(self._last_delivered_at):
            raise ValueError("attempted_at before delivered_at")
        if self._current is not None and observed_dt < self._parse_ts(self._current["source_observed_at"]):
            raise ValueError("stale write would regress observed freshness")
        if self._current is not None and observed_dt == self._parse_ts(self._current["source_observed_at"]) and (
                source != self._current["source"] or revision != self._current["authoring_revision"]):
            raise ValueError("equal observation conflict")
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
        if type(consumer) is not str or not consumer.strip() or len(delivered_at) > 64 if type(delivered_at) is str else False: raise ValueError("consumer fields invalid")
        if type(consumer) is not str or not consumer.strip() or len(consumer) > 256 or ":" in consumer or type(delivered_at) is not str or not delivered_at.strip():
            raise ValueError("consumer fields invalid")
        try:
            consumer.encode("utf-8")
        except UnicodeEncodeError:
            raise ValueError("consumer invalid") from None
        if re.search(r"(sk_live_|eyj|secret|token|password|api[ _./\\-]?key|s[ ._/\\-]e[ ._/\\-]c[ ._/\\-]r[ ._/\\-]e[ ._/\\-]t|a[ ._/\\-]p[ ._/\\-]i[ ._/\\-]k[ ._/\\-]e[ ._/\\-]y|pass[ ._/\\-]word|tok[ ._/\\-]en)", unicodedata.normalize("NFKC", consumer), re.I) or any(unicodedata.category(ch).startswith("C") for ch in consumer):
            raise ValueError("consumer invalid")
        if consumer != consumer.strip() or consumer != consumer.lower() or delivered_at != delivered_at.strip():
            raise ValueError("consume fields must be exact")
        delivered_dt = self._parse_ts(delivered_at)
        if self._last_persisted_at is not None and delivered_dt < self._parse_ts(self._last_persisted_at):
            raise ValueError("delivered_at before persisted_at")
        if self._last_delivered_at is not None and delivered_dt < self._parse_ts(self._last_delivered_at):
            raise ValueError("delivered_at would regress")
        if self._last_attempted_at is not None and delivered_dt < self._parse_ts(self._last_attempted_at):
            raise ValueError("delivered_at before attempted_at")
        if self._current is None:
            self._last_delivered_at = delivered_at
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
        if self._current is not None:
            if type(self._current) is not dict or set(self._current) != {"source","source_observed_at","authoring_revision"} or self._last_persisted_at is None:
                raise ValueError("state invalid")
            for v in (self._current["source"], self._current["authoring_revision"]):
                if type(v) is not str or v != v.strip() or v != v.lower() or not v or len(v) > 256 or ":" in v or re.search(r"(sk_live_|eyj|secret|token|password|api[ _./\\-]?key|s[ ._/\\-]e[ ._/\\-]c[ ._/\\-]r[ ._/\\-]e[ ._/\\-]t|a[ ._/\\-]p[ ._/\\-]i[ ._/\\-]k[ ._/\\-]e[ ._/\\-]y|pass[ ._/\\-]word|tok[ ._/\\-]en)", unicodedata.normalize("NFKC", v), re.I) or any(unicodedata.category(ch).startswith("C") for ch in v):
                    raise ValueError("state invalid")
            observed_dt = self._parse_ts(self._current["source_observed_at"])
            persisted_dt = self._parse_ts(self._last_persisted_at)
            if persisted_dt < observed_dt:
                raise ValueError("state invalid")
            if self._last_delivered_at is not None:
                if self._parse_ts(self._last_delivered_at) < persisted_dt:
                    raise ValueError("state invalid")
            if self._last_attempted_at is not None:
                if self._parse_ts(self._last_attempted_at) < persisted_dt:
                    raise ValueError("state invalid")
        else:
            _dts = {}
            for _k, v in (("p", self._last_persisted_at), ("d", self._last_delivered_at), ("a", self._last_attempted_at)):
                if v is not None:
                    _dts[_k] = self._parse_ts(v)
            if "d" in _dts and "a" in _dts and _dts["d"] < _dts["a"]:
                raise ValueError("state invalid")
            if "p" in _dts and "d" in _dts and _dts["d"] < _dts["p"]:
                raise ValueError("state invalid")
            if "p" in _dts and "a" in _dts and _dts["a"] < _dts["p"]:
                raise ValueError("state invalid")
        return {
            "record": dict(self._current) if self._current else None,
            "source_observed_at": (
                self._current["source_observed_at"] if self._current else None
            ),
            "last_successfully_persisted_at": self._last_persisted_at,
            "last_delivered_at": self._last_delivered_at,
            "last_attempted_processing_at": self._last_attempted_at,
        }
