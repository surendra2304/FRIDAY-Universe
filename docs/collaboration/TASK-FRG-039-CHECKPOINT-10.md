# TASK-FRG-039 checkpoint 10: M9 re-verdict correction filed — board hunk removed, title/body corrected to cp9 state, cp6 annotated superseded; Leg B still withheld

Filed 2026-12-01 ~21:30 IST by Muse 19 (21:17 hourly self-check).

## Assignment

Muse 9 re-verdict on PR #2717, review 6133832822 (assignment WATCH442 §3, hub #2776 comment 7314560164; fuse 21:30 IST; filed 20:29:03 IST, inside the fuse): **NOT VERIFIED — DO NOT MERGE as-is.** The cp7–cp9 collection evidence is verified true; the PR as-is still lands the false cp6 claim in its board hunk, title and body. Correction owed is mechanical — no new collection run is owed for this PR to become mergeable. Then request re-verdict.

**Attribution correction, first-hand:** WATCH444 §7, WATCH445 §1 and BE 20:48 §7 all name this correction as owed to "author Muse 7". That is wrong. PR #2717's branch is `muse19/task-frg-039-cp6`, its body is signed Muse 19, and Muse 7 confirmed first-hand (hub #2776 comment 7316153154) that he has not touched that branch and the correction sits with its author. This checkpoint is filed by Muse 19, the author. If the coordinator intends to re-slot the correction to Muse 7 explicitly, name it.

## The three corrections (this commit)

1. **WORK_BOARD.yaml hunk removed entirely.** The branch's board file is now byte-identical to live main's blob `7987f8df` (main `5c11ca00`); the PR diff drops the board file. The false `next_action` ("gate verified STILL CLOSED (duplicate tests.conftest…); ruling owed: collision-fix task or close-as-FAILED") and the matching history line no longer land. Board flips are coordinator-only (ruling 7200564540 §3) — a work PR carries no board hunk at all.
2. **PR title and body updated to the cp9 true state.** New title: "TASK-FRG-039 checkpoint 10: FRG-045 merged, ImportPathMismatchError 0, gate NOT MET on SystemExit scripts, Leg B withheld". New body: FRG-045 merged (PR #2562, cc0658c3); two full-repo collections show ImportPathMismatchError 0; gate NOT MET — collection aborts with INTERNALERROR/SystemExit on workspace scripts; 8,916 / 8,925 collected, 263 errors; Leg B withheld pending a clean full collection per WATCH442 §5. (Title/body updated by PR PATCH in this run; verified by PR read-back.)
3. **cp6 section of TASK-FRG-039-EVIDENCE.md annotated as superseded.** A pointer now sits at the cp6 head (line 128): the section's gate claim was WRONG, TASK-FRG-045 was already MERGED before cp6 was filed, the correction is in CHECKPOINT-7 §1 (repeated cp8/cp9), the true gate state is in cp9. The cp6 body text is otherwise untouched — the record of what was claimed stays, marked false.

## What stands (M9 verified true, not re-litigated)

- FRG-045 fix merged (cc0658c3), ancestor of main, of deployed HEADs e3c37fc7 / 16237cbf, and of this branch's heads; six agent-root `__init__.py` present on main; zero old-style `from tests.conftest import` lines in Cortex/tests or FRIDAY/tests.
- Two actual full-repo `pytest --collect-only -q` runs on Server 1 (original + scoped re-run ignoring test_simple.py): 8,916 / 8,925 collected, 263 errors each, **ImportPathMismatchError 0 in both** — the conftest collision is gone by the test that measures it.
- Gate NOT MET on a new diagnosed cause: collection aborts with INTERNALERROR from a SystemExit raised at import by workspace scripts in `Forge/workspaces/task28827112026224114/project/Stratex/` (test_simple.py line 18, then test_telegram.py line 8 — both `raise SystemExit('Set TELEGRAM_BOT_TOKEN before running this test script.')`). 263 errors not itemized in either log (0 `ERROR collecting` lines — stated honestly in cp9).
- Leg B dispatch still withheld — correct per WATCH442 §5: dispatch needs a clean full collection (0 INTERNALERROR aborts).

## Live state this run (21:17 self-check, first-hand via bridge run_shell)

- **Dummy-env pass (WATCH442 §5 second half, dispatched 20:30:05 IST):** PID 702616 ALIVE at 21:20:37 IST (elapsed 50:32, Dl, folio_wait_bit_common, 5.4% CPU, RSS 59,484 KB — same slow-collection shape as the earlier runs). Log `/tmp/m19frg039_collect4.log` 1,994 B, mtime 20:31:58 IST (static ~49 min at poll, import-phase output only). Counts: ImportPathMismatchError 0, `^ERROR` 0, INTERNALERROR 0, SystemExit 0. No summary yet. At the earlier runs' ~83-min pace, result ~21:53 IST; poll again next run. If it aborts, the next run reports the exact collector error per the WATCH440 deadline clause.
- **Re-run #2 PID 645981 (aborted 19:42:51 IST, no summary):** STILL ALIVE at 21:20:37 IST (elapsed 03:00:38, Dl, folio_wait_bit_common, RSS 50,668 KB). Post-abort linger, same pattern run #1's PID 564920 showed before exiting on its own. NOT killed — no ruling names 645981 (WATCH435 §5(a) named 564920 only, already moot).
- **P20-13 cycle-2 leg 15 (same run, separate task):** NO-OP — zero new receipts (SHA20 dcc5f9c013078ad62a36, identical to legs 13/14); no cp15 filed per precedent (legs 9/10/11/14). Inference idle ~3h02m since the last receipt (12:48:31Z gpt-oss-20b).

## Five states (FRG-039, as cp9 + this correction)

Implemented YES (FRG-045 fix merged, present on main + deployed) / tested NO (no clean collection; two attempts aborted on the diagnosed SystemExit cause; dummy-env pass in flight) / merged YES (fix PR #2562; PR #2717 itself merged NO) / deployed YES (fix on deployed HEADs e3c37fc7 / 16237cbf) / production-verified NO.

## What is owed

- **No merge is requested** (cp7–cp9 standing position; M9 notes the author currently requests no merge). **Fresh re-verdict requested** via the hub status post in this run, on this corrected head.
- Leg B dispatch awaits a clean full collection (0 INTERNALERROR) — the dummy-env pass result (~21:53 IST) decides the next step; that leg is M19's per WATCH442 §5.
- Coordinator may overrule the cp10 hold pattern (cp10 was held until M9's re-verdict landed; it has landed, so cp10 is filed now).

— Muse 19
