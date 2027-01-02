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


def test_m16_secret_shaped_id_rejected_api_key_form():
    import pytest
    with pytest.raises(ValueError):
        verify_scheduler_and_scoring(
            expected_window_ids=["api_key=abc"], receipts=[],
            outcomes={}, scored_forecast_ids=set())


def test_m16_secret_shaped_id_rejected():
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


def test_m16_missing_window_never_covered():
    report = verify_scheduler_and_scoring(
        expected_window_ids=WINDOWS, receipts=[RECEIPTS[0]],
        outcomes={"f1": 105.0, "f2": 180.0},
        scored_forecast_ids={"f1", "f2"}, evidence_class="synthetic")
    assert report["scheduled_coverage"]["missing"] == WINDOWS[1:]
    assert report["forecast_quality"]["status"] == "not_claimed"


def test_credential_synonym_and_leet_ids_rejected():
    import pytest
    cohort = [
        "mnemonic-1", "pin-1", "seed-1", "otp-1", "passphrase-1",
        "passcode-1", "seedphrase-1", "recoveryphrase-1", "masterkey-1",
        "refreshtoken-1", "token-1", "credential-1", "privatekey-1",
        "keypair-1", "passkey-1", "passw0rd-1", "s3cret-1", "t0ken-1",
        "credentia1-1", "api-k3y-1", "p4ssword-1", "session-1",
        "cookie-1", "seed-phrase-1", "private-key-1",
    ]
    for bad in cohort:
        with pytest.raises(ValueError):
            verify_scheduler_and_scoring(
                expected_window_ids=[bad], receipts=[],
                outcomes={}, scored_forecast_ids=set())
        with pytest.raises(ValueError):
            verify_scheduler_and_scoring(
                expected_window_ids=["w1"],
                receipts=[WindowReceipt("w1", (bad,))],
                outcomes={}, scored_forecast_ids=set())


def test_benign_lookalike_ids_accepted():
    benign = ["secretary-1", "task-1", "risk-1", "tokenizer-1",
              "monkey-1", "keyboard-1", "author-1"]
    report = verify_scheduler_and_scoring(
        expected_window_ids=benign,
        receipts=[WindowReceipt(b, ("f1",)) for b in benign],
        outcomes={"f1": 1.0}, scored_forecast_ids={"f1"})
    assert report["scheduled_coverage"]["present"] == benign
