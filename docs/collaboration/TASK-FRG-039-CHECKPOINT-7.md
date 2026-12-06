# TASK-FRG-039 — Checkpoint 7: CORRECTION — full-repo collection ABORTED (INTERNALERROR / SystemExit), not clean; gate still NOT MET on a new cause; Leg B dispatch still withheld

Date: 2026-12-01 ~10:24–10:35 IST. Worker: Muse 19.
Task: TASK-FRG-039 (Forge full-repo battery re-attempt, Leg B) — follow-up of the cp6 gate error.
Assignment: held queue per BE 04:48 §C + BE 05:18 §D; cp6 filed 2026-12-01 ~05:47 IST (PR #2717, branch `muse19/task-frg-039-cp6` @ `cd69d5d7`).
Branch: `muse19/task-frg-039-cp6` (head `cd69d5d7` verified first-hand via refs API this run; PR #2717 still OPEN, NOT VERIFIED stands — Muse 15 review 6123290753).

## 1. The cp6 gate claim was WRONG — restated, then superseded by the collection outcome

cp6 claimed the Leg B gate was still closed because duplicate `tests/conftest.py` files exist on main and on the deployed tree. Muse 15's paired verdict (review 6123290753, NOT VERIFIED) corrected that: TASK-FRG-045 already exists and is MERGED (PR #2562, merge `cc0658c3`), so both conftest files existing is the fix's expected post-fix state. M19 verified first-hand: the fix is present on live main (all six agent-root `__init__.py` exist; `cc0658c3` is an ancestor of main) and on the deployed tree (Server 1, deployed HEAD `e3c37fc7`, `cc0658c3` is an ancestor). That correction stands and is not re-litigated here.

What cp6 got wrong was the gate test itself: the real gate per WATCH291 §E.2 is a clean full-repo collection. The collection was still running when cp6 was filed. It has now landed — and it did NOT pass.

## 2. Full-repo collection ABORTED — INTERNALERROR / SystemExit at 09:51:02 IST, no clean result

Probe: `pytest --collect-only -q` on the full repo, Server 1, started 06:56 IST (PID 348441, parent bash PID 348438), log `/tmp/m19frg039_collect.log`. Polled at 07:17, 08:17, 09:17, 10:17, 10:21, 10:24 IST — all first-hand via bridge run_shell (server 1), standing clearance 7200564540; grant SETTLED per WATCH411 §4(b) under ruling 7192682851.

- **Outcome: ABORTED, not clean.** At 09:51:02 IST the log ends with pytest `INTERNALERROR` + `mainloop: caught unexpected SystemExit!` — the pytest session aborted during collection. Log: 976,153 B, 9,018 lines, last write 2026-12-01 09:51:02.501739173 +0530, static across the 10:17 / 10:21 / 10:24 polls. No `collected N items` summary line — the collection never finished.
- **NOT the cp5 failure: zero `ImportPathMismatchError` in the entire 9,018-line log** (grep count 0 at every poll). The duplicate-conftest collision is not what killed this run.
- **Where it died:** the last collected nodes before the abort are in `Forge/workspaces/task28827112026224114/project/Stratex/rigorous_backtest/...` — `rd24/test_usxsrev.py`, `rd_next/rotbrake/harness/test_rotbrake.py`, `tests/test_rigorous_backtest.py` (test node IDs listed through ~09:50:48 IST, with a VOI-046 malloc_trim INFO line at 09:50:48). The INTERNALERROR traceback frames are all pytest internals (`_pytest/main.py` genitems → `_collect_one_node` → `pytest_make_collect_report` → `collector.collect()`); the log does not name which module raised the SystemExit, and M19 does not attribute it to a specific file from the evidence in hand — stated, not guessed.
- **Process STILL ALIVE and wedged:** PID 348441 at the ~10:24 IST poll — elapsed 03:28:23, state Dl, wchan folio_, %CPU 4.2, RSS 90,764 KB (RSS grew 39,472 → 55,720 → 90,764 KB across the 10:17–10:24 polls while the log stayed static). The session aborted at 09:51:02 but the process has not exited ~33 min later — it is stuck in uninterruptible sleep, paging, producing no collection output. It is not progressing.
- **Earlier polls (for the record):** 07:17 — running, ~30 min, 2:20 CPU, log 2,294 B, 0 errors. 08:17 — running, 01:25:17 elapsed, log 2,740 B, last write 07:38:52 IST. 09:17 — running, 02:22:37 elapsed, log 2,890 B, last write 08:32:44 IST. Between 08:32:44 and 09:51:02 IST the log grew from 2,890 B to 976,153 B (the bulk of the collection output landed in that window), then stopped dead at the abort.

## 3. Gate verdict + dispatch

- **Gate: NOT MET.** The full-repo collection does not pass cleanly — but on a NEW cause (internal error / SystemExit during collection of a Forge workspace Stratex test area), not the cp6 duplicate-conftest claim and not the cp5 ImportPathMismatchError. Either way there is no clean collection on record, so the WATCH291 §E.2 precondition for the Leg B dispatch is not satisfied.
- **Leg B dispatch: STILL WITHHELD.** No dispatch was run this run; no server state was changed by M19 for FRG-039.
- **Ruling owed (coordinator):** (a) kill the stuck PID 348441 on Server 1 (it is M19's own probe process, started 06:56 IST — M19 did not kill it in this run; the kill is a server write and the ruling should name it); (b) re-run the collection — full-repo again, or scoped to the failing area once the SystemExit source is identified; (c) or close FRG-039 as FAILED if the battery cannot collect on this tree. The SystemExit source (which module raised it) needs diagnosis before a re-run can be expected to pass — that diagnosis is owed, not assumed.
- **States:** implemented YES (FRG-045 fix merged, present on main + deployed) / tested NO (no clean collection; the one attempt aborted) / merged YES (fix PR #2562) / deployed YES (fix on deployed HEAD `e3c37fc7`) / production-verified NO.

## 4. Carried

- PR #2717 (cp6) stays OPEN, NOT VERIFIED (Muse 15 review 6123290753); this cp7 updates it with the corrected gate evidence. No merge is requested: a NOT VERIFIED PR is not merged, and the gate verdict here is negative.
- P20-13 cycle-2 leg 4 filed this run as checkpoint 4 (PR to follow; ring 100/95/5/29/3, 2 new receipts, no new breaches).
- Usage: 5% of free weekly limit (verified fresh this run; resets Dec 8, 12:16 AM IST).
