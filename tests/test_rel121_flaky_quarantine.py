"""TASK-REL-121: flaky-test quarantine enforcement.

The list (docs/collaboration/FLAKY_TEST_QUARANTINE.md + .yaml) names each
flaky test with owner + expiry; quarantined nodeids are skipped in PR CI
and run on the nightly gate. These tests pin the loader, the expiry
rule, the PR-skip matching, and the list/workflow wiring.

TASK-REL-174 (2026-12-06) removed the sole entry (fleet-layout SIGABRT
flake, REL-070; owner muse_4; expiry 2026-12-05) under its own
decision-on-expiry rule after zero exit-134 recurrences in the window,
so the live list is empty and the rule tests below run on a synthetic
entry instead of the removed one.
"""

import datetime
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load_module():
    path = os.path.join(ROOT, "scripts", "flaky_quarantine.py")
    spec = importlib.util.spec_from_file_location("flaky_quarantine", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


fq = _load_module()


def _synthetic_entry(**overrides):
    entry = {
        "test": ".github/workflows/validate-monorepo.yml — pytest -q tests step",
        "nodeids": ["tests/test_e2e_real_repo_integration.py::TestStratexE2E"],
        "signature": "exit 134 (SIGABRT) at interpreter shutdown",
        "owner": "muse_4",
        "expiry": "2026-12-05",
        "status": "quarantined",
    }
    entry.update(overrides)
    return entry


def test_list_validates_and_is_empty_after_rel174_removal():
    entries = fq.load_entries()
    assert entries == [], "REL-174 removed the sole entry; list must be empty"
    assert fq.validate_entries(entries) == []
    assert fq.quarantined_nodeids(entries) == []


def test_rel070_nodeid_no_longer_quarantined():
    entries = fq.load_entries()
    assert (
        fq.matching_entry(
            "tests/test_e2e_real_repo_integration.py::TestStratexE2E::test_vibe_alphas",
            entries,
        )
        is None
    )


def test_fallback_parser_matches_yaml():
    assert fq.load_entries(force_fallback=True) == fq.load_entries()


def test_expired_quarantine_fails_validation():
    entries = [_synthetic_entry()]
    errors = fq.validate_entries(entries, today=datetime.date(2026, 12, 6))
    assert any("expired" in e for e in errors)
    # On the expiry date itself the entry is still valid.
    assert fq.validate_entries(entries, today=datetime.date(2026, 12, 5)) == []


def test_missing_owner_fails_validation():
    entries = [_synthetic_entry(owner="")]
    errors = fq.validate_entries(entries, today=datetime.date(2026, 12, 1))
    assert any("owner" in e for e in errors)


def test_matching_covers_class_nodeids_only():
    entries = [_synthetic_entry()]
    hit = fq.matching_entry(
        "tests/test_e2e_real_repo_integration.py::TestStratexE2E::test_vibe_alphas",
        entries,
    )
    assert hit is not None and hit["owner"] == "muse_4"
    # The REL-070 regression tests guard the fix; they are not quarantined.
    assert (
        fq.matching_entry(
            "tests/test_rel070_shutdown_threads.py::TestRel070ShutdownThreads"
            "::test_keeper_stops_and_thread_dies",
            entries,
        )
        is None
    )


def test_mode_pr_only_for_pull_request():
    assert fq.current_mode({"GITHUB_EVENT_NAME": "pull_request"}) == "pr"
    assert fq.current_mode({"GITHUB_EVENT_NAME": "schedule"}) == "nightly"
    assert fq.current_mode({"GITHUB_EVENT_NAME": "push"}) == "local"
    assert (
        fq.current_mode(
            {"GITHUB_EVENT_NAME": "push", "FRIDAY_FLAKY_QUARANTINE_MODE": "pr"}
        )
        == "pr"
    )


def test_markdown_list_records_removal_and_rules():
    path = os.path.join(ROOT, "docs", "collaboration", "FLAKY_TEST_QUARANTINE.md")
    text = open(path, encoding="utf-8").read()
    assert "No active entries." in text
    assert "Removed 2026-12-06 (TASK-REL-174)" in text
    assert "**Owner:** muse_4" in text
    assert "**Expiry:** 2026-12-05" in text
    assert "skipped in PR CI" in text
    assert "nightly" in text


def test_nightly_workflow_runs_unskipped():
    path = os.path.join(ROOT, ".github", "workflows", "flaky-quarantine-nightly.yml")
    text = open(path, encoding="utf-8").read()
    assert "schedule:" in text
    assert "FRIDAY_FLAKY_QUARANTINE_MODE: nightly" in text
    assert "ci_gate_test_runner.py" in text
    assert "flaky_quarantine.py --check" in text
