"""UTP-093: CRM forecast vs time-ordered baseline, no leakage."""
import os
import sys
from datetime import date, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from futuris.services.baseline_comparison import compare

START = date(2026, 12, 1)


def dated(values, start=START):
    return [(start + timedelta(days=i), value)
            for i, value in enumerate(values)]


def test_same_days_count_coverage_units_errors():
    result = compare(training=dated([10, 12, 11, 13]),
                     holdout=dated([12, 12, 13], START + timedelta(days=4)))
    assert result["status"] == "compared"
    assert result["sample_count"] == 3
    assert result["units"] == "follow-ups/day"
    assert "3/3" in result["coverage"]
    assert result["holdout_days"] == ["2026-12-05", "2026-12-06",
                                       "2026-12-07"]
    assert result["baseline"]["method"] == "last_observation"
    assert result["baseline"]["forecast"] == 13
    assert result["model"]["mae"] >= 0 and result["baseline"]["mae"] >= 0


def test_no_holdout_leakage_into_training():
    # Holdout values far from training must not move the forecast.
    result = compare(training=dated([10, 10, 10]),
                     holdout=dated([1000, 1000], START + timedelta(days=3)))
    assert result["model"]["forecast"] == 10
    assert result["baseline"]["forecast"] == 10
    assert result["leakage"].startswith("none")


def test_insufficient_series_abstains():
    result = compare(training=dated([10, 12]),
                     holdout=dated([11], START + timedelta(days=2)))
    assert result["status"] == "insufficient_history"
    assert result["abstained"] is True
    assert result["skill_claimed"] is False


def test_worse_result_not_reported_as_skill():
    # Training mean far from holdout; last observation close.
    result = compare(training=dated([0, 0, 30]),
                     holdout=dated([30, 30], START + timedelta(days=3)))
    assert result["model"]["mae"] > result["baseline"]["mae"]
    assert result["beats_baseline"] is False
    assert result["skill_claimed"] is False
    assert "no skill claimed" in result["verdict"]


def test_nonfinite_series_abstains():
    result = compare(training=dated([10, float("nan"), 11]),
                     holdout=dated([12], START + timedelta(days=3)))
    assert result["abstained"] is True
    assert result["skill_claimed"] is False


def test_negative_count_invalid():
    out = compare(training=dated([1, 2, -1]),
                  holdout=dated([2], START + timedelta(days=3)))
    assert out["status"] == "invalid_series"


def test_m16_overflow_series_and_min_holdout():
    assert compare(training=dated([1e308, 1e308, 1e308]),
                   holdout=dated([1], START + timedelta(days=3))
                   )["status"] == "invalid_series"
    assert compare(training="abc", holdout=dated([1])
                   )["status"] == "invalid_request"
    assert compare(training=dated([1, 2, 10]),
                   holdout=dated([4], START + timedelta(days=3))
                   )["skill_claimed"] is False


def test_bare_values_without_day_identities_refused():
    # Regression (verdict 6508723085): bare lists made ordering,
    # duplicate days and leakage caller-trusted assertions.
    result = compare(training=[13, 11, 12, 10], holdout=[12, 12, 12])
    assert result["status"] == "invalid_request"
    assert result["reason"] == "day_identities_required"
    assert result["skill_claimed"] is False


def test_bare_values_with_explicit_day_identities_compared():
    result = compare(
        training=[10, 12, 11, 13], holdout=[12, 12, 13],
        training_days=["2026-12-01", "2026-12-02", "2026-12-03",
                       "2026-12-04"],
        holdout_days=["2026-12-05", "2026-12-06", "2026-12-07"])
    assert result["status"] == "compared"
    assert result["training_days"][0] == "2026-12-01"


def test_reversed_duplicate_and_overlapping_days_refused():
    holdout = dated([12, 12, 13], START + timedelta(days=4))
    reversed_training = list(reversed(dated([10, 12, 11, 13])))
    assert compare(training=reversed_training,
                   holdout=holdout)["status"] == "invalid_request"
    duplicate = [(START, 10), (START, 12),
                 (START + timedelta(days=1), 11)]
    assert compare(training=duplicate,
                   holdout=holdout)["status"] == "invalid_request"
    overlapping = dated([12], START + timedelta(days=3))
    assert compare(training=dated([10, 12, 11, 13]),
                   holdout=overlapping)["status"] == "invalid_request"
    duplicate_holdout = [(START + timedelta(days=4), 12),
                         (START + timedelta(days=4), 12)]
    assert compare(training=dated([10, 12, 11, 13]),
                   holdout=duplicate_holdout)["status"] == "invalid_request"


def test_holdout_gap_is_reported_not_hidden():
    holdout = [(START + timedelta(days=4), 12),
               (START + timedelta(days=6), 13),
               (START + timedelta(days=7), 12)]
    result = compare(training=dated([10, 12, 11, 13]), holdout=holdout)
    assert result["status"] == "compared"
    assert "1 without observations" in result["coverage"]


def test_secret_and_unbounded_units_refused_without_echo():
    secret = "sk-" + "A" * 32
    for units in (secret, "x" * 1_000_000, "api-key/day", "token/day",
                  "follow-ups", "", None, 7, "follow-ups/day\ud800"):
        result = compare(training=dated([1, 2, 3]),
                         holdout=dated([2], START + timedelta(days=3)),
                         units=units)
        assert result["status"] == "invalid_request", units
        assert result["units"] is None
        assert secret not in repr(result)


def test_benign_units_normalized_and_allowlisted():
    for units, expected in ((" Follow-Ups / Day ", "follow-ups/day"),
                            ("leads per day", "leads/day"),
                            ("secretary/day", "secretary/day")):
        result = compare(training=dated([1, 2, 3]),
                         holdout=dated([2], START + timedelta(days=3)),
                         units=units)
        assert result["status"] == "compared", units
        assert result["units"] == expected


def test_hostile_containers_and_values_typed_refused_without_echo():
    secret = "sk-" + "B" * 32

    class EvilList(list):
        def __iter__(self):
            raise RuntimeError(secret)

    class EvilFloat(float):
        def __lt__(self, other):
            raise RuntimeError(secret)

    class EvilStr(str):
        def strip(self, *args):
            raise RuntimeError(secret)

    holdout = dated([2], START + timedelta(days=3))
    cases = [
        dict(training=EvilList(dated([1, 2, 3])), holdout=holdout),
        dict(training=dated([1, 2, EvilFloat(3)]), holdout=holdout),
        dict(training=[(EvilStr("2026-12-01"), 1)] + dated([2, 3],
             START + timedelta(days=1)), holdout=holdout),
        dict(training=dated([1, 2, 3]), holdout=holdout,
             units=EvilStr("follow-ups/day")),
        dict(training={"2026-12-01": 1}, holdout=holdout),
        dict(training=(item for item in dated([1, 2, 3])), holdout=holdout),
        dict(training=dated([1, 2, 3]), holdout=holdout,
             training_days=EvilList([START] * 3)),
    ]
    for kwargs in cases:
        result = compare(**kwargs)
        assert result["status"] in ("invalid_request", "invalid_series")
        assert result["skill_claimed"] is False
        assert secret not in repr(result)


def test_mismatched_or_ambiguous_day_identities_refused():
    assert compare(training=[1, 2, 3], holdout=[2],
                   training_days=[START, START + timedelta(days=1)],
                   holdout_days=[START + timedelta(days=3)]
                   )["status"] == "invalid_request"
    assert compare(training=dated([1, 2, 3]),
                   holdout=dated([2], START + timedelta(days=3)),
                   training_days=[START] * 3)["status"] == "invalid_request"
    assert compare(training=[(START, 1), 2, 3],
                   holdout=dated([2], START + timedelta(days=3))
                   )["status"] == "invalid_request"


def test_muse11_credential_units_refused():
    for bad in ("akia123/day", "aiza123/day", "sk-ab1/day"):
        out = compare(training=dated([10, 12, 11, 13]), holdout=dated([12, 12], START + timedelta(days=4)), units=bad)
        assert out["abstained"] is True and bad not in str(out)
