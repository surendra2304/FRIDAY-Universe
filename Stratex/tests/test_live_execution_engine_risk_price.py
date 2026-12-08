"""Regression tests for fail-closed notional sizing in live execution."""

import pytest

from execution.live_execution_engine import LiveExecutionEngine, OrderRequest


@pytest.mark.parametrize("price", [0, -1])
def test_risk_check_rejects_missing_or_nonpositive_reference_price(price):
    engine = LiveExecutionEngine()
    engine.set_account_balance(10_000)

    result = engine.check_risk(OrderRequest(
        symbol="BTC/USDT", side="buy", type="market", quantity=1_000,
        price=price,
    ))

    assert result.passed is False
    assert "A positive reference price is required for risk sizing" in result.reasons


def test_risk_check_applies_position_cap_with_reference_price():
    engine = LiveExecutionEngine()
    engine.set_account_balance(10_000)

    result = engine.check_risk(OrderRequest(
        symbol="BTC/USDT", side="buy", type="market", quantity=2,
        price=1_000,
    ))

    assert result.passed is False
    assert any("Position size exceeds limit" in reason for reason in result.reasons)

