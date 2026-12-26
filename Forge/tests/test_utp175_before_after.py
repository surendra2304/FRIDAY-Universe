"""UTP-175 regression: before-and-after evidence, approved fixture
change only. Pure stdlib, non-networked toy runner."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app.selfrepair.before_after_evidence import (  # noqa: E402
    BeforeAfterEvidence, ControlCase, FixtureProject)

BASE = {"fixture/textproc.py": "def normalize(s):\n    return s.strip()\n",
        "fixture/README.md": "toy\n"}
FIXED = dict(BASE, **{"fixture/textproc.py":
                      "def normalize(s):\n    return collapse_spaces(s).lower()\n"})


def make(calls=None):
    def runner(files, exact_input):
        if calls is not None:
            calls.append(exact_input)
        src = files.get("fixture/textproc.py", "")
        out = exact_input.strip()
        if "collapse_spaces" in src:
            out = " ".join(out.split())
        if "lower()" in src:
            out = out.lower()
        return out
    project = FixtureProject(
        name="toy-textproc", baseline_revision="rev-baseline",
        baseline_files=BASE, allowed_paths=("fixture/",),
        cases=(
            ControlCase("target", "target", "  Hello   World ", "hello world"),
            ControlCase("pos", "positive", " hi ", "hi"),
            ControlCase("neg", "negative", "a1!", "a1!"),
        ))
    return BeforeAfterEvidence(project, runner)


def test_baseline_must_be_observed_first():
    calls = []
    ev = make(calls)
    r = ev.evaluate_candidate("rev-fixed", FIXED, approval_id="a1")
    assert r.decision == "rejected" and r.reason == "baseline_not_observed"
    assert calls == [] and not r.promotable


def test_before_record_attributable_and_failing():
    ev = make()
    before = ev.record_baseline()
    assert before.kind == "before" and before.revision == "rev-baseline"
    assert before.decision == "baseline_observed_target_failing"
    tgt = next(x for x in before.results if x["kind"] == "target")
    assert tgt["observed"] == "Hello   World" and not tgt["passed"]
    assert set(before.source_digests) == set(BASE)


def test_valid_candidate_promotable_after_record():
    ev = make()
    before = ev.record_baseline()
    after = ev.evaluate_candidate("rev-fixed", FIXED, approval_id="a1")
    assert after.kind == "after" and after.promotable
    assert after.combined_digest != before.combined_digest
    assert after.criteria_digest == before.criteria_digest
    assert all(x["passed"] for x in after.results)
    assert ev.as_dict()["promotable_revisions"] == ["rev-fixed"]


def test_unrelated_change_visible_not_promoted():
    ev = make()
    ev.record_baseline()
    r = ev.evaluate_candidate(
        "rev-unrelated", dict(BASE, **{"fixture/README.md": "toy v2\n"}),
        approval_id="a2")
    assert r.decision == "rejected" and r.reason == "target_not_fixed"
    assert r in ev.records and not r.promotable


def test_outside_fixture_rejected_before_execution():
    calls = []
    ev = make(calls)
    ev.record_baseline()
    n = len(calls)
    r = ev.evaluate_candidate(
        "rev-outside", dict(FIXED, **{"real/app.py": "x\n"}), approval_id="a3")
    assert r.reason.startswith("change_outside_fixture")
    assert len(calls) == n


def test_criteria_change_and_unchanged_and_unapproved_rejected():
    ev = make()
    ev.record_baseline()
    assert ev.evaluate_candidate(
        "r1", FIXED, approval_id="a", criteria_digest="0" * 64
    ).reason == "criteria_changed"
    assert ev.evaluate_candidate(
        "r2", dict(BASE), approval_id="a"
    ).reason == "unchanged_outcome_not_upgrade"
    assert ev.evaluate_candidate(
        "r3", FIXED, approval_id=None).reason == "not_approved"


def test_control_regression_not_promoted():
    ev = make()
    ev.record_baseline()
    # lower() only: target still fails on inner spaces -> not fixed;
    # collapse+lower but breaks negative via marker-free path is hard,
    # so use a source that fixes target yet mangles "a1!" through
    # lower() on an uppercase negative variant project instead.
    project = FixtureProject(
        name="toy2", baseline_revision="b", baseline_files=BASE,
        allowed_paths=("fixture/",),
        cases=(
            ControlCase("target", "target", "  Hello   World ", "hello world"),
            ControlCase("pos", "positive", " hi ", "hi"),
            ControlCase("neg", "negative", "A1!", "A1!"),
        ))
    ev2 = BeforeAfterEvidence(project, ev.runner)
    ev2.record_baseline()
    r = ev2.evaluate_candidate("rev-fixed", FIXED, approval_id="a")
    assert r.decision == "rejected" and r.reason == "control_regression"
    assert not r.promotable


def test_replay_idempotent_no_deployment_claim():
    ev = make()
    assert ev.record_baseline() is ev.record_baseline()
    after = ev.evaluate_candidate("rev-fixed", FIXED, approval_id="a1")
    n = len(ev.records)
    assert ev.evaluate_candidate("rev-fixed", FIXED, approval_id="a1") is after
    assert len(ev.records) == n
    assert ev.as_dict()["deployment_claim"] is False


def test_m16_unapproved_candidate_not_promotable():
    ev = make()
    ev.record_baseline()
    r = ev.evaluate_candidate("rev-x", FIXED, approval_id=None)
    assert r.promotable is False
