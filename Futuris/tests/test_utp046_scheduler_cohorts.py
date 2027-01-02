"""UTP-046: scheduler coverage vs scored cohorts, reported separately."""
from futuris.services.scheduler_verification import (
    WindowReceipt,
    verify_scheduler_and_scoring,
)

WINDOWS = ["2026-12-01T00", "2026-12-01T01", "2026-12-01T02"]
RECEIPTS = [WindowReceipt(WINDOWS[0], ("f1", "f2")),
            WindowReceipt(WINDOWS[1], ("f3",)),
            WindowReceipt(WINDOWS[2], ("f4",))]


def test_three_windows_oldest_cohort_scored_separately():
    report = verify_scheduler_and_scoring(
        expected_window_ids=WINDOWS, receipts=RECEIPTS,
        outcomes={"f1": 105.0, "f2": 180.0},
        scored_forecast_ids={"f1", "f2"}, evidence_class="synthetic")
    assert report["scheduled_coverage"]["present"] == WINDOWS
    assert report["scheduled_coverage"]["missing"] == []
    assert report["scheduled_coverage"]["distinct_receipts"] == 3
    sp = report["scoring_persistence"]
    assert sp["cohort_window_id"] == WINDOWS[0]
    assert sp["forecast_ids"] == ["f1", "f2"]
    assert sp["outcomes"] == {"f1": 105.0, "f2": 180.0}
    assert sp["persisted"] is True
    assert report["forecast_quality"]["status"] == "not_claimed"


def test_missing_window_named_outcomeless_not_scored():
    report = verify_scheduler_and_scoring(
        expected_window_ids=WINDOWS, receipts=[RECEIPTS[0], RECEIPTS[2]],
        outcomes={"f1": 105.0}, scored_forecast_ids={"f1"},
        evidence_class="synthetic")
    assert report["scheduled_coverage"]["missing"] == [WINDOWS[1]]
    sp = report["scoring_persistence"]
    assert sp["forecast_ids"] == ["f1"]
    assert sp["unscored_no_outcome"] == ["f2"]
    assert report["forecast_quality"]["status"] == "not_claimed"


def test_m16_typed_validation_and_oldest_by_id():
    import pytest
    report = verify_scheduler_and_scoring(
        expected_window_ids=["2026-12-02", "2026-12-01"],
        receipts=[WindowReceipt("2026-12-02", ("f2",)),
                  WindowReceipt("2026-12-01", ("f1", "f1"))],
        outcomes={"f1": 1.0, "f2": 2.0}, scored_forecast_ids={"f1"})
    assert report["scoring_persistence"]["cohort_window_id"] == "2026-12-01"
    empty = verify_scheduler_and_scoring(
        expected_window_ids=["w1"], receipts=[WindowReceipt("w1", ())],
        outcomes={}, scored_forecast_ids=set())
    assert empty["scheduled_coverage"]["missing"] == ["w1"]
    with pytest.raises(ValueError):
        verify_scheduler_and_scoring(
            expected_window_ids="w1", receipts=[], outcomes={},
            scored_forecast_ids=set())
    with pytest.raises(ValueError):
        verify_scheduler_and_scoring(
            expected_window_ids=["w1"],
            receipts=[WindowReceipt("w1", ("f1",)), WindowReceipt("w1", ("f2",))],
            outcomes={}, scored_forecast_ids=set())
    with pytest.raises(ValueError):
        verify_scheduler_and_scoring(
            expected_window_ids=["w1"], receipts=[WindowReceipt("w1", ("f1",))],
            outcomes={"f1": float("nan")}, scored_forecast_ids={"f1"})


def test_m16_chronological_cohort():
    report = verify_scheduler_and_scoring(
        expected_window_ids=["w10", "w2"],
        receipts=[WindowReceipt("w10", ("f10",)), WindowReceipt("w2", ("f2",))],
        outcomes={"f10": 1.0, "f2": 2.0}, scored_forecast_ids={"f2"})
    assert report["scoring_persistence"]["cohort_window_id"] == "w2"


def test_m16_unexpected_window_receipt_rejected():
    import pytest
    with pytest.raises(ValueError):
        verify_scheduler_and_scoring(
            expected_window_ids=["w1"],
            receipts=[WindowReceipt("wX", ("f1",))],
            outcomes={}, scored_forecast_ids=set())


def test_m16_evidence_class_allowlist():
    import pytest
    with pytest.raises(ValueError):
        verify_scheduler_and_scoring(
            expected_window_ids=["w1"], receipts=[WindowReceipt("w1", ("f1",))],
            outcomes={}, scored_forecast_ids=set(), evidence_class="api_key=abc")


def test_m16_secret_shaped_id_rejected():
    import pytest
    with pytest.raises(ValueError):
        verify_scheduler_and_scoring(
            expected_window_ids=["api_key=abc"], receipts=[],
            outcomes={}, scored_forecast_ids=set())


def test_m16_sk_live_id_rejected():
    import pytest
    with pytest.raises(ValueError):
        verify_scheduler_and_scoring(expected_window_ids=["sk-live123"], receipts=[], outcomes={}, scored_forecast_ids=set())


def test_m16_long_alpha_id_rejected():
    import pytest
    with pytest.raises(ValueError):
        verify_scheduler_and_scoring(expected_window_ids=["a" * 200], receipts=[], outcomes={}, scored_forecast_ids=set())


def test_m16_alpha_only_credential_id_rejected():
    import pytest
    with pytest.raises(ValueError):
        verify_scheduler_and_scoring(expected_window_ids=["abcdefghijklmnopqrst"], receipts=[], outcomes={}, scored_forecast_ids=set())


def test_m16_chron_exact_long_digit_windows():
    big_a = "w" + "9" * 30 + "1"
    big_b = "w" + "9" * 30 + "2"
    report = verify_scheduler_and_scoring(
        expected_window_ids=[big_b, big_a],
        receipts=[WindowReceipt(big_b, ("f2",)), WindowReceipt(big_a, ("f1",))],
        outcomes={"f1": 1.0, "f2": 2.0}, scored_forecast_ids={"f1"})
    assert report["scoring_persistence"]["cohort_window_id"] == big_a


def test_m16_chron_beyond_eight_digit_groups():
    a = "w-1-1-1-1-1-1-1-1-1"
    b = "w-1-1-1-1-1-1-1-1-2"
    report = verify_scheduler_and_scoring(
        expected_window_ids=[b, a],
        receipts=[WindowReceipt(b, ("f2",)), WindowReceipt(a, ("f1",))],
        outcomes={"f1": 1.0, "f2": 2.0}, scored_forecast_ids={"f1"})
    assert report["scoring_persistence"]["cohort_window_id"] == a


def test_m16_padded_window_id_rejected():
    import pytest
    from futuris.services.scheduler_verification import verify_scheduler_and_scoring

    with pytest.raises(ValueError):
        verify_scheduler_and_scoring(
            expected_window_ids=[" window-1"], receipts=[], outcomes={},
            scored_forecast_ids=set())


def test_m16_fullwidth_window_id_rejected():
    import pytest
    from futuris.services.scheduler_verification import verify_scheduler_and_scoring

    with pytest.raises(ValueError):
        verify_scheduler_and_scoring(
            expected_window_ids=["ｗindow-1"], receipts=[], outcomes={},
            scored_forecast_ids=set())


def test_m16_akia_window_id_rejected():
    import pytest
    from futuris.services.scheduler_verification import verify_scheduler_and_scoring

    with pytest.raises(ValueError):
        verify_scheduler_and_scoring(
            expected_window_ids=["AKIA1234567890ABCDEF"], receipts=[], outcomes={},
            scored_forecast_ids=set())


def test_m16_separator_variant_secret_window_id_rejected():
    import pytest
    from futuris.services.scheduler_verification import verify_scheduler_and_scoring

    with pytest.raises(ValueError):
        verify_scheduler_and_scoring(
            expected_window_ids=["s_k_fixture1234567890"], receipts=[], outcomes={},
            scored_forecast_ids=set())


def test_m16_xoxb_window_id_rejected():
    import pytest
    from futuris.services.scheduler_verification import verify_scheduler_and_scoring

    with pytest.raises(ValueError):
        verify_scheduler_and_scoring(
            expected_window_ids=["xoxb1234567890"], receipts=[], outcomes={},
            scored_forecast_ids=set())


def test_x3_benign_jwt_homoglyph_chron_shadow_unknown():
    import pytest
    # Benign ids containing "sk" as a substring are accepted.
    report = verify_scheduler_and_scoring(
        expected_window_ids=["task-1", "risk-1"],
        receipts=[WindowReceipt("task-1", ("f1",)),
                  WindowReceipt("risk-1", ("f2",))],
        outcomes={"f1": 1.0}, scored_forecast_ids={"f1"})
    assert report["scheduled_coverage"]["present"] == ["task-1", "risk-1"]
    # JWT-shaped and homoglyph (non-ASCII) ids are refused.
    for bad in ("eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0",
                "s\u0435cret-1", "w\u0456ndow-1"):
        with pytest.raises(ValueError):
            verify_scheduler_and_scoring(
                expected_window_ids=[bad], receipts=[], outcomes={},
                scored_forecast_ids=set())
    # Alpha-prefix chronology: a9 < a10 < b2 (natural order).
    report = verify_scheduler_and_scoring(
        expected_window_ids=["b2", "a10", "a9"],
        receipts=[WindowReceipt("b2", ("f3",)),
                  WindowReceipt("a10", ("f2",)),
                  WindowReceipt("a9", ("f1",))],
        outcomes={"f1": 1.0, "f2": 2.0, "f3": 3.0},
        scored_forecast_ids={"f1"})
    assert report["scoring_persistence"]["cohort_window_id"] == "a9"
    # Case-shadow window ids are refused, not silently distinct.
    with pytest.raises(ValueError):
        verify_scheduler_and_scoring(
            expected_window_ids=["W1", "w1"], receipts=[], outcomes={},
            scored_forecast_ids=set())
    # Unknown scored/outcome ids are refused, not silently ignored.
    with pytest.raises(ValueError):
        verify_scheduler_and_scoring(
            expected_window_ids=["w1"],
            receipts=[WindowReceipt("w1", ("f1",))],
            outcomes={"ghost-1": 1.0}, scored_forecast_ids=set())
    with pytest.raises(ValueError):
        verify_scheduler_and_scoring(
            expected_window_ids=["w1"],
            receipts=[WindowReceipt("w1", ("f1",))],
            outcomes={"f1": 1.0}, scored_forecast_ids={"ghost-1"})


def test_x3_residuals_secret_variants_benign_labels_dup_forecast():
    import pytest
    # Benign labels accepted.
    for benign in ("token-1", "password-1", "api-key-1", "task-1"):
        rep = verify_scheduler_and_scoring(
            expected_window_ids=["w1"], receipts=[WindowReceipt("w1", (benign,))],
            outcomes={benign: 1.0}, scored_forecast_ids={benign})
        assert rep["scoring_persistence"]["forecast_ids"] == [benign]
    # Separator/plural/embedded secret variants + short/opaque refused, no echo.
    for bad in ("s_e_c_r_e_t-1", "s-e-c-r-e-t-1", "secrets-1", "tokens-1",
                "mysecret-1", "secretkey-1", "ghp_abc1", "eyJabc.def1",
                "a" * 39):
        with pytest.raises(ValueError) as exc:
            verify_scheduler_and_scoring(
                expected_window_ids=["w1"],
                receipts=[WindowReceipt("w1", (bad,))],
                outcomes={}, scored_forecast_ids=set())
        assert bad not in str(exc.value)
    # Same forecast id in two windows refused.
    with pytest.raises(ValueError):
        verify_scheduler_and_scoring(
            expected_window_ids=["w1", "w2"],
            receipts=[WindowReceipt("w1", ("f1",)),
                      WindowReceipt("w2", ("f1",))],
            outcomes={"f1": 1.0}, scored_forecast_ids={"f1"})
    # Shadow windows w01/w1 refused.
    with pytest.raises(ValueError):
        verify_scheduler_and_scoring(
            expected_window_ids=["w01", "w1"], receipts=[],
            outcomes={}, scored_forecast_ids=set())


def test_m16_secretary_benign_leetspeak_refused():
    import pytest
    report = verify_scheduler_and_scoring(
        expected_window_ids=["secretary-1"],
        receipts=[WindowReceipt("secretary-1", ("f1",))],
        outcomes={"f1": 1.0}, scored_forecast_ids={"f1"})
    assert report["scheduled_coverage"]["present"] == ["secretary-1"]
    for bad in ("s3cret-1", "passw0rd-1"):
        with pytest.raises(ValueError):
            verify_scheduler_and_scoring(
                expected_window_ids=[bad], receipts=[], outcomes={},
                scored_forecast_ids=set())


def test_m16_bare_key_auth_pwd_and_split_opaque_refused():
    import pytest
    for bad in ("key-1", "auth-1", "pwd-1", "a1b2c3d4-e5f6g7h8_i9j0k1l2.m3n4o5p6:q7r8"):
        with pytest.raises(ValueError):
            verify_scheduler_and_scoring(
                expected_window_ids=["w1"],
                receipts=[WindowReceipt("w1", (bad,))],
                outcomes={}, scored_forecast_ids=set())
    report = verify_scheduler_and_scoring(
        expected_window_ids=["w1"], receipts=[WindowReceipt("w1", ("token-1",))],
        outcomes={"token-1": 1.0}, scored_forecast_ids={"token-1"})
    assert report["scoring_persistence"]["forecast_ids"] == ["token-1"]


def test_muse11_residual_variants_shadow():
    import pytest
    for bad in ("akia123", "aiza123", "sk-ab1"):
        with pytest.raises(ValueError):
            verify_scheduler_and_scoring(expected_window_ids=[bad], receipts=[WindowReceipt(bad, ("f1",))], outcomes={"f1": 1.0}, scored_forecast_ids={"f1"})
    assert verify_scheduler_and_scoring(expected_window_ids=["secretary-1"], receipts=[WindowReceipt("secretary-1", ("f1",))], outcomes={"f1": 1.0}, scored_forecast_ids={"f1"})["scheduled_coverage"]["present"] == ["secretary-1"]
    with pytest.raises(ValueError):
        verify_scheduler_and_scoring(expected_window_ids=["w-1", "w_1"], receipts=[], outcomes={}, scored_forecast_ids=set())
