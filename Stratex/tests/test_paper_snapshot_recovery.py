"""A persisted paper snapshot must not be mistaken for a fresh portfolio."""

import json

import pytest

from paper_engine.exceptions import StateCorruptionError
from paper_engine.portfolio import PaperPortfolio
from paper_engine.config import STARTING_PAPER_CAPITAL


def _fixture():
    return {
        "starting_capital": 10000.0, "cash": 11250.0,
        "realized_pnl": 1250.0, "used_margin": 0.0,
        "cumulative_fees": 22.5, "cumulative_slippage": 0.0,
        "cumulative_spread": 0.0, "cumulative_funding": 0.0,
        "positions": {}, "peak_equity": 11250.0, "daily_loss": 0.0,
        "daily_realized_pnl": 1250.0, "daily_fees": 22.5,
        "daily_funding": 0.0, "last_day_ts": 0,
        "processed_event_ids": ["recorded-fixture"],
    }


@pytest.mark.parametrize("kind", [
    "empty_object", "missing_cash", "missing_replay_ids", "missing_daily_fees",
    "nan_cash", "infinite_equity", "overflow_number", "boolean_pnl", "numeric_string",
    "positions_list", "position_not_object", "replay_string", "replay_duplicate",
    "replay_non_string", "duplicate_key",
])
def test_corrupt_existing_snapshot_never_restores_defaults(tmp_path, kind):
    data = _fixture()
    if kind == "empty_object":
        data = {}
    elif kind == "missing_cash":
        data.pop("cash")
    elif kind == "missing_replay_ids":
        data.pop("processed_event_ids")
    elif kind == "missing_daily_fees":
        data.pop("daily_fees")
    elif kind == "nan_cash":
        data["cash"] = float("nan")
    elif kind == "infinite_equity":
        data["peak_equity"] = float("inf")
    elif kind == "boolean_pnl":
        data["realized_pnl"] = False
    elif kind == "numeric_string":
        data["cash"] = "11250"
    elif kind == "positions_list":
        data["positions"] = []
    elif kind == "position_not_object":
        data["positions"] = {"fixture": "not an object"}
    elif kind == "replay_string":
        data["processed_event_ids"] = "recorded-fixture"
    elif kind == "replay_duplicate":
        data["processed_event_ids"] = ["recorded-fixture", "recorded-fixture"]
    elif kind == "replay_non_string":
        data["processed_event_ids"] = [123]
    raw = json.dumps(data)
    if kind == "overflow_number":
        raw = raw.replace('"cash": 11250.0', '"cash": 1e999')
    if kind == "duplicate_key":
        raw = raw.replace('"cash": 11250.0', '"cash": 11250.0, "cash": 0.0')
    path = tmp_path / "paper.json"
    path.write_text(raw)
    with pytest.raises(StateCorruptionError):
        PaperPortfolio(filename=str(path))
    assert path.read_text() == raw  # no quarantine, rewrite or reset


def test_complete_snapshot_preserves_observed_accounting_and_replay_marker(tmp_path):
    path = tmp_path / "paper.json"
    path.write_text(json.dumps(_fixture()))
    portfolio = PaperPortfolio(filename=str(path))
    assert portfolio.cash == 11250.0 and portfolio.realized_pnl == 1250.0
    assert portfolio.cumulative_fees == 22.5
    assert portfolio.processed_event_ids == {"recorded-fixture"}


def test_missing_snapshot_still_initializes_a_new_paper_portfolio(tmp_path):
    path = tmp_path / "new-paper.json"
    portfolio = PaperPortfolio(filename=str(path))
    assert portfolio.cash == STARTING_PAPER_CAPITAL
    assert portfolio.processed_event_ids == set()
    assert not path.exists()


def test_actual_atomic_writer_roundtrip_is_accepted(tmp_path):
    path = tmp_path / "paper.json"
    portfolio = PaperPortfolio(filename=str(path))
    # Synthetic accounting state only, no order or venue interaction.
    portfolio.cash = 11250.0
    portfolio.realized_pnl = 1250.0
    portfolio.processed_event_ids = {"recorded-fixture"}
    portfolio._save()
    restored = PaperPortfolio(filename=str(path))
    assert restored.cash == portfolio.cash and restored.realized_pnl == portfolio.realized_pnl
    assert restored.processed_event_ids == portfolio.processed_event_ids


def _active_position(**changes):
    return {
        "status": "OPEN", "symbol": "FIXTURE", "direction": "LONG",
        "entry_price": 100.0, "quantity": 2.0,
        **changes,
    }


@pytest.mark.parametrize("patch,missing", [
    ({}, "status"), ({"status": "UNKNOWN"}, None), ({"status": True}, None),
    ({}, "symbol"), ({"symbol": ""}, None), ({"symbol": " padded "}, None),
    ({}, "direction"), ({"direction": "unknown"}, None), ({"direction": "long"}, None),
    ({}, "entry_price"), ({"entry_price": "100"}, None),
    ({"entry_price": True}, None), ({"entry_price": -100.0}, None),
    ({"entry_price": 0}, None), ({"entry_price": float("inf")}, None),
    ({}, "quantity"), ({"quantity": "2"}, None), ({"quantity": True}, None),
    ({"quantity": -2}, None), ({"quantity": 0}, None),
    ({"quantity": float("nan")}, None),
])
def test_corrupt_nested_active_position_never_restores_as_valid_state(tmp_path, patch, missing):
    position = _active_position(**patch)
    if missing is not None:
        position.pop(missing)
    data = _fixture()
    data["positions"] = {"open-fixture": position}
    path = tmp_path / "paper.json"
    raw = json.dumps(data)
    path.write_text(raw)
    with pytest.raises(StateCorruptionError):
        PaperPortfolio(filename=str(path))
    assert path.read_text() == raw  # do not rewrite or reset corrupted evidence


def test_active_position_controls_restore_nonempty_accounting_without_inventing_direction(tmp_path):
    data = _fixture()
    data["positions"] = {
        "long": _active_position(status="OPEN", symbol="A", direction="LONG"),
        "short": _active_position(status="OPENING", symbol="B", direction="SHORT", quantity=1),
        "reducing": _active_position(status="REDUCING", symbol="C", direction="SELL", quantity=1),
        "historical-closed": {"status": "CLOSED"},  # inactive history is not active equity
        "historical-stale": {"status": "STALE"},
    }
    data["used_margin"] = 100.0
    path = tmp_path / "paper.json"
    raw = json.dumps(data)
    path.write_text(raw)
    restored = PaperPortfolio(filename=str(path))
    assert restored.positions == data["positions"]
    assert restored.processed_event_ids == {"recorded-fixture"}
    # Synthetic price map: +20 (long), +5 (short), -3 (reducing sell).
    assert restored.get_unrealized_pnl({"A": 110.0, "B": 95.0, "C": 103.0}) == pytest.approx(22.0)
    assert restored.get_equity({"A": 110.0, "B": 95.0, "C": 103.0}) == pytest.approx(11372.0)
    assert path.read_text() == raw
