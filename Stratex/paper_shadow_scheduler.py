"""Opt-in live market-data scheduler for durable, paper-only shadow research.

This scheduler is separate from the frozen ``paper_forward_runner`` and never
imports the testnet execution service. It will not request candles until a
Memora checkpoint has been restored (if present) and a durable receipt for the
current state has been confirmed. A failed checkpoint discards trial state and
retries the durable preflight after the next poll interval.
"""

from __future__ import annotations

import copy
import datetime as dt
import os
import threading
import time
from collections import defaultdict
from typing import Any, Callable

import pandas as pd

from market_data_quality import UNUSABLE, sanitize_ohlcv
from paper_shadow_memora import MemoraShadowStore, ShadowPersistenceError
from paper_shadow_processor import (
    DEFAULT_SHADOW_STREAMS,
    EVIDENCE_STATUS,
    ShadowPaperProcessor,
)
from paper_engine.paper_fill_reconciliation import record_paper_fill_once


PUBLIC_DATA_SOURCE = "BINANCE_PUBLIC"
POLL_SECONDS = 60
CANDLE_LIMIT = 500
TIMEFRAME_MS = {
    "1m": 60_000,
    "3m": 180_000,
    "5m": 300_000,
    "15m": 900_000,
    "30m": 1_800_000,
    "1h": 3_600_000,
    "2h": 7_200_000,
    "4h": 14_400_000,
    "6h": 21_600_000,
    "8h": 28_800_000,
    "12h": 43_200_000,
    "1d": 86_400_000,
}
ENABLED_ENV = "STRATEX_SHADOW_PAPER_ENABLED"


class AmbiguousPaperCandles(RuntimeError):
    """Multiple different values were supplied for a closed candle."""


class ShadowPaperScheduler:
    """Durability-gated processor for real, completed public klines."""

    def __init__(
        self,
        *,
        store: Any | None = None,
        market_data_client: Any | None = None,
        market_data_factory: Callable[[], Any] | None = None,
        processor: ShadowPaperProcessor | None = None,
        streams: tuple[tuple[str, str, str], ...] = DEFAULT_SHADOW_STREAMS,
        now_ms: Callable[[], float] | None = None,
        poll_seconds: int = POLL_SECONDS,
        enabled: bool | None = None,
    ) -> None:
        self.store = store or MemoraShadowStore()
        self.market_data_client = market_data_client
        self.market_data_factory = market_data_factory or _create_read_only_market_data_client
        self.processor = processor or ShadowPaperProcessor()
        self.processor.market_data_source = PUBLIC_DATA_SOURCE
        self.streams = tuple(streams)
        self.now_ms = now_ms or (lambda: time.time() * 1000)
        self.poll_seconds = max(1, int(poll_seconds))
        env_enabled = os.getenv(ENABLED_ENV, "true").strip().lower() not in {"0", "false", "no", "off"}
        self.enabled = env_enabled if enabled is None else bool(enabled)
        self.ready = False
        self.stopped = False
        self.status: dict[str, Any] = {
            "shadow_paper_status": "STARTING" if self.enabled else "DISABLED",
            "shadow_paper_enabled": self.enabled,
            "shadow_paper_evidence_status": EVIDENCE_STATUS,
            "shadow_paper_data_source": "NOT_CONNECTED",
            "shadow_paper_reason": "awaiting_memora_durable_receipt" if self.enabled else "disabled_by_environment",
            "shadow_paper_last_checkpoint_at": None,
            "shadow_paper_last_checkpoint_id": None,
            "shadow_paper_candles_processed": 0,
            "shadow_paper_stream_count": len(self.streams),
            "shadow_paper_last_cycle_at": None,
        }
        self._status_lock = threading.Lock()
        self._validate_streams()

    def _validate_streams(self) -> None:
        if not self.streams:
            raise ValueError("at least one paper shadow stream is required")
        if len(set(self.streams)) != len(self.streams):
            raise ValueError("paper shadow streams must be unique")
        from paper_shadow_processor import SHADOW_CANDIDATES

        for strategy, _symbol, timeframe in self.streams:
            if strategy not in SHADOW_CANDIDATES:
                raise ValueError(f"unsupported observe-only shadow candidate: {strategy}")
            if timeframe not in TIMEFRAME_MS:
                raise ValueError(f"unsupported shadow timeframe: {timeframe}")

    def _set_status(self, status: str, reason: str | None = None, **fields: Any) -> None:
        with self._status_lock:
            self.status["shadow_paper_status"] = status
            if reason is not None:
                self.status["shadow_paper_reason"] = reason
            self.status.update(fields)

    def get_status(self) -> dict[str, Any]:
        with self._status_lock:
            return dict(self.status)

    def _bootstrap(self) -> bool:
        if not self.enabled:
            self._set_status("DISABLED", "disabled_by_environment")
            self.stopped = True
            return False
        try:
            restored = self.store.load_latest(self.processor)
        except Exception as exc:
            detail = _safe_persistence_detail(exc)
            self._set_status(
                "DEGRADED",
                f"memora_restore_failed:{detail}",
                shadow_paper_ready=False,
            )
            return False
        if not self._flush_paper_fill_outbox():
            return False
        try:
            receipt = self.store.save(self.processor)
            _require_durable_receipt(receipt)
        except Exception as exc:
            detail = _safe_persistence_detail(exc)
            self._set_status(
                "DEGRADED",
                f"memora_bootstrap_write_failed:{detail}",
                shadow_paper_ready=False,
            )
            return False
        self.ready = True
        self._set_status(
            "RUNNING",
            "memora_durable_receipt_confirmed",
            shadow_paper_ready=True,
            shadow_paper_state_restored=bool(restored),
            shadow_paper_last_checkpoint_at=dt.datetime.now(dt.timezone.utc).isoformat(),
            shadow_paper_last_checkpoint_id=receipt.get("memory_id"),
        )
        return True

    def process_once(self) -> bool:
        """Poll real klines and commit a batch only after durable Memora receipt.

        Returns True when at least one candle transition was durably committed.
        Data failures are reported as degraded and retried on a later cycle;
        Memora failures stop this scheduler instance and discard the trial copy.
        """
        if self.stopped:
            return False
        if not self.ready and not self._bootstrap():
            return False

        if not self._flush_paper_fill_outbox():
            return False

        trial = copy.deepcopy(self.processor)
        grouped: dict[tuple[str, str], list[tuple[str, str, str]]] = defaultdict(list)
        for stream in self.streams:
            grouped[(stream[1], stream[2])].append(stream)

        errors: list[str] = []
        transitions = 0
        cycle_decisions: list[dict[str, Any]] = []
        client = None
        for (symbol, timeframe), stream_keys in grouped.items():
            try:
                if client is None:
                    client = self.market_data_client or self.market_data_factory()
                    self.market_data_client = client
                observed_at_ms = self.now_ms()
                candles = _fetch_closed_candles(
                    client,
                    symbol,
                    timeframe,
                    limit=CANDLE_LIMIT,
                    now_ms=observed_at_ms,
                )
                self._set_status("STARTING", "reading_public_klines", shadow_paper_data_source=PUBLIC_DATA_SOURCE)
            except AmbiguousPaperCandles:
                errors.append(f"{symbol}/{timeframe}:conflicting_candles")
                continue
            except Exception as exc:
                errors.append(f"{symbol}/{timeframe}:market_data:{type(exc).__name__}")
                continue
            if candles.empty:
                errors.append(f"{symbol}/{timeframe}:no_closed_candles")
                continue

            # A nonempty response can still be a stale cached snapshot. Give
            # the feed a short publication grace, then hold this market's
            # cursor until the missing closed candles actually arrive.
            step_ms = TIMEFRAME_MS[timeframe]
            newest_open_ms = candles.iloc[-1]["timestamp"].value // 1_000_000
            grace_ms = min(60_000, step_ms // 4)
            if observed_at_ms >= newest_open_ms + 2 * step_ms + grace_ms:
                errors.append(f"{symbol}/{timeframe}:stale_closed_candles")
                continue

            for strategy, stream_symbol, stream_timeframe in stream_keys:
                stream_key = (strategy, stream_symbol, stream_timeframe)
                cursor = trial.last_timestamps.get(stream_key)
                if cursor is None:
                    # Cold start: use the newest completed candle only. Earlier
                    # history is feature context, never counted as a sample.
                    indices = [len(candles) - 1]
                else:
                    newer = candles.index[candles["timestamp"] > cursor].tolist()
                    if not newer:
                        continue
                    # Commit only the consecutive prefix. A missing bar inside
                    # the batch must not advance the durable cursor past it.
                    step = pd.Timedelta(milliseconds=TIMEFRAME_MS[timeframe])
                    expected = cursor + step
                    indices = []
                    for index in newer:
                        if candles.iloc[index]["timestamp"] != expected:
                            errors.append(f"{strategy}/{symbol}/{timeframe}:candle_gap")
                            break
                        indices.append(index)
                        expected += step

                for index in indices:
                    try:
                        decision = trial.process_closed_candle(
                            strategy,
                            stream_symbol,
                            stream_timeframe,
                            candles.iloc[: index + 1],
                        )
                        advanced = decision["decision"] != "DUPLICATE_OR_OUT_OF_ORDER"
                    except Exception as exc:
                        # The trial may already contain other fills and cursor
                        # changes. Drop the whole uncommitted batch and retry
                        # from the last durable state on the next poll.
                        self._set_status(
                            "DEGRADED",
                            f"{strategy}/{symbol}/{timeframe}:paper_evaluation:{type(exc).__name__}",
                            shadow_paper_last_cycle_at=dt.datetime.now(dt.timezone.utc).isoformat(),
                            shadow_paper_uncommitted_transitions=transitions,
                        )
                        return False
                    if advanced:
                        transitions += 1
                        cycle_decisions.append(decision)

        self._set_status(
            "RUNNING" if not errors else "DEGRADED",
            "market_data_ok" if not errors else ";".join(errors[:8]),
            shadow_paper_last_cycle_at=dt.datetime.now(dt.timezone.utc).isoformat(),
        )
        if transitions == 0:
            return False

        # Put fills beside the candle cursor in the same durable checkpoint.
        # A restart between confirmation and the local ledger write can replay them.
        trial.paper_fill_outbox = [
            decision for decision in cycle_decisions
            if decision.get("decision") in {"PAPER_ENTRY", "PAPER_EXIT", "PAPER_ENTRY_AND_EXIT"}
        ]
        try:
            receipt = self.store.save(trial)
            _require_durable_receipt(receipt)
        except Exception as exc:
            # The write may have committed before its response was lost.
            # Restore the newest durable cursor/outbox before polling again,
            # even if the market feed is down on the next cycle.
            self.ready = False
            detail = _safe_persistence_detail(exc)
            self._set_status(
                "DEGRADED",
                f"memora_checkpoint_failed:{detail}",
                shadow_paper_ready=False,
                shadow_paper_uncommitted_transitions=transitions,
            )
            return False

        # Publish the in-memory state only after Memora confirms durability.
        self.processor = trial
        self._set_status(
            "RUNNING" if not errors else "DEGRADED",
            "memora_durable_receipt_confirmed" if not errors else ";".join(errors[:8]),
            shadow_paper_ready=True,
            shadow_paper_last_checkpoint_at=dt.datetime.now(dt.timezone.utc).isoformat(),
            shadow_paper_last_checkpoint_id=receipt.get("memory_id"),
            shadow_paper_candles_processed=(
                int(self.status.get("shadow_paper_candles_processed", 0)) + transitions
            ),
            shadow_paper_uncommitted_transitions=0,
        )
        self._flush_paper_fill_outbox()
        return True

    def _flush_paper_fill_outbox(self) -> bool:
        pending = self.processor.paper_fill_outbox
        if not pending:
            return True
        if not self._record_paper_fills(pending):
            self._set_status(
                "DEGRADED", "paper_fill_ledger_pending",
                shadow_paper_pending_fill_decisions=len(pending),
            )
            return False
        # Do not need a second checkpoint: a crash before the next save replays
        # the already-confirmed batch, and stable fill IDs deduplicate every row.
        self.processor.paper_fill_outbox = []
        with self._status_lock:
            if self.status["shadow_paper_reason"] == "paper_fill_ledger_pending":
                self.status["shadow_paper_reason"] = "paper_fill_ledger_confirmed"
                self.status["shadow_paper_status"] = "RUNNING"
            self.status["shadow_paper_pending_fill_decisions"] = 0
        return True

    def _record_paper_fills(self, decisions: list[dict[str, Any]]) -> bool:
        """Confirm all durable paper fills in the local ledger before advancing."""
        for decision in decisions:
            decision_type = decision.get("decision")
            if decision_type in {"PAPER_ENTRY", "PAPER_ENTRY_AND_EXIT"}:
                if not self._record_entry_fill(decision):
                    return False
            if decision_type in {"PAPER_EXIT", "PAPER_ENTRY_AND_EXIT"}:
                trade = decision.get("trade")
                if not isinstance(trade, dict):
                    return False
                # Keep existing same-bar ledger IDs compatible with historical replays.
                exit_id = decision.get("signal_id") if decision_type == "PAPER_ENTRY_AND_EXIT" else trade.get("signal_id")
                if not self._record_exit_fill(trade, exit_id):
                    return False
        return True

    def _record_entry_fill(self, decision: dict[str, Any]) -> bool:
        try:
            timestamp = pd.Timestamp(decision["timestamp"])
            if pd.isna(timestamp) or not decision.get("signal_id"):
                raise ValueError("missing fill time or identity")
            fill_time = timestamp.timestamp()
        except (KeyError, TypeError, ValueError, OverflowError):
            return False
        quantity = decision.get("quantity")
        if quantity is None and isinstance(decision.get("trade"), dict):
            quantity = decision["trade"].get("quantity")
        trade = decision.get("trade") if isinstance(decision.get("trade"), dict) else {}
        entry_fill = decision.get("entry_fill")
        if entry_fill is None:
            entry_fill = trade.get("entry_fill")
        reference_price = decision.get("entry")
        if reference_price is None:
            reference_price = trade.get("entry_price")
        if quantity is None or entry_fill is None or reference_price is None:
            print(
                "PAPER FILL LEDGER WRITE FAILED fill_id=%s reason=missing_fill_fields"
                % (decision.get("signal_id"),),
                flush=True,
            )
            return False
        fill = {
            "fill_id": f"{decision.get('signal_id')}:entry",
            "symbol": decision.get("symbol"),
            "side": decision.get("side"),
            "quantity": quantity,
            "fill_price": entry_fill,
            "fill_time": fill_time,
            "reference_price": reference_price,
            "reference_time": fill_time,
            "status": "FILLED",
            "source": "stratex:paper_shadow",
            "strategy": decision.get("strategy"),
            "timeframe": decision.get("timeframe"),
        }
        recorded = record_paper_fill_once(fill)
        if recorded is None:
            print(
                "PAPER FILL LEDGER WRITE FAILED fill_id=%s"
                % fill["fill_id"],
                flush=True,
            )
        return recorded is not None

    def _record_exit_fill(self, trade: dict[str, Any], signal_id: str | None) -> bool:
        side = trade.get("side")
        exit_fill_price = trade.get("exit_fill")
        exit_reference_price = trade.get("exit_price")
        quantity = trade.get("quantity")
        if not signal_id or side not in {"LONG", "SHORT"} or any(
            value is None for value in (quantity, exit_fill_price, exit_reference_price)
        ):
            print("PAPER FILL LEDGER WRITE FAILED reason=missing_exit_fields", flush=True)
            return False
        try:
            timestamp = pd.Timestamp(trade["exit_timestamp"])
            if pd.isna(timestamp):
                raise ValueError("missing close time")
            exit_time = timestamp.timestamp()
        except (KeyError, TypeError, ValueError, OverflowError):
            print("PAPER FILL LEDGER WRITE FAILED reason=invalid_exit_timestamp", flush=True)
            return False

        exit_fill = {
            "fill_id": f"{signal_id}:exit",
            "symbol": trade.get("symbol"),
            "side": "SELL" if side == "LONG" else "BUY",
            "quantity": quantity,
            "fill_price": exit_fill_price,
            "fill_time": exit_time,
            "reference_price": exit_reference_price,
            "reference_time": exit_time,
            "status": "FILLED",
            "source": "stratex:paper_shadow",
            "strategy": trade.get("strategy"),
            "timeframe": trade.get("timeframe"),
        }
        if record_paper_fill_once(exit_fill) is None:
            print("PAPER FILL LEDGER WRITE FAILED fill_id=%s" % exit_fill["fill_id"], flush=True)
            return False
        return True

    def run_forever(self) -> None:
        """Poll until disabled or explicitly stopped, retrying transient failures."""
        if not self.enabled:
            self._bootstrap()
            return
        while not self.stopped:
            self.process_once()
            if not self.stopped:
                time.sleep(self.poll_seconds)


def _require_durable_receipt(receipt: Any) -> None:
    if not isinstance(receipt, dict) or receipt.get("storage_durable") is not True:
        raise ShadowPersistenceError("Memora durable checkpoint receipt was not confirmed")


def _safe_persistence_detail(exc: Exception) -> str:
    """Expose only adapter-authored persistence diagnostics, never raw errors."""
    if isinstance(exc, ShadowPersistenceError):
        return str(exc).replace("\n", " ")[:160] or type(exc).__name__
    return type(exc).__name__


def _create_read_only_market_data_client() -> Any:
    # Lazy import: failed Memora preflight does not even construct a market
    # client. MarketDataClient exposes read-only get_klines and no order API.
    from data_client import MarketDataClient

    client = MarketDataClient()
    if getattr(client, "public_data_source", None) != PUBLIC_DATA_SOURCE:
        raise RuntimeError("BINANCE_PUBLIC USD-M market data client unavailable")
    if not hasattr(client, "get_public_futures_klines"):
        raise RuntimeError("public USD-M read-only klines method unavailable")
    return client


def _fetch_closed_candles(
    client: Any,
    symbol: str,
    timeframe: str,
    *,
    limit: int,
    now_ms: float,
) -> pd.DataFrame:
    if getattr(client, "public_data_source", None) != PUBLIC_DATA_SOURCE:
        raise RuntimeError("market data source is not confirmed as BINANCE_PUBLIC")
    if not hasattr(client, "get_public_futures_klines"):
        raise RuntimeError("market data client lacks production public USD-M klines")
    raw = client.get_public_futures_klines(symbol=symbol, interval=timeframe, limit=limit)
    if not raw:
        return pd.DataFrame(columns=["timestamp", "open", "high", "low", "close", "volume"])
    columns = [
        "timestamp", "open", "high", "low", "close", "volume", "close_time",
        "quote_volume", "n_trades", "taker_buy_base", "taker_buy_quote", "ignore",
    ]
    frame = pd.DataFrame(raw, columns=columns)
    opened = pd.to_numeric(frame["timestamp"], errors="raise")
    closed = pd.to_numeric(frame["close_time"], errors="raise")
    step_ms = TIMEFRAME_MS[timeframe]
    # Binance timestamps are integer milliseconds on the interval grid.
    # An incorrect early close time must not turn an open bar into a fill.
    valid_clock = (opened >= 0) & (opened % step_ms == 0) & (closed == opened + step_ms - 1)
    if not valid_clock.all():
        raise ValueError("inconsistent public candle timestamps")
    frame = frame.loc[closed < float(now_ms)].copy()
    if frame.empty:
        return pd.DataFrame(columns=["timestamp", "open", "high", "low", "close", "volume"])
    frame["timestamp"] = pd.to_datetime(pd.to_numeric(frame["timestamp"], errors="raise"), unit="ms", utc=True)
    for column in ("open", "high", "low", "close", "volume"):
        frame[column] = pd.to_numeric(frame[column], errors="raise")
    frame, quality = sanitize_ohlcv(frame[["timestamp", "open", "high", "low", "close", "volume"]], interval=timeframe)
    if quality.conflicting_duplicates:
        # The shared sanitizer resolves duplicates for display. A paper
        # decision must not select one of two conflicting closed candles.
        raise AmbiguousPaperCandles()
    if quality.status == UNUSABLE:
        # The shadow sample must not evaluate an older bar as the newest one,
        # nor bars with NaN/zero prices or high<low.
        raise RuntimeError(f"unusable public candles for {symbol} {timeframe}: {quality.summary()}")
    return frame


_singleton: ShadowPaperScheduler | None = None
_singleton_lock = threading.Lock()
_scheduler_thread: threading.Thread | None = None
_global_status: dict[str, Any] = {
    "shadow_paper_status": "DISABLED",
    "shadow_paper_enabled": False,
    "shadow_paper_evidence_status": EVIDENCE_STATUS,
    "shadow_paper_data_source": "NOT_CONNECTED",
    "shadow_paper_reason": "not_started",
}


def start_shadow_paper_scheduler(*, force: bool = False) -> bool:
    """Start one background scheduler; enabled by default, killable by env."""
    global _singleton, _scheduler_thread, _global_status
    if os.getenv("PYTEST_CURRENT_TEST") or ("pytest" in __import__("sys").modules and not force):
        return False
    if os.getenv(ENABLED_ENV, "true").strip().lower() in {"0", "false", "no", "off"} and not force:
        _global_status = {
            "shadow_paper_status": "DISABLED",
            "shadow_paper_enabled": False,
            "shadow_paper_evidence_status": EVIDENCE_STATUS,
            "shadow_paper_reason": "disabled_by_environment",
        }
        return False
    with _singleton_lock:
        if _scheduler_thread is not None and _scheduler_thread.is_alive():
            return True
        _singleton = ShadowPaperScheduler()
        _global_status = _singleton.get_status()

        def run() -> None:
            global _global_status
            try:
                _singleton.run_forever()
            except BaseException as exc:
                _singleton.stopped = True
                _singleton._set_status("DEGRADED", f"scheduler_failed:{type(exc).__name__}")
            finally:
                _global_status = _singleton.get_status()

        _scheduler_thread = threading.Thread(
            target=run, name="stratex-paper-shadow", daemon=True
        )
        _scheduler_thread.start()
        return True


def get_shadow_scheduler_status() -> dict[str, Any]:
    if _singleton is not None:
        return _singleton.get_status()
    return dict(_global_status)

