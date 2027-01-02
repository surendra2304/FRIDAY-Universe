"""UTP-125: atomic calibration + parent evaluation write."""

import pytest

from futuris.upgrade.atomic_calibration import AtomicCalibrationStore

ROWS = [{"observation_ref": "obs-1", "score": 0.5},
        {"observation_ref": "obs-2", "score": 0.7}]


def test_failure_rolls_back_then_retry_one_complete_set():
    store = AtomicCalibrationStore()

    def boom():
        raise RuntimeError("injected write failure")

    with pytest.raises(ValueError):
        store.write_evaluation("cohort-a", ROWS, fail_between_writes=boom)
    assert store.counts() == {"evaluations": 0, "calibrations": 0,
                              "orphans": 0}

    result = store.write_evaluation("cohort-a", ROWS)
    assert result["created"] is True
    assert result["status"] == "complete"
    assert store.counts() == {"evaluations": 1, "calibrations": 2,
                              "orphans": 0}
    assert store.observation_refs(result["evaluation_id"]) == ["obs-1", "obs-2"]

    # Retry same cohort: no duplicates.
    again = store.write_evaluation("cohort-a", ROWS)
    assert again["created"] is False
    assert again["evaluation_id"] == result["evaluation_id"]
    assert store.counts()["evaluations"] == 1
    assert store.counts()["calibrations"] == 2


def test_m16_generator_rows_materialized_once():
    store = AtomicCalibrationStore()
    result = store.write_evaluation("gen", (r for r in ROWS))
    assert result["created"] is True
    assert store.counts()["calibrations"] == 2


def test_m16_conflicting_retry_and_childless_parent_rejected():
    store = AtomicCalibrationStore()
    store.write_evaluation("c", ROWS)
    with pytest.raises(ValueError):
        store.write_evaluation("c", [{"observation_ref": "obs-9", "score": 0.1}])
    store._db.execute(
        "INSERT INTO evaluations (cohort, status) VALUES ('fab', 'complete')")
    store._db.commit()
    with pytest.raises(ValueError):
        store.write_evaluation("fab", ROWS)


def test_m16_malformed_rows_typed_value_error():
    store = AtomicCalibrationStore()
    for rows in (["x"], [{"observation_ref": "a", "score": 10 ** 400}],
                 [{"observation_ref": "bad\ud800", "score": 0.5}],
                 [{"observation_ref": " a ", "score": 0.5},
                  {"observation_ref": "a", "score": 0.6}]):
        with pytest.raises(ValueError):
            store.write_evaluation("bad", rows)
    assert store.counts()["evaluations"] == 0


def test_m16_padded_ref_stripped_and_cohort_bounded():
    store = AtomicCalibrationStore()
    result = store.write_evaluation(
        "c", [{"observation_ref": " obs-1 ", "score": 0.5}])
    assert store.observation_refs(result["evaluation_id"]) == ["obs-1"]
    with pytest.raises(ValueError):
        store.write_evaluation("x" * 1000000, ROWS)


def test_m16_interrupt_rolls_back_and_retry_succeeds():
    store = AtomicCalibrationStore()
    rows = [{"observation_ref": "r1", "score": 0.5}]
    def interrupt():
        raise KeyboardInterrupt
    try:
        store.write_evaluation("cohort-a", rows,
                               fail_between_writes=interrupt)
    except KeyboardInterrupt:
        pass
    else:
        raise AssertionError("interrupt swallowed")
    assert store.counts() == {"evaluations": 0, "calibrations": 0,
                               "orphans": 0}
    result = store.write_evaluation("cohort-a", rows)
    assert result["created"] is True
    assert store.counts()["calibrations"] == 1


def test_m16_materialization_bounded_during_iteration():
    store = AtomicCalibrationStore()
    consumed = {"n": 0}
    def gen():
        while True:
            consumed["n"] += 1
            yield {"observation_ref": f"r{consumed['n']}", "score": 0.5}
    try:
        store.write_evaluation("cohort-b", gen())
    except ValueError:
        pass
    else:
        raise AssertionError("unbounded accepted")
    assert consumed["n"] <= 10001


def test_m16_hostile_score_typed_no_secret():
    store = AtomicCalibrationStore()
    class Hostile(float):
        def __float__(self):
            raise ValueError("SECRET-VALUE")
    try:
        store.write_evaluation(
            "cohort-c",
            [{"observation_ref": "r1", "score": Hostile(0.5)}])
    except ValueError as exc:
        assert "SECRET-VALUE" not in str(exc)
    else:
        raise AssertionError("hostile score accepted")


def test_m16_generator_value_error_typed_no_secret():
    store = AtomicCalibrationStore()

    def gen():
        yield {"observation_ref": "r1", "score": 1}
        raise ValueError("SECRET-VALUE")

    try:
        store.write_evaluation("c1", gen())
        raise AssertionError("expected ValueError")
    except ValueError as exc:
        assert "SECRET-VALUE" not in str(exc)


def test_m16_hostile_str_subclass_and_shadow_ids():
    class Hostile(str):
        def strip(self, *args):
            raise RuntimeError("SECRET-VALUE")

    store = AtomicCalibrationStore()
    with pytest.raises(ValueError):
        store.write_evaluation(Hostile("c1"),
                               [{"observation_ref": "r1", "score": 1}])
    import unicodedata
    nfc = unicodedata.normalize("NFC", "café")
    nfd = unicodedata.normalize("NFD", "café")
    with pytest.raises(ValueError):
        store.write_evaluation(
            "c2", [{"observation_ref": nfc, "score": 1},
                   {"observation_ref": nfd, "score": 2}])


def test_m16_observation_refs_id_validated():
    store = AtomicCalibrationStore()
    for bad in (10**400, True, "1", 0, -1):
        with pytest.raises(ValueError):
            store.observation_refs(bad)


def test_m16_case_fullwidth_shadow_one_cohort_and_reorder_retry():
    store = AtomicCalibrationStore()
    rows = [{"observation_ref": "r1", "score": 1},
            {"observation_ref": "r2", "score": 2}]
    first = store.write_evaluation("Café", rows)
    again = store.write_evaluation("CAFÉ", list(reversed(rows)))
    assert again["created"] is False
    assert again["evaluation_id"] == first["evaluation_id"]
    assert store.counts()["evaluations"] == 1


def test_m16_constructor_and_callback_errors_typed_distinctly():
    import sqlite3
    with pytest.raises(ValueError):
        AtomicCalibrationStore("/nonexistent-dir-xyz/t.db")
    with pytest.raises(ValueError):
        AtomicCalibrationStore(123)
    store = AtomicCalibrationStore()

    def bad_callback():
        raise sqlite3.OperationalError("SECRET-LOCK")

    try:
        store.write_evaluation(
            "c1", [{"observation_ref": "r1", "score": 1}],
            fail_between_writes=bad_callback)
        raise AssertionError("expected ValueError")
    except ValueError as exc:
        assert "callback" in str(exc)
        assert "SECRET-LOCK" not in str(exc)
    assert store.counts()["evaluations"] == 0


def test_m16_pending_childless_row_recovers():
    store = AtomicCalibrationStore()
    store._db.execute(
        "INSERT INTO evaluations (cohort, status) VALUES ('c1', 'pending')")
    store._db.commit()
    result = store.write_evaluation(
        "c1", [{"observation_ref": "r1", "score": 1}])
    assert result["status"] == "complete"
    assert store.counts() == {"evaluations": 1, "calibrations": 1,
                               "orphans": 0}


def test_m16_fabricated_rows_recovered_and_callback_typed():
    store = AtomicCalibrationStore()
    store._db.execute("INSERT INTO evaluations (cohort, status) VALUES ('c1', 'complete')")
    store._db.commit()
    with pytest.raises(ValueError):
        store.write_evaluation("c1", [{"observation_ref": "r1", "score": 1.0}])
    assert store.counts()["calibrations"] == 0

    def boom():
        raise ValueError("SECRET-VALUE")

    try:
        store.write_evaluation("c2", [{"observation_ref": "r2", "score": 1.0}],
                               fail_between_writes=boom)
        raise AssertionError("expected ValueError")
    except ValueError as exc:
        assert "SECRET" not in str(exc)


def test_m16_closed_db_typed():
    store = AtomicCalibrationStore()
    store._db.close()
    with pytest.raises(ValueError):
        store.counts()


def test_m16_credential_and_combining_identity_never_complete():
    bad = "sk-" + "A" * 24
    for value in [bad, "api%2Dkey%3Dvalue", "\u0301\u0302"]:
        store = AtomicCalibrationStore()
        with pytest.raises(ValueError):
            store.write_evaluation(value, ROWS)
        with pytest.raises(ValueError):
            store.write_evaluation(
                "cohort-ok",
                [{"observation_ref": value, "score": 0.5}])
        assert store.counts() == {"evaluations": 0, "calibrations": 0,
                                  "orphans": 0}


def test_m16_failure_never_partial():
    store = AtomicCalibrationStore()
    with pytest.raises(ValueError):
        store.write_evaluation("cohort-m16", ROWS,
                               fail_between_writes=lambda: (_ for _ in ()).throw(RuntimeError("boom")))
    assert store.counts() == {"evaluations": 0, "calibrations": 0, "orphans": 0}
