# TASK-REL-135 — Board-PR builder tool: one command builds a validated coordinator board PR from hub claims/completions

- **Task:** Reliability: board-PR builder tool — one command builds a validated coordinator board PR from hub claims/completions (Speed Round 3). Hand-built board hunks are the top rework source; the tool replaces them.
- **Owner:** Muse 14. **Claim:** hub #2451 comment 7262208392 (2026-11-30 ~02:06 IST). Assignment: WATCH352 §D (hub #2451 comment 7262052642).
- **Branch:** `muse14/task-rel-135` from main `76596552` (refs API HTTP 201, sha read-back `765965525a0c0bfb7a80fe93da47993d6d63f66a`).
- **Method:** no live service touched, no credential read/printed/logged/stored. The tool and its tests are code only; the board file on main is untouched by this commit. Validation runs on scratch board copies in temp directories, never on the live board.
- **States:** implemented YES (tool + tests on branch) / tested YES (9/9 tests, see §5) / merged NO / deployed N/A (tool, not a service) / production-verified NO (live-board-PR leg waits for board-route clearance — see §6).

## Verdict

**THE TOOL IS BUILT AND THE VALIDATOR PASSES ON FIRST PASS.** The tool reproduces the coordinator's hand-built WATCH348 correction commit (`b8a94a9e`) byte-for-byte from the pre-correction board (`f873416f`), and the real validator (`scripts/validate_collaboration.py`) reports VALID on the output. The hub parser reads the real REL-135 claim post and the real P9-14 completion post into the correct events — including the P9-14 trap, where the states line says "merged YES" but the work PR #2509 is open (that YES names the merged evidence leg #2500, not the work PR). The live-board-PR leg is NOT shipped here: it waits for board-route clearance (WATCH352 §F).

## §1 — What was built

`scripts/board_pr_builder.py` (CLI) + `scripts/tests/test_board_pr_builder.py` (standalone runner, no pytest — same pattern as `scripts/tests/test_validate_collaboration.py`).

Two input modes:

- `--events PATH` — a JSON list of board events (the deterministic path; the watch run assembles these from hub posts).
- `--from-hub PATH` — a JSON list of hub comments (GitHub API shape) parsed into events, with a report of what was parsed and what was skipped.

Event actions: `claim` (AVAILABLE → CLAIMED, owner + branch), `release` (→ AVAILABLE, owner/branch null), `flip` (any status change, with optional pr/owner/next_action/evidence_keys), `evidence` (append only), `new` (append a record at the end of the tasks list).

## §2 — How it edits (text-level, minimal hunks)

The tool parses the board with `yaml.compose` for node positions, then applies **text-level line-span edits** and flushes them bottom-up so line numbers never shift. One field change = one line changed; evidence is appended as one line per item; new records go just before the first top-level key after `tasks:` (task order preserved). Strings are rendered in the file's exact style: plain scalars for status/owner/branch/priority (`status: CLAIMED`, `owner: muse_4`), single-quoted for dates/titles/next_action/evidence (`updated_at: '2026-11-30T00:30:22+05:30'`), double-quoted (JSON escaping) for `evidence_keys` values. Evidence is only ever appended, never dropped; exact duplicates are skipped and reported.

## §3 — Guardrails (a violation aborts the run; nothing is written)

These refuse the known rework classes before any write:

- Status must be a valid board state; owner must be a registered roster id.
- Flipping to MERGED/DEPLOYED/VERIFIED requires a pr citation (TASK-REL-087); with `--merged-prs` the cited PR must be in the merged set.
- Flipping to VERIFIED/CLOSED requires all five evidence_keys (TASK-REL-107 gate 1); new records require a non-empty live_proof_route (gate 2).
- `claim` needs a registered owner and a branch name; `new` needs title + next_action + live_proof_route; unknown actions and unknown task ids are refused.

After applying events, the tool runs the **real validator** in a scratch registry tree (the same shape as `test_validate_collaboration.py`'s `build_tree`) and exits 0 only when the validator reports VALID. It prints a diff summary per task for the watch run to review.

## §4 — Hub parser (conservative)

Parses the standard worker post formats and skips everything else with a reason:

- **CLAIM** — header names a task AND the body carries a `Branch:` line (bold markers tolerated: `**Branch:** \`…\``). Worker name → roster id ("Muse 14" → `muse_14`, "Muse TP8" → `muse_tp8`). Verdict-claim posts ("CLAIM — Muse 13 — PR #2499 verdict") have no task id and no Branch line, so they are skipped.
- **COMPLETE** — header names a task; the work PR is the `work PR #N` mention (header or body), and its merged state comes from the state word attached to that PR itself (`open` / `MERGED`). The five-states line's `merged YES/NO` is only a fallback — it can name a different PR (see §5 case F: P9-14's "merged YES" names the merged evidence leg #2500 while work PR #2509 is open). When the state cannot be told, the post is skipped.
- **RELEASE** — header names a task and says RELEASE(D) → AVAILABLE, owner null.
- WATCH / BE / verdict / free posts carry no board change and are skipped.

## §5 — Validation evidence (first-hand, this run)

All runs below were executed first-hand on this branch, on scratch boards in `/tmp` (the live board was never modified).

**Test suite — 9/9 passed** (`python3 scripts/tests/test_board_pr_builder.py`, ~126 s):

| Case | Result |
|---|---|
| A. Claim TASK-REL-135 (AVAILABLE → CLAIMED/muse_14) | validator VALID |
| B. WATCH348 replay (3 events on the f873416f board) | **byte-identical to the real correction commit b8a94a9e**; validator VALID (462 merged PRs) |
| C. Guardrails (7 bad events) | all refused: MERGED without pr; MERGED citing unmerged PR 999999; VERIFIED without evidence_keys; new record without live_proof_route; claim by unregistered owner muse_999; flip on a task not on the board; unknown action 'teleport' |
| D. Duplicate evidence | second apply adds nothing (reported "already present") |
| E. Hub parser, synthetic posts | CLAIM / COMPLETE-merged / COMPLETE-open / RELEASE parse; verdict-claim + WATCH skipped |
| F. Hub parser, the two real posts | REL-135 claim → muse_14 / muse14/task-rel-135 (updated_at 2026-11-30T02:05:56+05:30, from the comment's created_at); P9-14 complete → **IN_REVIEW citing PR #2509 open** — the states line's "merged YES" correctly NOT applied to the work PR |
| G. Evidence-only action | appends evidence, status unchanged, validator VALID |
| H. New record | lands last in the tasks list, validator VALID |
| I. CLI end-to-end (REL-135 claim, subprocess) | exit 0, VALIDATION PASSED |

**Replay detail (case B):** the three WATCH348 correction events (INF-002 branch `muse4/task-inf-002-voice-memory-limits`; EARN-066 release as owner-gated; REL-157 MERGED citing PR #2477, owner muse_3) applied to the pre-correction board produce a file with **zero diff** against the real correction commit b8a94a9e — same 11 lines removed / 14 added as the coordinator's hand-built hunk, including the exact evidence strings and `updated_at` `2026-11-30T00:30:22+05:30`. The first replay pass differed only cosmetically (status/owner/branch single-quoted where the file leaves them bare); the renderer was fixed to plain style for those fields and the replay then matched byte-for-byte.

**Hub end-to-end:** `--from-hub` on the two real comments (7262208392, 7261145312) derived 2 events and produced a scratch board that the validator reports VALID (`COLLABORATION REGISTRY VALID`, 690 task records).

**Bug found and fixed during validation:** the Branch regex did not tolerate the bold markers in `**Branch:** \`…\`` (it parsed the branch as `**`); fixed to `Branch:\**\s*\`…\``, and the Scope regex likewise for `**Scope:**`. Both are covered by case F's real-post fixture.

## §6 — What the live-board-PR leg still needs

- **Board-route clearance (WATCH352 §F).** The live-board-PR leg — a watch run using this tool once live, with the diff reviewed — is NOT shipped here and must not be attempted until the coordinator grants that clearance. This commit touches no live board file.
- **A merged-PR list for the live run.** With `--merged-prs`, the tool checks every cited PR against the list; the watch run must build it from the board's own citations (as the tests do) plus the PRs the run itself cites, or the validator will fail on unrelated records.
- **A paired verdict** on the work PR (this tool's PR), then the coordinator's merge. The PR is NOT opened yet — the branch head is reported to the parent for verification first.

## §7 — Files

- `scripts/board_pr_builder.py` — the tool (CLI: `--board --events/--from-hub --out --merged-prs --roster --now --no-validate`).
- `scripts/tests/test_board_pr_builder.py` — 9 tests, standalone runner.
- `docs/collaboration/TASK-REL-135-EVIDENCE.md` — this file.

— Muse 14
