"""Paper-only simulated fill reconciliation tests."""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from paper_engine.paper_fill_reconciliation import (
    PAPER_ONLY,
    append_paper_fill,
    paper_fill_ledger_path,
    read_paper_fills,
    reconcile_fill,
    reconcile_paper_fills,
)


def test_reconciled_fill_reports_small_price_difference():
    fill = {
        "fill_id": "fill-1",
        "symbol": "BTCUSDT",
        "side": "BUY",
        "quantity": 0.1,
        "fill_price": 100.05,
        "fill_time": 1000.0,
    }
    report = reconcile_paper_fills(
        fills=[fill],
        reference_prices={"fill-1": (100.0, 1000.0)},
    )

    assert report["total_paper_fills"] == 1
    assert report["reconciled"] == 1
    assert report["unreconciled"] == 0
    assert report["paper_only"] is True
    assert report["fills"][0]["reconciled"] is True
    assert report["fills"][0]["reconciliation_reason"] is None
    assert report["average_price_difference_bps"] == pytest.approx(5.0)
    assert report["worst_price_difference_bps"] == pytest.approx(5.0)


def test_unreconciled_fill_reports_reason():
    fill = {
        "fill_id": "fill-2",
        "symbol": "BTCUSDT",
        "side": "SELL",
        "quantity": 0.1,
        "fill_price": 100.0,
        "fill_time": 1000.0,
    }
    report = reconcile_paper_fills(fills=[fill])

    assert report["total_paper_fills"] == 1
    assert report["reconciled"] == 0
    assert report["unreconciled"] == 1
    assert report["unreconciled_fills"][0]["fill_id"] == "fill-2"
    assert report["unreconciled_fills"][0]["reconciliation_reason"] == "no fresh reference price"
    assert report["status"] == "unreconciled_fills_present"


def test_unreconciled_price_difference_reason():
    fill = {
        "fill_id": "fill-3",
        "symbol": "ETHUSDT",
        "side": "BUY",
        "quantity": 1.0,
        "fill_price": 200.0,
        "fill_time": 2000.0,
        "reference_price": 100.0,
        "reference_time": 2000.0,
    }
    reconciled = reconcile_fill(fill)
    assert reconciled["reconciled"] is False
    assert reconciled["reconciliation_reason"] == "price_difference_exceeds_tolerance"


def test_zero_fills_is_honest():
    with tempfile.TemporaryDirectory() as directory:
        path = os.path.join(directory, "empty_paper_fills.jsonl")
        report = reconcile_paper_fills(path=path)

    assert report["status"] == "no_paper_fills"
    assert report["total_paper_fills"] == 0
    assert report["reconciled"] == 0
    assert report["unreconciled"] == 0
    assert report["average_price_difference_bps"] == 0.0
    assert report["worst_price_difference_bps"] == 0.0
    assert report["paper_only"] is True
    assert "No paper fills recorded" in report["message"]


def test_paper_only_marking_and_ledger_round_trip(tmp_path, monkeypatch):
    ledger_path = tmp_path / "paper_fills.jsonl"
    monkeypatch.setenv("PAPER_FILL_LEDGER", str(ledger_path))

    record = append_paper_fill(
        {
            "fill_id": "fill-4",
            "symbol": "BTCUSDT",
            "side": "BUY",
            "quantity": 0.25,
            "fill_price": 101.0,
            "fill_time": 3000.0,
            "reference_price": 100.5,
            "reference_time": 3000.0,
        }
    )
    assert record["paper_only"] is True

    loaded = read_paper_fills(str(ledger_path))
    assert len(loaded) == 1
    assert loaded[0]["paper_only"] is True
    assert paper_fill_ledger_path() == str(ledger_path)

    report = reconcile_paper_fills(path=str(ledger_path))
    assert report["total_paper_fills"] == 1
    assert all(fill["paper_only"] is True for fill in report["fills"])
    assert report["paper_only"] is True


def test_record_paper_fill_once_writes_once(tmp_path, monkeypatch):
    from paper_engine.paper_fill_reconciliation import record_paper_fill_once

    ledger_path = tmp_path / "live_paper_fills.jsonl"
    monkeypatch.setenv("PAPER_FILL_LEDGER", str(ledger_path))
    fill = {
        "fill_id": "live-fill-1",
        "symbol": "BTCUSDT",
        "side": "BUY",
        "quantity": 0.1,
        "fill_price": 100.02,
        "fill_time": 4000.0,
        "reference_price": 100.0,
        "reference_time": 4000.0,
        "status": "FILLED",
    }

    first = record_paper_fill_once(fill)
    second = record_paper_fill_once(fill)

    assert first is not None
    assert second is not None
    assert second["fill_id"] == first["fill_id"]
    records = read_paper_fills(str(ledger_path))
    assert len(records) == 1
    assert records[0]["paper_only"] is True


def test_record_paper_fill_once_write_failure_is_honest(tmp_path, monkeypatch, caplog):
    from paper_engine import paper_fill_reconciliation as module

    ledger_path = tmp_path / "failed_paper_fills.jsonl"
    monkeypatch.setenv("PAPER_FILL_LEDGER", str(ledger_path))
    monkeypatch.setattr(
        module,
        "append_paper_fill",
        lambda *args, **kwargs: (_ for _ in ()).throw(OSError("boom")),
    )

    fill = {
        "fill_id": "failed-fill",
        "symbol": "BTCUSDT",
        "side": "BUY",
        "quantity": 0.1,
        "fill_price": 100.02,
        "fill_time": 4100.0,
    }

    result = module.record_paper_fill_once(fill)
    assert result is None
    assert "PAPER FILL LEDGER WRITE FAILED" in caplog.text


def test_tolerance_and_staleness_behaviour():
    fresh_reconciled = reconcile_fill(
        {
            "fill_id": "tol-ok",
            "fill_price": 100.10,
            "fill_time": 5000.0,
            "reference_price": 100.0,
            "reference_time": 5000.0,
        },
        tolerance_bps=20.0,
        stale_seconds=300.0,
    )
    assert fresh_reconciled["reconciled"] is True

    too_far = reconcile_fill(
        {
            "fill_id": "tol-bad",
            "fill_price": 100.30,
            "fill_time": 5000.0,
            "reference_price": 100.0,
            "reference_time": 5000.0,
        },
        tolerance_bps=20.0,
        stale_seconds=300.0,
    )
    assert too_far["reconciled"] is False
    assert too_far["reconciliation_reason"] == "price_difference_exceeds_tolerance"

    stale = reconcile_fill(
        {
            "fill_id": "stale",
            "fill_price": 100.05,
            "fill_time": 5000.0,
            "reference_price": 100.0,
            "reference_time": 4600.0,
        },
        tolerance_bps=20.0,
        stale_seconds=300.0,
    )
    assert stale["reconciled"] is False
    assert stale["reconciliation_reason"] == "no fresh reference price"


def test_default_reconciliation_settings():
    from paper_engine.paper_fill_reconciliation import (
        DEFAULT_TOLERANCE_BPS,
        DEFAULT_STALE_SECONDS,
        get_reconciliation_tolerance_bps,
        get_reconciliation_stale_seconds,
    )

    assert DEFAULT_TOLERANCE_BPS == 20.0
    assert DEFAULT_STALE_SECONDS == 300.0
    assert get_reconciliation_tolerance_bps() == 20.0
    assert get_reconciliation_stale_seconds() == 300.0


def test_exit_fill_uses_real_reference_price():
    exit_fill_price = 99.95  # includes exit slippage
    reference_price = 100.0

    result = reconcile_fill(
        {
            "fill_id": "exit-fill-real-reference",
            "fill_price": exit_fill_price,
            "fill_time": 6000.0,
            "reference_price": reference_price,
            "reference_time": 6000.0,
        },
        tolerance_bps=20.0,
        stale_seconds=300.0,
    )

    assert result["reconciled"] is True
    assert result["price_difference_bps"] == pytest.approx(5.0)
    assert result["reference_price"] == reference_price


def test_exit_fill_missing_reference_price_is_unreconciled():
    result = reconcile_fill(
        {
            "fill_id": "exit-fill-no-reference",
            "fill_price": 99.95,
            "fill_time": 6000.0,
            "reference_price": None,
            "reference_time": None,
        },
        tolerance_bps=20.0,
        stale_seconds=300.0,
    )

    assert result["reconciled"] is False
    assert result["reconciliation_reason"] == "no fresh reference price"


def test_exit_fill_without_fresh_reference_is_not_false_reconciled():
    result = reconcile_fill(
        {
            "fill_id": "exit-fill-stale-reference",
            "fill_price": 100.0,
            "fill_time": 6000.0,
            "reference_price": 100.0,
            "reference_time": 5000.0,
        },
        tolerance_bps=20.0,
        stale_seconds=300.0,
    )

    assert result["reconciled"] is False
    assert result["reconciliation_reason"] == "no fresh reference price"


@pytest.mark.parametrize("fill_price,reference_price,reason", [
    (100.0, -100.0, "invalid_reference_price"),
    (-100.0, 100.0, "invalid_fill_price"),
    (-100.0, -100.0, "invalid_fill_price"),
    (0.0, 0.001, "invalid_fill_price"),
    (100.0, 0.0, "invalid_reference_price"),
    (True, 1.0, "missing_fill_price"),
    (1.0, True, "no fresh reference price"),
    (float("inf"), 100.0, "missing_fill_price"),
    (100.0, float("nan"), "no fresh reference price"),
    (10 ** 1000, 100.0, "missing_fill_price"),
    (1e308, 1e-308, "invalid_price_difference"),
])
def test_invalid_paper_prices_never_reconcile(fill_price, reference_price, reason):
    fill = {"fill_id": "invalid-price-fixture", "fill_price": fill_price, "fill_time": 1000.0}
    report = reconcile_paper_fills([fill], reference_prices={"invalid-price-fixture": (reference_price, 1000.0)})
    assert report["status"] == "unreconciled_fills_present"
    assert report["reconciled"] == 0 and report["unreconciled"] == 1
    assert report["fills"][0]["reconciliation_reason"] == reason
    assert report["fills"][0]["price_difference_bps"] is None
    assert report["average_price_difference_bps"] == 0.0


@pytest.mark.parametrize("tolerance_bps,stale_seconds", [
    (-1.0, 300.0), (float("inf"), 300.0), (True, 300.0),
    (20.0, -1.0), (20.0, float("nan")), (20.0, False),
])
def test_invalid_reconciliation_settings_never_reconcile(tolerance_bps, stale_seconds):
    fill = {"fill_id": "settings-fixture", "fill_price": 100.0, "fill_time": 1000.0}
    report = reconcile_paper_fills(
        [fill], reference_prices={"settings-fixture": (100.0, 1000.0)},
        tolerance_bps=tolerance_bps, stale_seconds=stale_seconds,
    )
    assert report["status"] == "unreconciled_fills_present"
    assert report["reconciled"] == 0 and report["unreconciled"] == 1
    assert report["fills"][0]["reconciliation_reason"] == "invalid_reconciliation_settings"
    assert report["reconciliation_tolerance_bps"] is None or report["reconciliation_stale_seconds"] is None


def test_zero_valid_settings_allow_exact_match_only():
    fill = {"fill_id": "exact-fixture", "fill_price": 100.0, "fill_time": 1000.0}
    assert reconcile_fill(fill, reference_price=100.0, reference_time=1000.0,
                          tolerance_bps=0.0, stale_seconds=0.0)["reconciled"] is True
    assert reconcile_fill(fill, reference_price=100.0, reference_time=1001.0,
                          tolerance_bps=0.0, stale_seconds=0.0)["reconciled"] is False
    assert reconcile_fill(fill, reference_price=101.0, reference_time=1000.0,
                          tolerance_bps=0.0, stale_seconds=0.0)["reconciled"] is False


def test_large_finite_differences_have_finite_batch_average():
    fills = [{"fill_id": str(i), "fill_price": 1e304, "fill_time": 1000.0} for i in range(3)]
    report = reconcile_paper_fills(fills, reference_prices={str(i): (1.0, 1000.0) for i in range(3)})
    assert report["reconciled"] == 0 and report["unreconciled"] == 3
    assert report["average_price_difference_bps"] == pytest.approx(1e308)
    assert report["worst_price_difference_bps"] == pytest.approx(1e308)


def _evidence_fill(fill_id="fixture", **changes):
    return dict({"fill_id": fill_id, "fill_price": 100.0, "fill_time": 1000.0,
                 "reference_price": 100.0, "reference_time": 1000.0}, **changes)


def test_duplicate_fill_ids_never_inflate_verified_count():
    report = reconcile_paper_fills([
        _evidence_fill("duplicate"), _evidence_fill("duplicate", fill_price=101.0),
        _evidence_fill("unique")
    ])
    assert report["status"] == "unreconciled_fills_present"
    assert report["total_paper_fills"] == 3
    assert report["reconciled"] == 1 and report["unreconciled"] == 2
    assert all(x["reconciliation_reason"] == "duplicate_fill_id"
               and x["price_difference_bps"] is None for x in report["unreconciled_fills"])


@pytest.mark.parametrize("fill_id", [None, "", "  ", " padded ", 123, True, []])
def test_missing_or_malformed_fill_identity_is_unreconciled(fill_id):
    report = reconcile_paper_fills([_evidence_fill(fill_id)])
    assert report["reconciled"] == 0
    assert report["unreconciled_fills"][0]["reconciliation_reason"] == "invalid_fill_id"


@pytest.mark.parametrize("reference,reason", [
    ((None, None), "no fresh reference price"),
    ((100.0, None), "no fresh reference price"),
    ((None, 1000.0), "no fresh reference price"),
    (None, "invalid_reference_evidence"),
    ((100.0,), "invalid_reference_evidence"),
    ("100", "invalid_reference_evidence"),
])
def test_explicit_failed_reference_may_not_reuse_stored_evidence(reference, reason):
    report = reconcile_paper_fills([_evidence_fill()], reference_prices={"fixture": reference})
    assert report["reconciled"] == 0
    assert report["unreconciled_fills"][0]["reconciliation_reason"] == reason


def test_corrupt_jsonl_entries_are_visible_as_unreconciled(tmp_path):
    path = tmp_path / "synthetic.jsonl"
    valid = json.dumps(_evidence_fill("valid", paper_only=True, status="FILLED"))
    duplicate_key = valid.replace('"fill_id": "valid"', '"fill_id": "first", "fill_id": "last"')
    path.write_text("\n".join([valid, "null", "[]", "42", "{", duplicate_key]) + "\n")
    report = reconcile_paper_fills(path=str(path))
    assert report["total_paper_fills"] == 6
    assert report["reconciled"] == 1 and report["unreconciled"] == 5
    assert all(x["reconciliation_reason"] == "corrupt_fill_record"
               for x in report["unreconciled_fills"])
    assert path.read_text().endswith(duplicate_key + "\n")


def test_not_paper_and_nonobject_records_cannot_become_verified():
    report = reconcile_paper_fills([_evidence_fill(paper_only=False), None])
    assert report["reconciled"] == 0 and report["unreconciled"] == 2
    assert {x["reconciliation_reason"] for x in report["unreconciled_fills"]} == {
        "not_paper_fill", "corrupt_fill_record"
    }
    rejected = next(x for x in report["unreconciled_fills"]
                    if x["reconciliation_reason"] == "not_paper_fill")
    assert rejected["paper_only"] is False


def test_valid_explicit_reference_overrides_stored_price_and_time():
    report = reconcile_paper_fills([_evidence_fill(reference_price=1, reference_time=1)],
                                   reference_prices={"fixture": (100.0, 1000.0)})
    assert report["status"] == "ok" and report["reconciled"] == 1


def test_persisted_fill_scope_and_filled_status_cannot_be_inferred_by_reader(tmp_path):
    path = tmp_path / "synthetic-scope.jsonl"
    records = [
        _evidence_fill("missing-scope", status="FILLED"),
        _evidence_fill("missing-status", paper_only=True),
        _evidence_fill("cancelled", paper_only=True, status="CANCELLED"),
        _evidence_fill("rejected", paper_only=True, status="REJECTED"),
        _evidence_fill("non-paper", paper_only=False, status="FILLED"),
        _evidence_fill("valid-explicit-paper", paper_only=True, status="FILLED"),
    ]
    original = "\n".join(json.dumps(row) for row in records) + "\n"
    path.write_text(original)
    loaded = read_paper_fills(str(path))
    assert loaded[0]["paper_only"] is None
    assert loaded[1]["status"] is None
    # Also fail closed if a caller passes loaded rows explicitly.
    for report in (reconcile_paper_fills(path=str(path)), reconcile_paper_fills(loaded)):
        assert report["status"] == "unreconciled_fills_present"
        assert report["reconciled"] == 1 and report["unreconciled"] == 5
        by_id = {row["fill_id"]: row for row in report["unreconciled_fills"]}
        assert by_id["missing-scope"]["reconciliation_reason"] == "not_paper_fill"
        assert by_id["missing-status"]["reconciliation_reason"] == "invalid_fill_status"
        assert by_id["cancelled"]["reconciliation_reason"] == "invalid_fill_status"
        assert by_id["rejected"]["reconciliation_reason"] == "invalid_fill_status"
        assert by_id["non-paper"]["reconciliation_reason"] == "not_paper_fill"
        assert all(row["price_difference_bps"] is None for row in by_id.values())
        assert by_id["missing-scope"]["paper_only"] is None
    assert path.read_text() == original


@pytest.mark.parametrize("changes,reason", [
    ({"paper_only": False}, "not_paper_fill"),
    ({"paper_only": None}, "not_paper_fill"),
    ({"paper_only": 1}, "not_paper_fill"),
    ({"status": "CANCELLED"}, "invalid_fill_status"),
    ({"status": "PENDING"}, "invalid_fill_status"),
    ({"status": ""}, "invalid_fill_status"),
    ({"status": None}, "invalid_fill_status"),
])
def test_direct_reconciliation_cannot_relabel_explicit_nonfill_evidence(changes, reason):
    fill = _evidence_fill(**changes)
    direct = reconcile_fill(fill)
    batch = reconcile_paper_fills([fill])
    assert direct["reconciled"] is False and direct["price_difference_bps"] is None
    assert direct["reconciliation_reason"] == reason
    assert batch["reconciled"] == 0
    assert batch["unreconciled_fills"][0]["reconciliation_reason"] == reason


@pytest.mark.parametrize(
    "bad_row,reason",
    [
        (b'{"secret-fixture":', "INVALID_LEDGER_RECORD"),
        (b'["not-object"]', "INVALID_LEDGER_RECORD"),
        (b'{"trade_id":"t2","pnl":NaN}', "INVALID_LEDGER_RECORD"),
        (b'{"trade_id":"t1","trade_id":"t2"}', "INVALID_LEDGER_RECORD"),
        (b'{"trade_id":"t2","signal_id":"s1","signal_id":"s2"}', "INVALID_LEDGER_RECORD"),
        (b'{"trade_id":"t2","metadata":{"pnl":1,"pnl":2}}', "INVALID_LEDGER_RECORD"),
        (b'{"trade_id":"t2","pnl":1e999}', "INVALID_LEDGER_RECORD"),
        (b'{"trade_id":"t2","pnl":-1e999}', "INVALID_LEDGER_RECORD"),
        (b'{"trade_id":"t2","note":"\xff"}', "INVALID_LEDGER_RECORD"),
        (b'{"signal_id":"s2"}', "INVALID_TRADE_ID"),
        (b'{"trade_id":27}', "INVALID_TRADE_ID"),
        (b'{"trade_id":" "}', "INVALID_TRADE_ID"),
        (b'{"trade_id":"t2","signal_id":false}', "INVALID_SIGNAL_ID"),
        (b'{"trade_id":"t2","signal_id":[]}', "INVALID_SIGNAL_ID"),
    ],
)
def test_paper_closed_ledger_malformed_row_never_reports_ok(
    tmp_path, monkeypatch, caplog, bad_row, reason
):
    from types import SimpleNamespace
    from unittest.mock import Mock
    from paper_forward_runner import run_reconciliation

    ledger = tmp_path / "closed.jsonl"
    receipt = tmp_path / "reconciliation.jsonl"
    # Mixed good record, torn/invalid record, good record. Preserve every byte.
    raw = b'{"trade_id":"t1","signal_id":"s1"}\n' + bad_row + b'\n{"trade_id":"t3"}\n'
    ledger.write_bytes(raw)
    monkeypatch.setenv("FORWARD_RECONCILIATION_FILE", str(receipt))
    health = Mock()
    assert run_reconciliation(SimpleNamespace(ledger_file=str(ledger)), health) is False
    health.set.assert_called_once_with("reconciliation", "RECONCILIATION_ERROR")
    report = json.loads(receipt.read_text())
    assert report["status"] == "RECONCILIATION_ERROR"
    assert report["detail"] == f"{reason}: line=2"
    assert ledger.read_bytes() == raw
    assert "secret-fixture" not in caplog.text
    assert "secret-fixture" not in receipt.read_text()


@pytest.mark.parametrize(
    "rows,expected_ok,detail",
    [
        (None, True, "OK"),
        ([], True, "OK"),
        ([{"trade_id":"t1","signal_id":"s1"},{"trade_id":"t2","signal_id":"s2"}], True, "OK"),
        ([{"trade_id":"t1","signal_id":None},{"trade_id":"t2","signal_id":None}], True, "OK"),
        ([{"trade_id":"t1"},{"trade_id":"t1"}], False, "DUPLICATE_TRADE_IDS: count=1"),
        ([{"trade_id":"t1","signal_id":"s1"},{"trade_id":"t2","signal_id":"s1"}], False, "DUPLICATE_SIGNAL_IDS: count=1"),
    ],
)
def test_paper_closed_ledger_startup_and_identity_checks(tmp_path, rows, expected_ok, detail):
    from paper_engine.reconciliation import PaperReconciliation

    ledger = tmp_path / "closed.jsonl"
    receipt = tmp_path / "reconciliation.jsonl"
    if rows is not None:
        ledger.write_text("".join(json.dumps(row) + "\n" for row in rows))
    result = PaperReconciliation(str(ledger), reconciliation_file=str(receipt)).run()
    assert result is expected_ok
    report = json.loads(receipt.read_text())
    assert report["status"] == ("OK" if expected_ok else "RECONCILIATION_ERROR")
    assert report["detail"] == detail


@pytest.mark.parametrize("mode,elapsed,wanted", [
    ("valid", 30.0, "ALLOWED"),
    ("valid", 29.9, "BLOCKED_DURATION"),
    ("small_sample", 30.0, "BLOCKED_TRADES"),
    ("small_sample", 29.0, "BLOCKED_BOTH"),
    ("empty_start", 1.0, "BLOCKED_BOTH"),
    ("missing", 30.0, "BLOCKED_EVIDENCE"),
    ("wrong_identity", 30.0, "BLOCKED_EVIDENCE"),
    ("missing_row", 30.0, "BLOCKED_EVIDENCE"),
    ("duplicate", 30.0, "BLOCKED_EVIDENCE"),
    ("duplicate_signal", 30.0, "BLOCKED_EVIDENCE"),
    ("ledger_signal_missing", 30.0, "BLOCKED_EVIDENCE"),
    ("ledger_signal_null", 30.0, "BLOCKED_EVIDENCE"),
    ("snapshot_signal_missing", 30.0, "BLOCKED_EVIDENCE"),
    ("snapshot_signal_null", 30.0, "BLOCKED_EVIDENCE"),
    ("snapshot_signal_mismatch", 30.0, "BLOCKED_EVIDENCE"),
    ("snapshot_signal_duplicate", 30.0, "BLOCKED_EVIDENCE"),
    ("snapshot_signal_blank", 30.0, "BLOCKED_EVIDENCE"),
    ("malformed", 30.0, "BLOCKED_EVIDENCE"),
    ("nonclosed_ledger", 30.0, "BLOCKED_EVIDENCE"),
    ("status_absent", 30.0, "BLOCKED_EVIDENCE"),
    ("receipt_write_failure", 30.0, "BLOCKED_EVIDENCE"),
    ("exact_time_boundaries", 30.0, "ALLOWED"),
    ("missing_entry_time", 30.0, "BLOCKED_EVIDENCE"),
    ("missing_exit_time", 30.0, "BLOCKED_EVIDENCE"),
    ("boolean_timestamp", 30.0, "BLOCKED_EVIDENCE"),
    ("reverse_chronology", 30.0, "BLOCKED_EVIDENCE"),
    ("future_close", 30.0, "BLOCKED_EVIDENCE"),
    ("prior_experiment", 30.0, "BLOCKED_EVIDENCE"),
    ("snapshot_time_mismatch", 30.0, "BLOCKED_EVIDENCE"),
    ("snapshot_time_missing", 30.0, "BLOCKED_EVIDENCE"),
    ("invalid_start", 30.0, "BLOCKED_EVIDENCE"),
    ("future_observation", 30.0, "BLOCKED_EVIDENCE"),
    ("duration_infinite", float("inf"), "BLOCKED_EVIDENCE"),
    ("duration_nan", float("nan"), "BLOCKED_EVIDENCE"),
    ("duration_boolean", True, "BLOCKED_EVIDENCE"),
    ("duration_mismatch", 31.0, "BLOCKED_EVIDENCE"),
])
def test_paper_forward_classification_requires_matching_recorded_closed_evidence(
    tmp_path, monkeypatch, mode, elapsed, wanted
):
    import math
    import time
    from types import SimpleNamespace
    from unittest.mock import Mock
    from paper_forward_runner import evaluate_paper_classification_gate

    ledger = tmp_path / "closed.jsonl"
    receipt = tmp_path / "reconciliation.jsonl"
    if mode == "receipt_write_failure":
        receipt.mkdir()  # deterministic failed append; no permissions or real path touched
    monkeypatch.setenv("FORWARD_RECONCILIATION_FILE", str(receipt))
    count = 0 if mode == "empty_start" else 29 if mode == "small_sample" else 30
    started = 1_700_000_000.0
    observed = started + (float(elapsed) if type(elapsed) in (int,float) and math.isfinite(elapsed) else 30.0) * 86400.0
    if mode in {"duration_mismatch","duration_boolean"}:
        observed = started + 30 * 86400.0
    rows = [{"trade_id":f"t{i}", "signal_id":f"s{i}", "status":"CLOSED",
             "entry_time":started+100+i, "exit_time":started+200+i} for i in range(count)]
    positions = {row["trade_id"]:{"status":"CLOSED","open_time":row["entry_time"],"close_time":row["exit_time"],
                                    "signal_id":row["signal_id"]}
                 for row in rows}
    positions["open-fixture"] = {"status":"OPEN"}
    if mode == "wrong_identity":
        rows[-1]["trade_id"] = "different"
    elif mode == "missing_row":
        rows.pop()
    elif mode == "duplicate":
        rows[-1]["trade_id"] = rows[0]["trade_id"]
    elif mode == "duplicate_signal":
        rows[-1]["signal_id"] = rows[0]["signal_id"]
    elif mode == "ledger_signal_missing":
        rows[-1].pop("signal_id")
    elif mode == "ledger_signal_null":
        rows[-1]["signal_id"] = None
    elif mode == "snapshot_signal_missing":
        positions["t29"].pop("signal_id")
    elif mode == "snapshot_signal_null":
        positions["t29"]["signal_id"] = None
    elif mode == "snapshot_signal_mismatch":
        positions["t29"]["signal_id"] = "other-signal"
    elif mode == "snapshot_signal_duplicate":
        positions["t29"]["signal_id"] = positions["t0"]["signal_id"]
    elif mode == "snapshot_signal_blank":
        positions["t29"]["signal_id"] = " "
    elif mode == "nonclosed_ledger":
        rows[-1]["status"] = "OPEN"
    elif mode == "status_absent":
        rows[-1].pop("status")
    elif mode == "exact_time_boundaries":
        rows[0]["entry_time"] = positions["t0"]["open_time"] = started
        rows[-1]["exit_time"] = positions["t29"]["close_time"] = observed
    elif mode == "missing_entry_time":
        rows[-1].pop("entry_time")
    elif mode == "missing_exit_time":
        rows[-1].pop("exit_time")
    elif mode == "boolean_timestamp":
        rows[-1]["entry_time"] = positions["t29"]["open_time"] = True
    elif mode == "reverse_chronology":
        rows[-1]["exit_time"] = positions["t29"]["close_time"] = rows[-1]["entry_time"] - 1
    elif mode == "future_close":
        rows[-1]["exit_time"] = positions["t29"]["close_time"] = observed + 1
    elif mode == "prior_experiment":
        rows[0]["entry_time"] = positions["t0"]["open_time"] = started - 1
    elif mode == "snapshot_time_mismatch":
        positions["t29"]["close_time"] += 1
    elif mode == "snapshot_time_missing":
        positions["t29"].pop("open_time")
    elif mode == "future_observation":
        observed = time.time() + 60
    if mode not in {"missing", "empty_start"}:
        raw = "".join(json.dumps(row) + "\n" for row in rows)
        if mode == "malformed":
            raw += '{"fixture-private-content":'
        ledger.write_text(raw)
    original = ledger.read_bytes() if ledger.exists() else None

    portfolio = SimpleNamespace(ledger_file=str(ledger), positions=positions)
    health = Mock()
    cfg = SimpleNamespace(planned_duration_days=30, min_required_trades=30,
                          started_at=None if mode=="invalid_start" else started)
    gate = evaluate_paper_classification_gate(portfolio, health, cfg, elapsed, observed_at=observed)
    assert gate["verdict"] == wanted
    assert gate["allowed"] is (wanted == "ALLOWED")
    if wanted == "BLOCKED_EVIDENCE":
        assert gate["n_closed_trades"] is None
        assert "fixture-private-content" not in repr(gate)
    else:
        assert gate["n_closed_trades"] == count
    if mode in {"duplicate","duplicate_signal","malformed"}:
        health.set.assert_called_once_with("reconciliation", "RECONCILIATION_ERROR")
    else:
        # The prior risk/health semantics are unchanged: classification needs
        # stronger evidence than the historical consistency health check.
        health.set.assert_called_once_with("reconciliation", "OK")
    if mode != "receipt_write_failure":
        assert receipt.is_file()
    assert (ledger.read_bytes() if ledger.exists() else None) == original


def test_persisted_paper_fill_mixed_utf8_and_nonfinite_rows_are_isolated(tmp_path, monkeypatch):
    path = tmp_path / "mixed-evidence.jsonl"
    monkeypatch.setenv("PAPER_FILL_LEDGER", str(path))
    first = _evidence_fill("first", paper_only=True, status="FILLED", details={"finite": 1.25})
    # This previously collided with the reader's synthetic corrupt-line-2 ID.
    last = _evidence_fill("corrupt-line-2", paper_only=True, status="FILLED")
    finite = json.dumps(_evidence_fill("invalid-number", paper_only=True, status="FILLED"))
    nonfinite = [
        (finite[:-1] + ', "details": {"bad": ' + value + '}}').encode("utf-8")
        for value in ("NaN", "Infinity", "-Infinity", "1e999")
    ]
    rows = [
        json.dumps(first).encode("utf-8"),
        b'{"private-fixture":"\xff"}',
        b"",  # physical line accounting must include a blank line
        *nonfinite,
        json.dumps(last).encode("utf-8"),
    ]
    original = b"\n".join(rows) + b"\n"
    path.write_bytes(original)

    loaded = read_paper_fills(str(path))
    assert loaded[0] == first and loaded[-1] == last
    # Same report entrypoint invoked by dashboard /api/paper/reconciliation.
    report = reconcile_paper_fills()
    assert report["status"] == "unreconciled_fills_present"
    assert report["total_paper_fills"] == 7
    assert report["reconciled"] == 2 and report["unreconciled"] == 5
    assert {row["fill_id"] for row in report["fills"] if row["reconciled"]} == {"first", "corrupt-line-2"}
    rejected = report["unreconciled_fills"]
    assert [row["ledger_line"] for row in rejected] == [2, 4, 5, 6, 7]
    assert all(row["fill_id"] is None and row["paper_only"] is None and row["status"] is None
               and row["reconciliation_reason"] == "corrupt_fill_record"
               and row["price_difference_bps"] is None for row in rejected)
    # The nonfinite metadata cannot leak into an invalid JSON dashboard response.
    encoded = json.dumps(report, allow_nan=False)
    assert "private-fixture" not in encoded
    assert path.read_bytes() == original


def test_valid_persisted_paper_fill_with_finite_nested_evidence_is_preserved(tmp_path):
    path = tmp_path / "finite-evidence.jsonl"
    row = _evidence_fill("clean", paper_only=True, status="FILLED",
                         details={"reference_samples": [1e-100, 1e100, 0.0]})
    path.write_text(json.dumps(row) + "\n", encoding="utf-8")
    assert read_paper_fills(str(path)) == [row]
    report = reconcile_paper_fills(path=str(path))
    assert report["reconciled"] == 1 and report["unreconciled"] == 0
    assert report["fills"][0]["details"] == row["details"]
    json.dumps(report, allow_nan=False)


@pytest.mark.parametrize("mode,wants_receipt", [
    ("identical", True),
    ("explicit_timestamp_same", True),
    ("price", False),
    ("quantity", False),
    ("reference_time", False),
    ("boolean_quantity", False),
    ("duplicate_stored_rows", False),
    ("explicit_timestamp_conflict", False),
    ("unreadable", False),
])
def test_paper_fill_replay_requires_exact_existing_receipt_and_readable_ledger(
    tmp_path, monkeypatch, caplog, mode, wants_receipt
):
    from paper_engine import paper_fill_reconciliation as module

    path = tmp_path / "paper-replay.jsonl"
    fill = {
        "fill_id": "fixture-replay", "symbol": "SYNTHETIC", "side": "BUY",
        "quantity": 1, "fill_price": 100.0, "fill_time": 1000.0,
        "reference_price": 100.0, "reference_time": 1000.0, "status": "FILLED",
    }
    original = module.record_paper_fill_once(fill, path=str(path))
    assert original is not None
    incoming = dict(fill)
    if mode == "price":
        incoming["fill_price"] = 101.0
    elif mode == "quantity":
        incoming["quantity"] = 2
    elif mode == "reference_time":
        incoming["reference_time"] = 1001.0
    elif mode == "boolean_quantity":
        incoming["quantity"] = True  # Python equality is not identical JSON evidence.
    elif mode == "duplicate_stored_rows":
        prior = path.read_bytes()
        path.write_bytes(prior + prior)
    elif mode == "explicit_timestamp_same":
        incoming["created_at_utc"] = original["created_at_utc"]
    elif mode == "explicit_timestamp_conflict":
        incoming["created_at_utc"] = "2001-01-01T00:00:00Z"
    elif mode == "unreadable":
        def unreadable(*args, **kwargs):
            raise OSError("synthetic private read detail")
        monkeypatch.setattr(module, "read_paper_fills", unreadable)

    before = path.read_bytes()
    append_attempts = []
    def forbidden_append(*args, **kwargs):
        append_attempts.append(True)
        raise AssertionError("Existing or unreadable ledger must not be appended")
    monkeypatch.setattr(module, "append_paper_fill", forbidden_append)
    result = module.record_paper_fill_once(incoming, path=str(path))
    if wants_receipt:
        assert result == original
    else:
        assert result is None
        assert ("PAPER FILL LEDGER READ FAILED" if mode == "unreadable" else
                "PAPER FILL LEDGER REPLAY CONFLICT") in caplog.text
    assert not append_attempts
    assert "synthetic private read detail" not in caplog.text
    assert path.read_bytes() == before


def _atomic_replay_fixture(**changes):
    fill={"fill_id":"fixture-atomic","symbol":"SYNTHETIC","side":"BUY","quantity":1,
          "fill_price":100.0,"fill_time":1000.0,"reference_price":100.0,
          "reference_time":1000.0,"status":"FILLED"}
    fill.update(changes)
    return fill


def _atomic_replay_worker(path, start, result, price):
    from paper_engine.paper_fill_reconciliation import record_paper_fill_once
    start.wait(10)
    result.put(record_paper_fill_once(_atomic_replay_fixture(fill_price=price),path=path))


def test_concurrent_paper_receipts_have_one_durable_identity(tmp_path):
    import multiprocessing as mp
    from paper_engine.paper_fill_reconciliation import read_paper_fills
    ctx=mp.get_context("spawn")
    path=str(tmp_path/"paper.jsonl")
    start=ctx.Event()
    result=ctx.Queue()
    prices=[100.0,100.0,100.0,101.0,101.0,101.0]
    workers=[ctx.Process(target=_atomic_replay_worker,args=(path,start,result,price)) for price in prices]
    try:
        for worker in workers:worker.start()
        start.set()
        receipts=[result.get(timeout=15) for _ in workers]
        for worker in workers:
            worker.join(10)
            assert worker.exitcode==0
        rows=read_paper_fills(path)
        assert len(rows)==1
        winners=[r for r in receipts if r is not None]
        assert len(winners)==3
        assert all(r==rows[0] for r in winners)
        assert receipts.count(None)==3
    finally:
        for worker in workers:
            if worker.is_alive():worker.terminate()
            worker.join(5)


def test_corrupt_existing_paper_ledger_cannot_attest_replay_or_new_fill(tmp_path, caplog):
    from paper_engine import paper_fill_reconciliation as module
    path=tmp_path/"paper.jsonl"
    f=_atomic_replay_fixture()
    assert module.record_paper_fill_once(f,path=str(path))
    with path.open("ab") as h:h.write(b'{"fill_id":"fixture-hidden"')
    before=path.read_bytes()
    for candidate in (f, _atomic_replay_fixture(fill_id="fixture-hidden"),
                      _atomic_replay_fixture(fill_id="fixture-new")):
        assert module.record_paper_fill_once(candidate,path=str(path)) is None
        assert path.read_bytes()==before
    assert "PAPER FILL LEDGER READ FAILED" in caplog.text


@pytest.mark.parametrize("changes",[
    {"paper_only":False},{"status":"CANCELLED"},{"fill_id":True},{"fill_id":" bad "},
    {"fill_id":None,"fill_time":None},{"fill_price":float("nan")},
    {"reference_price":float("inf")},{"nested":{"bad":float("inf")}},
])
def test_paper_writer_never_relabels_or_persists_invalid_receipt(tmp_path,changes):
    from paper_engine import paper_fill_reconciliation as module
    path=tmp_path/"paper.jsonl"
    candidate=_atomic_replay_fixture(**changes)
    assert module.record_paper_fill_once(candidate,path=str(path)) is None
    assert not path.exists()
    with pytest.raises((ValueError,TypeError)):
        module.append_paper_fill(candidate,path=str(path))
    assert not path.exists()


def test_paper_writer_lock_failure_never_falls_back_to_append(tmp_path,monkeypatch):
    from paper_engine import paper_fill_reconciliation as module
    path=tmp_path/"paper.jsonl"
    monkeypatch.setattr(module,"locked_path",lambda *a: (_ for _ in ()).throw(OSError("fixture lock failure")))
    monkeypatch.setattr(module,"append_paper_fill",lambda *a,**k: pytest.fail("unlocked append"))
    assert module.record_paper_fill_once(_atomic_replay_fixture(),path=str(path)) is None
    assert not path.exists()
