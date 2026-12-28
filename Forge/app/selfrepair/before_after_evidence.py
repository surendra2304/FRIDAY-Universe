"""UTP-175: before-and-after evidence for one approved fixture change.

An observable-change claim is only evidence when the failing baseline
was actually measured first, the candidate change stayed inside the
declared fixture project, and the same immutable known-answer criteria
were rerun afterwards.  This ledger records the baseline ("before")
result and each candidate ("after") result as separately attributable
records -- revision, per-file source digests, exact input, observed
output, expected output -- and promotes only a candidate that fixes
the target while keeping every positive and negative control green.
A rejected candidate (unrelated change, outside-fixture change,
weakened criteria, unchanged bytes, missing approval, unobserved
baseline) stays visible in the ledger without promotion.  Pure
stdlib; the runner is caller-supplied, receives a copy of the file
mapping, and is expected to be non-networked: no real codebase,
deployment, external effect or automatic repository edit happens here.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Callable, Mapping, Optional

# Runner: (files copy, exact input) -> observed output (JSON-ish).
Runner = Callable[[dict, object], object]


def _digest(content) -> str:
    if isinstance(content, str):
        content = content.encode("utf-8")
    return hashlib.sha256(content).hexdigest()


def _norm(path: str) -> str:
    p = str(path).replace("\\", "/").strip()
    while p.startswith("./"):
        p = p[2:]
    return p


@dataclass(frozen=True)
class ControlCase:
    case_id: str
    kind: str  # target | positive | negative
    input: object
    expected: object


@dataclass(frozen=True)
class FixtureProject:
    name: str
    baseline_revision: str
    baseline_files: Mapping[str, object]
    allowed_paths: tuple  # exact paths or "dir/" prefixes inside fixture
    cases: tuple  # of ControlCase; exactly one target

    def __post_init__(self):
        kinds = [c.kind for c in self.cases]
        if kinds.count("target") != 1:
            raise ValueError("exactly one target case required")
        if "positive" not in kinds or "negative" not in kinds:
            raise ValueError("positive and negative controls required")

    @property
    def criteria_digest(self) -> str:
        payload = json.dumps(
            [{"id": c.case_id, "kind": c.kind, "input": c.input,
              "expected": c.expected} for c in self.cases],
            sort_keys=True, default=str)
        return _digest(payload)

    def digests(self, files) -> dict:
        return {_norm(p): _digest(c) for p, c in sorted(files.items())}

    def combined_digest(self, files) -> str:
        return _digest(json.dumps(self.digests(files), sort_keys=True))

    def _allowed(self, path: str) -> bool:
        for a in self.allowed_paths:
            a = _norm(a)
            if a.endswith("/") and path.startswith(a):
                return True
            if path == a:
                return True
        return False


@dataclass
class EvidenceRecord:
    sequence: int
    kind: str  # before | after | rejected
    revision: str
    decision: str
    reason: str
    source_digests: dict
    combined_digest: str
    criteria_digest: str
    results: list = field(default_factory=list)  # per-case dicts
    changed_paths: list = field(default_factory=list)
    approval_id: Optional[str] = None
    promotable: bool = False

    def as_dict(self) -> dict:
        return {
            "sequence": self.sequence, "kind": self.kind,
            "revision": self.revision, "decision": self.decision,
            "reason": self.reason, "source_digests": self.source_digests,
            "combined_digest": self.combined_digest,
            "criteria_digest": self.criteria_digest,
            "results": self.results,
            "changed_paths": list(self.changed_paths),
            "approval_id": self.approval_id,
            "promotable": self.promotable,
        }


class BeforeAfterEvidence:
    """Append-only before/after ledger for one fixture project."""

    def __init__(self, project: FixtureProject, runner: Runner):
        self.project = project
        self.runner = runner
        self.records: list = []
        self._before: Optional[EvidenceRecord] = None
        self._by_candidate: dict = {}

    def _run_cases(self, files) -> list:
        results = []
        for case in self.project.cases:
            observed = self.runner(dict(files), case.input)
            results.append({
                "case_id": case.case_id, "kind": case.kind,
                "input": case.input, "expected": case.expected,
                "observed": observed, "passed": observed == case.expected,
            })
        return results

    def _append(self, record: EvidenceRecord) -> EvidenceRecord:
        record.sequence = len(self.records) + 1
        self.records.append(record)
        return record

    def record_baseline(self) -> EvidenceRecord:
        """Measure the pinned baseline. Idempotent: replay returns the
        stored before-record unchanged."""
        if self._before is not None:
            return self._before
        files = {_norm(p): c for p, c in self.project.baseline_files.items()}
        results = self._run_cases(files)
        target = next(r for r in results if r["kind"] == "target")
        decision = ("baseline_observed_target_failing" if not target["passed"]
                    else "baseline_observed_target_passing")
        self._before = self._append(EvidenceRecord(
            sequence=0, kind="before",
            revision=self.project.baseline_revision,
            decision=decision,
            reason=("target behavior failing on pinned baseline"
                    if not target["passed"] else
                    "target already passes; no upgrade can be claimed"),
            source_digests=self.project.digests(files),
            combined_digest=self.project.combined_digest(files),
            criteria_digest=self.project.criteria_digest,
            results=results))
        return self._before

    def evaluate_candidate(self, candidate_revision: str,
                           candidate_files: Mapping,
                           approval_id: Optional[str],
                           criteria_digest: Optional[str] = None
                           ) -> EvidenceRecord:
        files = {_norm(p): c for p, c in candidate_files.items()}
        key = (candidate_revision, self.project.combined_digest(files))
        if key in self._by_candidate:
            return self._by_candidate[key]  # replay: stored record

        base_files = {_norm(p): c
                      for p, c in self.project.baseline_files.items()}
        changed = sorted(
            p for p in set(base_files) | set(files)
            if base_files.get(p) != files.get(p))

        def reject(reason: str, cache: bool = True) -> EvidenceRecord:
            rec = self._append(EvidenceRecord(
                sequence=0, kind="rejected", revision=candidate_revision,
                decision="rejected", reason=reason,
                source_digests=self.project.digests(files),
                combined_digest=self.project.combined_digest(files),
                criteria_digest=self.project.criteria_digest,
                changed_paths=changed, approval_id=approval_id,
                promotable=False))
            if cache:
                self._by_candidate[key] = rec
            return rec

        # Gates run before the candidate is ever executed.  The
        # baseline gate is not cached: once the baseline is observed
        # the same candidate must be evaluable for real.
        if self._before is None:
            return reject("baseline_not_observed", cache=False)
        if not approval_id:
            return reject("not_approved")
        if (criteria_digest is not None
                and criteria_digest != self.project.criteria_digest):
            return reject("criteria_changed")
        outside = [p for p in changed if not self.project._allowed(p)]
        if outside:
            return reject("change_outside_fixture:" + ",".join(outside))
        if not changed:
            return reject("unchanged_outcome_not_upgrade")
        if self._before.decision != "baseline_observed_target_failing":
            return reject("baseline_target_not_failing")

        results = self._run_cases(files)
        target = next(r for r in results if r["kind"] == "target")
        controls = [r for r in results if r["kind"] != "target"]
        if not target["passed"]:
            decision, reason, promotable = (
                "rejected", "target_not_fixed", False)
        elif not all(r["passed"] for r in controls):
            decision, reason, promotable = (
                "rejected", "control_regression", False)
        else:
            decision, reason, promotable = (
                "candidate_verified",
                "target fixed, all controls green, criteria unchanged",
                True)
        rec = self._append(EvidenceRecord(
            sequence=0,
            kind="after" if promotable else "rejected",
            revision=candidate_revision, decision=decision, reason=reason,
            source_digests=self.project.digests(files),
            combined_digest=self.project.combined_digest(files),
            criteria_digest=self.project.criteria_digest,
            results=results, changed_paths=changed,
            approval_id=approval_id, promotable=promotable))
        self._by_candidate[key] = rec
        return rec

    def as_dict(self) -> dict:
        return {
            "project": self.project.name,
            "baseline_revision": self.project.baseline_revision,
            "criteria_digest": self.project.criteria_digest,
            "records": [r.as_dict() for r in self.records],
            "promotable_revisions": [
                r.revision for r in self.records if r.promotable],
            "deployment_claim": False,
        }
