"""UTP-064: interval coverage from observed outcomes only."""

from futuris.upgrade.interval_coverage import interval_coverage_report

RECORDS = [
    {"prediction": 10, "lower": 8, "upper": 12, "observed": 11},
    {"prediction": 20, "lower": 18, "upper": 22, "observed": 30},
    {"prediction": 5, "lower": 4, "upper": 6, "observed": None},
]


def test_one_of_two_observed_covered():
    report = interval_coverage_report(RECORDS, interval_level_pct=90)
    assert report["status"] == "measured"
    assert report["eligible_observed"] == 2
    assert report["covered"] == 1
    assert report["coverage_fraction"] == 0.5
    assert report["coverage_pct"] == 50
    assert report["unresolved"] == 1
    assert report["interval_level_pct"] == 90
    assert report["provenance"] == "observed-outcomes-only"


def test_replay_identical():
    assert interval_coverage_report(RECORDS) == interval_coverage_report(RECORDS)


def test_zero_eligible_is_insufficient_data_not_zero_misses():
    stripped = [{**r, "observed": None} for r in RECORDS]
    report = interval_coverage_report(stripped)
    assert report["status"] == "insufficient_data"
    assert report["eligible_observed"] == 0
    assert report["coverage_fraction"] is None
    assert "unknown" in report["summary"]


def test_forecast_never_its_own_observed_outcome():
    # Prediction inside its interval but no observed value: unscored.
    report = interval_coverage_report(
        [{"prediction": 10, "lower": 8, "upper": 12}]
    )
    assert report["status"] == "insufficient_data"
    assert report["covered"] == 0


def test_nan_inf_bool_malformed_oversized_excluded_never_crash():
    import math
    bad = [
        {"lower": 8, "upper": 12, "observed": math.nan},
        {"lower": 8, "upper": 12, "observed": math.inf},
        {"lower": 8, "upper": 12, "observed": True},
        {"lower": 0, "upper": 2, "observed": True},
        {"lower": "8", "upper": 12, "observed": 11},
        {"lower": [8], "upper": 12, "observed": 11},
        {"lower": 8, "upper": 12, "observed": [11]},
        {"lower": 8, "upper": 12, "observed": "11"},
        {"lower": 8, "upper": 12, "observed": 10 ** 400},
        {"lower": -(10 ** 400), "upper": 12, "observed": 11},
        "not-a-record",
        None,
    ]
    report = interval_coverage_report(bad)
    assert report["status"] == "insufficient_data"
    assert report["eligible_observed"] == 0
    assert report["covered"] == 0
    assert report["unresolved"] == len(bad)
    # Valid records still measured alongside invalid ones.
    mixed = interval_coverage_report(RECORDS + bad)
    assert mixed["eligible_observed"] == 2
    assert mixed["covered"] == 1


def test_invalid_level_provenance_inverted():
    rec = [{"lower": 0, "upper": 10, "observed": 5}]
    assert interval_coverage_report(rec, interval_level_pct=float("nan"))["status"] == "invalid_request"
    assert interval_coverage_report(rec, interval_level_pct=999)["status"] == "invalid_request"
    assert interval_coverage_report(rec, provenance="  ")["status"] == "invalid_request"
    out = interval_coverage_report([{"lower": 10, "upper": 0, "observed": 5}])
    assert out["status"] == "insufficient_data" and out["unresolved"] == 1


def test_m16_provenance_records_and_decimal():
    from decimal import Decimal
    rec = [{"lower": Decimal("0"), "upper": Decimal("10"), "observed": Decimal("5")}]
    assert interval_coverage_report(rec)["covered"] == 1
    assert interval_coverage_report(rec, provenance="SECRET-VALUE")["status"] == "invalid_request"
    assert interval_coverage_report("junk")["status"] == "invalid_request"
    assert interval_coverage_report(None)["status"] == "invalid_request"


def test_m16_padded_provenance_invalid():
    report = interval_coverage_report(RECORDS, provenance=" observed ")
    assert report["status"] == "invalid_request"


def test_m16_exact_numeric():
    report = interval_coverage_report(RECORDS, interval_level_pct=True)
    assert report["status"] == "invalid_request"


def test_m16_exact_records_list():
    report = interval_coverage_report(tuple(RECORDS))
    assert report["status"] == "invalid_request"


def test_credential_shaped_provenance_refused_never_echoed():
    rec = [{"lower": 0, "upper": 10, "observed": 5}]
    for prov in (
        "***REDACTED***",
        "ghp_abcdefgh12345678",
        "github_pat_abcdefgh12345678",
        "AKIAIOSFODNN7EXAMPLE",
        "Bearer abcdefgh12345678",
        "xoxb-1234567890-abcd",
        "a" * 40,
    ):
        report = interval_coverage_report(rec, provenance=prov)
        assert report["status"] == "invalid_request"
        assert report["provenance"] is None
        assert prov not in report["summary"]


def test_decimal_fraction_precision_outside_not_flipped_covered():
    from decimal import Decimal
    from fractions import Fraction
    dec = interval_coverage_report(
        [{"lower": 0, "upper": 1,
          "observed": Decimal("1.0000000000000000001")}])
    assert dec["eligible_observed"] == 1 and dec["covered"] == 0
    frac = interval_coverage_report(
        [{"lower": 0, "upper": 1,
          "observed": Fraction(10 ** 20 + 1, 10 ** 20)}])
    assert frac["eligible_observed"] == 1 and frac["covered"] == 0
    # Exactly on the bound still counts as covered, exactly.
    edge = interval_coverage_report(
        [{"lower": Decimal("0.1"), "upper": Decimal("0.3"),
          "observed": Fraction(3, 10)}])
    assert edge["covered"] == 1


def test_conflicting_aliases_unresolved_identical_count_once():
    conflict = interval_coverage_report(
        [{"lower": 0, "upper": 10, "observed": 5, "observed_value": 99}])
    assert conflict["status"] == "insufficient_data"
    assert conflict["unresolved"] == 1
    conflict_lo = interval_coverage_report(
        [{"lower": 0, "range_lower": 6, "upper": 10, "observed": 5}])
    assert conflict_lo["unresolved"] == 1
    same = interval_coverage_report(
        [{"lower": 0, "range_lower": 0, "upper": 10, "range_upper": 10,
          "observed": 5, "observed_value": 5}])
    assert same["eligible_observed"] == 1 and same["covered"] == 1


def test_duplicate_records_counted_per_occurrence():
    rec = {"lower": 0, "upper": 10, "observed": 5}
    report = interval_coverage_report([rec, dict(rec), dict(rec)])
    assert report["eligible_observed"] == 3 and report["covered"] == 3


def test_m16_non_ascii_provenance_rejected():
    from futuris.upgrade.interval_coverage import _provenance_ok

    assert _provenance_ok("caf\u00e9") is False


def test_muse3_residual_variants_hostile_shadow():
    for bad in ("auth-1","key-1","s.e.c.r.e.t-1","%73ecret-1","%2573ecret-1","akia123","aiza123","sk.live_abc123","ghp.abc123","xoxb.123","api key abc123","secret-1","token-1"):
        r=interval_coverage_report(RECORDS,provenance=bad)
        assert r["status"]=="invalid_request" and r["provenance"] is None,bad
    assert interval_coverage_report(RECORDS,provenance="secretary-1")["status"]=="measured"
    class Hostile:
        def __eq__(self,other): raise KeyboardInterrupt("caller-text")
    r=interval_coverage_report([{"lower":1,"upper":2,"observed":Hostile(),"observed_value":Hostile()}])
    assert r["unresolved"]==1 and "caller-text" not in repr(r)
    assert interval_coverage_report(RECORDS,provenance="A_B")["provenance"]=="a-b"


def test_userinfo_colon_credential_provenance_refused_unechoed():
    for bad in ("https://user:pass123@host/x", "admin:hunter2",
                "admin : hunter2", "admin%3Ahunter2",
                "https://user%3Apass123@host/x"):
        r = interval_coverage_report(RECORDS, provenance=bad)
        assert r["status"] == "invalid_request", bad
        assert r["provenance"] is None
        assert "hunter2" not in repr(r) and "pass123" not in repr(r)
    # Benign labels still measure; colon in a longer label is not a
    # bare credential identity.
    assert interval_coverage_report(
        RECORDS, provenance="secretary-1")["status"] == "measured"
    assert interval_coverage_report(
        RECORDS, provenance="run 10:30 batch")["status"] == "measured"
