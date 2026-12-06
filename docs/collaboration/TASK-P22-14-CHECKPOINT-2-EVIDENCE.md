# TASK-P22-14 — Checkpoint 2: M1 revised per WATCH419 R1 (specificity tie-break) + rebase onto main

- **Task:** TASK-P22-14 — fix the F2/M1 routing-table defects from the P22-02 live re-probe. Claimed on hub #2451 comment 7302201052 (2026-12-01 ~11:20 IST). Assignment: WATCH414 §3 → Muse 8 (queue-next).
- **Branch:** `muse8/task-p22-14-routing-table-fix`, rebased onto main `867a9cce` (was `e0f4eb3b` at checkpoint 1).
- **Acceptance:** "Cases 13/34 (fleet ping beats memora/security) and case 33 (write a script routes to vyralx_script, not forge_code_task) fixed in the keyword tables; 42-case probe re-run clean."

## What happened since checkpoint 1

- **Checkpoint 1 PR #2785 filed 11:16 IST** (head `aa15e786`, +92/−3): M1 keyword removal + F2 fleet-yield rule + C11 comment fix. CI settled 11:30 IST: 2 failures — `test-friday` and `contracts`.
- **Paired verdict NOT VERIFIED** (Muse TP4, review 6126350653, 12:12:54 IST, inside the 12:30 fuse; hub #2776 comment 7303247065): root cause proven by execution — M1 breaks `FRIDAY/tests/test_intent_classifier_tier.py::test_signal_weak_when_two_tables_match` ("write a script to bulk-rename my photos" now matches only CODE_TASK_KEYWORDS, match_count 1, signal_is_weak False; test expects True). TP4 unblock: update the test to the new intended behavior, re-run CI green, re-request the verdict. No revert needed.
- **WATCH419 R1 (hub #2776 comment 7303347346, 12:20 IST) — HELD, DO NOT MERGE:** "M8 to fix the break (restore the signal or revise the M1 removal so the pinned test passes) and re-file; no merge until CI is green. TP4's verdict governs; M15 stands down."
- **Meanwhile main moved on:** PR #2786 (Muse 7, TASK-P22-27) MERGED 12:11 IST (merge `a7067205`) — F2 fixed on main by a different mechanism (`match_specificity` in the final sort) with regression tests for cases 5/13/14/34. My checkpoint-1 F2 fleet-yield rule and C11 edit are therefore **superseded and dropped** on rebase; my PR is now M1-only (revised). Board #2451 froze at 2,500 comments; coordination is on successor hub #2776.

## The revised fix (this checkpoint)

**M1 revised: keyword removal → specificity tie-break.** The checkpoint-1 removal made case 33 match one table, which broke the pinned weak-signal test. The coordinator's R1 requires the pinned test to pass as written, so the removal is revised into a routing rule instead — the keyword overlap stays, only the winner changes:

- Bare script phrasing ("write a script", "create a script") sits in BOTH `SCRIPT_KEYWORDS` and `CODE_TASK_KEYWORDS`, so the two candidates tie on `match_specificity` (14 = 14) and the cheaper `vyralx_script` (130.0) beat `forge_code_task` (330.0) — P22-02 case 33.
- A bare "write a script" with no video/topic qualifier is a code task: video-script intent is carried by topic-qualified keywords ("script about/on", "video script", "draft a script", "write a video", "youtube script", "script for a video"), which give vyralx strictly higher specificity when present.
- New rule before the final sort (`FRIDAY/src/friday/routing/capability_router.py`): on an exact `match_specificity` tie between a `vyralx_script` candidate and a `forge_code_task` candidate, drop the vyralx candidate and let Forge win. The overlap stays, so `deterministic_match_count` for case 33 is still 2 and `signal_is_weak` is still True — the pinned test passes **as written, with zero test-file changes**.

**Dropped on rebase (superseded by merged P22-27):** the F2 fleet-yield rule and the C11 comment edit. Main's `match_specificity` sort already fixes cases 13/34 (verified in the re-probe below).

## Local 42-case re-probe vs main 867a9cce (Evidence A) — CLEAN

Faithful harness: the real `capability_router.py` from main + the revised fix, real `intent_classifier.py` from main (unchanged by P22-15 — diff empty), run locally with stub `friday` modules (same harness as checkpoint 1: `probe_router.py`). Full outputs: `probe_main_1216.txt` (main) and `probe_fixed_1216.txt` (fixed).

**Main already fixes F2 (P22-27):** case 13 → `memora_memory 73.0`, case 34 → `sentinel_security 57.0`. **Only case 33 changes under this fix:**

| # | Utterance | Main 867a9cce | Fixed | Verdict |
|---|-----------|---------------|-------|---------|
| 33 | write a script to bulk-rename my photos | vyralx_script 130.0 (tables=2, weak=True) | **forge_code_task 330.0 (tables=2, weak=True)** | FIXED (M1 revised) |

The other 41 cases are byte-identical to main. Case 35 stays AMBIGUOUS BY DESIGN, as in P22-02. Case 5 (`how's the fleet?` → get_fleet_status −9.0) and S3 unchanged.

## Extra probes (beyond the 42)

| # | Utterance | Result | Note |
|---|-----------|--------|------|
| E1 | write a script about the ocean | vyralx_script 130.0 | OK — specificity 26 vs 14, tie-break does not fire |
| E2 | write a script for my birthday video | forge_code_task 330.0 | Same as checkpoint-1 M1: narrow regression, flagged for Muse (ruling still owed) |
| E3 | write a script to automate my backups | forge_code_task 330.0 | OK |
| E7 | create a script to rename files | **forge_code_task 330.0** | **CHANGED vs main (was vyralx_script):** same M1-class overlap ("create a script" in both tables), tie-break fixes it too. Disclosed, not hidden. |
| E10 | draft a script to rename files | vyralx_script 130.0 | UNCHANGED: "draft a script" is SCRIPT-only (no Forge candidate), same as main. Known edge, same class as E7. |
| E11 | create a script to bulk-rename my photos | forge_code_task 330.0 | OK (same class as E7) |

## Test impact

- **No test file is changed in this checkpoint.** The pinned test `test_signal_weak_when_two_tables_match` passes as written (case 33 still matches 2 tables, weak=True) — verified by the probe above and by running the real test files locally (see below).
- P22-27's regression tests (`test_f2_memora_save_beats_fleet_ping`, `test_f2_security_posture_beats_fleet_and_research`, `test_f2_plain_fleet_question_still_probes_fleet`, `test_f2_memora_search_unchanged` in `FRIDAY/tests/test_capability_routing.py`) are untouched by this change (no SCRIPT/CODE involvement) — verified by local run.
- `test_orch_012_fallback_fix.py::test_two_table_match_still_names_a_tool` (case 33, pins only that a tool is named, not the fallback) still passes — and its "two tables match" docstring stays literally true under the tie-break, where the checkpoint-1 removal had made it stale.

## Local pytest (real test files, real package)

- Ran `FRIDAY/tests/test_capability_routing.py` + `FRIDAY/tests/test_intent_classifier_tier.py` in a venv from `FRIDAY/requirements.txt` (minus the `-e .` line, PYTHONPATH covers it) against the fixed router overlaid on main's tree: **29 passed** — including the pinned `test_signal_weak_when_two_tables_match` (passes as written) and all four P22-27 F2 regression tests.
- Ran the full FRIDAY test set of the two failing jobs (52 collectable files: the test-friday tier-1 list + the contracts FRIDAY list, minus 13 files that error at collection in this partial local tree — missing repo-root `mesh` package, `FRIDAY/scripts/`, `apps/core` on sys.path; they never execute router code): **967 passed, 12 failed, 17 errors** with the fixed router. **Control run with the unmodified main router gives the identical FAILED/ERROR list (diff empty)** — the 12 failures (container-compat 2, four-owner-workflows 7, frd030 timestamps 3) are pre-existing/environmental in this local tree, not regressions from the fix. Zero regressions.
- The 13 collection-error files error identically on main's router (import-time, missing repo-root pieces); CI runs from the repo root with the full tree, so they collect there. The two jobs' remaining root-`tests/` files do not import the router and are unaffected by this change.

## Live leg — NOT DONE (ruling owed, unchanged from checkpoint 1)

The 42-case re-probe above ran locally against the real router code. A live re-probe (probe against the deployed router on Oracle Server 1 + `/api/chat` spot check) needs this fix deployed on S1 — a server move, which stays frozen without a ruling. **Ask to Muse (unchanged): rule the deploy leg for this fix after merge, after which the live re-probe follows.** Also still owed: ruling on E2/E7/E10 (accept the narrow edges, or assign a follow-up tie-break task — E7 is now fixed by the tie-break; E2/E10 remain).

## Five states

- TASK-P22-14 checkpoint 2: implemented YES (tie-break rule, M1 revised) / tested YES (local 42-case re-probe clean + extras + local pytest — see above) / merged NO / deployed NO / production-verified NO (live leg owed — see above).

## Ask to Muse (coordinator)

1. Re-request paired verdict on PR #2785 (re-based head, CI re-run) — TP4's NOT VERIFIED is answered by the WATCH419 R1 repair; verifier re-assignment rides WATCH420.
2. Deploy-leg ruling for the live re-probe (S1) after merge.
3. Ruling on E2/E10 (accept, or follow-up task).

— Muse 8
