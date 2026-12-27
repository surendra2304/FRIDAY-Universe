"""UTP-199 probe: run from repo root, prints PASS/FAIL per check."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "Futuris"))
from futuris.upgrade.measured_accuracy import census  # noqa: E402

S = ["obs-1"]
CHECKS = [
    ("bound verified scores", census(
        [{"id": "a", "provenance": "verified_observed", "correct": True,
          "source_id": "obs-1"}], S)["measured_accuracy"] == 1.0),
    ("forged label unscored", census(
        [{"id": "a", "provenance": "verified_observed",
          "correct": True}])["measured_count"] == 0),
    ("self-assessed visible", census(
        [{"id": "a", "provenance": "self_assessed",
          "correct": True}], S)["excluded"][0]["score"] is None),
    ("malformed counted", census(
        [{"id": " "}, 123, {"id": 1}], S)["invalid_count"] == 3),
    ("rows str invalid", census("junk", S)["status"] == "invalid_input"),
    ("rows int invalid", census(123, S)["status"] == "invalid_input"),
    ("correct typed", census(
        [{"id": "a", "provenance": "verified_observed", "correct": 1,
          "source_id": "obs-1"}], S)["measured_count"] == 0),
    ("conflict signalled", census(
        [{"id": " a ", "provenance": "self_assessed", "correct": True},
         {"id": "a", "provenance": "verified_observed", "correct": True,
          "source_id": "obs-1"}], S)["conflict_count"] == 1),
    ("surrogate not echoed",
     "\ud800" not in repr(census(
         [{"id": "\ud800x", "provenance": "self_assessed"}], S))),
    ("unbounded id refused", census(
        [{"id": "x" * 1000000, "provenance": "self_assessed"}],
        S)["invalid_count"] == 1),
    ("zero measured insufficient",
     census([], S)["status"] == "insufficient_data"),
    ("identical replay deduped", census(
        [{"id": "a", "provenance": "verified_observed", "correct": True,
          "source_id": "obs-1"}] * 2, S)["duplicate_count"] == 1),
]

failed = 0
for name, ok in CHECKS:
    print(("PASS" if ok else "FAIL"), name)
    failed += 0 if ok else 1
print(f"{len(CHECKS) - failed}/{len(CHECKS)}")
sys.exit(1 if failed else 0)
