import copy

import pytest

from carry_depth import measure


def snapshot():
    return {"received_ms": 10000, "started_ms": 9500, "server_ms": 9000,
            "book": {"lastUpdateId": 1, "T": 9950,
                     "bids": [["99", "5"], ["98", "30"]],
                     "asks": [["101", "5"], ["102", "30"]]}}


def test_quote_hits_depth_on_both_sides_and_charges_four_fees():
    quote = measure("BTCUSDT", snapshot(), snapshot())
    assert quote["coins"] == 25
    assert quote["spot_buy"] == pytest.approx(101.8)
    assert quote["futures_sell"] == pytest.approx(98.2)
    assert quote["spread_depth_usdt"] == pytest.approx(180.)
    assert quote["fees_usdt"] == pytest.approx(7.5)
    assert quote["round_trip_bps"] == pytest.approx(750.)


@pytest.mark.parametrize("case", ["crossed", "too_small", "missing", "repeated",
                                   "stale", "future", "skew", "slow", "nan", "negative"])
def test_no_estimate_for_unusable_pair(case):
    spot, perp = snapshot(), copy.deepcopy(snapshot())
    if case == "crossed":
        spot["book"]["asks"][0][0] = "98"
    if case == "too_small":
        spot["book"]["asks"].pop()
    if case == "missing":
        del perp["book"]["T"]
    if case == "repeated":
        perp["book"]["bids"][1][0] = "99"
    if case == "stale":
        spot["server_ms"] = 5000
    if case == "future":
        perp["book"]["T"] = 20000
    if case == "skew":
        for key in ("started_ms", "received_ms", "server_ms"):
            spot[key] += 2200
    if case == "slow":
        perp["started_ms"] = 1000
    if case == "nan":
        spot["book"]["bids"][0][1] = "NaN"
    if case == "negative":
        spot["book"]["asks"][0][1] = "-1"
    with pytest.raises(ValueError):
        measure("BTCUSDT", spot, perp)
