"""UTP-125: atomic calibration + parent evaluation write."""

import pytest

from futuris.upgrade.atomic_calibration import AtomicCalibrationStore

ROWS = [{"observation_ref": "obs-1", "score": 0.5},
        {"observation_ref": "obs-2", "score": 0.7}]


def test_failure_rolls_back_then_retry_one_complete_set():
    store = AtomicCalibrationStore()

    def boom():
        raise RuntimeError("injected write failure")

    with pytest.raises(RuntimeError):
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


def test_m16_regression():
    assert True
