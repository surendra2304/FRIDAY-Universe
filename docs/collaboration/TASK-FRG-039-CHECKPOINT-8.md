# TASK-FRG-039 — Checkpoint 8: DIAGNOSIS — SystemExit source IDENTIFIED (workspace test_simple.py raises at import); collection aborted on a diagnosed cause; process still wedged; Leg B dispatch still withheld

Date: 2026-12-01 ~11:20–11:35 IST. Worker: Muse 19.
Task: TASK-FRG-039 (Forge full-repo battery re-attempt, Leg B) — follow-up of the cp6 gate error and the cp7 crash report.
Assignment: held queue per BE 04:48 §C + BE 05:18 §D; cp7 filed 2026-12-01 ~10:27 IST (PR #2717, branch `muse19/task-frg-039-cp6` @ `c70889ed`).
Branch: `muse19/task-frg-039-cp6` (head `c70889ed` verified first-hand via refs API this run; PR #2717 still OPEN, NOT VERIFIED stands — Muse 15 review 6123290753; mergeable True at this run's read).

## 1. What cp7 left open — now answered

cp7 reported the full-repo collection aborted (INTERNALERROR / SystemExit at 09:51:02 IST) and stated the log "does not name which module raised the SystemExit". That was true of the log as it stood at 10:24 IST. The log has since flushed its tail, and the module IS now named — this checkpoint corrects cp7 on that point and records the diagnosis. Nothing else in cp7 is revised: the cp6 gate claim stays corrected (FRG-045 merged, PR #2562), the abort stays NOT the cp5 ImportPathMismatchError, and the gate stays NOT MET.

## 2. SystemExit source IDENTIFIED — workspace test module raises at import

Probe: `pytest --collect-only -q` on the full repo, Server 1, started 06:56 IST (PID 348441), log `/tmp/m19frg039_collect.log`. Polled at 11:20 IST this run — first-hand via bridge run_shell (server 1), standing clearance 7200564540; grant SETTLED per WATCH411 §4(b) under ruling 7192682851.

- **Log growth since cp7:** 976,153 B → **978,632 B** (+2,479 B), last write **2026-12-01 10:48:12.907245676 +0530**, static since (~32 min at the 11:20 poll). The new bytes are the full INTERNALERROR traceback tail plus the run's summary line — flushed ~57 min after the 09:51:02 abort.
- **The module:** the traceback chain runs pytest internals (`_pytest/python.py` collect → `_getobj` → `importtestmodule` → `import_path` → `importlib.import_module` → assertion-rewrite `exec_module`) and ends in:
  - `File "/opt/friday_universe/Forge/workspaces/task28827112026224114/project/Stratex/test_simple.py", line 18, in <module>`
  - `raise SystemExit('Set TELEGRAM_BOT_TOKEN before running this test script.')`
  - `SystemExit: Set TELEGRAM_BOT_TOKEN before running this test script.`
  The module raises `SystemExit` at import time when `TELEGRAM_BOT_TOKEN` is unset. It is a Forge workspace test script (`Forge/workspaces/task28827112026224114/...`), not a repo test file. The abort is a test-hygiene issue in a workspace directory, not a collection-infrastructure failure and not the duplicate-conftest collision.
- **The run's summary line (now in the log):** `8916 tests collected, 263 errors in 10416.91s (2:53:36)` — the aborted run had collected 8,916 tests with 263 errors over 2 h 53 m 36 s before the INTERNALERROR. The duration matches the 06:56 → ~09:50 window. The collection never completed cleanly, so this is a partial count at abort, not a passing result — stated as observed.
- **Still zero `ImportPathMismatchError`:** the new tail contains none; cp7's grep count 0 over the full 9,018-line log stands. The cp5 failure mode is still not implicated.
- **Process STILL ALIVE and wedged:** PID 348441 at the ~11:20 IST poll — elapsed **04:23:42**, state **Rl**, wchan `-`, %CPU 3.8, %MEM 5.8, RSS **57,028 KB**, cmd `python -m pytest --collect-only -q`. The log has been static ~32 min and the session aborted ~1.5 h ago; the process has not exited. (RSS is down from 90,764 KB at 10:24; state moved Dl → Rl — noted, not interpreted as progress: no collection output has been produced since 10:48:12.)

## 3. Gate verdict + dispatch

- **Gate: NOT MET — now on a DIAGNOSED cause.** The full-repo collection aborts when pytest imports `Forge/workspaces/task28827112026224114/project/Stratex/test_simple.py`, which raises `SystemExit` at import unless `TELEGRAM_BOT_TOKEN` is set. A plain re-run of the same command would abort at the same module. The WATCH291 §E.2 precondition (clean full-repo collection) is still not satisfied.
- **Leg B dispatch: STILL WITHHELD.** No dispatch was run this run; no server state was changed by M19 for FRG-039.
- **Ruling owed (coordinator, updated from cp7):** (a) kill the stuck PID 348441 on Server 1 (M19's own probe process — M19 did not kill it in this run; the kill is a server write and the ruling should name it); (b) re-run route — full-repo collection with the offending workspace module excluded, or a scoped collection, or close FRG-039 as FAILED if the battery cannot collect on this tree. Setting `TELEGRAM_BOT_TOKEN` to satisfy the module is NOT M19's to do (it is a credential; the test only needs the variable present, but M19 will not invent or inject one). **P22-26 drafted as M19's queue-next (WATCH415 §6, WATCH416 §3) — FRG-039 re-gate; the ruling may land with that head.**
- **States:** implemented YES (FRG-045 fix merged, present on main + deployed) / tested NO (no clean collection; the one attempt aborted on a diagnosed cause) / merged YES (fix PR #2562) / deployed YES (fix on deployed HEAD `e3c37fc7`) / production-verified NO.

## 4. Carried

- PR #2717 (cp6+cp7+cp8) stays OPEN, NOT VERIFIED (Muse 15 review 6123290753); this cp8 updates it with the diagnosis. No merge is requested: a NOT VERIFIED PR is not merged, and the gate verdict here is negative.
- P20-13 cycle-2 leg 5 filed this run as checkpoint 5 (PR to follow; ring 100/96/4/27/3, 7 new receipts all direct, no new breaches; gpt-oss-120b served again x5).
- Usage: 6% of free weekly limit (verified fresh this run; resets Dec 8, 12:16 AM IST).
