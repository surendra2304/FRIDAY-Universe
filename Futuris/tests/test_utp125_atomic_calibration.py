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


def test_m16_conflicting_retry_rejected_childless_parent_recovers():
    store = AtomicCalibrationStore()
    store.write_evaluation("c", ROWS)
    with pytest.raises(ValueError):
        store.write_evaluation("c", [{"observation_ref": "obs-9", "score": 0.1}])
    # Childless fabricated parent is recovered, not rejected: the
    # stale rejection expectation contradicted recovery semantics.
    store._db.execute(
        "INSERT INTO evaluations (cohort, status) VALUES ('fab', 'complete')")
    result = store.write_evaluation("fab", ROWS)
    assert result["created"] is True
    assert store.observation_refs(result["evaluation_id"]) == ["obs-1", "obs-2"]
    assert store.counts() == {"evaluations": 2, "calibrations": 4,
                              "orphans": 0}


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
    except ValueError:
        pass
    else:
        raise AssertionError("interrupt not typed")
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
    out = store.write_evaluation("c1", [{"observation_ref": "r1", "score": 1.0}])
    assert out["created"] is True and store.counts()["calibrations"] == 1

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
    with pytest.raises(ValueError):
        store.write_evaluation("c1", ROWS)
    with pytest.raises(ValueError):
        store.observation_refs(1)


def test_m002_callback_commit_cannot_leave_childless_complete():
    store = AtomicCalibrationStore()

    def commit_then_raise():
        store._db.commit()
        raise RuntimeError("boom")

    with pytest.raises(ValueError):
        store.write_evaluation("c1", ROWS,
                               fail_between_writes=commit_then_raise)
    assert store.counts() == {"evaluations": 0, "calibrations": 0,
                              "orphans": 0}
    result = store.write_evaluation("c1", ROWS)
    assert result["created"] is True
    assert store.counts() == {"evaluations": 1, "calibrations": 2,
                              "orphans": 0}


def test_m002_callback_commit_returning_still_atomic():
    store = AtomicCalibrationStore()
    try:
        result = store.write_evaluation(
            "c1", ROWS, fail_between_writes=lambda: store._db.commit())
    except ValueError:
        # Tamper detected and cleaned up: nothing survives.
        assert store.counts() == {"evaluations": 0, "calibrations": 0,
                                  "orphans": 0}
    else:
        # Commit denied inside the callback; the one transaction
        # still lands the complete set exactly once.
        assert result["created"] is True
        assert store.counts() == {"evaluations": 1, "calibrations": 2,
                                  "orphans": 0}


def test_m002_reentrant_write_refused_no_duplicates():
    store = AtomicCalibrationStore()
    seen = []

    def reenter():
        try:
            store.write_evaluation("c1", ROWS)
        except ValueError as exc:
            seen.append(str(exc))

    result = store.write_evaluation("c1", ROWS, fail_between_writes=reenter)
    assert result["created"] is True
    assert seen and "in progress" in seen[0]
    assert store.counts() == {"evaluations": 1, "calibrations": 2,
                              "orphans": 0}

    store2 = AtomicCalibrationStore()
    with pytest.raises(ValueError):
        store2.write_evaluation(
            "c1", ROWS,
            fail_between_writes=lambda: store2.write_evaluation("c2", ROWS))
    assert store2.counts() == {"evaluations": 0, "calibrations": 0,
                               "orphans": 0}


def test_m002_pending_with_children_never_silently_replaced():
    store = AtomicCalibrationStore()
    store._db.execute(
        "INSERT INTO evaluations (cohort, status) VALUES ('c1', 'pending')")
    eid = store._db.execute("SELECT id FROM evaluations").fetchone()[0]
    store._db.execute(
        "INSERT INTO calibrations (evaluation_id, observation_ref, score)"
        " VALUES (?, 'orig', 9.0)", (eid,))
    with pytest.raises(ValueError):
        store.write_evaluation("c1", ROWS)
    # Original pending set preserved untouched.
    assert store.observation_refs(eid) == ["orig"]
    status = store._db.execute(
        "SELECT status FROM evaluations WHERE id = ?", (eid,)).fetchone()[0]
    assert status == "pending"
    # Exact-match retry completes the pending set in place.
    result = store.write_evaluation(
        "c1", [{"observation_ref": "orig", "score": 9.0}])
    assert result == {"evaluation_id": eid, "status": "complete",
                      "created": False}
    assert store.counts() == {"evaluations": 1, "calibrations": 1,
                              "orphans": 0}


def test_m002_failed_recovery_preserves_original_row():
    store = AtomicCalibrationStore()
    store._db.execute(
        "INSERT INTO evaluations (cohort, status) VALUES ('c1', 'complete')")

    def boom():
        raise RuntimeError("boom")

    with pytest.raises(ValueError):
        store.write_evaluation("c1", ROWS, fail_between_writes=boom)
    # Recovery deletion rode the same transaction: original intact.
    assert store.counts() == {"evaluations": 1, "calibrations": 0,
                              "orphans": 0}
    result = store.write_evaluation("c1", ROWS)
    assert result["created"] is True
    assert store.counts() == {"evaluations": 1, "calibrations": 2,
                              "orphans": 0}


def test_m002_callback_closing_db_typed_not_programming_error():
    import sqlite3
    store = AtomicCalibrationStore()
    try:
        store.write_evaluation("c1", ROWS,
                               fail_between_writes=lambda: store._db.close())
    except sqlite3.ProgrammingError:
        raise AssertionError("raw ProgrammingError escaped")
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")


def test_m002_secret_shaped_identity_refused_and_forged_rows_typed():
    store = AtomicCalibrationStore()
    with pytest.raises(ValueError):
        store.write_evaluation("***REDACTED***", ROWS)
    with pytest.raises(ValueError):
        store.write_evaluation(
            "c1", [{"observation_ref": "ghp_1234567890abcdef",
                    "score": 1.0}])
    assert store.counts()["evaluations"] == 0
    # Forged stored rows (duplicate ref, text score) are a typed
    # conflict, preserved, never a raw comparison error.
    store._db.execute(
        "INSERT INTO evaluations (cohort, status) VALUES ('c2', 'complete')")
    eid = store._db.execute("SELECT id FROM evaluations").fetchone()[0]
    store._db.execute(
        "INSERT INTO calibrations (evaluation_id, observation_ref, score)"
        " VALUES (?, 'r1', 'abc')", (eid,))
    store._db.execute(
        "INSERT INTO calibrations (evaluation_id, observation_ref, score)"
        " VALUES (?, 'r1', 1.0)", (eid,))
    with pytest.raises(ValueError):
        store.write_evaluation("c2", [{"observation_ref": "r1",
                                       "score": 1.0}])
    assert store.counts()["calibrations"] == 2


def test_m16_oversize_cohort_rejected_before_normalize():
    from futuris.upgrade.atomic_calibration import _clean

    assert _clean("x" * 100000) is None


def test_m16_sk_live_cohort_rejected():
    from futuris.upgrade.atomic_calibration import _clean

    assert _clean("sk_live_example") is None


def test_muse11_residual_variants_shadow_hostile():
    for bad in ("auth-1","key-1","s.e.c.r.e.t-1","%73ecret-1","akia123","aiza123","sk-ab1","xoxb.123"):
        s=AtomicCalibrationStore()
        with pytest.raises(ValueError):
            s.write_evaluation(bad,[{"observation_ref":"obs-1","score":1}])
        assert s.counts()["evaluations"]==0
    s=AtomicCalibrationStore()
    s.write_evaluation("secretary-1",[{"observation_ref":"obs-1","score":1}])
    s=AtomicCalibrationStore()
    s.write_evaluation("cohort-1",[{"observation_ref":"obs-1","score":1}])
    with pytest.raises(ValueError):
        s.write_evaluation("cohort_1",[{"observation_ref":"obs-2","score":2}])
    def boom():
        raise KeyboardInterrupt("caller-text")
    s=AtomicCalibrationStore()
    with pytest.raises(ValueError):
        s.write_evaluation("c1",[{"observation_ref":"o1","score":1}],fail_between_writes=boom)
    assert s.counts()=={"evaluations":0,"calibrations":0,"orphans":0}
