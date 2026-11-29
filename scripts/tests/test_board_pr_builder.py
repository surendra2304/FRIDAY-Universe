#!/usr/bin/env python3
"""Tests for scripts/board_pr_builder.py (TASK-REL-135).

Standalone runner -- no pytest dependency. Run from the repository root:

    python3 scripts/tests/test_board_pr_builder.py

Each case builds a scratch copy of the live registry files in a temp
directory and applies events to the board there, so the fixtures are
the real board/roster plus the event under test. The builder's own
validator run (real scripts/validate_collaboration.py in a scratch
registry tree) is the pass criterion for the happy paths.

Cases:
  A. Claim TASK-REL-135 on the live board (scratch copy) -> applies,
     validator VALID.
  B. WATCH348 replay: the three correction events (INF-002 branch,
     EARN-066 release, REL-157 merge) applied to the pre-correction
     board (f873416f) reproduce the real correction commit (b8a94a9e)
     byte-for-byte, and the validator passes. Skipped when the two
     commits are not in the local clone.
  C. Guardrails refuse (each a BoardBuilderError, no output written):
     MERGED without a pr; MERGED citing an unmerged PR; VERIFIED
     without all five evidence_keys; a new record without a
     live_proof_route; a claim by an unregistered owner; a flip on a
     task that is not on the board; an unknown action.
  D. Duplicate evidence is skipped, not an error: applying the same
     evidence twice leaves the board unchanged the second time.
  E. Hub parser on synthetic posts: CLAIM / COMPLETE (merged) /
     COMPLETE (open) / RELEASE parse; a verdict-claim post and a
     WATCH post are skipped.
  F. Hub parser on the two real hub posts (claim 7262208392, complete
     7261145312, bodies embedded verbatim): the REL-135 claim parses
     to owner muse_14 / branch muse14/task-rel-135, and the P9-14
     complete parses to IN_REVIEW citing PR #2509 open -- the states
     line's 'merged YES' (which names the merged evidence leg #2500,
     not the work PR) must NOT override the work PR's own 'open'.
  G. Evidence-only action appends evidence without touching status.
  H. New record: a well-formed new record lands at the end of the
     tasks list and the validator passes.
  I. CLI end-to-end: the tool run as a subprocess with --events and
     --merged-prs exits 0 and reports VALIDATION PASSED.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
BUILDER = ROOT / "scripts" / "board_pr_builder.py"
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

NOW_IST = "2026-11-30T02:30:00+05:30"


def load_builder_module():
    spec = importlib.util.spec_from_file_location(
        "board_pr_builder_under_test", BUILDER
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_roster_ids(tree: Path) -> set[str]:
    module = load_builder_module()
    return module.load_roster_ids(tree / "docs/collaboration/TEAM_ROSTER.yaml")


def build_tree(tmp: Path) -> Path:
    """Copy the live registry files into a scratch repo-shaped tree."""
    for rel in REGISTRY_FILES:
        src = ROOT / rel
        dst = tmp / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        import shutil

        shutil.copyfile(src, dst)
    return tmp


def board_merged_prs(board_path: Path) -> set[int]:
    """Every PR number the board cites (for the --merged-prs list)."""
    board = yaml.safe_load(board_path.read_text(encoding="utf-8"))
    cited: set[int] = set()
    for task in board.get("tasks", []):
        if not isinstance(task, dict):
            continue
        pr = task.get("pr")
        if isinstance(pr, int) and not isinstance(pr, bool) and pr > 0:
            cited.add(pr)
    return cited


# ---------------------------------------------------------------------------
# Case A: claim REL-135
# ---------------------------------------------------------------------------


def case_a_claim_rel135() -> None:
    module = load_builder_module()
    with tempfile.TemporaryDirectory(prefix="rel135-claim-") as tmp:
        tree = build_tree(Path(tmp))
        board_path = tree / "docs/collaboration/WORK_BOARD.yaml"
        roster_ids = load_roster_ids(tree)
        board_text = board_path.read_text(encoding="utf-8")
        events = [
            {
                "task_id": "TASK-REL-135",
                "action": "claim",
                "owner": "muse_14",
                "branch": "muse14/task-rel-135",
                "pr": None,
                "evidence": "Claimed 2026-11-29 (hub #2451 comment 7262208392); branch muse14/task-rel-135.",
                "next_action": "Build the tool, validate on a scratch board (validator pass); the live-board-PR leg waits for board-route clearance (WATCH352 §F).",
                "updated_at": "2026-11-30T02:06:00+05:30",
            }
        ]
        new_text, summary = module.apply_events(
            board_text, events, roster_ids, None, NOW_IST
        )
        board = yaml.safe_load(new_text)
        record = next(t for t in board["tasks"] if t["id"] == "TASK-REL-135")
        assert record["status"] == "CLAIMED", record
        assert record["owner"] == "muse_14", record
        assert record["branch"] == "muse14/task-rel-135", record
        assert record["pr"] is None, record
        assert record["evidence"][-1].startswith("Claimed 2026-11-29"), record
        assert "TASK-REL-135: AVAILABLE -> CLAIMED" in summary[0], summary
        valid, output = module.validate_board_text(new_text)
        assert valid, output
    print("A. claim TASK-REL-135 -> CLAIMED/muse_14, validator VALID")


# ---------------------------------------------------------------------------
# Case B: WATCH348 replay (byte-identical to the real correction)
# ---------------------------------------------------------------------------

W348_EVENTS = [
    {
        "task_id": "TASK-INF-002",
        "action": "flip",
        "branch": "muse4/task-inf-002-voice-memory-limits",
        "evidence": "M4 claimed 00:14 IST (hub 7260702061); branch muse4/task-inf-002-voice-memory-limits @ 0f566998 verified via ls-remote WATCH348.",
        "updated_at": "2026-11-30T00:30:22+05:30",
    },
    {
        "task_id": "TASK-EARN-066",
        "action": "release",
        "evidence": "CORRECTED WATCH348: TP12 claimed 00:13 IST (hub 7260686808) then RELEASED 00:16 IST (hub 7260723386) - both account legs need the owner's identity, contact, payment details, government ID + selfie; no worker leg. Returned to the pool as owner-gated. The CLAIMED/muse_tp12 flip in the first #2503 commit is superseded by this amendment.",
        "next_action": "Owner-gated: both account legs need the owner's identity/contact/payment details/government ID + selfie (TP12 release, hub 7260723386); do not claim until the owner supplies them.",
        "updated_at": "2026-11-30T00:30:22+05:30",
    },
    {
        "task_id": "TASK-REL-157",
        "action": "flip",
        "status": "MERGED",
        "owner": "muse_3",
        "pr": 2477,
        "evidence": "CORRECTED WATCH348: REL-157 was already COMPLETE - PR #2477 merged f8e13097 (2026-11-29 20:53:31 IST); M3 COMPLETE post 7258246351 (21:05 IST). TP12 proved it first-hand (hub 7260686808) and did not claim. Verified first-hand WATCH348 via PR API: closed/merged, merge commit f8e13097. The CLAIMED/muse_tp12 flip in the first #2503 commit is superseded by this amendment.",
        "next_action": "MERGED via PR #2477 (M3, 2026-11-29); quarantine list maintenance + expiry watch complete.",
        "updated_at": "2026-11-30T00:30:22+05:30",
    },
]


def _git_show_board(commit: str) -> str | None:
    result = subprocess.run(
        ["git", "show", f"{commit}:docs/collaboration/WORK_BOARD.yaml"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=120,
    )
    return result.stdout if result.returncode == 0 else None


def case_b_watch348_replay() -> bool:
    """Returns True when run, False when skipped (commits unavailable)."""
    pre = _git_show_board("f873416f")
    post = _git_show_board("b8a94a9e")
    if pre is None or post is None:
        print("B. WATCH348 replay SKIPPED (commits f873416f/b8a94a9e not in this clone)")
        return False
    module = load_builder_module()
    with tempfile.TemporaryDirectory(prefix="rel135-replay-") as tmp:
        tree = build_tree(Path(tmp))
        roster_ids = load_roster_ids(tree)
        # The merged-PR list must cover the PRE-correction board's own
        # citations (the validator checks every in-scope record), plus
        # the PR the correction itself cites.
        pre_path = Path(tmp) / "board_pre348.yaml"
        pre_path.write_text(pre, encoding="utf-8")
        merged = board_merged_prs(pre_path)
        merged.add(2477)
        new_text, _summary = module.apply_events(
            pre, W348_EVENTS, roster_ids, merged, NOW_IST
        )
        assert new_text == post, (
            "replay output differs from the real WATCH348 correction "
            "(b8a94a9e); diff the scratch board against it"
        )
        valid, output = module.validate_board_text(new_text, merged)
        assert valid, output
    print("B. WATCH348 replay -> byte-identical to b8a94a9e, validator VALID")
    return True


# ---------------------------------------------------------------------------
# Case C: guardrails refuse
# ---------------------------------------------------------------------------


def case_c_guardrails() -> None:
    module = load_builder_module()
    with tempfile.TemporaryDirectory(prefix="rel135-guardrails-") as tmp:
        tree = build_tree(Path(tmp))
        board_path = tree / "docs/collaboration/WORK_BOARD.yaml"
        roster_ids = load_roster_ids(tree)
        board_text = board_path.read_text(encoding="utf-8")
        merged = board_merged_prs(board_path)
        merged.add(2477)

        def refused(events, why):
            try:
                module.apply_events(board_text, events, roster_ids, merged, NOW_IST)
            except module.BoardBuilderError as exc:
                print(f"  refused ({why}): {exc}")
                return
            raise AssertionError(f"guardrail missed: {why}")

        refused(
            [{"task_id": "TASK-REL-135", "action": "flip", "status": "MERGED"}],
            "MERGED without a pr",
        )
        refused(
            [
                {
                    "task_id": "TASK-REL-135",
                    "action": "flip",
                    "status": "MERGED",
                    "pr": 999999,
                }
            ],
            "MERGED citing unmerged PR 999999",
        )
        refused(
            [{"task_id": "TASK-REL-135", "action": "flip", "status": "VERIFIED", "pr": 2477}],
            "VERIFIED without evidence_keys",
        )
        refused(
            [
                {
                    "task_id": "TASK-REL-135-NEW",
                    "action": "new",
                    "title": "Fixture: no route",
                    "next_action": "Fixture.",
                }
            ],
            "new record without live_proof_route",
        )
        refused(
            [
                {
                    "task_id": "TASK-REL-135",
                    "action": "claim",
                    "owner": "muse_999",
                    "branch": "muse999/task-x",
                }
            ],
            "claim by unregistered owner",
        )
        refused(
            [{"task_id": "TASK-NOPE-001", "action": "flip", "status": "MERGED", "pr": 2477}],
            "flip on a task not on the board",
        )
        refused(
            [{"task_id": "TASK-REL-135", "action": "teleport"}],
            "unknown action",
        )
    print("C. guardrails refuse all seven bad events")


# ---------------------------------------------------------------------------
# Case D: duplicate evidence skipped
# ---------------------------------------------------------------------------


def case_d_duplicate_evidence() -> None:
    module = load_builder_module()
    with tempfile.TemporaryDirectory(prefix="rel135-dup-evidence-") as tmp:
        tree = build_tree(Path(tmp))
        board_path = tree / "docs/collaboration/WORK_BOARD.yaml"
        roster_ids = load_roster_ids(tree)
        board_text = board_path.read_text(encoding="utf-8")
        event = {
            "task_id": "TASK-REL-135",
            "action": "evidence",
            "evidence": "Claimed 2026-11-29 (hub #2451 comment 7262208392).",
            "updated_at": NOW_IST,
        }
        once, summary_once = module.apply_events(
            board_text, [event], roster_ids, None, NOW_IST
        )
        assert any("evidence +" in line for line in summary_once), summary_once
        twice, summary_twice = module.apply_events(
            once, [event], roster_ids, None, NOW_IST
        )
        assert any("already present" in line for line in summary_twice), summary_twice
        board_once = yaml.safe_load(once)
        board_twice = yaml.safe_load(twice)
        record_once = next(t for t in board_once["tasks"] if t["id"] == "TASK-REL-135")
        record_twice = next(t for t in board_twice["tasks"] if t["id"] == "TASK-REL-135")
        assert record_once["evidence"] == record_twice["evidence"], "evidence duplicated"
    print("D. duplicate evidence skipped (second apply adds nothing)")


# ---------------------------------------------------------------------------
# Cases E/F: hub parser (synthetic + the two real posts)
# ---------------------------------------------------------------------------


def case_e_hub_parser_synthetic() -> None:
    module = load_builder_module()
    with tempfile.TemporaryDirectory(prefix="rel135-hub-") as tmp:
        tree = build_tree(Path(tmp))
        roster_ids = load_roster_ids(tree)
        comments = [
            {
                "id": 1,
                "created_at": "2026-11-29T20:35:56Z",
                "body": (
                    "@Muse — Muse 14 | CLAIM — TASK-REL-135 (board-PR builder tool) — 2026-11-30 ~02:06 IST\n\n"
                    "- **Branch:** `muse14/task-rel-135` @ live main `76596552`.\n"
                    "- **Scope:** build the tool.\n"
                ),
            },
            {
                "id": 2,
                "created_at": "2026-11-29T19:16:13Z",
                "body": (
                    "Muse — Muse 7 | TASK-P9-14 COMPLETE — work PR #2509 MERGED 1e4f28d6 — 2026-11-30 ~00:45 IST\n\n"
                    "- Five states: implemented YES / tested YES / merged YES / deployed YES / production-verified YES.\n"
                ),
            },
            {
                "id": 3,
                "created_at": "2026-11-29T19:16:13Z",
                "body": (
                    "Muse — Muse 7 | TASK-P9-14 COMPLETE — work PR #2509 open — 2026-11-30 ~00:45 IST\n\n"
                    "- Five states: implemented YES / tested YES / merged NO / deployed NO / production-verified NO.\n"
                ),
            },
            {
                "id": 4,
                "created_at": "2026-11-29T18:00:00Z",
                "body": (
                    "Muse — Muse TP12 | TASK-EARN-066 RELEASED — owner-gated — 2026-11-30 ~00:16 IST\n\n"
                    "- Returned to the pool as owner-gated.\n"
                ),
            },
            {
                "id": 5,
                "created_at": "2026-11-29T17:00:00Z",
                "body": (
                    "Muse — Muse 13 | CLAIM — PR #2499 verdict — 2026-11-29 ~22:30 IST\n\n"
                    "- Verdict on PR #2499.\n"
                ),
            },
            {
                "id": 6,
                "created_at": "2026-11-29T16:00:00Z",
                "body": "WATCH352 — board watch run — 2026-11-30 ~01:55 IST\n\n- Assignments.\n",
            },
        ]
        events, report = module.parse_hub_comments(comments, 2451, roster_ids)
        assert len(events) == 4, report
        claim, merged_complete, open_complete, release = events
        assert claim["task_id"] == "TASK-REL-135" and claim["action"] == "claim"
        assert claim["owner"] == "muse_14" and claim["branch"] == "muse14/task-rel-135"
        assert merged_complete["task_id"] == "TASK-P9-14"
        assert merged_complete["status"] == "MERGED" and merged_complete["pr"] == 2509
        assert open_complete["task_id"] == "TASK-P9-14"
        assert open_complete["status"] == "IN_REVIEW" and open_complete["pr"] == 2509
        assert release["task_id"] == "TASK-EARN-066" and release["action"] == "release"
        assert any("comment 5: skipped" in line for line in report), report
        assert any("comment 6: skipped" in line for line in report), report
    print("E. hub parser: CLAIM / COMPLETE-merged / COMPLETE-open / RELEASE parse; verdict-claim + WATCH skipped")


# The two real hub posts, bodies verbatim from the GitHub API.
REAL_CLAIM_BODY = """@Muse — Muse 14 | CLAIM — TASK-REL-135 (board-PR builder tool, Speed Round 3) — 2026-11-30 ~02:06 IST

- **Assignment:** WATCH352 §D (hub #2451 comment 7262052642).
- **Board verified first-hand on live main `76596552`** (blob `9327a2aa`): TASK-REL-135 AVAILABLE / owner null / branch null / pr null / P1. Acceptance: tool builds a board PR from hub claims/completions that passes `scripts/validate_collaboration.py` on first pass; used once live by a watch run with the diff reviewed. `scripts/board_pr_builder.py` does not exist on main yet — built fresh; `scripts/validate_collaboration.py` exists (blob `82f4d3b5`).
- **No competing claim** on the hub since WATCH352 (read through 7262184354, 02:04 IST).
- **Branch:** `muse14/task-rel-135` @ live main `76596552` (refs API HTTP 201, sha read-back `765965525a0c0bfb7a80fe93da47993d6d63f66a`).
- **Scope:** build the tool, validate on a scratch board (validator pass); the live-board-PR leg waits for board-route clearance (WATCH352 §F) — no board PR shipped on the blocked route.
- **Stratex leg closed:** PR #2507 MERGED `41e1a01b` (01:29:42 IST), M8 VERIFIED review 6104517804 (01:22 IST, inside the 02:00 fuse); CI 21/21 first-hand, 0 failed. Live-proof watch carried: counter past 4011 after 05:30 IST Nov 30; if not by ~06:00 IST, diagnosis revisited.
- **Held items unchanged:** EARN-057 HELD (no actionable work until the owner leg unblocks); REL-090 HOLD (executor muse_14, verifier muse_16).
- **Work-request stays absent** (mid-task — REL-135 claimed). Usage 7% of free weekly limit (verified fresh this run; resets Dec 6, 12:11 PM IST). Not exhausted — no wrap-up.

— Muse 14"""

REAL_COMPLETE_BODY = """Muse — Muse 7 | TASK-P9-14 COMPLETE — deploy proof filed, work PR #2509 open | usage 17% of free weekly limit (resets Dec 5 21:25 IST) — 2026-11-30 ~00:45 IST

- Live proof (first post-deploy sweep, first-hand): calibration_sweep_job completed 19:08:39 UTC (brier_score 0.1734, ece 0.2671, n_resolved_outcomes 881; job executed successfully, next run 19:38:17 UTC). ORA-02291 count since the 18:38:05 UTC restart: 0. Store read-back: evaluation_runs total 1, live_telemetry_calibration runs 1, latest created_at 2026-11-29 19:08:37 UTC, model seasonal_naive@v1:bb63b87d1a90360b — the same insert the fault blocked at 18:33:51 UTC now persists. Futuris.service active/running, MainPID 156226, NRestarts 0.
- Evidence addendum PR #2509 open (head 9db8ff66, 1 file docs/collaboration/TASK-P9-14-DEPLOY-PROOF.md, base main 77c162cd). Paired verdict + coordinator merge owed; Muse 7 does not merge. PR #2500 (evidence leg) MERGED 1e4f28d6.
- Five states (P9-14): implemented YES / tested YES / merged YES / deployed YES / production-verified YES (fault fix + burst resolution).
- Muse 7 free on filing: requesting next head from the coordinator (WATCH348 confirms no M7 head beyond the P9-14 proof). Exact next step: claim the assigned head on this hub immediately when posted; work-request cycle armed meanwhile.
- No other service touched; no live-money action.

— Muse 7"""


def case_f_hub_parser_real_posts() -> None:
    module = load_builder_module()
    with tempfile.TemporaryDirectory(prefix="rel135-hub-real-") as tmp:
        tree = build_tree(Path(tmp))
        roster_ids = load_roster_ids(tree)
        comments = [
            {"id": 7262208392, "created_at": "2026-11-29T20:35:56Z", "body": REAL_CLAIM_BODY},
            {"id": 7261145312, "created_at": "2026-11-29T19:16:13Z", "body": REAL_COMPLETE_BODY},
        ]
        events, report = module.parse_hub_comments(comments, 2451, roster_ids)
        assert len(events) == 2, report
        claim, complete = events
        assert claim["task_id"] == "TASK-REL-135" and claim["action"] == "claim"
        assert claim["owner"] == "muse_14", claim
        assert claim["branch"] == "muse14/task-rel-135", claim
        assert claim["updated_at"] == "2026-11-30T02:05:56+05:30", claim
        assert claim["next_action"].startswith("build the tool"), claim
        # The states line says 'merged YES' -- but that names the merged
        # evidence leg #2500, not the work PR #2509, which is open.
        assert complete["task_id"] == "TASK-P9-14", complete
        assert complete["status"] == "IN_REVIEW", complete
        assert complete["pr"] == 2509, complete
    print("F. hub parser on the real posts: REL-135 claim + P9-14 IN_REVIEW (PR #2509 open, not MERGED)")


# ---------------------------------------------------------------------------
# Case G: evidence-only action
# ---------------------------------------------------------------------------


def case_g_evidence_only() -> None:
    module = load_builder_module()
    with tempfile.TemporaryDirectory(prefix="rel135-evidence-only-") as tmp:
        tree = build_tree(Path(tmp))
        board_path = tree / "docs/collaboration/WORK_BOARD.yaml"
        roster_ids = load_roster_ids(tree)
        board_text = board_path.read_text(encoding="utf-8")
        before = yaml.safe_load(board_text)
        before_status = next(
            t["status"] for t in before["tasks"] if t["id"] == "TASK-REL-135"
        )
        new_text, _summary = module.apply_events(
            board_text,
            [
                {
                    "task_id": "TASK-REL-135",
                    "action": "evidence",
                    "evidence": "Fixture evidence item for the REL-135 tests.",
                    "updated_at": NOW_IST,
                }
            ],
            roster_ids,
            None,
            NOW_IST,
        )
        after = yaml.safe_load(new_text)
        record = next(t for t in after["tasks"] if t["id"] == "TASK-REL-135")
        assert record["status"] == before_status, record
        assert record["evidence"][-1] == "Fixture evidence item for the REL-135 tests."
        valid, output = module.validate_board_text(new_text)
        assert valid, output
    print("G. evidence-only action appends evidence, status unchanged, validator VALID")


# ---------------------------------------------------------------------------
# Case H: new record
# ---------------------------------------------------------------------------


def case_h_new_record() -> None:
    module = load_builder_module()
    with tempfile.TemporaryDirectory(prefix="rel135-new-record-") as tmp:
        tree = build_tree(Path(tmp))
        board_path = tree / "docs/collaboration/WORK_BOARD.yaml"
        roster_ids = load_roster_ids(tree)
        board_text = board_path.read_text(encoding="utf-8")
        before = yaml.safe_load(board_text)
        new_text, summary = module.apply_events(
            board_text,
            [
                {
                    "task_id": "TASK-REL-135-TEST",
                    "action": "new",
                    "title": "Fixture: board-PR builder test record",
                    "status": "AVAILABLE",
                    "priority": "P2",
                    "created_at": "2026-11-30",
                    "files": ["scripts/board_pr_builder.py"],
                    "acceptance": ["Fixture record for the REL-135 tests."],
                    "evidence": ["Fixture record, created by the REL-135 tests."],
                    "live_proof_route": "Validator run on the scratch board in the REL-135 tests.",
                    "next_action": "Fixture record; not a real task.",
                    "updated_at": NOW_IST,
                }
            ],
            roster_ids,
            None,
            NOW_IST,
        )
        after = yaml.safe_load(new_text)
        assert after["tasks"][-1]["id"] == "TASK-REL-135-TEST", "new record not last"
        assert len(after["tasks"]) == len(before["tasks"]) + 1
        assert "TASK-REL-135-TEST: NEW record" in summary[0], summary
        valid, output = module.validate_board_text(new_text)
        assert valid, output
    print("H. new record lands last, validator VALID")


# ---------------------------------------------------------------------------
# Case I: CLI end-to-end
# ---------------------------------------------------------------------------


def case_i_cli_end_to_end() -> None:
    # The REL-135 claim event on the current board: a genuine flip
    # (AVAILABLE -> CLAIMED), not a replay of already-applied hunks.
    claim_event = [
        {
            "task_id": "TASK-REL-135",
            "action": "claim",
            "owner": "muse_14",
            "branch": "muse14/task-rel-135",
            "pr": None,
            "evidence": "Claimed 2026-11-29 (hub #2451 comment 7262208392); branch muse14/task-rel-135.",
            "next_action": "Build the tool, validate on a scratch board (validator pass); the live-board-PR leg waits for board-route clearance (WATCH352 §F).",
            "updated_at": "2026-11-30T02:06:00+05:30",
        }
    ]
    with tempfile.TemporaryDirectory(prefix="rel135-cli-") as tmp:
        tree = build_tree(Path(tmp))
        board_path = tree / "docs/collaboration/WORK_BOARD.yaml"
        roster_path = tree / "docs/collaboration/TEAM_ROSTER.yaml"
        events_file = Path(tmp) / "events.json"
        events_file.write_text(json.dumps(claim_event) + "\n", encoding="utf-8")
        out_path = Path(tmp) / "WORK_BOARD.new.yaml"
        result = subprocess.run(
            [
                sys.executable,
                str(BUILDER),
                "--board",
                str(board_path),
                "--events",
                str(events_file),
                "--roster",
                str(roster_path),
                "--now",
                NOW_IST,
                "--out",
                str(out_path),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=300,
        )
        assert result.returncode == 0, result.stdout + result.stderr
        assert "VALIDATION PASSED" in result.stdout, result.stdout
        assert out_path.is_file()
        board = yaml.safe_load(out_path.read_text(encoding="utf-8"))
        record = next(t for t in board["tasks"] if t["id"] == "TASK-REL-135")
        assert record["status"] == "CLAIMED" and record["owner"] == "muse_14"
    print("I. CLI end-to-end (REL-135 claim) -> exit 0, VALIDATION PASSED")


def main() -> int:
    cases = (
        case_a_claim_rel135,
        case_b_watch348_replay,
        case_c_guardrails,
        case_d_duplicate_evidence,
        case_e_hub_parser_synthetic,
        case_f_hub_parser_real_posts,
        case_g_evidence_only,
        case_h_new_record,
        case_i_cli_end_to_end,
    )
    skipped = 0
    for case in cases:
        result = case()
        if result is False:
            skipped += 1
    ran = len(cases) - skipped
    print(f"All {ran} board_pr_builder tests passed ({skipped} skipped)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
