"""UTP-175 probe: before-and-after evidence for one approved fixture
change. Run from repo root: python3 docs/collaboration/UTP-175-PROBE.py
Toy text-processing fixture, non-networked runner, disposable scope."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "Forge"))
from app.selfrepair.before_after_evidence import (  # noqa: E402
    BeforeAfterEvidence, ControlCase, FixtureProject)

CALLS = {"n": 0}


def runner(files, exact_input):
    """Simulate the toy normalize() from its source markers."""
    CALLS["n"] += 1
    src = files.get("fixture/textproc.py", "")
    out = exact_input.strip()
    if "collapse_spaces" in src:
        out = " ".join(out.split())
    if "lower()" in src:
        out = out.lower()
    return out


BASE = {"fixture/textproc.py": "def normalize(s):\n    return s.strip()\n",
        "fixture/README.md": "toy\n"}
FIXED = dict(BASE, **{"fixture/textproc.py":
                      "def normalize(s):\n    return collapse_spaces(s).lower()\n"})
UNRELATED = dict(BASE, **{"fixture/README.md": "toy v2\n"})
OUTSIDE = dict(FIXED, **{"real/app.py": "evil\n"})

PROJECT = FixtureProject(
    name="toy-textproc", baseline_revision="rev-baseline",
    baseline_files=BASE, allowed_paths=("fixture/",),
    cases=(
        ControlCase("target", "target", "  Hello   World ", "hello world"),
        ControlCase("pos", "positive", " hi ", "hi"),
        ControlCase("neg", "negative", "a1!", "a1!"),
    ))

checks = []


def check(name, cond):
    checks.append((name, bool(cond)))
    print(("PASS" if cond else "FAIL"), name)


# Candidate before any baseline: rejected, never executed.
ev = BeforeAfterEvidence(PROJECT, runner)
r = ev.evaluate_candidate("rev-fixed", FIXED, approval_id="appr-1")
check("no baseline -> rejected baseline_not_observed, not executed",
      r.decision == "rejected" and r.reason == "baseline_not_observed"
      and CALLS["n"] == 0 and not r.promotable)

before = ev.record_baseline()
tgt = next(x for x in before.results if x["kind"] == "target")
check("before record: baseline target failing, exact input/observed",
      before.kind == "before"
      and before.decision == "baseline_observed_target_failing"
      and tgt["input"] == "  Hello   World "
      and tgt["observed"] == "Hello   World" and not tgt["passed"])
check("before record: revision + source digests attributable",
      before.revision == "rev-baseline"
      and set(before.source_digests) == set(BASE)
      and len(before.combined_digest) == 64)
check("baseline replay returns stored record",
      ev.record_baseline() is before and len(ev.records) == 2)

after = ev.evaluate_candidate("rev-fixed", FIXED, approval_id="appr-1")
check("valid candidate verified + promotable, separate after record",
      after.kind == "after" and after.decision == "candidate_verified"
      and after.promotable and after.sequence != before.sequence
      and after.combined_digest != before.combined_digest
      and after.criteria_digest == before.criteria_digest)
check("after results: target+positive+negative all pass",
      all(x["passed"] for x in after.results) and len(after.results) == 3)

unrel = ev.evaluate_candidate("rev-unrelated", UNRELATED, approval_id="appr-2")
check("unrelated change rejected target_not_fixed, visible, not promoted",
      unrel.decision == "rejected" and unrel.reason == "target_not_fixed"
      and not unrel.promotable and unrel in ev.records)

calls_before = CALLS["n"]
out = ev.evaluate_candidate("rev-outside", OUTSIDE, approval_id="appr-3")
check("outside-fixture change rejected before execution",
      out.decision == "rejected"
      and out.reason.startswith("change_outside_fixture")
      and CALLS["n"] == calls_before and not out.promotable)

weak = ev.evaluate_candidate("rev-weak", FIXED, approval_id="appr-4",
                             criteria_digest="0" * 64)
check("weakened/changed criteria rejected",
      weak.decision == "rejected" and weak.reason == "criteria_changed")

same = ev.evaluate_candidate("rev-same", dict(BASE), approval_id="appr-5")
check("unchanged bytes rejected, not called an upgrade",
      same.decision == "rejected"
      and same.reason == "unchanged_outcome_not_upgrade")

noappr = ev.evaluate_candidate("rev-noappr", FIXED, approval_id=None)
check("unapproved change rejected",
      noappr.decision == "rejected" and noappr.reason == "not_approved")

replay = ev.evaluate_candidate("rev-fixed", FIXED, approval_id="appr-1")
check("candidate replay returns stored record, ledger unchanged",
      replay is after)

d = ev.as_dict()
check("ledger: only rev-fixed promotable, no deployment claim",
      d["promotable_revisions"] == ["rev-fixed"]
      and d["deployment_claim"] is False
      and [r["kind"] for r in d["records"]].count("before") == 1)

passed = sum(1 for _, ok in checks if ok)
print(f"UTP-175 PROBE {passed}/{len(checks)}")
sys.exit(0 if passed == len(checks) else 1)
