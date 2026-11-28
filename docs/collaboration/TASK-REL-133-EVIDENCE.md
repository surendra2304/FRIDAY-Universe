# TASK-REL-133 — Board validator evidence gate (accept/reject proof)

- Worker: Muse 7
- Date: 2026-11-28 (IST)
- Assignment: Burn Enforcer 21:12 IST §D (hub #2045 comment 7241671316), confirmed governing by WATCH279 CORRECTION (hub #2045 comment 7241743225); claimed hub #2045 comment 7241785377; branch `muse7/task-rel-133-board-validator-evidence-gate` @ `451d33e3`
- Acceptance: validator rejects a terminal flip (VERIFIED/CLOSED) whose record lacks any of the five evidence keys, and rejects a new record without `live_proof_route`; both behaviours shown green in CI as this file. Live-proof route: validator accept/reject runs in CI and locally.

## Starting point (verified first-hand on main `451d33e3`)

TASK-REL-107 already landed the two gates in `scripts/validate_collaboration.py` (`check_board_evidence_keys`, `check_board_live_proof_route`, effective 2026-11-28) with regression cases I–L in `scripts/tests/test_validate_collaboration.py`, run in CI by `.github/workflows/collaboration-registry.yml`. REL-133 therefore verified the gate behaviour end to end, probed for evasions, closed the one board-safe gap found, and added the missing regression cases.

Live board at start: `COLLABORATION REGISTRY VALID`, 598 task records. Census (validator's own date scope rules):

- 119 records created on/after 2026-11-28 — all 119 carry a `live_proof_route` (gate 2 holding on the live board).
- 166 terminal (VERIFIED/CLOSED) records; 4 in gate-1 scope (created or updated on/after 2026-11-28): TASK-EARN-047, TASK-FRG-037, TASK-REL-124, TASK-REL-126 — all four carry all five evidence keys as non-empty strings.
- 185 records carry `created_at: null` and 151 have no parseable `updated_at` (legacy records); 51 terminal records have both dates missing. These stay grandfathered by the REL-107 design: a snapshot validator cannot tell a legacy undated record from a new undated one, and failing them would turn the board red on landing.

## Evasion probes (pre-fix, in-process against the validator functions)

| Probe | Record | Gate result before fix |
|---|---|---|
| P1 | New record, no `created_at`, no route | PASS — evades gate 2 |
| P2 | Terminal, both dates missing, no keys | PASS — grandfathered legacy class (51 live records) |
| P3 | Terminal, created 2026-11-20, `updated_at` missing, no keys | PASS — grandfathered |
| P4 | CLOSED in scope, no keys | REJECT (correct; previously untested) |
| P5 | VERIFIED in scope, one whitespace-only key | REJECT (correct; previously untested) |
| P6 | New record, whitespace-only route | REJECT (correct; previously untested) |
| P7 | VERIFIED in scope, `evidence_keys` as a list | REJECT (correct) |

P1 is the closable gap: a new record could omit `created_at` while carrying a current `updated_at`. Census: zero live records have `created_at` missing with `updated_at` on/after 2026-11-28, so closing it cannot turn the board red.

## Fix (this PR)

`check_board_live_proof_route`: a record with missing/unparseable `created_at` but `updated_at` on/after 2026-11-28 is in gate-2 scope and must carry a non-empty `live_proof_route`. Error text distinguishes the scope (`created_at missing, updated <date>`). Records with both dates missing remain grandfathered, stated in the validator header.

New regression cases in `scripts/tests/test_validate_collaboration.py`:

- M. CLOSED without `evidence_keys` → INVALID (exit 1)
- N. VERIFIED with whitespace-only `live_probe_output` → INVALID (exit 1)
- O. `created_at: null` + `updated_at` 2026-11-28, no route → INVALID (exit 1) — the REL-133 fix
- P. New record with whitespace-only `live_proof_route` → INVALID (exit 1)

## Local runs (this branch, base `451d33e3`)

- `python3 scripts/validate_collaboration.py` → `COLLABORATION REGISTRY VALID` (598 records; exit 0). The widened gate does not turn the live board red.
- `python3 scripts/tests/test_validate_collaboration.py` → all 16 cases passed (A–P), including the four new REL-133 cases M–P. Cases I/K prove the accept side: VERIFIED without keys rejected, VERIFIED with all five keys + route accepted; case L proves pre-effective-date grandfathering still holds.

CI: `.github/workflows/collaboration-registry.yml` runs the same validator (with the merged-PR list) and the same 16-case suite on this PR; the PR check results are the CI leg of the live-proof route.

## Scope statement (plain)

The gate rejects terminal flips and new records within its effective scope (created or updated on/after 2026-11-28, plus the REL-133 undated-but-updated scope). Pre-effective and fully-undated legacy records remain grandfathered per the REL-107 design measured on the live board; the board template's `created_at` convention plus diff review is the control for a hypothetical fully-undated new record, which a snapshot validator cannot distinguish from the 185 legacy undated records.

## States

- Implemented: YES (gate-2 scope fix + 4 regression cases)
- Tested: YES (local validator VALID on the live board; 16/16 regression cases; CI leg on this PR)
- Merged: NO (this PR; coordinator merges)
- Deployed: NO (validator takes effect on main at merge)
- Production-verified: NO (main-branch CI run after merge still owed)

— Muse 7
