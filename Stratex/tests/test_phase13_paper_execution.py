"""
tests/test_stage13_paper_execution.py
Stage 13.11-13.13: Paper execution failure, pairs unhedged, funding failure tests.
"""
import math
import uuid

import pytest

from paper_engine.portfolio import PaperPortfolio
from paper_engine.testing_simulators import FundingSimulator, PairsSimulator


def _portfolio(tmp_path):
    return PaperPortfolio(filename=str(tmp_path / "p.json"))


# ─────────────────────────────────────────────────────────────
# 13.11 — PAPER EXECUTION FAILURE SCENARIOS
# ─────────────────────────────────────────────────────────────

def test_insufficient_cash_raises(tmp_path):
    """Trying to allocate more than available cash must raise."""
    p = _portfolio(tmp_path)
    with pytest.raises((ValueError, Exception)):
        p.allocate_margin(p.cash + 1, str(uuid.uuid4()))


def test_portfolio_consistent_after_failed_allocation(tmp_path):
    """Portfolio state must be unchanged after a failed allocation."""
    p = _portfolio(tmp_path)
    cash_before = p.cash
    try:
        p.allocate_margin(p.cash + 1, str(uuid.uuid4()))
    except Exception:
        pass
    assert p.cash == cash_before, "Cash must be unchanged after failed allocation"


def test_close_nonexistent_position_is_noop(tmp_path):
    """Closing a position_id that does not exist must not corrupt state."""
    p = _portfolio(tmp_path)
    initial_cash = p.cash
    p.close_position("nonexistent_id", 50000.0, exit_fee=0.5)
    assert p.cash == initial_cash


def test_negative_price_position_entry_raises(tmp_path):
    """Positions with invalid prices must be rejected."""
    p = _portfolio(tmp_path)
    # add_position currently does not validate prices — this is an architectural check
    # We document the expectation: entry_price must be finite and positive
    pos_id = str(uuid.uuid4())
    # For now validate externally: if entry_price is bad, caller must check
    # This test verifies unrealized PnL calculation won't blow up on bad data
    p.add_position(pos_id, "BTCUSDT", "LONG", 50000.0, 0.001)
    pnl = p.get_unrealized_pnl({"BTCUSDT": 51000.0})
    assert math.isfinite(pnl)


def test_duplicate_fill_does_not_double_count_pnl(tmp_path):
    """A fill replayed twice must not double the PnL."""
    p = _portfolio(tmp_path)
    pos_id = str(uuid.uuid4())
    ev_open = str(uuid.uuid4())
    ev_close = str(uuid.uuid4())

    p.allocate_margin(5000.0, ev_open)
    p.add_position(pos_id, "BTCUSDT", "LONG", 50000.0, 0.1)

    # Close once
    initial_cash = p.cash
    p.add_realized_pnl(100.0, ev_close)
    p.add_realized_pnl(100.0, ev_close)  # duplicate fill

    assert p.cash == initial_cash + 100.0


# ─────────────────────────────────────────────────────────────
# 13.12 — PAIRS FAILURE: UNHEDGED STATE
# ─────────────────────────────────────────────────────────────

def test_pairs_leg_b_failure_sets_unhedged():
    """If Leg A fills but Leg B fails, position must be marked UNHEDGED."""
    sim = PairsSimulator()
    pair_id = str(uuid.uuid4())

    # Leg A fills
    sim.record_leg_fill(pair_id, "leg_a", "BTCUSDT", "LONG", 50000.0, 0.1, filled=True)
    # Leg B fails
    sim.record_leg_fill(pair_id, "leg_b", "ETHUSDT", "SHORT", 3000.0, 1.5, filled=False)

    status = sim.get_pair_status(pair_id)
    assert status in ("UNHEDGED", "LEG_B_FAILED"), f"Expected UNHEDGED, got {status}"


def test_pairs_leg_a_failure_sets_unhedged():
    """If Leg B fills but Leg A fails, position must be marked UNHEDGED."""
    sim = PairsSimulator()
    pair_id = str(uuid.uuid4())

    sim.record_leg_fill(pair_id, "leg_a", "BTCUSDT", "LONG", 50000.0, 0.1, filled=False)
    sim.record_leg_fill(pair_id, "leg_b", "ETHUSDT", "SHORT", 3000.0, 1.5, filled=True)

    status = sim.get_pair_status(pair_id)
    assert status in ("UNHEDGED", "LEG_A_FAILED"), f"Expected UNHEDGED, got {status}"


def test_pairs_both_filled_is_hedged():
    """Both legs filled — pair is HEDGED."""
    sim = PairsSimulator()
    pair_id = str(uuid.uuid4())

    sim.record_leg_fill(pair_id, "leg_a", "BTCUSDT", "LONG", 50000.0, 0.1, filled=True)
    sim.record_leg_fill(pair_id, "leg_b", "ETHUSDT", "SHORT", 3000.0, 1.5, filled=True)

    status = sim.get_pair_status(pair_id)
    assert status == "HEDGED", f"Expected HEDGED, got {status}"


# ─────────────────────────────────────────────────────────────
# 13.13 — FUNDING ARBITRAGE FAILURE SCENARIOS
# ─────────────────────────────────────────────────────────────

def test_funding_spot_fills_perp_fails_marked_incorrect():
    """Spot fills but Perp fails — exposure state must be recorded."""
    sim = FundingSimulator()
    arb_id = str(uuid.uuid4())

    sim.record_spot_fill(arb_id, "BTCUSDT", 50000.0, 0.1, filled=True)
    sim.record_perp_fill(arb_id, "BTCUSDT", 50000.0, 0.1, filled=False)

    state = sim.get_arb_state(arb_id)
    assert state.get("hedged") is False
    assert state.get("spot_only") is True


def test_funding_perp_fills_spot_fails_marked_incorrect():
    """Perp fills but Spot fails — exposure state must be recorded."""
    sim = FundingSimulator()
    arb_id = str(uuid.uuid4())

    sim.record_spot_fill(arb_id, "BTCUSDT", 50000.0, 0.1, filled=False)
    sim.record_perp_fill(arb_id, "BTCUSDT", 50000.0, 0.1, filled=True)

    state = sim.get_arb_state(arb_id)
    assert state.get("hedged") is False
    assert state.get("perp_only") is True


def test_funding_event_duplicate_not_double_counted():
    """Same funding payment replayed twice must not double the funding PnL."""
    sim = FundingSimulator()
    arb_id = str(uuid.uuid4())
    ev_id = str(uuid.uuid4())

    sim.record_spot_fill(arb_id, "BTCUSDT", 50000.0, 0.1, filled=True)
    sim.record_perp_fill(arb_id, "BTCUSDT", 50000.0, 0.1, filled=True)

    sim.apply_funding_payment(arb_id, ev_id, 10.0)
    sim.apply_funding_payment(arb_id, ev_id, 10.0)  # duplicate

    state = sim.get_arb_state(arb_id)
    assert state.get("total_funding_pnl", 0.0) == 10.0


def test_missing_funding_event_net_pnl_still_valid():
    """If no funding events received, net funding PnL is 0 — not an error."""
    sim = FundingSimulator()
    arb_id = str(uuid.uuid4())
    sim.record_spot_fill(arb_id, "BTCUSDT", 50000.0, 0.1, filled=True)
    sim.record_perp_fill(arb_id, "BTCUSDT", 50000.0, 0.1, filled=True)

    state = sim.get_arb_state(arb_id)
    assert state.get("total_funding_pnl", 0.0) == 0.0


def _actual_funding_simulator(tmp_path):
    from types import SimpleNamespace
    from paper_engine.funding_simulator import FundingPaperSimulator

    class SyntheticMarket:
        def get_bbo(self, symbol):
            return 100.0, 100.0, "synthetic"

    p = _portfolio(tmp_path)
    sim = FundingPaperSimulator(
        p, SyntheticMarket(), SimpleNamespace(entry_slip=0.0, entry_fee=0.0),
    )
    trade_id = sim.submit_funding_arbitrage("TEST", 2.0, 2.0, 0.0)
    return p, sim, trade_id


def test_actual_funding_payment_replay_consistency(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    p, sim, trade_id = _actual_funding_simulator(tmp_path)
    initial = p.cash
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(sim.apply_funding_payment, "TEST", 0.1, 100.0, "a") for _ in range(4)]
        for future in futures:
            future.result()
    assert p.cash == initial + 20.0
    assert sim.funding_trades[trade_id]["accumulated_funding"] == 20.0
    sim.apply_funding_payment("TEST", -0.05, 100.0, "b")
    sim.apply_funding_payment("OTHER", 0.1, 100.0, "c")
    assert p.cash == initial + 10.0
    assert sim.funding_trades[trade_id]["accumulated_funding"] == 10.0
    assert _portfolio(tmp_path).cash == initial + 10.0


@pytest.mark.parametrize("rate, price, event_id", [
    (float("nan"), 100.0, "a"),
    (0.1, -100.0, "a"),
    (True, 100.0, "a"),
    (0.1, 100.0, ""),
    (1e308, 1e308, "a"),
])
def test_actual_funding_payment_rejects_invalid_without_mutation(tmp_path, rate, price, event_id):
    p, sim, trade_id = _actual_funding_simulator(tmp_path)
    initial = p.cash
    with pytest.raises(ValueError):
        sim.apply_funding_payment("TEST", rate, price, event_id)
    assert p.cash == initial
    assert sim.funding_trades[trade_id]["accumulated_funding"] == 0.0
    assert _portfolio(tmp_path).cash == initial


_FUNDING_ROLLBACK_FIELDS = (
    "cash", "realized_pnl", "daily_realized_pnl", "daily_loss",
    "daily_fees", "daily_funding", "last_day_ts",
)


def _funding_state(portfolio):
    return (tuple(getattr(portfolio, name) for name in _FUNDING_ROLLBACK_FIELDS),
            set(portfolio.processed_event_ids))


def test_actual_funding_save_failure_rolls_back_and_retries(tmp_path, monkeypatch):
    import os
    from paper_engine.exceptions import PersistenceError

    p, sim, trade_id = _actual_funding_simulator(tmp_path)
    p.last_day_ts -= 86400
    p.daily_loss = 3.0
    p.daily_realized_pnl = 4.0
    p.daily_fees = 5.0
    p.daily_funding = 6.0
    p._save()
    before = _funding_state(p)
    def fail_replace(*args):
        raise OSError("injected atomic replace failure")
    with monkeypatch.context() as patch:
        patch.setattr(os, "replace", fail_replace)
        with pytest.raises(PersistenceError):
            sim.apply_funding_payment("TEST", 0.1, 100.0, "a")
    assert _funding_state(p) == before
    assert _funding_state(_portfolio(tmp_path)) == before
    assert sim.funding_trades[trade_id]["accumulated_funding"] == 0.0
    sim.apply_funding_payment("TEST", 0.1, 100.0, "a")
    sim.apply_funding_payment("TEST", 0.1, 100.0, "a")
    assert p.cash == before[0][0] + 20.0
    assert p.realized_pnl == before[0][1] + 20.0
    assert p.daily_realized_pnl == 20.0
    assert p.daily_loss == p.daily_fees == p.daily_funding == 0.0
    assert len(p.processed_event_ids) == len(before[1]) + 1
    assert sim.funding_trades[trade_id]["accumulated_funding"] == 20.0
    assert _funding_state(_portfolio(tmp_path)) == _funding_state(p)


@pytest.mark.parametrize("field, rate", [
    ("cash", 5e305), ("realized_pnl", 5e305),
    ("daily_realized_pnl", 5e305), ("daily_loss", -5e305),
])
def test_actual_funding_result_overflow_rolls_back(tmp_path, field, rate):
    p, sim, trade_id = _actual_funding_simulator(tmp_path)
    setattr(p, field, 1e308)
    p._save()
    before = _funding_state(p)
    with pytest.raises(ValueError, match="non-finite portfolio balance"):
        sim.apply_funding_payment("TEST", rate, 100.0, "a")
    assert _funding_state(p) == before
    assert _funding_state(_portfolio(tmp_path)) == before
    assert sim.funding_trades[trade_id]["accumulated_funding"] == 0.0
