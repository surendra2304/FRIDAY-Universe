#!/usr/bin/env python3
"""Tests for scripts/validate_collaboration.py (TASK-REL-069).

Standalone runner -- no pytest dependency. Run from the repository root:

    python3 scripts/tests/test_validate_collaboration.py

Each case builds a scratch copy of the live registry files in a temp
directory and runs the real validator against it, so the fixtures are
the real board/roster/ownership files plus one deliberate break.

Cases:
  A. Pristine registry -> VALID, exit 0.
  B. Duplicate ``evidence:`` key in one board record -> INVALID, exit 1.
  C. Duplicate (non-evidence) key in TEAM_ROSTER.yaml -> INVALID, exit 1.
  D. Duplicate (non-evidence) key in FILE_OWNERSHIP.yaml -> INVALID, exit 1.
  E. Evidence-count diff, in-process: a parse whose per-record evidence
     count differs from the raw text fails even with duplicate-key
     detection bypassed (defence in depth).
  F. MERGED-with-null-pr (TASK-REL-087): flipping the TASK-REL-087 record
     to MERGED while its ``pr`` stays null fails, exit 1. The record is
     synthesised by the fixture (see ``ensure_rel087_record``): the
     2026-11-27 board shrink archived REL-087 off the live board.
  G. MERGED-with-unmerged-pr (TASK-REL-087): flipping it to MERGED citing
     PR 999999, with a merged-PR list built from every PR the live board
     cites, fails -- the cited PR is not in the merged set.
  H. Positive control: the same flip citing a PR drawn from the
     merged-PR list (``live_merged_prs``) passes, exit 0. The old
     hard-coded PR 1372 is cited 0x on the shrunk live board.
  I. VERIFIED without evidence_keys (TASK-REL-107): a terminal record
     created/updated on the gate's effective date (2026-11-28) with no
     ``evidence_keys`` mapping fails, exit 1.
  J. New record without live_proof_route (TASK-REL-107): a record
     created on the effective date with no ``live_proof_route`` fails,
     exit 1.
  K. Positive control: the same record VERIFIED with all five evidence
     keys and a live_proof_route (and a cited merged PR) passes, exit 0.
  L. Grandfathering: the same record VERIFIED but dated 2026-11-27
     (before the effective date), with neither new field, passes --
     the gates do not reach back before they land.
  M. CLOSED without evidence_keys (TASK-REL-133): the other terminal
     state is gated too -- CLOSED on the effective date with no
     ``evidence_keys`` fails, exit 1.
  N. VERIFIED with one whitespace-only evidence key (TASK-REL-133):
     all five keys present but ``live_probe_output`` blank fails --
     presence without content is not evidence.
  O. New record, ``created_at: null``, ``updated_at`` on the effective
     date, no live_proof_route (TASK-REL-133): omitting ``created_at``
     no longer evades gate 2 when the record is newly touched.
  P. New record with a whitespace-only live_proof_route
     (TASK-REL-133): a blank route fails gate 2.
  Q. Passing fixture board (TASK-P9-03): the checked-in
     board_evidence_gate_pass.yaml board, run through the full validator
     in a scratch registry tree, reports VALID, exit 0.
  R. Failing fixture board, gate 1 (TASK-P9-03): the checked-in
     board_evidence_gate_fail_gate1.yaml board fails, exit 1, with the
     gate-1 error naming exactly the VERIFIED record without
     evidence_keys.
  S. Failing fixture board, gate 2 (TASK-P9-03): the checked-in
     board_evidence_gate_fail_gate2.yaml board fails, exit 1, with the
     gate-2 error naming exactly the new record without
     live_proof_route.
  T. In-process per-gate proof (TASK-P9-03): the two gate functions
     called directly on the loaded fixture boards — the passing board
     raises neither, the gate-1 board raises only gate 1, the gate-2
     board raises only gate 2. Same gates as Q/R/S, without the rest
     of the registry in the way.
  U. Bad flip (TASK-P22-535 canary 1/2): the fixture record CLAIMED
     with pre-effective dates in the base board flips to VERIFIED in
     the head board, dates untouched, no evidence_keys — the
     date-scoped snapshot gates stay silent, only the diff-aware flip
     gate fires, exit 1.
  V. Good flip (TASK-P22-535 canary 2/2): the same flip with all five
     evidence keys passes, exit 0 — the flip gate accepts a good flip.
  W. New undated record without live_proof_route (TASK-P22-535): the
     record is absent from the base board and carries both dates null
     — the snapshot gates stay silent, the flip gate's new-record half
     fires, exit 1.
  X. New undated record with a live_proof_route (TASK-P22-535):
     same as W with a route — passes, exit 0.
  Y. Pristine board, base == head (TASK-P22-535): the live board
     stays VALID under the flip gate — the 133 terminal records
     without all five keys are untouched, so nothing is named.
  Z. In-process flip-gate proof (TASK-P22-535): the flip-gate
     function called directly on small boards — bad flip raises,
     good flip passes, new record without a route raises, untouched
     legacy terminal record passes.
"""

from __future__ import annotations

import importlib.util
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
VALIDATOR = ROOT / "scripts" / "validate_collaboration.py"

REGISTRY_FILES = (
    "docs/MASTER_PLAN.md",
    "docs/handoff.md",
    "docs/ARCHITECTURE_AS_BUILT.md",
    "docs/collaboration/README.md",
    "docs/collaboration/TEAM_ROSTER.yaml",
    "docs/collaboration/WORK_BOARD.yaml",
    "docs/collaboration/FILE_OWNERSHIP.yaml",
    "docs/collaboration/ACTIVITY_LOG.md",
    "docs/collaboration/DECISIONS.md",
    "docs/collaboration/HANDOFFS.md",
    "docs/collaboration/TASK_TEMPLATE.yaml",
    "docs/collaboration/HANDOFF_TEMPLATE.md",
)


def build_tree(tmp: Path) -> Path:
    """Copy the live registry files into a scratch repo-shaped tree."""
    for rel in REGISTRY_FILES:
        src = ROOT / rel
        dst = tmp / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    validator_dst = tmp / "scripts" / "validate_collaboration.py"
    validator_dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(VALIDATOR, validator_dst)
    return tmp


def run_validator(tree: Path, args: tuple[str, ...] = ()) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "scripts/validate_collaboration.py", *args],
        cwd=tree,
        capture_output=True,
        text=True,
        timeout=300,
    )


def ensure_rel087_record(board_path: Path) -> None:
    """Insert a synthetic TASK-REL-087 record if the live board lacks one.

    The 2026-11-27 board shrink archived REL-087 (and REL-069) off the
    live board, so cases F/G/H synthesise the record in the fixture:
    created 2026-11-23, CLAIMED, pr null, no owner -- the REL-087 rule
    applies to it either way. It is inserted before the
    ``task_id_warnings:`` key, i.e. at the end of the ``tasks:`` list,
    and carries every field the validator requires (title, next_action,
    files) so the pristine-board checks still pass with it present.
    """
    text = board_path.read_text(encoding="utf-8")
    if "  - id: TASK-REL-087\n" in text:
        return
    marker = "\ntask_id_warnings:\n"
    assert text.count(marker) == 1, "task_id_warnings key not found exactly once"
    record = (
        "  - id: TASK-REL-087\n"
        "    title: \"Fixture record for TASK-REL-069 validator tests (synthesised: archived off the live board by the 2026-11-27 shrink)\"\n"
        "    status: CLAIMED\n"
        "    owner: null\n"
        "    branch: null\n"
        "    pr: null\n"
        "    contributors: []\n"
        "    priority: P2\n"
        "    created_at: \"2026-11-23T00:00:00+05:30\"\n"
        "    updated_at: \"2026-11-23T00:00:00+05:30\"\n"
        "    evidence: []\n"
        "    blockers: []\n"
        "    next_action: \"Fixture record for the validator regression tests; not a real task.\"\n"
        "    files: []\n"
    )
    board_path.write_text(text.replace(marker, "\n" + record + "task_id_warnings:\n", 1), encoding="utf-8")


def set_rel087_merged(board_path: Path, pr: str | None) -> None:
    """Flip the TASK-REL-087 record to MERGED with the given ``pr`` line.

    Anchored on the record's own segment so edits to other records do not
    move it. The status and ``pr`` lines are replaced whatever they
    currently say. ``pr=None`` forces ``pr: null`` (case F); otherwise the
    record cites that PR number (cases G/H). The record was created
    2026-11-23, so the REL-087 rule applies to it either way.
    """
    ensure_rel087_record(board_path)
    text = board_path.read_text(encoding="utf-8")
    start = text.index("  - id: TASK-REL-087\n")
    next_record = text.find("\n  - id: ", start + 1)
    end = len(text) if next_record == -1 else next_record + 1
    segment = text[start:end]
    status_match = re.search(r"^    status: \w+\n", segment, re.M)
    assert status_match is not None, "REL-087 status line not found"
    segment = (
        segment[: status_match.start()]
        + "    status: MERGED\n"
        + segment[status_match.end() :]
    )
    pr_match = re.search(r"^    pr: .*\n", segment, re.M)
    assert pr_match is not None, "REL-087 pr line not found"
    new_pr = "null" if pr is None else pr
    segment = (
        segment[: pr_match.start()]
        + f"    pr: {new_pr}\n"
        + segment[pr_match.end() :]
    )
    board_path.write_text(text[:start] + segment + text[end:], encoding="utf-8")


def live_merged_prs(tree: Path) -> set[int]:
    """Every PR number the live board's in-scope post-merge records cite.

    Reuses the validator's own scope rule, so the fixture set is exactly
    "the PRs the board already treats as merged" -- the only bad citation
    in cases G/H is the injected one.
    """
    module = load_validator_module(tree)
    board = yaml.safe_load((tree / "docs/collaboration/WORK_BOARD.yaml").read_text(encoding="utf-8"))
    cited: set[int] = set()
    for task in board.get("tasks", []):
        if not isinstance(task, dict):
            continue
        if task.get("status") not in module.POST_MERGE_STATES:
            continue
        created = module._record_date(task.get("created_at"))
        updated = module._record_date(task.get("updated_at"))
        in_scope = (
            created is not None and created >= module.MERGED_PR_RULE_EFFECTIVE
        ) or (updated is not None and updated >= module.MERGED_PR_RULE_EFFECTIVE)
        if not in_scope:
            continue
        pr = task.get("pr")
        if isinstance(pr, int) and not isinstance(pr, bool) and pr > 0:
            cited.add(pr)
    return cited


def inject_duplicate_evidence_key(board_path: Path) -> None:
    """Add a second ``evidence:`` block to the TASK-INTENT-001 record.

    Mirrors the PR #1241 defect: the plain parse keeps only the second
    block and drops the real evidence while reporting VALID. The
    injection is anchored on the record's own ``blockers:`` line so it
    survives edits to the record's other fields. TASK-INTENT-001 is the
    first record on the live board with exactly one ``evidence:`` block
    and one ``blockers: []`` line (verified against the 2026-11-27 shrunk
    board); the old TASK-REL-069 anchor was archived off the live board
    by that shrink.
    """
    text = board_path.read_text(encoding="utf-8")
    start = text.index("  - id: TASK-INTENT-001\n")
    next_record = text.find("\n  - id: ", start + 1)
    end = len(text) if next_record == -1 else next_record + 1
    segment = text[start:end]
    assert segment.count("    blockers: []\n") == 1, "INTENT-001 blockers line not found"
    duplicate = (
        "    evidence:\n"
        "    - 'DUPLICATE-KEY FIXTURE - this line must never survive a parse silently'\n"
    )
    segment = segment.replace("    blockers: []\n", duplicate + "    blockers: []\n", 1)
    board_path.write_text(text[:start] + segment + text[end:], encoding="utf-8")


def inject_duplicate_key(path: Path, anchor_line: str, duplicate_line: str) -> None:
    """Insert a duplicate mapping key directly after its first occurrence."""
    text = path.read_text(encoding="utf-8")
    assert text.count(anchor_line) >= 1, f"anchor not found in {path.name}: {anchor_line!r}"
    path.write_text(text.replace(anchor_line, anchor_line + duplicate_line, 1), encoding="utf-8")


def ensure_rel107_fixture(board_path: Path) -> None:
    """Insert a synthetic TASK-REL-107-FIXTURE record if absent.

    Created/updated 2026-11-28, i.e. on the REL-107 effective date, so
    both gates apply to it: gate 1 when its status is terminal, gate 2
    always (it is a new record). It is inserted before the
    ``task_id_warnings:`` key, i.e. at the end of the ``tasks:`` list,
    and carries every field the validator requires (title, next_action,
    files) so the pristine-board checks still pass with it present. The
    record starts CLAIMED with neither new field, so cases I/J fail on
    the missing field and case K passes once both are added.
    """
    text = board_path.read_text(encoding="utf-8")
    if "  - id: TASK-REL-107-FIXTURE\n" in text:
        return
    marker = "\ntask_id_warnings:\n"
    assert text.count(marker) == 1, "task_id_warnings key not found exactly once"
    record = (
        "  - id: TASK-REL-107-FIXTURE\n"
        "    title: \"Fixture record for TASK-REL-107 validator tests (synthesised)\"\n"
        "    status: CLAIMED\n"
        "    owner: null\n"
        "    branch: null\n"
        "    pr: null\n"
        "    contributors: []\n"
        "    priority: P2\n"
        "    created_at: \"2026-11-28T00:00:00+05:30\"\n"
        "    updated_at: \"2026-11-28T00:00:00+05:30\"\n"
        "    evidence: []\n"
        "    blockers: []\n"
        "    next_action: \"Fixture record for the validator regression tests; not a real task.\"\n"
        "    files: []\n"
    )
    board_path.write_text(text.replace(marker, "\n" + record + "task_id_warnings:\n", 1), encoding="utf-8")


def set_rel107_fixture(
    board_path: Path,
    *,
    status: str | None = None,
    created: str | None = None,
    updated: str | None = None,
    pr: str | None = None,
    evidence_keys: dict[str, str] | None = None,
    live_proof_route: str | None = None,
) -> None:
    """Mutate the TASK-REL-107-FIXTURE record in place.

    Anchored on the record's own segment so edits to other records do
    not move it. ``evidence_keys`` (a mapping) and ``live_proof_route``
    (a string) are inserted after the record's ``pr:`` line when given;
    the inserted fixture record carries neither, so each case adds only
    what it needs. ``pr`` cites a PR number when given (cases I/K/L
    cite a merged PR so the REL-087 check does not fire first and mask
    the gate under test). Dates are written verbatim; case L rewinds
    both to 2026-11-27 to prove the grandfathering.
    """
    ensure_rel107_fixture(board_path)
    text = board_path.read_text(encoding="utf-8")
    start = text.index("  - id: TASK-REL-107-FIXTURE\n")
    next_record = text.find("\n  - id: ", start + 1)
    end = len(text) if next_record == -1 else next_record + 1
    segment = text[start:end]
    if status is not None:
        status_match = re.search(r"^    status: \w+\n", segment, re.M)
        assert status_match is not None, "REL-107-FIXTURE status line not found"
        segment = (
            segment[: status_match.start()]
            + f"    status: {status}\n"
            + segment[status_match.end() :]
        )
    for field, value in (("created_at", created), ("updated_at", updated)):
        if value is not None:
            date_match = re.search(rf"^    {field}: .*\n", segment, re.M)
            assert date_match is not None, f"REL-107-FIXTURE {field} line not found"
            # TASK-REL-133: the literal string "null" writes a YAML null
            # date (case O); anything else is a quoted date string.
            rendered = "null" if value == "null" else f'"{value}"'
            segment = (
                segment[: date_match.start()]
                + f"    {field}: {rendered}\n"
                + segment[date_match.end() :]
            )
    if pr is not None:
        pr_match = re.search(r"^    pr: .*\n", segment, re.M)
        assert pr_match is not None, "REL-107-FIXTURE pr line not found"
        segment = (
            segment[: pr_match.start()]
            + f"    pr: {pr}\n"
            + segment[pr_match.end() :]
        )
    if evidence_keys is not None:
        lines = "".join(f'      {key}: "{value}"\n' for key, value in evidence_keys.items())
        block = "    evidence_keys:\n" + lines
        pr_match = re.search(r"^    pr: .*\n", segment, re.M)
        assert pr_match is not None, "REL-107-FIXTURE pr line not found"
        segment = segment[: pr_match.end()] + block + segment[pr_match.end() :]
    if live_proof_route is not None:
        pr_match = re.search(r"^    pr: .*\n", segment, re.M)
        assert pr_match is not None, "REL-107-FIXTURE pr line not found"
        segment = (
            segment[: pr_match.end()]
            + f'    live_proof_route: "{live_proof_route}"\n'
            + segment[pr_match.end() :]
        )
    board_path.write_text(text[:start] + segment + text[end:], encoding="utf-8")


def load_validator_module(tree: Path):
    spec = importlib.util.spec_from_file_location(
        "validate_collaboration_under_test",
        tree / "scripts" / "validate_collaboration.py",
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# TASK-P9-03: checked-in fixture boards for the evidence gates. Unlike
# cases I-P (which mutate a scratch copy of the live board), these are
# standalone boards a reviewer can run the validator against directly.
FIXTURES_DIR = ROOT / "scripts" / "tests" / "fixtures"
# The fixture boards cite PR 2124 (TASK-REL-107, genuinely merged), so the
# merged-PR list for the fixture runs is exactly that one number.
FIXTURE_MERGED_PRS = {2124}


def load_fixture_board(name: str) -> dict:
    """Load a P9-03 fixture board from the repo (not the scratch tree)."""
    path = FIXTURES_DIR / name
    assert path.is_file(), f"fixture board missing: {path}"
    board = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(board, dict) and isinstance(board.get("tasks"), list)
    return board


def run_validator_on_fixture(
    tree: Path, fixture: str
) -> subprocess.CompletedProcess:
    """Replace the scratch tree's board with a fixture board and validate.

    The fixture is copied over the tree's WORK_BOARD.yaml; the validator
    then runs exactly as CI runs it (with the merged-PR list the fixture
    cites). Returns the completed process so the caller asserts on the
    exit code and the exact error text.
    """
    fixture_path = FIXTURES_DIR / fixture
    assert fixture_path.is_file(), f"fixture board missing: {fixture_path}"
    shutil.copyfile(fixture_path, tree / "docs/collaboration/WORK_BOARD.yaml")
    prs_file = tree / "merged_prs.txt"
    prs_file.write_text(
        "\n".join(str(n) for n in sorted(FIXTURE_MERGED_PRS)) + "\n",
        encoding="utf-8",
    )
    return run_validator(tree, ("--merged-prs", "merged_prs.txt"))


def case_a_pristine() -> None:
    with tempfile.TemporaryDirectory(prefix="rel069-valid-") as tmp:
        result = run_validator(build_tree(Path(tmp)))
    assert result.returncode == 0, f"pristine registry must be VALID:\n{result.stderr}"
    assert "COLLABORATION REGISTRY VALID" in result.stdout
    print("A. pristine registry -> VALID (exit 0)")


def case_b_duplicate_evidence_key() -> None:
    with tempfile.TemporaryDirectory(prefix="rel069-dup-evidence-") as tmp:
        tree = build_tree(Path(tmp))
        inject_duplicate_evidence_key(tree / "docs/collaboration/WORK_BOARD.yaml")
        result = run_validator(tree)
    assert result.returncode == 1, f"duplicate evidence: key must FAIL:\n{result.stdout}"
    assert "duplicate key 'evidence'" in result.stderr, result.stderr
    print("B. duplicate evidence: key -> INVALID (exit 1):", result.stderr.strip().split(": ", 1)[-1][:120])


def case_c_duplicate_roster_key() -> None:
    with tempfile.TemporaryDirectory(prefix="rel069-dup-roster-") as tmp:
        tree = build_tree(Path(tmp))
        roster = tree / "docs/collaboration/TEAM_ROSTER.yaml"
        inject_duplicate_key(
            roster,
            '  - id: "human_surendra"\n',
            '    id: "human_surendra"\n',
        )
        result = run_validator(tree)
    assert result.returncode == 1, f"duplicate roster key must FAIL:\n{result.stdout}"
    assert "duplicate key 'id'" in result.stderr, result.stderr
    print("C. duplicate roster key -> INVALID (exit 1)")


def case_d_duplicate_ownership_key() -> None:
    with tempfile.TemporaryDirectory(prefix="rel069-dup-ownership-") as tmp:
        tree = build_tree(Path(tmp))
        ownership = tree / "docs/collaboration/FILE_OWNERSHIP.yaml"
        inject_duplicate_key(
            ownership,
            "  - path: FRIDAY/ui/components/VoiceCall.tsx\n",
            "    path: FRIDAY/ui/components/VoiceCall.tsx\n",
        )
        result = run_validator(tree)
    assert result.returncode == 1, f"duplicate ownership key must FAIL:\n{result.stdout}"
    assert "duplicate key 'path'" in result.stderr, result.stderr
    print("D. duplicate ownership key -> INVALID (exit 1)")


def case_e_evidence_count_diff() -> None:
    """Diff check alone: raw text 3 evidence items, parsed board 1."""
    with tempfile.TemporaryDirectory(prefix="rel069-diff-") as tmp:
        tree = build_tree(Path(tmp))
        module = load_validator_module(tree)
        board_text = (
            "tasks:\n"
            "  - id: TASK-FIXTURE\n"
            "    evidence:\n"
            "    - 'first block, item one'\n"
            "    - 'first block, item two'\n"
            "    evidence:\n"
            "    - 'second block, item three'\n"
        )
        board_path = tree / "fixture-board.yaml"
        board_path.write_text(board_text, encoding="utf-8")
        parsed = yaml.safe_load(board_text)  # plain parse: keeps only the last block
        assert len(parsed["tasks"][0]["evidence"]) == 1
        try:
            module.check_board_evidence_counts(board_path, parsed)
        except module.RegistryValidationError as exc:
            assert "TASK-FIXTURE" in str(exc) and "3 evidence items" in str(exc), str(exc)
            print("E. evidence-count diff (3 raw vs 1 parsed) -> INVALID:", str(exc)[:120])
            return
        raise AssertionError("evidence-count diff missed the mismatch")


def case_f_merged_null_pr() -> None:
    with tempfile.TemporaryDirectory(prefix="rel087-null-pr-") as tmp:
        tree = build_tree(Path(tmp))
        set_rel087_merged(tree / "docs/collaboration/WORK_BOARD.yaml", None)
        result = run_validator(tree)
    assert result.returncode == 1, f"MERGED-with-null-pr must FAIL:\n{result.stdout}"
    assert "TASK-REL-087" in result.stderr and "null/invalid pr citation" in result.stderr, result.stderr
    print("F. MERGED-with-null-pr -> INVALID (exit 1):", result.stderr.strip().split(": ", 1)[-1][:120])


def case_g_merged_unmerged_pr() -> None:
    with tempfile.TemporaryDirectory(prefix="rel087-unmerged-pr-") as tmp:
        tree = build_tree(Path(tmp))
        merged = live_merged_prs(tree)  # pristine board, before the mutation
        assert 999999 not in merged
        set_rel087_merged(tree / "docs/collaboration/WORK_BOARD.yaml", "999999")
        prs_file = tree / "merged_prs.txt"
        prs_file.write_text("\n".join(str(n) for n in sorted(merged)) + "\n", encoding="utf-8")
        result = run_validator(tree, ("--merged-prs", "merged_prs.txt"))
    assert result.returncode == 1, f"MERGED-with-unmerged-pr must FAIL:\n{result.stdout}"
    assert "TASK-REL-087" in result.stderr and "not in the merged-PR list" in result.stderr, result.stderr
    print("G. MERGED citing unmerged PR 999999 -> INVALID (exit 1):", result.stderr.strip().split(": ", 1)[-1][:120])


def case_h_merged_cited_pr_ok() -> None:
    with tempfile.TemporaryDirectory(prefix="rel087-merged-pr-ok-") as tmp:
        tree = build_tree(Path(tmp))
        merged = live_merged_prs(tree)  # pristine board, before the mutation
        assert merged, "live board cites no merged PRs"
        good_pr = sorted(merged)[0]
        set_rel087_merged(tree / "docs/collaboration/WORK_BOARD.yaml", str(good_pr))
        prs_file = tree / "merged_prs.txt"
        prs_file.write_text("\n".join(str(n) for n in sorted(merged)) + "\n", encoding="utf-8")
        result = run_validator(tree, ("--merged-prs", "merged_prs.txt"))
    assert result.returncode == 0, f"MERGED citing a merged PR must be VALID:\n{result.stderr}"
    assert "COLLABORATION REGISTRY VALID" in result.stdout
    assert "verified against" in result.stdout and "merged PRs" in result.stdout, result.stdout
    print(f"H. MERGED citing merged PR {good_pr} -> VALID (exit 0)")


def case_i_terminal_without_evidence_keys() -> None:
    with tempfile.TemporaryDirectory(prefix="rel107-no-keys-") as tmp:
        tree = build_tree(Path(tmp))
        merged = live_merged_prs(tree)  # pristine board, before the mutation
        good_pr = sorted(merged)[0]
        set_rel107_fixture(
            tree / "docs/collaboration/WORK_BOARD.yaml",
            status="VERIFIED",
            pr=str(good_pr),
            live_proof_route="validator run against the REL-107 fixture",
        )
        prs_file = tree / "merged_prs.txt"
        prs_file.write_text("\n".join(str(n) for n in sorted(merged)) + "\n", encoding="utf-8")
        result = run_validator(tree, ("--merged-prs", "merged_prs.txt"))
    assert result.returncode == 1, f"VERIFIED-without-evidence-keys must FAIL:\n{result.stdout}"
    assert "TASK-REL-107-FIXTURE" in result.stderr and "evidence keys" in result.stderr, result.stderr
    print("I. VERIFIED without evidence_keys -> INVALID (exit 1):", result.stderr.strip().split(": ", 1)[-1][:120])


def case_j_new_record_without_live_proof_route() -> None:
    with tempfile.TemporaryDirectory(prefix="rel107-no-route-") as tmp:
        tree = build_tree(Path(tmp))
        ensure_rel107_fixture(tree / "docs/collaboration/WORK_BOARD.yaml")
        result = run_validator(tree)
    assert result.returncode == 1, f"new-record-without-live_proof_route must FAIL:\n{result.stdout}"
    assert "TASK-REL-107-FIXTURE" in result.stderr and "live_proof_route" in result.stderr, result.stderr
    print("J. new record without live_proof_route -> INVALID (exit 1):", result.stderr.strip().split(": ", 1)[-1][:120])


def case_k_terminal_with_all_keys_and_route() -> None:
    with tempfile.TemporaryDirectory(prefix="rel107-gates-ok-") as tmp:
        tree = build_tree(Path(tmp))
        merged = live_merged_prs(tree)  # pristine board, before the mutation
        good_pr = sorted(merged)[0]
        set_rel107_fixture(
            tree / "docs/collaboration/WORK_BOARD.yaml",
            status="VERIFIED",
            pr=str(good_pr),
            evidence_keys={
                "diff": "https://github.com/surendra2304/FRIDAY-Universe/pull/2093/files",
                "ci_link": "https://github.com/surendra2304/FRIDAY-Universe/actions/runs/1",
                "deploy_proof": "deployed on main cb3a9c6d",
                "live_probe_output": "validator run: fixture fails both gates, passes after fix",
                "non_author_verdict": "Muse TP6 VERIFIED review 6086258484",
            },
            live_proof_route="validator run against the REL-107 fixture",
        )
        prs_file = tree / "merged_prs.txt"
        prs_file.write_text("\n".join(str(n) for n in sorted(merged)) + "\n", encoding="utf-8")
        result = run_validator(tree, ("--merged-prs", "merged_prs.txt"))
    assert result.returncode == 0, f"VERIFIED with all five keys + route must be VALID:\n{result.stderr}"
    assert "COLLABORATION REGISTRY VALID" in result.stdout
    assert "Evidence gate (TASK-REL-107)" in result.stdout, result.stdout
    print("K. VERIFIED with all five evidence keys + live_proof_route -> VALID (exit 0)")


def case_l_grandfathered_before_effective_date() -> None:
    with tempfile.TemporaryDirectory(prefix="rel107-grandfather-") as tmp:
        tree = build_tree(Path(tmp))
        merged = live_merged_prs(tree)  # pristine board, before the mutation
        good_pr = sorted(merged)[0]
        set_rel107_fixture(
            tree / "docs/collaboration/WORK_BOARD.yaml",
            status="VERIFIED",
            created="2026-11-27T00:00:00+05:30",
            updated="2026-11-27T00:00:00+05:30",
            pr=str(good_pr),
        )
        prs_file = tree / "merged_prs.txt"
        prs_file.write_text("\n".join(str(n) for n in sorted(merged)) + "\n", encoding="utf-8")
        result = run_validator(tree, ("--merged-prs", "merged_prs.txt"))
    assert result.returncode == 0, f"pre-effective-date VERIFIED must be VALID:\n{result.stderr}"
    assert "COLLABORATION REGISTRY VALID" in result.stdout
    print("L. VERIFIED dated 2026-11-27, no new fields -> VALID (grandfathered, exit 0)")


def case_m_closed_without_evidence_keys() -> None:
    with tempfile.TemporaryDirectory(prefix="rel133-closed-no-keys-") as tmp:
        tree = build_tree(Path(tmp))
        set_rel107_fixture(
            tree / "docs/collaboration/WORK_BOARD.yaml",
            status="CLOSED",
            live_proof_route="validator run against the REL-133 fixture",
        )
        result = run_validator(tree)
    assert result.returncode == 1, f"CLOSED-without-evidence-keys must FAIL:\n{result.stdout}"
    assert "TASK-REL-107-FIXTURE" in result.stderr and "status CLOSED" in result.stderr, result.stderr
    print("M. CLOSED without evidence_keys -> INVALID (exit 1):", result.stderr.strip().split(": ", 1)[-1][:120])


def case_n_terminal_with_blank_evidence_key() -> None:
    with tempfile.TemporaryDirectory(prefix="rel133-blank-key-") as tmp:
        tree = build_tree(Path(tmp))
        merged = live_merged_prs(tree)  # pristine board, before the mutation
        good_pr = sorted(merged)[0]
        set_rel107_fixture(
            tree / "docs/collaboration/WORK_BOARD.yaml",
            status="VERIFIED",
            pr=str(good_pr),
            evidence_keys={
                "diff": "https://github.com/surendra2304/FRIDAY-Universe/pull/2093/files",
                "ci_link": "https://github.com/surendra2304/FRIDAY-Universe/actions/runs/1",
                "deploy_proof": "deployed on main cb3a9c6d",
                "live_probe_output": " ",
                "non_author_verdict": "Muse TP6 VERIFIED review 6086258484",
            },
            live_proof_route="validator run against the REL-133 fixture",
        )
        prs_file = tree / "merged_prs.txt"
        prs_file.write_text("\n".join(str(n) for n in sorted(merged)) + "\n", encoding="utf-8")
        result = run_validator(tree, ("--merged-prs", "merged_prs.txt"))
    assert result.returncode == 1, f"VERIFIED-with-blank-key must FAIL:\n{result.stdout}"
    assert "TASK-REL-107-FIXTURE" in result.stderr and "live_probe_output" in result.stderr, result.stderr
    print("N. VERIFIED with whitespace-only live_probe_output -> INVALID (exit 1):", result.stderr.strip().split(": ", 1)[-1][:120])


def case_o_undated_new_record_without_live_proof_route() -> None:
    with tempfile.TemporaryDirectory(prefix="rel133-undated-no-route-") as tmp:
        tree = build_tree(Path(tmp))
        set_rel107_fixture(
            tree / "docs/collaboration/WORK_BOARD.yaml",
            created="null",
        )
        result = run_validator(tree)
    assert result.returncode == 1, f"undated-new-record-without-route must FAIL:\n{result.stdout}"
    assert "TASK-REL-107-FIXTURE" in result.stderr and "created_at missing" in result.stderr, result.stderr
    print("O. created_at null + updated 2026-11-28, no live_proof_route -> INVALID (exit 1):", result.stderr.strip().split(": ", 1)[-1][:120])


def case_p_new_record_with_blank_live_proof_route() -> None:
    with tempfile.TemporaryDirectory(prefix="rel133-blank-route-") as tmp:
        tree = build_tree(Path(tmp))
        set_rel107_fixture(
            tree / "docs/collaboration/WORK_BOARD.yaml",
            live_proof_route="   ",
        )
        result = run_validator(tree)
    assert result.returncode == 1, f"new-record-with-blank-route must FAIL:\n{result.stdout}"
    assert "TASK-REL-107-FIXTURE" in result.stderr and "live_proof_route" in result.stderr, result.stderr
    print("P. new record with whitespace-only live_proof_route -> INVALID (exit 1):", result.stderr.strip().split(": ", 1)[-1][:120])


def case_q_passing_fixture_board() -> None:
    with tempfile.TemporaryDirectory(prefix="p9-03-pass-fixture-") as tmp:
        tree = build_tree(Path(tmp))
        result = run_validator_on_fixture(tree, "board_evidence_gate_pass.yaml")
    assert result.returncode == 0, f"passing fixture board must be VALID:\n{result.stderr}"
    assert "COLLABORATION REGISTRY VALID" in result.stdout
    assert "Task records: 4" in result.stdout, result.stdout
    print("Q. passing fixture board -> VALID (exit 0)")


def case_r_failing_fixture_board_gate1() -> None:
    with tempfile.TemporaryDirectory(prefix="p9-03-fail-gate1-") as tmp:
        tree = build_tree(Path(tmp))
        result = run_validator_on_fixture(tree, "board_evidence_gate_fail_gate1.yaml")
    assert result.returncode == 1, f"gate-1 failing fixture must FAIL:\n{result.stdout}"
    assert "TASK-P9-03-FAIL-G1" in result.stderr, result.stderr
    assert "without an evidence_keys mapping" in result.stderr, result.stderr
    # Exactly one record trips: the control record must not be named.
    assert "TASK-P9-03-FAIL-G1-CONTROL" not in result.stderr, result.stderr
    print("R. gate-1 failing fixture -> INVALID (exit 1):", result.stderr.strip().split(": ", 1)[-1][:120])


def case_s_failing_fixture_board_gate2() -> None:
    with tempfile.TemporaryDirectory(prefix="p9-03-fail-gate2-") as tmp:
        tree = build_tree(Path(tmp))
        result = run_validator_on_fixture(tree, "board_evidence_gate_fail_gate2.yaml")
    assert result.returncode == 1, f"gate-2 failing fixture must FAIL:\n{result.stdout}"
    assert "TASK-P9-03-FAIL-G2" in result.stderr, result.stderr
    assert "without a live_proof_route" in result.stderr, result.stderr
    # Exactly one record trips: the control record must not be named.
    assert "TASK-P9-03-FAIL-G2-CONTROL" not in result.stderr, result.stderr
    print("S. gate-2 failing fixture -> INVALID (exit 1):", result.stderr.strip().split(": ", 1)[-1][:120])


def case_t_gates_called_directly_on_fixtures() -> None:
    """Per-gate trip/pass without the rest of the registry in the way."""
    with tempfile.TemporaryDirectory(prefix="p9-03-direct-gates-") as tmp:
        tree = build_tree(Path(tmp))
        module = load_validator_module(tree)
        passing = load_fixture_board("board_evidence_gate_pass.yaml")
        fail_gate1 = load_fixture_board("board_evidence_gate_fail_gate1.yaml")
        fail_gate2 = load_fixture_board("board_evidence_gate_fail_gate2.yaml")
        # Passing board: neither gate raises.
        module.check_board_evidence_keys(passing)
        module.check_board_live_proof_route(passing)
        # Gate-1 board: gate 1 raises naming exactly the G1 record;
        # gate 2 does not fire on this board.
        try:
            module.check_board_evidence_keys(fail_gate1)
        except module.RegistryValidationError as exc:
            assert "TASK-P9-03-FAIL-G1" in str(exc), str(exc)
            assert "evidence keys" in str(exc), str(exc)
        else:
            raise AssertionError("gate 1 missed the VERIFIED record without evidence_keys")
        module.check_board_live_proof_route(fail_gate1)
        # Gate-2 board: gate 2 raises naming exactly the G2 record;
        # gate 1 does not fire on this board.
        module.check_board_evidence_keys(fail_gate2)
        try:
            module.check_board_live_proof_route(fail_gate2)
        except module.RegistryValidationError as exc:
            assert "TASK-P9-03-FAIL-G2" in str(exc), str(exc)
            assert "live_proof_route" in str(exc), str(exc)
        else:
            raise AssertionError("gate 2 missed the new record without live_proof_route")
    print("T. gates called directly: pass raises neither, fail-gate1 raises gate 1 only, fail-gate2 raises gate 2 only")


def snapshot_base_board(tree: Path) -> Path:
    """Copy the tree's current board aside as the base board.

    Cases U-Z diff the mutated head board against this snapshot, the
    way CI diffs a PR board against the base branch (TASK-P22-535).
    """
    base = tree / "base_board.yaml"
    shutil.copyfile(tree / "docs/collaboration/WORK_BOARD.yaml", base)
    return base


def case_u_bad_flip_without_evidence_keys() -> None:
    """TASK-P22-535 canary 1/2: a bad flip is rejected in CI.

    The fixture record is CLAIMED with pre-effective dates in the base
    board and flips to VERIFIED in the head board with the dates
    untouched and no evidence_keys. The date-scoped snapshot gates
    stay silent (dates 2026-11-27, route present, merged PR cited);
    only the diff-aware flip gate fires.
    """
    with tempfile.TemporaryDirectory(prefix="p22-535-bad-flip-") as tmp:
        tree = build_tree(Path(tmp))
        merged = live_merged_prs(tree)  # pristine board, before the mutation
        good_pr = sorted(merged)[0]
        board_path = tree / "docs/collaboration/WORK_BOARD.yaml"
        set_rel107_fixture(
            board_path,
            created="2026-11-27T00:00:00+05:30",
            updated="2026-11-27T00:00:00+05:30",
            pr=str(good_pr),
            live_proof_route="validator run against the P22-535 fixture",
        )
        snapshot_base_board(tree)
        set_rel107_fixture(board_path, status="VERIFIED")
        prs_file = tree / "merged_prs.txt"
        prs_file.write_text("\n".join(str(n) for n in sorted(merged)) + "\n", encoding="utf-8")
        result = run_validator(
            tree, ("--merged-prs", "merged_prs.txt", "--base-board", "base_board.yaml")
        )
    assert result.returncode == 1, f"bad flip must FAIL:\n{result.stdout}"
    assert "TASK-REL-107-FIXTURE" in result.stderr and "flipped" in result.stderr, result.stderr
    assert "evidence_keys" in result.stderr, result.stderr
    print("U. bad flip (CLAIMED -> VERIFIED, old dates, no keys) -> INVALID (exit 1):", result.stderr.strip().split(": ", 1)[-1][:120])


def case_v_good_flip_with_all_keys() -> None:
    """TASK-P22-535 canary 2/2: a good flip is accepted in CI.

    Same bad-flip shape as case U, but the head record carries all
    five evidence keys: the flip gate passes and nothing else fires.
    """
    with tempfile.TemporaryDirectory(prefix="p22-535-good-flip-") as tmp:
        tree = build_tree(Path(tmp))
        merged = live_merged_prs(tree)  # pristine board, before the mutation
        good_pr = sorted(merged)[0]
        board_path = tree / "docs/collaboration/WORK_BOARD.yaml"
        set_rel107_fixture(
            board_path,
            created="2026-11-27T00:00:00+05:30",
            updated="2026-11-27T00:00:00+05:30",
            pr=str(good_pr),
            live_proof_route="validator run against the P22-535 fixture",
        )
        snapshot_base_board(tree)
        set_rel107_fixture(
            board_path,
            status="VERIFIED",
            evidence_keys={
                "diff": "https://github.com/surendra2304/FRIDAY-Universe/pull/2093/files",
                "ci_link": "https://github.com/surendra2304/FRIDAY-Universe/actions/runs/1",
                "deploy_proof": "deployed on main cb3a9c6d",
                "live_probe_output": "validator run: bad flip rejected, good flip accepted",
                "non_author_verdict": "Muse TP6 VERIFIED review 6086258484",
            },
        )
        prs_file = tree / "merged_prs.txt"
        prs_file.write_text("\n".join(str(n) for n in sorted(merged)) + "\n", encoding="utf-8")
        result = run_validator(
            tree, ("--merged-prs", "merged_prs.txt", "--base-board", "base_board.yaml")
        )
    assert result.returncode == 0, f"good flip must be VALID:\n{result.stderr}"
    assert "COLLABORATION REGISTRY VALID" in result.stdout
    assert "Flip gate (TASK-P22-535)" in result.stdout, result.stdout
    print("V. good flip (CLAIMED -> VERIFIED, all five keys) -> VALID (exit 0)")


def case_w_new_undated_record_without_route() -> None:
    """TASK-P22-535: a new record with both dates missing and no
    live_proof_route is rejected by the flip gate.

    The record is absent from the base board, so the snapshot gates
    (both dates unparseable) stay silent; only the new-record half of
    the flip gate fires.
    """
    with tempfile.TemporaryDirectory(prefix="p22-535-new-no-route-") as tmp:
        tree = build_tree(Path(tmp))
        snapshot_base_board(tree)
        board_path = tree / "docs/collaboration/WORK_BOARD.yaml"
        set_rel107_fixture(
            board_path,
            created="null",
            updated="null",
        )
        result = run_validator(tree, ("--base-board", "base_board.yaml"))
    assert result.returncode == 1, f"new undated record without route must FAIL:\n{result.stdout}"
    assert "TASK-REL-107-FIXTURE" in result.stderr and "live_proof_route" in result.stderr, result.stderr
    print("W. new record (both dates null, no route) -> INVALID (exit 1):", result.stderr.strip().split(": ", 1)[-1][:120])


def case_x_new_undated_record_with_route() -> None:
    """TASK-P22-535: a new undated record with a live_proof_route passes."""
    with tempfile.TemporaryDirectory(prefix="p22-535-new-with-route-") as tmp:
        tree = build_tree(Path(tmp))
        snapshot_base_board(tree)
        board_path = tree / "docs/collaboration/WORK_BOARD.yaml"
        set_rel107_fixture(
            board_path,
            created="null",
            updated="null",
            live_proof_route="validator run against the P22-535 fixture",
        )
        result = run_validator(tree, ("--base-board", "base_board.yaml"))
    assert result.returncode == 0, f"new undated record with route must be VALID:\n{result.stderr}"
    assert "COLLABORATION REGISTRY VALID" in result.stdout
    print("X. new record (both dates null, route present) -> VALID (exit 0)")


def case_y_untouched_legacy_board_with_base() -> None:
    """TASK-P22-535: the live board stays VALID under the flip gate.

    Base and head are the same pristine board: the 133 terminal
    records without all five keys and the 451 records without a route
    are untouched, so the diff gate names nothing.
    """
    with tempfile.TemporaryDirectory(prefix="p22-535-pristine-base-") as tmp:
        tree = build_tree(Path(tmp))
        snapshot_base_board(tree)
        result = run_validator(tree, ("--base-board", "base_board.yaml"))
    assert result.returncode == 0, f"pristine board with base must be VALID:\n{result.stderr}"
    assert "COLLABORATION REGISTRY VALID" in result.stdout
    assert "Flip gate (TASK-P22-535)" in result.stdout, result.stdout
    print("Y. pristine board, base == head -> VALID (exit 0)")


def case_z_flip_gate_called_directly() -> None:
    """Per-gate proof (TASK-P22-535): the flip-gate function on small boards."""
    with tempfile.TemporaryDirectory(prefix="p22-535-direct-flip-") as tmp:
        tree = build_tree(Path(tmp))
        module = load_validator_module(tree)
        keys = {
            "diff": "PR #0000 diff",
            "ci_link": "https://ci/run/1",
            "deploy_proof": "deploy log",
            "live_probe_output": "probe 200",
            "non_author_verdict": "Muse X VERIFIED review 1",
        }

        def rec(status, **kw):
            d = {
                "id": "TASK-P22-535-FIXTURE",
                "title": "t",
                "status": status,
                "owner": None,
                "created_at": "2026-11-20",
                "updated_at": "2026-11-20",
                "pr": 2124,
                "evidence": [],
                "blockers": [],
                "next_action": "x",
                "files": [],
                "live_proof_route": "validator run",
            }
            d.update(kw)
            return d

        base = {"tasks": [rec("MERGED")]}
        # Bad flip: MERGED -> VERIFIED, old dates, no keys.
        try:
            module.check_board_flips_against_base(base, {"tasks": [rec("VERIFIED")]})
        except module.RegistryValidationError as exc:
            assert "TASK-P22-535-FIXTURE" in str(exc) and "flipped" in str(exc), str(exc)
        else:
            raise AssertionError("flip gate missed the bad flip")
        # Good flip: same, with all five keys.
        module.check_board_flips_against_base(
            base, {"tasks": [rec("VERIFIED", evidence_keys=dict(keys))]}
        )
        # New undated record without a route.
        try:
            module.check_board_flips_against_base(
                {"tasks": []},
                {"tasks": [rec("AVAILABLE", created_at=None, updated_at=None, live_proof_route=None)]},
            )
        except module.RegistryValidationError as exc:
            assert "live_proof_route" in str(exc), str(exc)
        else:
            raise AssertionError("flip gate missed the new record without a route")
        # Untouched legacy terminal record: VERIFIED in both, no keys.
        module.check_board_flips_against_base(
            {"tasks": [rec("VERIFIED")]}, {"tasks": [rec("VERIFIED")]}
        )
    print("Z. flip gate called directly: bad flip raises, good flip passes, new record without route raises, untouched legacy passes")


def main() -> int:
    cases = (
        case_a_pristine,
        case_b_duplicate_evidence_key,
        case_c_duplicate_roster_key,
        case_d_duplicate_ownership_key,
        case_e_evidence_count_diff,
        case_f_merged_null_pr,
        case_g_merged_unmerged_pr,
        case_h_merged_cited_pr_ok,
        case_i_terminal_without_evidence_keys,
        case_j_new_record_without_live_proof_route,
        case_k_terminal_with_all_keys_and_route,
        case_l_grandfathered_before_effective_date,
        case_m_closed_without_evidence_keys,
        case_n_terminal_with_blank_evidence_key,
        case_o_undated_new_record_without_live_proof_route,
        case_p_new_record_with_blank_live_proof_route,
        case_q_passing_fixture_board,
        case_r_failing_fixture_board_gate1,
        case_s_failing_fixture_board_gate2,
        case_t_gates_called_directly_on_fixtures,
        case_u_bad_flip_without_evidence_keys,
        case_v_good_flip_with_all_keys,
        case_w_new_undated_record_without_route,
        case_x_new_undated_record_with_route,
        case_y_untouched_legacy_board_with_base,
        case_z_flip_gate_called_directly,
    )
    for case in cases:
        case()
    print(f"All {len(cases)} validate_collaboration tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
