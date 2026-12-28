"""UTP-230: partial-evidence self-improvement report."""

from app.selfrepair.partial_evidence_report import build_report

BASELINE = {"entry_id": "fixture-baseline", "kind": "baseline",
            "revision": "rev-base", "observed": "target failing"}
TEST_ONLY = {"entry_id": "fixture-test-fix", "kind": "test_only",
             "revision": "rev-test", "observed": "tests repaired"}
CHANGE = {"entry_id": "fixture-change", "kind": "behavior_change",
          "before_revision": "rev-base", "after_revision": "rev-fixed",
          "input": "fixture-input", "before_observed": "wrong",
          "after_observed": "right", "deployed": False}


def test_baseline_and_test_only_not_deployed_progress():
    report = build_report([BASELINE, TEST_ONLY, CHANGE])
    labels = {e["entry_id"]: e["label"] for e in report["entries"]}
    assert labels["fixture-baseline"] == "baseline_diagnostic"
    assert labels["fixture-test-fix"] == "test_maintenance_only"
    assert report["deployed_progress_count"] == 0
    assert report["read_only"] is True


def test_behavior_change_links_exact_revisions_and_input():
    report = build_report([CHANGE])
    entry = report["entries"][0]
    assert entry["label"] == "measured_behavior_change"
    assert entry["before_revision"] == "rev-base"
    assert entry["after_revision"] == "rev-fixed"
    assert entry["input"] == "fixture-input"
    assert entry["before_observed"] == "wrong"
    assert entry["after_observed"] == "right"


def test_incomplete_baseline_evidence_remains_unknown():
    incomplete = {**BASELINE, "observed": None}
    report = build_report([incomplete, TEST_ONLY, CHANGE])
    assert report["entries"][0]["evidence_state"] == "unknown"
    assert report["unknown_count"] == 1
    assert report["deployed_progress_count"] == 0


def test_unavailable_contributor_unknown_not_success():
    report = build_report([BASELINE, None, CHANGE])
    unavailable = report["entries"][1]
    assert unavailable["evidence_state"] == "unknown"
    assert unavailable["reason"] == "contributor_unavailable"
    assert unavailable["deployed_progress"] is False


def test_empty_evidence_unknown():
    from app.selfrepair.partial_evidence_report import build_report
    r = build_report([{"entry_id": "b", "kind": "baseline",
                       "revision": "r1", "observed": ""},
                      {"entry_id": "t", "kind": "test_only",
                       "observed": []}])
    assert r["unknown_count"] == 2
    assert all(e["evidence_state"] == "unknown" for e in r["entries"])


def test_deployed_false_string_not_progress():
    from app.selfrepair.partial_evidence_report import build_report
    r = build_report([{"entry_id": "c", "kind": "behavior_change",
                       "before_revision": "a", "after_revision": "b",
                       "input": "x", "before_observed": "1",
                       "after_observed": "2", "deployed": "false"}])
    assert r["deployed_progress_count"] == 0


def test_non_mapping_and_empty_entries_unknown():
    from app.selfrepair.partial_evidence_report import build_report
    r = build_report(["nope", 42, ["x"]])
    assert r["unknown_count"] == 3
    assert build_report([])["unknown_count"] == 1
