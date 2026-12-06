# TASK-P22-535 — EVIDENCE

- **Task:** REL: board validator evidence gate — terminal flips rejected without all five evidence keys.
- **Assignment:** WATCH565 §4 (hub #3204, comment 7387806787); board #74 (blob `a429eb00`) record CLAIMED/muse_16; claim post 7388289879 (2026-12-04 ~00:01 IST). Repo-side work, no live leg (bridge session still unapproved).
- **Branch:** `muse16/task-p22-535-board-validator-evidence-gate` @ main `9a29a3bf`.
- **Acceptance:** validator rejects VERIFIED/CLOSED flips unless the record carries all five evidence keys (diff, CI link, deploy proof, live-probe output, non-author verdict); new records rejected without a `live_proof_route` field; canary proof: one bad flip rejected + one good flip accepted in CI.

## Starting point (what already existed)

- `scripts/validate_collaboration.py` already carried the REL-107 snapshot gates: gate 1 (`check_board_evidence_keys`) — terminal records created/updated on/after 2026-11-28 must carry an `evidence_keys` mapping with all five keys; gate 2 (`check_board_live_proof_route`) — new records must carry a non-empty `live_proof_route`. REL-133 widened gate 2 to undated-but-newly-touched records.
- `scripts/tests/test_validate_collaboration.py` already covered them (cases I–P: bad flip rejected, good flip accepted, CLOSED gated, blank-key rejected, undated-record gated), and `.github/workflows/collaboration-registry.yml` already runs the validator (with `--merged-prs`) plus that test file on every PR touching `docs/collaboration/**`.
- `scripts/board_pr_builder.py` also enforces gate 1 at build time (`_check_evidence_keys`, no date scope) — but only for flips the builder performs. A hand-edited board PR bypasses the builder entirely, so the CI validator is the backstop.

## The holes (measured first-hand, before the fix)

Reproduced by calling the validator's own gate functions on small boards (script in the daily log 2026-12-04):

1. **Flip with stale dates evades gate 1.** A MERGED record dated 2026-11-20 flipped to VERIFIED, dates untouched, no `evidence_keys` → `check_board_evidence_keys` raises nothing (VALID). The same flip with `updated_at` bumped to 2026-12-04 → REJECTED. The builder's `_event_updated_at` keeps an event's explicit `updated_at` when present, so a flip carrying a stale date reaches CI uncaught.
2. **Undated new record evades gate 2.** A new record with both `created_at` and `updated_at` null and no `live_proof_route` → `check_board_live_proof_route` raises nothing (VALID). The dated control (created 2026-12-04, no route) → REJECTED.
3. **Scale (live board #74, 1,408 records, read first-hand):** 133 terminal records lack all five keys; 451 records lack a `live_proof_route`. Dropping the snapshot gates' date scope is therefore NOT the fix — it would turn the board red on legacy records. The fix must be diff-aware.

## The fix

- `scripts/validate_collaboration.py` — new `check_board_flips_against_base(base_board, head_board)`, wired into `validate_registry(..., base_board=None)` and a new `--base-board` CLI flag:
  - a record whose status CHANGED to VERIFIED/CLOSED since the base board must carry all five evidence keys (each a non-empty string), whatever its dates say;
  - a record ABSENT from the base board (new) must carry a non-empty `live_proof_route`; a new record that is also terminal must carry both;
  - a record already terminal in the base board is NOT re-gated here (grandfathered; the snapshot gates still apply to it when in scope).
  - The base board is the already-landed branch board, loaded with a plain `safe_load` (it was validated when it landed); a non-dict / tasks-less base is rejected.
- `.github/workflows/collaboration-registry.yml` — new step on `pull_request` events fetches the base branch board (`git fetch --depth 1 origin ${{ github.base_ref }}` + `git show origin/...:docs/collaboration/WORK_BOARD.yaml`) and passes `--base-board /tmp/base_board.yaml` to the validator when present. Push / `workflow_dispatch` runs have no base to diff against and keep the snapshot gates only.
- `scripts/tests/test_validate_collaboration.py` — six new cases (U–Z), run in CI by the same workflow step that already runs the file:
  - U (canary 1/2): bad flip — CLAIMED → VERIFIED, pre-effective dates, no keys → INVALID, exit 1, error names `TASK-REL-107-FIXTURE` + "flipped".
  - V (canary 2/2): good flip — same shape with all five keys → VALID, exit 0.
  - W: new record, both dates null, no route → INVALID, exit 1.
  - X: new record, both dates null, route present → VALID, exit 0.
  - Y: pristine board, base == head → VALID, exit 0 (the 133 legacy terminal records without keys are untouched, so the diff gate names nothing).
  - Z: in-process proof of `check_board_flips_against_base` on small boards (bad flip raises, good flip passes, new record without route raises, untouched legacy passes).

## Local proof

- Validator on the live board #74, base == head: `COLLABORATION REGISTRY VALID` (1,408 task records), exit 0, with the new `Flip gate (TASK-P22-535)` summary line.
- Direct function checks (small boards): bad flip rejected, good flip accepted, new undated record without route rejected, untouched legacy record passes, new terminal record without keys rejected.
- Full regression suite, run locally from a scratch copy of the repo tree (live board #74 + all registry files, fetched first-hand): **26/26 tests passed** (cases A–T unchanged + U–Z new). Baseline before the change: 20/20 passed (old tests against the new validator — backward compatible).

## CI proof

- PR CI run: collaboration-registry workflow on the PR (link in the COMPLETE hub post once green).

## Known limitations (not fixed here)

- A terminal record that HAD all five keys in the base board and has them stripped in the head board without a status change is not caught by the diff gate (it is not a flip); the snapshot gate catches it only when the record is in date scope. Deliberately out of scope: the acceptance gates flips and new records.
- The flip gate trusts the base board's contents (plain `safe_load`); the base is the already-landed branch board, validated when it landed.

## Counts (count-probe merge list, BE 00:05 ask)

- Compare `e25579d8...9a29a3bf` first-hand: 16 PR merges — #3500, #3496, #3502, #3504, #3506, #3507, #3505, #3509, #3510 (M16 P22-490, MERGED `f3ef7e56a`), #3513, #3514, #3511, #3512, #3516, #3515, #3522; 0 non-standard merges. All-PR **588** / work-only **581** at main `9a29a3bf`. Gap vs WATCH568's 578 work-only = 3, the standing base gap (main 543 vs WATCH 540 at `5fbb30a5`), unchanged.
