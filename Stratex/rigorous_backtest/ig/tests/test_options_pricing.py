"""Tests for TASK-IG-STR-01 options_pricing (stdlib-only, offline)."""
import math
import sys

import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from ig.options_pricing import (bs_price, greeks, implied_vol,
                                put_call_parity_residual)

# Hull's textbook example: S=100, K=100, T=1, r=5%, sigma=20%.
HULL = dict(S=100.0, K=100.0, T=1.0, r=0.05, sigma=0.20)


def test_hull_call_put_prices():
    assert abs(bs_price(**HULL, option_type="call") - 10.4506) < 1e-3
    assert abs(bs_price(**HULL, option_type="put") - 5.5735) < 1e-3


def test_put_call_parity_holds():
    for q in (0.0, 0.02):
        assert abs(put_call_parity_residual(q=q, **HULL)) < 1e-9


def test_hull_greeks():
    g = greeks(**HULL, option_type="call")
    assert abs(g["delta"] - 0.6368) < 1e-3
    assert abs(g["gamma"] - 0.01876) < 1e-4
    assert abs(g["vega"] - 37.524) < 1e-2
    assert abs(g["theta"] - (-6.414)) < 1e-2
    assert abs(g["rho"] - 53.232) < 1e-2
    gp = greeks(**HULL, option_type="put")
    assert abs(gp["delta"] - (-0.3632)) < 1e-3
    assert gp["gamma"] == g["gamma"]
    assert gp["vega"] == g["vega"]


def test_implied_vol_round_trip():
    for sigma in (0.05, 0.2, 0.6, 1.4):
        px = bs_price(100.0, 95.0, 0.5, 0.03, sigma, "call")
        iv = implied_vol(px, 100.0, 95.0, 0.5, 0.03, "call")
        assert abs(iv - sigma) < 1e-6
        px = bs_price(100.0, 105.0, 0.25, 0.01, sigma, "put", q=0.01)
        iv = implied_vol(px, 100.0, 105.0, 0.25, 0.01, "put", q=0.01)
        assert abs(iv - sigma) < 1e-6


def test_implied_vol_rejects_arbitrage_price():
    try:
        implied_vol(150.0, 100.0, 100.0, 1.0, 0.05, "call")
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for impossible price")


def test_intrinsic_at_expiry_and_validation():
    assert bs_price(120.0, 100.0, 0.0, 0.05, 0.2, "call") == 20.0
    assert bs_price(80.0, 100.0, 0.0, 0.05, 0.2, "put") == 20.0
    for bad in (dict(S=0.0), dict(K=-1.0), dict(T=-0.5), dict(sigma=0.0)):
        args = dict(HULL)
        args.update(bad)
        try:
            bs_price(**args)
        except ValueError:
            pass
        else:
            raise AssertionError("expected ValueError for %r" % (bad,))


def test_deep_itm_otm_limits():
    itm = bs_price(200.0, 100.0, 1.0, 0.05, 0.2, "call")
    assert 104.0 < itm < 105.2  # ~ S - K*e^{-rT} = 104.88, minus small time value effects
    otm = bs_price(50.0, 100.0, 0.25, 0.05, 0.2, "call")
    assert 0.0 <= otm < 0.05
    assert math.isfinite(itm) and math.isfinite(otm)


def test_dividend_yield_reference_and_documented_decimal_units():
    # Independent European-option reference values with a 2% continuous yield.
    args = dict(S=100.0, K=100.0, T=1.0, r=0.05, sigma=0.20, q=0.02)
    assert abs(bs_price(**args, option_type="call") - 9.2270) < 1e-3
    assert abs(bs_price(**args, option_type="put") - 6.3301) < 1e-3


@pytest.mark.parametrize(
    "field,value",
    [
        ("S", float("nan")), ("S", float("inf")), ("K", float("nan")),
        ("T", float("inf")), ("r", float("nan")), ("sigma", float("inf")),
        ("q", float("nan")), ("S", True),
    ],
)
def test_pricer_refuses_nonfinite_or_non_numeric_scalar_inputs(field, value):
    args = dict(HULL)
    args[field] = value
    with pytest.raises(ValueError, match="finite real number"):
        bs_price(**args)


@pytest.mark.parametrize("price", [float("nan"), float("inf"), float("-inf")])
def test_implied_vol_refuses_nonfinite_price(price):
    with pytest.raises(ValueError, match="option price must be a finite real number"):
        implied_vol(price, 100.0, 100.0, 1.0, 0.05)


def test_implied_vol_requires_valid_solver_bounds():
    with pytest.raises(ValueError, match="solver tolerance must be > 0"):
        implied_vol(10.0, 100.0, 100.0, 1.0, 0.05, tol=0.0)
    with pytest.raises(ValueError, match="max_iter must be an integer from 1 to 1000"):
        implied_vol(10.0, 100.0, 100.0, 1.0, 0.05, max_iter=0)


def test_greeks_refuse_nonfinite_or_unrepresentable_results():
    with pytest.raises(ValueError, match="finite real number"):
        greeks(100.0, 100.0, 1.0, float("inf"), 0.2)
    with pytest.raises(ValueError, match="finite Black-Scholes calculation range"):
        greeks(100.0, 100.0, 1.0, -1000.0, 0.2)


def test_implied_vol_rejects_overflowing_finite_inputs_and_excessive_iterations():
    with pytest.raises(ValueError, match="finite Black-Scholes calculation range"):
        implied_vol(10.0, 100.0, 100.0, 1.0, -1000.0)
    with pytest.raises(ValueError, match="integer from 1 to 1000"):
        implied_vol(10.0, 100.0, 100.0, 1.0, 0.05, max_iter=1001)


@pytest.mark.parametrize("fn", [bs_price, greeks])
@pytest.mark.parametrize("time", [0.0, 1.0])
def test_pricing_entry_points_require_volatility(fn, time):
    with pytest.raises(ValueError, match="volatility.*finite real number"):
        fn(**dict(HULL, sigma=None, T=time))


def test_unrepresentable_integer_uses_documented_error_type():
    with pytest.raises(ValueError, match="spot S must be a finite real number"):
        bs_price(**dict(HULL, S=10**400))


def test_greeks_reject_underflowed_gamma_denominator():
    # Same scaled spot and strike, so the log-moneyness is still valid.
    with pytest.raises(ValueError, match="finite Black-Scholes calculation range"):
        greeks(S=1e-300, K=1e-300, T=1.0, r=0.0, sigma=1e-50)
