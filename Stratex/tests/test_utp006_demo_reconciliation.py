"""UTP-006 regression coverage for exported demo-window reconciliation."""
import pytest

from paper_engine.demo_reconciliation import DemoReconciliationError, reconcile_demo_window


def record(key, event, **changes):
    row = {
        "execution_id": key, "event": event, "position_id": "pos-1",
        "symbol": "ETHUSDT", "quantity": 0.5, "fee": 0.1,
        "realized_pnl": 0.0 if event == "fill" else 5.0,
    }
    row.update(changes)
    return row


def position(**changes):
    row = {"position_id": "pos-2", "symbol": "BTCUSDT", "side": "long", "quantity": 0.01}
    row.update(changes)
    return row


def ledger(**changes):
    payload = {
        "source": "offline_demo_ledger", "environment": "demo", "window_id": "window-1",
        "records": [record("exec-1", "fill"), record("exec-2", "close")],
        "remaining_positions": [position()],
    }
    payload.update(changes)
    return payload


def venue(**changes):
    payload = {
        "source": "synthetic_venue_export", "environment": "demo",
        "window_id": "window-1", "export_status": "complete",
        "records": [record("exec-1", "fill"), record("exec-2", "close")],
        "remaining_positions": [position()],
    }
    payload.update(changes)
    return payload


def forecast():
    return {
        "status": "available", "prediction": 0.72,
        "observation_provenance": {"status": "measured", "source": "fixture"},
    }


def test_matching_window_reports_counts_fees_pnl_and_positions():
    report = reconcile_demo_window(ledger(), venue(), forecast=forecast())
    assert report["status"] == "reconciled"
    assert report["ledger"] == {
        "fill_count": 1, "close_count": 1, "fees": 0.2, "net_realized_pnl": 4.8,
    }
    assert report["venue"] == report["matched"] == report["ledger"]
    assert report["remaining_positions"] == {"ledger": ["pos-2"], "venue": ["pos-2"]}
    assert report["mismatches"] == []
    assert report["decision"]["status"] == "ready_for_demo_review"
    assert report["decision"]["new_orders"] == 0


def test_mismatches_are_listed_without_filling_gaps():
    export = venue(
        records=[record("exec-1", "fill", fee=0.25), record("exec-3", "close")],
        remaining_positions=[position(quantity=0.02)],
    )
    report = reconcile_demo_window(ledger(), export, forecast=forecast())
    assert report["status"] == "discrepancy"
    assert report["matched"]["fill_count"] == report["matched"]["close_count"] == 0
    assert report["mismatches"] == [
        {"kind": "record_difference", "execution_id": "exec-1", "fields": ["fee"]},
        {"kind": "missing_on_venue", "execution_id": "exec-2"},
        {"kind": "missing_in_ledger", "execution_id": "exec-3"},
        {"kind": "position_difference", "position_id": "pos-2", "fields": ["quantity"]},
    ]


def test_verified_empty_is_zero_not_missing():
    report = reconcile_demo_window(
        ledger(records=[], remaining_positions=[]),
        venue(export_status="verified_empty", records=[], remaining_positions=[]),
    )
    assert report["status"] == "reconciled"
    assert report["coverage"] == "verified_empty"
    assert report["venue"] == {
        "fill_count": 0, "close_count": 0, "fees": 0.0, "net_realized_pnl": 0.0,
    }
    assert report["remaining_positions"] == {"ledger": [], "venue": []}


def test_missing_export_is_incomplete_not_zero():
    report = reconcile_demo_window(ledger(), None, forecast=forecast())
    assert report["status"] == "incomplete"
    assert report["coverage"] == "missing_export"
    assert report["venue"] is report["matched"] is report["remaining_positions"] is None
    assert report["mismatches"] == [{"kind": "venue_export_missing"}]


@pytest.mark.parametrize(
    ("book", "export"),
    [
        (ledger(environment="live"), venue()),
        (ledger(), venue(source="production_venue_export")),
        (ledger(), venue(is_live=True)),
    ],
)
def test_any_live_marked_source_is_rejected(book, export):
    with pytest.raises(DemoReconciliationError, match="marked live"):
        reconcile_demo_window(book, export)


@pytest.mark.parametrize(
    "prediction",
    [
        None,
        {
            "status": "abstained", "reason": "synthetic_input_not_eligible",
            "prediction": None, "observation_provenance": {"status": "synthetic"},
        },
    ],
)
def test_missing_or_abstained_forecast_creates_no_order(prediction):
    decision = reconcile_demo_window(ledger(), venue(), forecast=prediction)["decision"]
    assert decision["status"] == "abstained"
    assert decision["new_orders"] == 0
    assert decision["reason"] in {"forecast_input_missing", "synthetic_input_not_eligible"}


def test_duplicate_execution_ids_fail_instead_of_double_counting():
    book = ledger(records=[record("exec-1", "fill"), record("exec-1", "close")])
    with pytest.raises(DemoReconciliationError, match="duplicate execution_id"):
        reconcile_demo_window(book, venue())


@pytest.mark.parametrize("field", ["records", "remaining_positions", "export_status"])
def test_incomplete_export_cannot_claim_empty_coverage(field):
    book = ledger(records=[], remaining_positions=[])
    export = venue(export_status="verified_empty", records=[], remaining_positions=[])
    del export[field]
    with pytest.raises(DemoReconciliationError, match=field):
        reconcile_demo_window(book, export)


@pytest.mark.parametrize("field", ["execution_id", "position_id", "symbol", "quantity", "fee", "realized_pnl"])
def test_identically_missing_fields_do_not_reconcile(field):
    row = record("exec-1", "fill")
    row.pop(field)
    with pytest.raises(DemoReconciliationError, match=field):
        reconcile_demo_window(ledger(records=[row]), venue(records=[row]))


@pytest.mark.parametrize("key", ["position_id", "symbol", "side", "quantity"])
def test_identically_incomplete_position_does_not_reconcile(key):
    pos = position()
    pos.pop(key)
    with pytest.raises(DemoReconciliationError, match=key):
        reconcile_demo_window(ledger(remaining_positions=[pos]), venue(remaining_positions=[pos]))


def test_null_execution_id_cannot_match_null_execution_id():
    row = record("exec-1", "fill", execution_id=None)
    with pytest.raises(DemoReconciliationError, match="execution_id"):
        reconcile_demo_window(ledger(records=[row]), venue(records=[row]))


def test_event_summary_uses_same_normalization_as_validation():
    row = record("exec-1", " Fill ")
    summary = reconcile_demo_window(ledger(records=[row]), venue(records=[row]))
    assert summary["matched"]["fill_count"] == 1
