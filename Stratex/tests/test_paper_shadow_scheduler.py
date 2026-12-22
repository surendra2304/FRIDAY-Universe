"""Durability and market-source tests for the paper-only shadow scheduler."""

import ast
from pathlib import Path

import pandas as pd
import pytest

import paper_shadow_processor as processor_module
from paper_shadow_memora import (
    ShadowPersistenceError,
    _restore_processor,
    _snapshot_processor,
)
from paper_shadow_scheduler import (
    EVIDENCE_STATUS,
    PUBLIC_DATA_SOURCE,
    ShadowPaperScheduler,
)


def make_klines(count=3, *, now_offset_ms=0):
    interval = 4 * 60 * 60 * 1000
    start = int(pd.Timestamp("2026-01-01T00:00:00Z").timestamp() * 1000)
    rows = []
    for index in range(count):
        opened = start + index * interval
        closed = opened + interval - 1
        rows.append([
            opened, "100", "102", "99", str(100 + index), "10", closed,
            "1000", 10, "5", "500", "0",
        ])
    return rows, rows[-1][6] + now_offset_ms


class FakeMemora:
    def __init__(self):
        self.save_calls = 0

    def load_latest(self, _processor):
        return False

    def save(self, _processor):
        self.save_calls += 1
        return {"storage_durable": True, "memory_id": f"receipt-{self.save_calls}"}


class ReadOnlyPublicClient:
    public_data_source = PUBLIC_DATA_SOURCE

    def __init__(self, rows):
        self.rows = rows
        self.calls = []

    def get_public_futures_klines(self, **kwargs):
        self.calls.append(kwargs)
        return self.rows

    def __getattr__(self, name):
        if "order" in name.lower() or "account" in name.lower():
            raise AssertionError(f"paper shadow must never access {name}")
        raise AttributeError(name)


def test_only_closed_public_candle_is_checkpointed_once(monkeypatch):
    rows, now_ms = make_klines(now_offset_ms=-1)
    client = ReadOnlyPublicClient(rows)
    store = FakeMemora()
    monkeypatch.setattr(
        processor_module, "_add_strategy_features", lambda _name, frame: frame
    )
    monkeypatch.setattr(
        processor_module,
        "_get_signal",
        lambda *_args: type("NoSignal", (), {"side": None, "sl": None, "tp": None})(),
    )
    scheduler = ShadowPaperScheduler(
        store=store,
        market_data_client=client,
        streams=(("adx_ema", "BTCUSDT", "4h"),),
        now_ms=lambda: now_ms,
        enabled=True,
    )

    assert scheduler.process_once() is True
    cursor = scheduler.processor.last_timestamps[("adx_ema", "BTCUSDT", "4h")]
    # The newest raw kline is still forming; the cursor points to the prior one.
    assert cursor == pd.Timestamp(rows[-2][0], unit="ms", tz="UTC")
    assert scheduler.get_status()["shadow_paper_data_source"] == "BINANCE_PUBLIC"
    assert scheduler.get_status()["shadow_paper_evidence_status"] == EVIDENCE_STATUS
    saves_after_first_cycle = store.save_calls

    assert scheduler.process_once() is False
    assert scheduler.processor.last_timestamps[("adx_ema", "BTCUSDT", "4h")] == cursor
    assert store.save_calls == saves_after_first_cycle
    assert len(client.calls) == 2
    assert all(call["symbol"] == "BTCUSDT" for call in client.calls)
    assert scheduler.get_status()["shadow_paper_status"] == "RUNNING"


def test_memora_unavailable_prevents_market_access_and_all_state_transitions():
    class UnavailableMemora:
        def load_latest(self, _processor):
            return False

        def save(self, _processor):
            raise ShadowPersistenceError("storage not durable")

    rows, now_ms = make_klines(now_offset_ms=2)
    client = ReadOnlyPublicClient(rows)
    scheduler = ShadowPaperScheduler(
        store=UnavailableMemora(),
        market_data_client=client,
        streams=(("adx_ema", "BTCUSDT", "4h"),),
        now_ms=lambda: now_ms,
        enabled=True,
    )

    assert scheduler.process_once() is False
    status = scheduler.get_status()
    assert status["shadow_paper_status"] == "DEGRADED"
    assert status["shadow_paper_ready"] is False
    assert "memora_bootstrap_write_failed" in status["shadow_paper_reason"]
    assert not client.calls
    assert not scheduler.processor.last_timestamps
    assert scheduler.process_once() is False  # retries the durable preflight
    assert not client.calls


def test_memora_bootstrap_reports_safe_adapter_failure_detail():
    class UnauthorizedMemora:
        def load_latest(self, _processor):
            raise ShadowPersistenceError("Memora returned HTTP 401")

        def save(self, _processor):
            raise AssertionError("save must not happen after failed restore")

    scheduler = ShadowPaperScheduler(store=UnauthorizedMemora(), enabled=True)

    assert scheduler.process_once() is False
    reason = scheduler.get_status()["shadow_paper_reason"]
    assert reason == "memora_restore_failed:Memora returned HTTP 401"
    assert "Bearer" not in reason
    assert not scheduler.processor.last_timestamps
    assert scheduler.process_once() is False  # retries without exposing credentials


def test_non_public_or_testnet_candle_client_is_rejected_before_use():
    class TestnetOnlyClient(ReadOnlyPublicClient):
        public_data_source = "BINANCE_TESTNET_READ_ONLY"

        def get_public_futures_klines(self, **kwargs):
            raise AssertionError("testnet data must never be accepted as public production data")

    rows, now_ms = make_klines(now_offset_ms=2)
    client = TestnetOnlyClient(rows)
    scheduler = ShadowPaperScheduler(
        store=FakeMemora(),
        market_data_client=client,
        streams=(("adx_ema", "BTCUSDT", "4h"),),
        now_ms=lambda: now_ms,
        enabled=True,
    )

    assert scheduler.process_once() is False
    assert scheduler.get_status()["shadow_paper_status"] == "DEGRADED"
    assert "market_data:RuntimeError" in scheduler.get_status()["shadow_paper_reason"]
    assert not scheduler.processor.last_timestamps


def test_checkpoint_failure_discards_trial_cursor_and_retries_without_restart(monkeypatch):
    class FailAfterBootstrap(FakeMemora):
        failed_checkpoint = False

        def save(self, processor):
            self.save_calls += 1
            if self.save_calls > 1 and not self.failed_checkpoint:
                self.failed_checkpoint = True
                raise ShadowPersistenceError("checkpoint unavailable")
            return {"storage_durable": True, "memory_id": "bootstrap"}

    rows, now_ms = make_klines(now_offset_ms=2)
    client = ReadOnlyPublicClient(rows)
    store = FailAfterBootstrap()
    monkeypatch.setattr(
        processor_module, "_add_strategy_features", lambda _name, frame: frame
    )
    monkeypatch.setattr(
        processor_module,
        "_get_signal",
        lambda *_args: type("NoSignal", (), {"side": None, "sl": None, "tp": None})(),
    )
    scheduler = ShadowPaperScheduler(
        store=store,
        market_data_client=client,
        streams=(("adx_ema", "BTCUSDT", "4h"),),
        now_ms=lambda: now_ms,
        enabled=True,
    )

    assert scheduler.process_once() is False
    assert scheduler.stopped is False
    assert not scheduler.processor.last_timestamps  # trial state was never adopted
    assert scheduler.get_status()["shadow_paper_status"] == "DEGRADED"
    assert "memora_checkpoint_failed" in scheduler.get_status()["shadow_paper_reason"]

    # Durable storage recovers without restarting the service. The old cursor
    # is reloaded and the same candle can be safely retried.
    assert scheduler.process_once() is True
    assert scheduler.get_status()["shadow_paper_status"] == "RUNNING"
    assert scheduler.processor.last_timestamps


def test_scheduler_has_no_exchange_execution_imports_or_order_calls():
    source = (Path(__file__).resolve().parents[1] / "paper_shadow_scheduler.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    imported_modules = {
        node.module
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom)
    }
    assert not any(module and module.split(".")[0] == "execution" for module in imported_modules)
    assert "place_market_order" not in source
    assert "create_order" not in source


def test_enabled_by_default_and_false_environment_is_a_kill_switch(monkeypatch):
    monkeypatch.delenv("STRATEX_SHADOW_PAPER_ENABLED", raising=False)
    assert ShadowPaperScheduler(store=FakeMemora()).enabled is True
    monkeypatch.setenv("STRATEX_SHADOW_PAPER_ENABLED", "false")
    disabled = ShadowPaperScheduler(store=FakeMemora())
    assert disabled.enabled is False
    assert disabled.process_once() is False
    assert disabled.get_status()["shadow_paper_status"] == "DISABLED"


def test_memora_checkpoint_records_and_validates_public_market_source():
    processor = processor_module.ShadowPaperProcessor()
    processor.market_data_source = PUBLIC_DATA_SOURCE
    checkpoint = _snapshot_processor(processor)
    assert checkpoint["market_data_source"] == "BINANCE_PUBLIC"

    restored = processor_module.ShadowPaperProcessor()
    restored.market_data_source = PUBLIC_DATA_SOURCE
    _restore_processor(restored, checkpoint)
    assert restored.market_data_source == "BINANCE_PUBLIC"

    wrong_source = processor_module.ShadowPaperProcessor()
    wrong_source.market_data_source = "BINANCE_TESTNET_READ_ONLY"
    with pytest.raises(ShadowPersistenceError, match="market data source differs"):
        _restore_processor(wrong_source, checkpoint)


def test_durable_fill_outbox_recovers_partial_ledger_after_restart(monkeypatch, tmp_path):
    import json
    from types import SimpleNamespace

    import paper_shadow_scheduler as scheduler_module
    from paper_engine.paper_fill_reconciliation import read_paper_fills, record_paper_fill_once

    class CheckpointStore:
        latest = None

        def load_latest(self, processor):
            if self.latest is None:
                return False
            _restore_processor(processor, json.loads(self.latest))
            return True

        def save(self, processor):
            self.latest = json.dumps(_snapshot_processor(processor), allow_nan=False)
            return {"storage_durable": True, "memory_id": "fixture-receipt"}

    ledger = str(tmp_path / "fills.jsonl")
    writable = False

    def write(fill):
        if not writable and fill["fill_id"].endswith(":exit"):
            return None
        return record_paper_fill_once(fill, ledger)

    monkeypatch.setattr(scheduler_module, "record_paper_fill_once", write)
    monkeypatch.setattr(processor_module, "_add_strategy_features", lambda _name, frame: frame)
    monkeypatch.setattr(processor_module, "_get_signal", lambda *_: SimpleNamespace(side=None))
    rows, now_ms = make_klines(now_offset_ms=2)
    stream = ("adx_ema", "BTCUSDT", "4h")
    store = CheckpointStore()

    def make_scheduler():
        client = ReadOnlyPublicClient(rows)
        worker = ShadowPaperScheduler(store=store, market_data_client=client, streams=(stream,),
                                      now_ms=lambda: now_ms, enabled=True)
        return worker, client

    first, client = make_scheduler()
    first.processor.pending_entries[stream] = {
        "signal_id": "fixture-signal", "side": "BUY", "stop": 99.5, "target": None,
    }
    assert first.process_once() is True
    assert first.get_status()["shadow_paper_reason"] == "paper_fill_ledger_pending"
    assert first.process_once() is False
    assert len(client.calls) == 1  # don't advance the cursor over missing evidence
    assert len(read_paper_fills(ledger)) == 1
    assert len(json.loads(store.latest)["paper_fill_outbox"]) == 1

    writable = True
    restarted, _ = make_scheduler()
    assert restarted.process_once() is False  # original candle cursor is restored
    entries = read_paper_fills(ledger)
    assert len(entries) == 2
    assert {row["fill_id"].rsplit(":", 1)[-1] for row in entries} == {"entry", "exit"}
    assert not restarted.processor.paper_fill_outbox
    again, _ = make_scheduler()
    assert again.process_once() is False
    assert read_paper_fills(ledger) == entries


def test_legacy_checkpoint_does_not_invent_pending_fills():
    worker = ShadowPaperScheduler(enabled=False).processor
    old_snapshot = _snapshot_processor(worker)
    old_snapshot.pop("paper_fill_outbox")
    _restore_processor(worker, old_snapshot)
    assert worker.paper_fill_outbox == []


def test_catchup_stops_at_internal_gap_and_recovers_in_order(monkeypatch):
    rows, now_ms = make_klines(count=5, now_offset_ms=2)
    for row in rows:
        row[2] = "110"
    key = ("adx_ema", "BTCUSDT", "4h")
    seen = []

    def no_signal(_strategy, frame):
        seen.append(frame.iloc[-1]["timestamp"])
        return type("NoSignal", (), {"side": None, "sl": None, "tp": None})()

    monkeypatch.setattr(processor_module, "_add_strategy_features", lambda _name, frame: frame)
    monkeypatch.setattr(processor_module, "_get_signal", no_signal)
    client = ReadOnlyPublicClient(rows[:2])
    clock = [rows[1][6] + 2]
    store = FakeMemora()
    scheduler = ShadowPaperScheduler(
        store=store, market_data_client=client, streams=(key,),
        now_ms=lambda: clock[0], enabled=True,
    )
    timestamps = [pd.Timestamp(row[0], unit="ms", tz="UTC") for row in rows]
    assert scheduler.process_once() is True
    assert scheduler.processor.last_timestamps[key] == timestamps[1]

    clock[0] = now_ms
    client.rows = rows[:3] + rows[4:]
    assert scheduler.process_once() is True
    assert scheduler.processor.last_timestamps[key] == timestamps[2]
    assert scheduler.get_status()["shadow_paper_status"] == "DEGRADED"
    assert scheduler.get_status()["shadow_paper_reason"].endswith(":candle_gap")
    assert seen == timestamps[1:3]
    saves_after_prefix = store.save_calls
    assert scheduler.process_once() is False
    assert store.save_calls == saves_after_prefix

    client.rows = rows
    assert scheduler.process_once() is True
    assert scheduler.processor.last_timestamps[key] == timestamps[4]
    assert seen == timestamps[1:]
    assert scheduler.get_status()["shadow_paper_status"] == "RUNNING"
    assert scheduler.get_status()["shadow_paper_candles_processed"] == 4


def test_conflicting_closed_candle_does_not_advance_and_clean_retry_recovers(monkeypatch):
    rows, now_ms = make_klines(now_offset_ms=2)
    conflict = list(rows[-1])
    conflict[4] = "101"  # a valid but different close at the same timestamp
    market = ReadOnlyPublicClient(rows + [conflict])
    store = FakeMemora()
    seen = []
    monkeypatch.setattr(processor_module, "_add_strategy_features", lambda _name, frame: frame)

    def record(_strategy, frame):
        seen.append(frame.iloc[-1]["timestamp"])
        return type("NoSignal", (), {"side": None, "sl": None, "tp": None})()

    monkeypatch.setattr(processor_module, "_get_signal", record)
    stream = ("adx_ema", "BTCUSDT", "4h")
    scheduler = ShadowPaperScheduler(
        store=store, market_data_client=market, streams=(stream,),
        now_ms=lambda: now_ms, enabled=True,
    )
    assert scheduler.process_once() is False
    assert scheduler.processor.last_timestamps == {}
    assert scheduler.get_status()["shadow_paper_reason"] == "BTCUSDT/4h:conflicting_candles"
    assert seen == []
    assert store.save_calls == 1  # bootstrap snapshot only

    # A clean repeat of the same candle is unambiguous and processed once.
    market.rows = rows + [list(rows[-1])]
    assert scheduler.process_once() is True
    assert scheduler.get_status()["shadow_paper_status"] == "RUNNING"
    assert seen == [pd.Timestamp(rows[-1][0], unit="ms", tz="UTC")]
    assert scheduler.process_once() is False
    assert store.save_calls == 2


def test_paper_evaluation_failure_retries_whole_batch_from_durable_cursor(monkeypatch, tmp_path):
    import paper_shadow_scheduler as scheduler_module
    from paper_engine.paper_fill_reconciliation import read_paper_fills, record_paper_fill_once

    ledger = str(tmp_path / "replayed-fills.jsonl")
    monkeypatch.setattr(scheduler_module, "record_paper_fill_once", lambda fill: record_paper_fill_once(fill, ledger))
    rows, now_ms = make_klines(count=4, now_offset_ms=2)
    for row in rows:
        row[2] = "110"
    stream = ("adx_ema", "BTCUSDT", "4h")
    timestamps = [pd.Timestamp(row[0], unit="ms", tz="UTC") for row in rows]
    client = ReadOnlyPublicClient(rows[:2])
    clock = [rows[1][6] + 2]
    store = FakeMemora()
    scheduler = ShadowPaperScheduler(
        store=store, market_data_client=client, streams=(stream,),
        now_ms=lambda: clock[0], enabled=True,
    )
    monkeypatch.setattr(processor_module, "_add_strategy_features", lambda _name, frame: frame)
    monkeypatch.setattr(processor_module, "_get_signal", lambda *_: type("NoSignal", (), {"side": None})())
    assert scheduler.process_once() is True
    assert scheduler.processor.last_timestamps[stream] == timestamps[1]
    scheduler.processor.pending_entries[stream] = {
        "signal_id": "retry-fixture", "side": "BUY", "stop": 99.5, "target": None,
    }
    saved = store.save_calls
    first_state = _snapshot_processor(scheduler.processor)
    original = processor_module.ShadowPaperProcessor.process_closed_candle
    processed = []
    fail = True

    def process(trial, *args):
        timestamp = args[-1].iloc[-1]["timestamp"]
        processed.append(timestamp)
        decision = original(trial, *args)
        if fail and timestamp == timestamps[3]:
            raise RuntimeError("private fixture detail")
        return decision

    monkeypatch.setattr(processor_module.ShadowPaperProcessor, "process_closed_candle", process)
    clock[0] = now_ms
    client.rows = rows
    assert scheduler.process_once() is False
    assert store.save_calls == saved
    assert read_paper_fills(ledger) == []
    assert _snapshot_processor(scheduler.processor) == first_state
    status = scheduler.get_status()
    assert status["shadow_paper_status"] == "DEGRADED"
    assert status["shadow_paper_reason"].endswith(":paper_evaluation:RuntimeError")
    assert "private fixture detail" not in status["shadow_paper_reason"]
    assert status["shadow_paper_uncommitted_transitions"] == 1

    fail = False
    assert scheduler.process_once() is True
    assert scheduler.processor.last_timestamps[stream] == timestamps[3]
    assert scheduler.get_status()["shadow_paper_candles_processed"] == 3
    assert scheduler.get_status()["shadow_paper_uncommitted_transitions"] == 0
    assert store.save_calls == saved + 1
    assert processed == timestamps[2:] + timestamps[2:]
    fills = read_paper_fills(ledger)
    assert len(fills) == 2
    assert {row["fill_id"].rsplit(":", 1)[-1] for row in fills} == {"entry", "exit"}
    assert scheduler.process_once() is False
    assert read_paper_fills(ledger) == fills


def test_reconcile_committed_checkpoint_after_lost_receipt_even_when_feed_is_down(monkeypatch, tmp_path):
    import json
    import paper_shadow_scheduler as scheduler_module
    from paper_engine.paper_fill_reconciliation import read_paper_fills, record_paper_fill_once
    from paper_shadow_memora import MemoraShadowStore, NAMESPACE

    records = {}
    query_count = 0
    lost_response = False

    def transport(method, url, headers, payload, timeout):
        nonlocal query_count, lost_response
        assert method == "POST"
        assert url.startswith("https://checkpoint.fixture.invalid/")
        if url.endswith("/query"):
            assert payload["namespace_path"] == NAMESPACE
            query_count += 1
            return 200, list(reversed(list(records.values())))
        assert payload["target_namespace_path"] == NAMESPACE
        content = payload["content_text"]
        record = records.setdefault(payload["idempotency_key"], {
            "id": f"fixture-{len(records)}", "content_text": content, "storage_durable": True,
        })
        if json.loads(content)["paper_fill_outbox"] and not lost_response:
            lost_response = True
            raise TimeoutError("fixture committed but response was lost")
        return 200, record

    class FlakyMarket(ReadOnlyPublicClient):
        offline = False

        def get_public_futures_klines(self, **kwargs):
            if self.offline:
                raise TimeoutError("fixture market temporarily down")
            return super().get_public_futures_klines(**kwargs)

    rows, now_ms = make_klines(now_offset_ms=2)
    stream = ("adx_ema", "BTCUSDT", "4h")
    client = FlakyMarket(rows)
    ledger = str(tmp_path / "lost-receipt.jsonl")
    monkeypatch.setattr(scheduler_module, "record_paper_fill_once", lambda fill: record_paper_fill_once(fill, ledger))
    monkeypatch.setattr(processor_module, "_add_strategy_features", lambda _name, frame: frame)
    monkeypatch.setattr(processor_module, "_get_signal", lambda *_: type("NoSignal", (), {"side": None})())
    scheduler = ShadowPaperScheduler(
        store=MemoraShadowStore(base_url="https://checkpoint.fixture.invalid", api_key="fixture", transport=transport),
        market_data_client=client, streams=(stream,), now_ms=lambda: now_ms, enabled=True,
    )
    scheduler.processor.pending_entries[stream] = {
        "signal_id": "lost-receipt-fixture", "side": "BUY", "stop": 99.5, "target": None,
    }
    assert scheduler.process_once() is False
    assert lost_response and query_count == 1
    assert read_paper_fills(ledger) == []
    assert not scheduler.processor.last_timestamps
    assert "memora_checkpoint_failed" in scheduler.get_status()["shadow_paper_reason"]

    client.offline = True
    assert scheduler.process_once() is False
    assert query_count == 2
    assert scheduler.processor.last_timestamps[stream] == pd.Timestamp(rows[-1][0], unit="ms", tz="UTC")
    fills = read_paper_fills(ledger)
    assert len(fills) == 2
    assert {row["fill_id"].rsplit(":", 1)[-1] for row in fills} == {"entry", "exit"}
    assert scheduler.get_status()["shadow_paper_state_restored"] is True

    client.offline = False
    assert scheduler.process_once() is False
    assert read_paper_fills(ledger) == fills


def test_stale_closed_feed_holds_cursor_then_replays_in_order(monkeypatch):
    rows, _ = make_klines(count=5, now_offset_ms=2)
    for row in rows:
        row[2] = "110"
    stream = ("adx_ema", "BTCUSDT", "4h")
    clock = [rows[2][6] + 2]
    client = ReadOnlyPublicClient(rows[:3])
    store = FakeMemora()
    observed = []
    monkeypatch.setattr(processor_module, "_add_strategy_features", lambda _, df: df)
    def no_signal(_strategy, frame):
        observed.append(frame.iloc[-1]["timestamp"])
        return type("NoSignal", (), {"side": None, "sl": None, "tp": None})()
    monkeypatch.setattr(processor_module, "_get_signal", no_signal)
    scheduler = ShadowPaperScheduler(store=store, market_data_client=client,
                                    streams=(stream,), now_ms=lambda: clock[0], enabled=True)
    stamps = [pd.Timestamp(row[0], unit="ms", tz="UTC") for row in rows]
    assert scheduler.process_once() is True
    assert scheduler.processor.last_timestamps[stream] == stamps[2]
    saves = store.save_calls

    # The next bar just closed; a short publication delay is not an outage.
    clock[0] = rows[3][6] + 2
    assert scheduler.process_once() is False
    assert scheduler.get_status()["shadow_paper_status"] == "RUNNING"

    # The snapshot now omits a full closed bar well past the grace period.
    clock[0] = rows[-1][6] + 2
    assert scheduler.process_once() is False
    assert scheduler.get_status()["shadow_paper_reason"] == "BTCUSDT/4h:stale_closed_candles"
    assert scheduler.get_status()["shadow_paper_status"] == "DEGRADED"
    assert scheduler.processor.last_timestamps[stream] == stamps[2]
    assert store.save_calls == saves

    client.rows = rows
    assert scheduler.process_once() is True
    assert scheduler.processor.last_timestamps[stream] == stamps[-1]
    assert scheduler.get_status()["shadow_paper_status"] == "RUNNING"
    assert observed == stamps[2:]


def test_stale_closed_feed_does_not_seed_a_new_shadow_stream():
    rows, now_ms = make_klines(count=5, now_offset_ms=2)
    scheduler = ShadowPaperScheduler(store=FakeMemora(),
                                    market_data_client=ReadOnlyPublicClient(rows[:3]),
                                    streams=(("adx_ema", "BTCUSDT", "4h"),),
                                    now_ms=lambda: now_ms, enabled=True)
    assert scheduler.process_once() is False
    assert scheduler.get_status()["shadow_paper_reason"].endswith(":stale_closed_candles")
    assert not scheduler.processor.last_timestamps


def test_bad_close_time_cannot_turn_forming_candle_into_a_fill(monkeypatch):
    rows, now_ms = make_klines(now_offset_ms=-1)
    bad_rows = [row.copy() for row in rows]
    bad_rows[-1][6] = now_ms - 1
    client = ReadOnlyPublicClient(bad_rows)
    store = FakeMemora()
    key = ("adx_ema", "BTCUSDT", "4h")
    monkeypatch.setattr(processor_module, "_add_strategy_features", lambda _, frame: frame)
    monkeypatch.setattr(processor_module, "_get_signal", lambda *_: type("NoSignal", (), {"side": None})())
    scheduler = ShadowPaperScheduler(
        store=store, market_data_client=client, streams=(key,),
        now_ms=lambda: now_ms, enabled=True,
    )
    assert scheduler.process_once() is False
    assert key not in scheduler.processor.last_timestamps
    assert store.save_calls == 1  # Bootstrap only.
    assert scheduler.get_status()["shadow_paper_status"] == "DEGRADED"

    client.rows = rows
    assert scheduler.process_once() is True
    assert scheduler.processor.last_timestamps[key] == pd.Timestamp(rows[-2][0], unit="ms", tz="UTC")
    assert scheduler.get_status()["shadow_paper_status"] == "RUNNING"



def test_outbox_waits_for_corrupt_or_unterminated_ledger_to_be_repaired(monkeypatch, tmp_path):
    import json
    import paper_shadow_scheduler as scheduler_module
    from paper_engine.paper_fill_reconciliation import read_paper_fills, record_paper_fill_once

    rows, now_ms = make_klines(now_offset_ms=2)
    client = ReadOnlyPublicClient(rows)
    ledger = tmp_path / "fill-recovery.jsonl"
    monkeypatch.setattr(scheduler_module, "record_paper_fill_once", lambda fill: record_paper_fill_once(fill, str(ledger)))
    monkeypatch.setattr(processor_module, "_add_strategy_features", lambda _, frame: frame)
    monkeypatch.setattr(processor_module, "_get_signal", lambda *_: type("NoSignal", (), {"side": None})())
    scheduler = ShadowPaperScheduler(
        store=FakeMemora(), market_data_client=client, streams=(("adx_ema", "BTCUSDT", "4h"),),
        now_ms=lambda: now_ms, enabled=True,
    )
    pending = {
        "decision": "PAPER_ENTRY", "signal_id": "fixture-signal", "symbol": "BTCUSDT",
        "side": "BUY", "timestamp": "2026-01-01T00:00:00Z", "quantity": 1,
        "entry_fill": 100, "entry": 100, "strategy": "adx_ema", "timeframe": "4h",
    }
    scheduler.processor.paper_fill_outbox = [pending]
    prior = json.dumps({"fill_id": "existing", "symbol": "BTCUSDT"})
    for damaged in (prior, "[]\n"):
        ledger.write_text(damaged)
        assert scheduler.process_once() is False
        assert ledger.read_text() == damaged
        assert scheduler.processor.paper_fill_outbox == [pending]
        assert scheduler.get_status()["shadow_paper_reason"] == "paper_fill_ledger_pending"
        assert client.calls == []

    ledger.write_text(prior + "\n")
    assert scheduler.process_once() is True
    assert scheduler.processor.paper_fill_outbox == []
    assert [row["fill_id"] for row in read_paper_fills(str(ledger))] == ["existing", "fixture-signal:entry"]
    assert scheduler.process_once() is False
    assert len(read_paper_fills(str(ledger))) == 2


def test_duplicate_ledger_ids_are_not_acknowledged_or_counted_as_reconciled(tmp_path):
    import json
    from paper_engine.paper_fill_reconciliation import (
        read_paper_fills, reconcile_paper_fills, record_paper_fill_once,
    )

    ledger = tmp_path / "duplicate-ledger.jsonl"
    fill = {
        "fill_id": "repeat", "symbol": "BTCUSDT", "side": "BUY", "quantity": 1,
        "fill_price": 100.1, "reference_price": 100.0, "fill_time": 25, "reference_time": 25,
        "source": "stratex:paper_shadow",
    }
    other = {**fill, "fill_id": "other", "fill_price": 100.0}
    def rows(*records):
        return "".join(json.dumps(item) + "\n" for item in records)

    for duplicate in (fill, {**fill, "fill_price": 100.15}):
        damaged = rows(fill, duplicate, other)
        ledger.write_text(damaged)
        assert record_paper_fill_once(fill, str(ledger)) is None
        assert ledger.read_text() == damaged
        report = reconcile_paper_fills(path=str(ledger), tolerance_bps=20)
        assert report["reconciled"] == 1
        assert report["unreconciled"] == 2
        assert all(item["reconciliation_reason"] == "duplicate_fill_id" for item in report["unreconciled_fills"])
        assert report["worst_price_difference_bps"] == 0

    ledger.write_text(rows(fill, other))
    assert record_paper_fill_once(fill, str(ledger))["fill_id"] == "repeat"
    assert len(read_paper_fills(str(ledger))) == 2
    assert reconcile_paper_fills(path=str(ledger), tolerance_bps=20)["reconciled"] == 2


def test_paper_reconciliation_rejects_nonphysical_prices_without_polluting_metrics(tmp_path):
    import json
    from paper_engine.paper_fill_reconciliation import reconcile_paper_fills

    base = {
        "fill_id": "good", "symbol": "BTCUSDT", "side": "BUY", "quantity": 1,
        "fill_price": 100.1, "reference_price": 100.0, "fill_time": 25, "reference_time": 25,
        "source": "stratex:paper_shadow",
    }
    bad = (
        ("neg-ref", {"reference_price": -100.0}, "invalid_reference_price"),
        ("zero-ref", {"reference_price": 0}, "invalid_reference_price"),
        ("bool-ref", {"reference_price": True, "fill_price": 1.0}, "invalid_reference_price"),
        ("neg-fill", {"fill_price": -100.0}, "invalid_fill_price"),
        ("zero-fill", {"fill_price": 0}, "invalid_fill_price"),
        ("bool-fill", {"fill_price": True, "reference_price": 1.0}, "invalid_fill_price"),
        ("huge-delta", {"fill_price": 1e307, "reference_price": 1e-307}, "invalid_price_difference"),
    )
    ledger = tmp_path / "bad-price-ledger.jsonl"
    rows = [base] + [{**base, **fields, "fill_id": key} for key, fields, _ in bad]
    ledger.write_text("".join(json.dumps(row) + "\n" for row in rows))
    report = reconcile_paper_fills(path=str(ledger), tolerance_bps=20)
    assert report["reconciled"] == 1
    assert report["unreconciled"] == len(bad)
    assert {item["fill_id"]: item["reconciliation_reason"] for item in report["unreconciled_fills"]} == {
        key: reason for key, _, reason in bad
    }
    assert abs(report["average_price_difference_bps"] - 10) < 1e-8
    assert abs(report["worst_price_difference_bps"] - 10) < 1e-8
    json.dumps(report, allow_nan=False)


def test_reconciliation_reports_unidentified_rows_without_losing_valid_fills(tmp_path):
    import json
    from paper_engine.paper_fill_reconciliation import reconcile_paper_fills

    base = {
        "symbol": "BTCUSDT", "side": "BUY", "quantity": 1,
        "fill_price": 100.1, "reference_price": 100.0, "fill_time": 25, "reference_time": 25,
        "source": "stratex:paper_shadow",
    }
    ledger = tmp_path / "unidentified-ledger.jsonl"
    rows = [dict(base, fill_id="good"), base] + [
        dict(base, fill_id=value) for value in (" ", 4, ["not-a-text-id"], {})
    ]
    snapshot = "".join(json.dumps(row) + "\n" for row in rows) + "[]\n"
    ledger.write_text(snapshot)
    report = reconcile_paper_fills(path=str(ledger), reference_prices={"good": (100, 25)}, tolerance_bps=20)
    assert report["total_paper_fills"] == 7
    assert report["reconciled"] == 1
    assert report["unreconciled"] == 6
    reasons = [row["reconciliation_reason"] for row in report["unreconciled_fills"]]
    assert reasons == ["invalid_fill_id"] * 5 + ["corrupt_fill_record"]
    assert abs(report["average_price_difference_bps"] - 10) < 1e-8
    assert ledger.read_text() == snapshot


def test_paper_fills_replay_once_across_process_exit_with_feed_offline(tmp_path):
    import json
    import os
    import subprocess
    import sys
    import textwrap

    import paper_shadow_scheduler as scheduler_module
    from paper_engine.paper_fill_reconciliation import read_paper_fills, reconcile_paper_fills

    stream = ("adx_ema", "BTCUSDT", "4h")
    checkpoint = tmp_path / "checkpoint.json"
    ledger = tmp_path / "fills.jsonl"
    seed = ShadowPaperScheduler(store=FakeMemora(), streams=(stream,), enabled=True).processor
    seed.paper_fill_outbox = [{
        "decision": "PAPER_ENTRY_AND_EXIT", "signal_id": "fixture-trade",
        "timestamp": "2026-01-01T00:00:00Z", "symbol": "BTCUSDT",
        "strategy": "adx_ema", "timeframe": "4h", "side": "BUY",
        "quantity": 1, "entry": 100, "entry_fill": 100.1,
        "trade": {"side": "LONG", "quantity": 1, "exit_price": 101, "exit_fill": 100.9,
                  "exit_timestamp": "2026-01-01T04:00:00Z", "symbol": "BTCUSDT",
                  "strategy": "adx_ema", "timeframe": "4h"},
    }]
    checkpoint.write_text(json.dumps(_snapshot_processor(seed), allow_nan=False))

    child_code = textwrap.dedent("""
        import json
        import os
        import sys
        from pathlib import Path

        import paper_shadow_scheduler as scheduler
        from paper_shadow_memora import _restore_processor, _snapshot_processor

        checkpoint = Path(sys.argv[1])
        crash = sys.argv[2] == "crash"

        class FixtureCheckpoint:
            def load_latest(self, processor):
                _restore_processor(processor, json.loads(checkpoint.read_text()))
                return True

            def save(self, processor):
                temporary = checkpoint.with_suffix(".pending")
                temporary.write_text(json.dumps(_snapshot_processor(processor), allow_nan=False))
                temporary.replace(checkpoint)
                return {"storage_durable": True, "memory_id": "fixture"}

        class OfflineFeed:
            public_data_source = scheduler.PUBLIC_DATA_SOURCE
            calls = 0

            def get_public_futures_klines(self, **kwargs):
                self.calls += 1
                raise ConnectionError("synthetic market feed unavailable")

        if crash:
            real_record = scheduler.record_paper_fill_once

            def stop_before_exit(fill):
                if fill["fill_id"].endswith(":exit"):
                    os._exit(71)
                return real_record(fill)

            scheduler.record_paper_fill_once = stop_before_exit

        feed = OfflineFeed()
        worker = scheduler.ShadowPaperScheduler(
            store=FixtureCheckpoint(), market_data_client=feed,
            streams=(("adx_ema", "BTCUSDT", "4h"),), enabled=True,
        )
        assert worker.process_once() is False
        assert worker.get_status()["shadow_paper_state_restored"]
        assert not worker.processor.paper_fill_outbox
        assert feed.calls == 1
    """)

    def run(mode):
        return subprocess.run(
            [sys.executable, "-c", child_code, str(checkpoint), mode],
            env={"PYTHONPATH": str(Path(scheduler_module.__file__).resolve().parent),
                 "PAPER_FILL_LEDGER": str(ledger), "PATH": os.defpath},
            cwd=tmp_path, capture_output=True, text=True, timeout=30,
        )

    interrupted = run("crash")
    assert interrupted.returncode == 71, interrupted.stderr
    assert [row["fill_id"] for row in read_paper_fills(str(ledger))] == ["fixture-trade:entry"]
    assert len(json.loads(checkpoint.read_text())["paper_fill_outbox"]) == 1

    repaired = run("recover")
    assert repaired.returncode == 0, repaired.stderr
    assert json.loads(checkpoint.read_text())["paper_fill_outbox"] == []
    reported = reconcile_paper_fills(path=str(ledger), tolerance_bps=20)
    assert reported["reconciled"] == 2
    assert {row["fill_id"] for row in reported["fills"]} == {"fixture-trade:entry", "fixture-trade:exit"}

    snapshot = ledger.read_bytes()
    restarted = run("recover")
    assert restarted.returncode == 0, restarted.stderr
    assert ledger.read_bytes() == snapshot


def test_paper_report_isolates_bad_reference_overrides_and_recovers(tmp_path):
    from paper_engine.paper_fill_reconciliation import reconcile_paper_fills, record_paper_fill_once

    path = str(tmp_path / "paper.jsonl")
    bad = {"null": None, "short": (100,), "half": (None, 25), "bool_time": (100, True)}
    for key in (*bad, "stored", "updated"):
        assert record_paper_fill_once({
            "fill_id": key, "fill_price": 100, "fill_time": 25,
            "reference_price": 100, "reference_time": 25,
        }, path) is not None
    refs = {**bad, "updated": (100, 26)}
    report = reconcile_paper_fills(path=path, reference_prices=refs)
    assert report["reconciled"] == 2
    assert report["unreconciled"] == len(bad)
    assert {item["fill_id"]: item["reconciliation_reason"]
            for item in report["unreconciled_fills"]} == dict.fromkeys(bad, "invalid_reference_override")
    assert next(item for item in report["fills"] if item["fill_id"] == "updated")["reference_time"] == 26
    recovered = reconcile_paper_fills(path=path, reference_prices=dict.fromkeys(refs, (100, 26)))
    assert recovered["reconciled"] == 6 and recovered["unreconciled"] == 0


def test_damaged_ledger_encoding_holds_appends_but_retains_valid_report(tmp_path):
    from paper_engine.paper_fill_reconciliation import reconcile_paper_fills, record_paper_fill_once

    ledger = tmp_path / "paper.jsonl"
    seed = {"fill_price": 100, "fill_time": 25, "reference_price": 100, "reference_time": 25}
    for name in ("before", "after"):
        assert record_paper_fill_once({**seed, "fill_id": name}, str(ledger)) is not None
    healthy = ledger.read_bytes()
    before, after = healthy.splitlines(keepends=True)
    damaged = before + b'{"fill_id":"bad-\xff-byte"}\n' + after
    ledger.write_bytes(damaged)
    report = reconcile_paper_fills(path=str(ledger))
    assert report["reconciled"] == 2 and report["unreconciled"] == 1
    assert report["unreconciled_fills"][0]["reconciliation_reason"] == "corrupt_fill_record"
    pending = {**seed, "fill_id": "pending-exit"}
    assert record_paper_fill_once(pending, str(ledger)) is None
    assert ledger.read_bytes() == damaged
    ledger.write_bytes(healthy)
    assert record_paper_fill_once(pending, str(ledger)) is not None
    recovered = ledger.read_bytes()
    assert record_paper_fill_once(pending, str(ledger)) is not None
    assert ledger.read_bytes() == recovered
    assert reconcile_paper_fills(path=str(ledger))["reconciled"] == 3


def test_paper_report_rejects_boolean_ledger_timestamps(tmp_path):
    from paper_engine.paper_fill_reconciliation import reconcile_paper_fills, record_paper_fill_once

    path = str(tmp_path / "paper.jsonl")
    seed = {"fill_price": 100, "fill_time": 1, "reference_price": 100, "reference_time": 1}
    for key, changes in (
        ("valid", {}), ("bad_fill_time", {"fill_time": True}),
        ("bad_reference_time", {"reference_time": True}),
        ("both_bad", {"fill_time": False, "reference_time": False}),
    ):
        assert record_paper_fill_once({**seed, "fill_id": key, **changes}, path) is not None
    outcome = reconcile_paper_fills(path=path)
    assert outcome["reconciled"] == 1 and outcome["unreconciled"] == 3
    reasons = {row["fill_id"]: row["reconciliation_reason"] for row in outcome["unreconciled_fills"]}
    assert reasons == {
        "bad_fill_time": "invalid_fill_time",
        "bad_reference_time": "invalid_reference_time",
        "both_bad": "invalid_fill_time",
    }
    corrected = reconcile_paper_fills(path=path, reference_prices={"bad_reference_time": (100, 1)})
    assert corrected["reconciled"] == 2 and corrected["unreconciled"] == 2


def test_paper_replay_rejects_boolean_numeric_identity_conflicts(tmp_path):
    from paper_engine.paper_fill_reconciliation import record_paper_fill_once

    # Python considers True == 1. A malformed persisted fill must not
    # count as a successful replay of a numeric outbox entry.
    seed = {"fill_id": "fixture-exit", "symbol": "BTCUSDT", "side": "SELL",
            "quantity": 1, "fill_price": 1, "fill_time": 1,
            "reference_price": 1, "reference_time": 1}
    for field in ("quantity", "fill_price", "fill_time", "reference_price", "reference_time"):
        ledger = tmp_path / (field + ".jsonl")
        assert record_paper_fill_once({**seed, field: True}, str(ledger)) is not None
        damaged = ledger.read_bytes()
        assert record_paper_fill_once(seed, str(ledger)) is None, field
        assert ledger.read_bytes() == damaged
        # A repaired numeric record is replayable, including equivalent
        # numeric representations from serialization.
        ledger.unlink()
        assert record_paper_fill_once(seed, str(ledger)) is not None
        repaired = ledger.read_bytes()
        assert record_paper_fill_once({**seed, field: 1.0}, str(ledger)) is not None
        assert record_paper_fill_once({**seed, field: True}, str(ledger)) is None
        assert ledger.read_bytes() == repaired


def test_reconciliation_refuses_invalid_explicit_diagnostic_limits(tmp_path):
    from paper_engine.paper_fill_reconciliation import reconcile_fill, reconcile_paper_fills, record_paper_fill_once

    ledger = tmp_path / "fills.jsonl"
    sample = {"fill_id": "fixture", "fill_price": 100.1, "fill_time": 1000,
              "reference_price": 100, "reference_time": 2000}
    assert record_paper_fill_once(sample, str(ledger)) is not None
    snapshot = ledger.read_bytes()
    for field in ("tolerance_bps", "stale_seconds"):
        for invalid in (True, float("nan"), float("inf"), -1, "unusable"):
            with pytest.raises(ValueError, match="reconciliation limit"):
                reconcile_fill(sample, **{field: invalid})
            with pytest.raises(ValueError, match="reconciliation limit"):
                reconcile_paper_fills(path=str(ledger), **{field: invalid})
            assert ledger.read_bytes() == snapshot
    bad = reconcile_paper_fills(path=str(ledger), tolerance_bps=20, stale_seconds=300)
    assert bad["reconciled"] == 0
    recovered = reconcile_paper_fills(path=str(ledger),
        reference_prices={"fixture": (100, 1000)}, tolerance_bps=20, stale_seconds=300)
    assert recovered["reconciled"] == 1 and recovered["unreconciled"] == 0
    assert ledger.read_bytes() == snapshot


def test_paper_diagnostics_never_certify_non_paper_record(tmp_path):
    import json
    from paper_engine.paper_fill_reconciliation import reconcile_paper_fills, record_paper_fill_once

    ledger = tmp_path / "fills.jsonl"
    sample = {"fill_id": "good", "fill_price": 100, "fill_time": 1000,
              "reference_price": 100, "reference_time": 1000}
    assert record_paper_fill_once(sample, str(ledger)) is not None
    with ledger.open("a") as out:
        for fid, marker in (("explicit_false", False), ("numeric", 1), ("text", "true")):
            out.write(json.dumps({**sample, "fill_id": fid, "paper_only": marker}) + "\n")
    before = ledger.read_bytes()
    result = reconcile_paper_fills(path=str(ledger))
    assert result["reconciled"] == 1 and result["unreconciled"] == 3
    assert all(row["reconciliation_reason"] == "invalid_paper_provenance" for row in result["unreconciled_fills"])
    assert record_paper_fill_once({**sample, "fill_id": "explicit_false"}, str(ledger)) is None
    assert ledger.read_bytes() == before
    # A known-good paper fill can still be acknowledged idempotently.
    assert record_paper_fill_once(sample, str(ledger)) is not None
    assert ledger.read_bytes() == before


def test_paper_writer_rejects_non_text_identity_before_normalization(tmp_path):
    from paper_engine.paper_fill_reconciliation import record_paper_fill_once, reconcile_paper_fills

    ledger = tmp_path / "paper.jsonl"
    sample = {"fill_id": "1", "fill_price": 100, "fill_time": 1000,
              "reference_price": 100, "reference_time": 1000}
    assert record_paper_fill_once(sample, str(ledger)) is not None
    before = ledger.read_bytes()
    for invalid in (1, True, ["1"], {"id": "1"}, " ", " 1"):
        assert record_paper_fill_once({**sample, "fill_id": invalid}, str(ledger)) is None
        assert ledger.read_bytes() == before
    assert record_paper_fill_once(sample, str(ledger)) is not None
    assert ledger.read_bytes() == before
    report = reconcile_paper_fills(path=str(ledger))
    assert report["reconciled"] == 1 and report["unreconciled"] == 0


def test_paper_writer_needs_stable_timestamp_when_id_is_absent(tmp_path):
    from paper_engine.paper_fill_reconciliation import record_paper_fill_once, reconcile_paper_fills

    ledger = tmp_path / "paper.jsonl"
    seed = {"symbol": "BTCUSDT", "side": "SELL", "quantity": 1, "fill_price": 100,
            "fill_time": 123.5, "reference_price": 100, "reference_time": 123.5}
    first = record_paper_fill_once(seed, str(ledger))
    assert first["fill_id"] == "paper-fill-BTCUSDT-SELL-123500"
    saved = ledger.read_bytes()
    assert record_paper_fill_once(seed, str(ledger))["fill_id"] == first["fill_id"]
    for bad in (None, True, -1, "not a timestamp", float("nan"), float("inf"), 1e308):
        assert record_paper_fill_once({**seed, "fill_time": bad}, str(ledger)) is None, bad
        assert ledger.read_bytes() == saved
    assert reconcile_paper_fills(path=str(ledger))["reconciled"] == 1


def test_paper_diagnostics_reject_negative_timestamps_without_rewriting_ledger(tmp_path):
    from paper_engine.paper_fill_reconciliation import record_paper_fill_once, reconcile_paper_fills

    path = tmp_path / "paper.jsonl"
    seed = {"fill_price": 100, "reference_price": 100, "fill_time": 1000,
            "reference_time": 1000}
    for values in (
        {"fill_id": "good"},
        {"fill_id": "epoch", "fill_time": 0, "reference_time": 0},
        {"fill_id": "bad-fill", "fill_time": -1, "reference_time": -1},
        {"fill_id": "bad-reference", "fill_time": 1, "reference_time": -1},
    ):
        assert record_paper_fill_once({**seed, **values}, str(path)) is not None
    saved = path.read_bytes()
    result = reconcile_paper_fills(path=str(path))
    assert result["reconciled"] == 2 and result["unreconciled"] == 2
    reasons = {r["fill_id"]: r["reconciliation_reason"] for r in result["unreconciled_fills"]}
    assert reasons == {"bad-fill": "invalid_fill_time", "bad-reference": "invalid_reference_time"}
    override = reconcile_paper_fills(path=str(path), reference_prices={"good": (100, -1)})
    assert any(r["fill_id"] == "good" and r["reconciliation_reason"] == "invalid_reference_override"
               for r in override["unreconciled_fills"])
    repaired = reconcile_paper_fills(path=str(path), reference_prices={"bad-reference": (100, 1)})
    assert repaired["reconciled"] == 3 and repaired["unreconciled"] == 1
    assert path.read_bytes() == saved


def test_paper_replay_does_not_acknowledge_cancelled_ledger_fill(tmp_path, monkeypatch):
    import json
    from paper_engine.paper_fill_reconciliation import read_paper_fills, reconcile_paper_fills, record_paper_fill_once

    ledger = tmp_path / "fills.jsonl"
    monkeypatch.setenv("PAPER_FILL_LEDGER", str(ledger))
    stream = ("adx_ema", "BTCUSDT", "4h")
    decision = {
        "decision": "PAPER_ENTRY", "signal_id": "fixture-trade",
        "timestamp": "2026-01-01T00:00:00Z", "symbol": "BTCUSDT",
        "strategy": "adx_ema", "timeframe": "4h", "side": "BUY",
        "quantity": 1, "entry": 100, "entry_fill": 100.1,
    }
    seed = ShadowPaperScheduler(store=FakeMemora(), streams=(stream,), enabled=True)
    seed.processor.paper_fill_outbox = [decision]
    snapshot = _snapshot_processor(seed.processor)

    class Checkpoint(FakeMemora):
        def load_latest(self, processor):
            _restore_processor(processor, snapshot)
            return True

    class OfflineFeed(ReadOnlyPublicClient):
        def get_public_futures_klines(self, **kwargs):
            self.calls.append(kwargs)
            raise ConnectionError("fixture feed unavailable")

    worker = ShadowPaperScheduler(store=Checkpoint(), market_data_client=OfflineFeed([]),
                                   streams=(stream,), enabled=True)
    assert seed._record_entry_fill(decision)
    legitimate = ledger.read_bytes()
    corrupted = json.loads(legitimate)
    for invalid in ("CANCELLED", "PENDING", None, True, "filled"):
        assert record_paper_fill_once({**corrupted, "status": invalid}, str(ledger)) is None
        assert ledger.read_bytes() == legitimate
    corrupted["status"] = "CANCELLED"
    ledger.write_text(json.dumps(corrupted) + "\n")
    bad = ledger.read_bytes()
    report = reconcile_paper_fills(path=str(ledger))
    assert report["reconciled"] == 0
    assert report["unreconciled_fills"][0]["reconciliation_reason"] == "invalid_fill_status"
    assert worker.process_once() is False
    assert worker.processor.paper_fill_outbox == [decision]
    assert worker.get_status()["shadow_paper_reason"] == "paper_fill_ledger_pending"
    assert worker.market_data_client.calls == []
    assert ledger.read_bytes() == bad

    # Restore the exact durable FILLED row and retry the production entry point.
    ledger.write_bytes(legitimate)
    assert worker.process_once() is False
    assert not worker.processor.paper_fill_outbox
    assert len(worker.market_data_client.calls) == 1
    assert len(read_paper_fills(str(ledger))) == 1
    assert reconcile_paper_fills(path=str(ledger))["reconciled"] == 1
    assert ledger.read_bytes() == legitimate
