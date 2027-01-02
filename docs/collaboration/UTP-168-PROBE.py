"""UTP-168 probe: frozen synthetic cohort, every forecast resolved or stated why."""
import importlib.util, json, pathlib, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "cohort_resolution", ROOT / "Futuris/futuris/infra/cohort_resolution.py")
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

MEMBERS = [
    {"forecast_id": "f-observed", "target": "synthetic-a", "forecast_value": 10,
     "window_start": 100, "horizon_expiry": 200},
    {"forecast_id": "f-tie", "target": "synthetic-b", "forecast_value": 6,
     "window_start": 100, "horizon_expiry": 200},
    {"forecast_id": "f-outside", "target": "synthetic-c", "forecast_value": 3,
     "window_start": 100, "horizon_expiry": 200},
    {"forecast_id": "f-missing", "target": "synthetic-d", "forecast_value": 4,
     "window_start": 100, "horizon_expiry": 200},
    {"forecast_id": "f-duplicate", "target": "synthetic-e", "forecast_value": 7,
     "window_start": 100, "horizon_expiry": 200},
    {"forecast_id": "f-fleet", "target": "fleet-capacity", "target_kind": "fleet",
     "forecast_value": 99, "window_start": 100, "horizon_expiry": 200},
]
OBS = [
    {"target": "synthetic-a", "timestamp": 150, "value": 12},
    {"target": "synthetic-a", "timestamp": 250, "value": 999},   # post-expiry, unused
    {"target": "synthetic-b", "timestamp": 180, "value": 2},     # last eligible tie
    {"target": "synthetic-b", "timestamp": 180, "value": 8},
    {"target": "synthetic-b", "timestamp": 120, "value": 100},   # earlier, not last
    {"target": "synthetic-c", "timestamp": 50, "value": 1},      # pre-window
    {"target": "synthetic-c", "timestamp": 300, "value": 2},     # post-expiry
    {"target": "synthetic-e", "timestamp": 160, "value": 7},
    {"target": "fleet-capacity", "timestamp": 150, "value": 99},
]

def main():
    checks = []
    def check(name, cond):
        checks.append((name, bool(cond))); print(("PASS" if cond else "FAIL"), name)
    with tempfile.TemporaryDirectory() as td:
        path = pathlib.Path(td) / "cohort.json"
        store = mod.CohortStore(path)
        sealed = store.seal("cohort-v1", "synthetic-v1", MEMBERS)
        check("sealed synthetic, no historical claim",
              sealed["synthetic"] is True and sealed["historical_claim"] is False)
        result = store.resolve("cohort-v1", OBS, evaluated_at=200)
        by_id = {o["forecast_id"]: o for o in result["outcomes"]}
        check("exactly one outcome per member (6)",
              len(result["outcomes"]) == 6 and len(by_id) == 6)
        check("observed single value resolved, post-expiry unused",
              by_id["f-observed"]["status"] == "resolved"
              and by_id["f-observed"]["observed_value"] == 12)
        check("last eligible tie median 5 range 2-8",
              by_id["f-tie"]["observed_value"] == 5
              and by_id["f-tie"]["observed_range"] == [2, 8]
              and by_id["f-tie"]["tie_count"] == 2)
        check("pre/post-window only deferred with reason, not zero",
              by_id["f-outside"]["status"] == "deferred"
              and by_id["f-outside"]["reason"] == "no_eligible_observations"
              and by_id["f-outside"]["observed_value"] is None)
        check("missing deferred missing_observations",
              by_id["f-missing"]["status"] == "deferred"
              and by_id["f-missing"]["reason"] == "missing_observations")
        check("fleet excluded by own rule, not synthetic",
              by_id["f-fleet"]["status"] == "excluded"
              and by_id["f-fleet"]["reason"] == "fleet_capacity_target_excluded")
        score_ids = {s["forecast_id"] for s in result["scores"]}
        check("only scoreable IDs have score rows",
              score_ids == {"f-observed", "f-tie", "f-duplicate"})
        check("counts resolved/deferred/excluded = 3/2/1",
              result["counts"] == {"resolved": 3, "deferred": 2, "excluded": 1})
        # duplicate attempt + reopen + replay: unchanged
        again = store.resolve("cohort-v1", OBS, evaluated_at=200)
        reopened = mod.CohortStore(path)
        replay = reopened.resolve("cohort-v1", [], evaluated_at=999)
        check("duplicate attempt and reopen replay unchanged",
              again == result and replay == result)
        try:
            reopened.seal("cohort-v1", "synthetic-v2", MEMBERS)
            conflict = False
        except mod.CohortConflictError:
            conflict = True
        check("sealed cohort immutable (conflict rejected)", conflict)
    passed = sum(1 for _, ok in checks if ok)
    print(f"UTP-168 probe {passed}/{len(checks)}")
    return 0 if passed == len(checks) else 1

if __name__ == "__main__":
    sys.exit(main())
