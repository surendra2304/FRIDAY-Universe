"""UTP-168: frozen synthetic cohort resolution regression tests."""
import importlib.util
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "cohort_resolution", ROOT / "Futuris/futuris/infra/cohort_resolution.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

MEMBERS = [
    {"forecast_id": "f1", "target": "synthetic-a", "forecast_value": 10,
     "window_start": 100, "horizon_expiry": 200},
    {"forecast_id": "f2", "target": "synthetic-b", "forecast_value": 6,
     "window_start": 100, "horizon_expiry": 200},
    {"forecast_id": "f3", "target": "synthetic-c", "forecast_value": 3,
     "window_start": 100, "horizon_expiry": 200},
    {"forecast_id": "f4", "target": "fleet-capacity", "target_kind": "capacity",
     "forecast_value": 99, "window_start": 100, "horizon_expiry": 200},
]
OBS = [
    {"target": "synthetic-a", "timestamp": 150, "value": 12},
    {"target": "synthetic-b", "timestamp": 180, "value": 2},
    {"target": "synthetic-b", "timestamp": 180, "value": 8},
    {"target": "synthetic-c", "timestamp": 50, "value": 1},
    {"target": "synthetic-c", "timestamp": 300, "value": 2},
    {"target": "fleet-capacity", "timestamp": 150, "value": 99},
]


def _resolved(tmp_path):
    store = mod.CohortStore(tmp_path / "cohort.json")
    store.seal("c1", "synthetic-v1", MEMBERS)
    return store, store.resolve("c1", OBS, evaluated_at=200)


def test_every_member_exactly_one_outcome(tmp_path):
    _, result = _resolved(tmp_path)
    assert len(result["outcomes"]) == 4
    assert result["counts"] == {"resolved": 2, "deferred": 1, "excluded": 1}
    assert result["synthetic"] is True and result["historical_claim"] is False


def test_last_eligible_tie_median_and_range(tmp_path):
    _, result = _resolved(tmp_path)
    tie = {o["forecast_id"]: o for o in result["outcomes"]}["f2"]
    assert tie["observed_value"] == 5 and tie["observed_range"] == [2, 8]


def test_deferred_never_zero_and_no_score_row(tmp_path):
    _, result = _resolved(tmp_path)
    deferred = {o["forecast_id"]: o for o in result["outcomes"]}["f3"]
    assert deferred["status"] == "deferred" and deferred["observed_value"] is None
    assert {s["forecast_id"] for s in result["scores"]} == {"f1", "f2"}


def test_fleet_capacity_excluded(tmp_path):
    _, result = _resolved(tmp_path)
    fleet = {o["forecast_id"]: o for o in result["outcomes"]}["f4"]
    assert fleet["status"] == "excluded"


def test_replay_after_reopen_unchanged(tmp_path):
    store, result = _resolved(tmp_path)
    assert store.resolve("c1", OBS, evaluated_at=200) == result
    reopened = mod.CohortStore(tmp_path / "cohort.json")
    assert reopened.resolve("c1", [], evaluated_at=999) == result


def test_sealed_immutable_and_corrupt_typed(tmp_path):
    store, _ = _resolved(tmp_path)
    with pytest.raises(mod.CohortConflictError):
        store.seal("c1", "synthetic-v2", MEMBERS)
    bad = tmp_path / "bad.json"
    bad.write_text("{not json")
    with pytest.raises(mod.CohortUnavailableError):
        mod.CohortStore(bad)


def test_m16_deferred_not_scored(tmp_path):
    _, result = _resolved(tmp_path)
    assert "f3" not in {s["forecast_id"] for s in result["scores"]}


def test_m16_deferred_never_zero(tmp_path):
    _, result = _resolved(tmp_path)
    deferred = {o["forecast_id"]: o for o in result["outcomes"]}["f3"]
    assert deferred["observed_value"] is None
