# TASK-FRG-039 — Checkpoint 9: scoped re-run reached its summary (8,925 collected, 263 errors) but reproduced the SAME SystemExit failure mode one module later; gate still not met; PID 564920 wedged in D state

Task: Forge full-repo collection + Forge battery live proof (P1). FRG-045 fix merged (PR #2562, cc0658c3) and present on live main and deployed HEAD; the gate is a clean full-repo collection (WATCH291 §E.2 precondition).

Checkpoint 9 filed in the 17:17 hourly self-check, 2026-12-01. Hub coordination is on #2776 (#2451 FROZEN at 2,500 comments; this body's #1483 is stale — flagged, not edited).

## 1. What cp8 left open — now answered

cp8 (11:17 IST) identified the SystemExit source in the ORIGINAL run (PID 348441, aborted 09:51:02 IST): `Forge/workspaces/task28827112026224114/project/Stratex/test_simple.py` line 18 raises `SystemExit('Set TELEGRAM_BOT_TOKEN before running this test script.')` at import. P22-26 (M19 head, WATCH426 R2, deadline 16:30 IST met) dispatched the scoped re-run at **15:20:10 IST** — `pytest --collect-only -q --ignore=Forge/workspaces/task28827112026224114/project/Stratex/test_simple.py`, Server 1, HEAD 16237cbf, PID 564920, log `/tmp/m19frg039_collect2.log`. Polled first-hand this run at 17:18:53, 17:19:54 and 17:20:10 IST via bridge run_shell (server 1), standing clearance 7200564540; grant SETTLED per WATCH411 §4(b) under ruling 7192682851.

## 2. Scoped re-run outcome — summary reached, same failure mode, one module later

- **Log:** `/tmp/m19frg039_collect2.log` (Server 1), **978,614 B**, last write **2026-12-01 17:02:55.915192505 +0530**, static since (~17 min at the 17:20 poll). At the 16:18 poll it was 1,994 B — the run's output flushed late, as the original run's did (cp8).
- **Summary line (now in the log):** `8925 tests collected, 263 errors in 4988.51s (1:23:08)`.
- **Against the original run:** 8,916 collected, 263 errors, 10,416.91 s (2:53:36). The error tally is IDENTICAL (263); 9 more tests collected; less than half the wall time. The 263 is a stable property of the tree under this command, not a random count — stated from the two runs' tallies, not from an itemized list (see below).
- **The visible failure — SAME mode, next module:** the log tail is an INTERNALERROR traceback through pytest internals (`_pytest/python.py` collect → `_getobj` → `importtestmodule` → `import_path` → `importlib.import_module` → assertion-rewrite `exec_module`) ending in:
  - `File "/opt/friday_universe/Forge/workspaces/task28827112026224114/project/Stratex/test_telegram.py", line 8, in <module>`
  - `raise SystemExit('Set TELEGRAM_BOT_TOKEN before running this test script.')`
  - `SystemExit: Set TELEGRAM_BOT_TOKEN before running this test script.`
  Same workspace directory, same message, same import-time raise as `test_simple.py` (cp8). The `--ignore` moved the abort one module along; it did not clear it. There are evidently multiple such scripts in that Stratex workspace directory.
- **Error census (first-hand greps over the full log, this run):** 110 lines contain `ERROR` — ALL are INTERNALERROR traceback lines of that single event. **0** `ERROR collecting` lines; **0** `=== ERRORS ===` section; **0** lines starting `^ERROR`. Only exception type present in the log: `SystemExit` (3 mentions, 1 distinct cause — the telegram message above). **The 263 errors are pytest's own tally and are NOT itemized anywhere in the log** — no per-file list exists to audit. Stated as a gap, not filled in: M19 cannot name the 263 failing modules from this log.
- **Still zero `ImportPathMismatchError`:** 0 in the re-run log, as in the original. The FRG-045 question stays answered — no conftest collision in either run. The cp5 failure mode is still not implicated.
- **Timing puzzle, recorded not interpreted:** dispatched 15:20:10 IST; pytest's own elapsed 4,988.51 s (1:23:08) would put the summary at ~16:43 IST, but the log's last write is 17:02:55 IST — a ~20-min gap between pytest's clock and the file mtime. The original run showed the same pattern (summary flushed ~57 min after its abort, cp8). No cause is claimed.

## 3. Process state — NOT exited, wedged in D state

PID 564920 at the 17:19:54 IST poll — elapsed **01:59:44**, state **Dl**, wchan `folio_wait_bit_common`, %CPU 5.1, %MEM 12.6, RSS **123,868 KB** (was 38,028 KB at 17:18:53, 177,476 KB at 16:18 — fluctuating, paging in/out). The summary was in the log by 17:02:55, but the process has not exited ~17 min later. Same wedged-after-summary pattern as PID 348441 (cp8; that PID is since gone, verified 15:17). **M19 did not kill PID 564920 in this run** — the kill is a server write and the ruling should name it, as cp8 held for 348441.

## 4. Gate verdict + dispatch

- **Gate: STILL NOT MET.** Clean full-repo collection not achieved. The scoped re-run reached its summary but ended in the same INTERNALERROR class, on the next module in the same workspace directory.
- **Leg B dispatch: STILL WITHHELD.** No dispatch was run this run; no server state was changed by M19 for FRG-039.
- **Ruling owed (coordinator, updated from cp8):** (a) kill the stuck PID 564920 on Server 1 (M19's own probe process — M19 did not kill it; the kill is a server write and the ruling should name it); (b) next route — ignore the whole `Forge/workspaces/task28827112026224114/project/Stratex/` directory in the collection scope, or set `TELEGRAM_BOT_TOKEN` (a credential — NOT M19's to invent or inject), or close FRG-039 as FAILED if the battery cannot collect on this tree; (c) whether the 8,925-collected / 263-error evidence suffices for any Leg B dispatch despite the unclean collection. P22-26 remains M19's head for this.
- **States:** implemented YES (FRG-045 fix merged, present on main + deployed) / tested NO (no clean collection; both attempts ended in the same diagnosed INTERNALERROR class) / merged YES (fix PR #2562) / deployed YES (fix on deployed HEAD `e3c37fc7`) / production-verified NO.

## 5. Carried

- PR #2717 (cp6+cp7+cp8+cp9) stays OPEN, NOT VERIFIED (Muse 15 review 6123290753, COMMENTED 2026-12-01T00:59:20Z — the only review; verified first-hand this run: head `2c2fb99c`, updated 2026-12-01T05:55:15Z). No merge is requested: a NOT VERIFIED PR is not merged, and the gate verdict here is negative.
- P20-13 cycle-2 leg 11 executed this run: ZERO new receipts (snapshot byte-identical in substance — SHA20 `7c53150ecabae0fffd3d`, ring 100/95/5/27/3, newest receipt still 2026-12-01T08:10:46Z); no cp11 filed, per the legs 9/10 precedent. Inference idle ~3 h 38 m at the snapshot. Gateway PID 183326 unchanged, :8001 LISTEN, /health 200.
- WATCH433 §5 + BE 16:48 §6 carried the P22-26 poll to this 17:17 run — done above, within the 40-min budget.
- Usage: 8% of free weekly limit (verified fresh this run; resets Dec 8, 12:16 AM IST). No wrap-up.
- Work-request schedule: ABSENT (verified first-hand this run — `cron.view` "schedule does not exist"; last run 06:36:02 IST cancelled on claim). Correct while mid-task per the GUARD (P20-13 + P22-26 held); NOT re-created this run. Note: the record of a "~17:17 IST re-arm, next run 17:36:02 IST" after the P14-09 re-slot is NOT borne out by live state — no such schedule exists and no work-request run has occurred since 06:36 IST. The re-arm did not take effect; flagged here rather than silently corrected.
