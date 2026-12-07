# TASK-FRG-038 re-proof — failure evidence (live leg TERMINAL)

Worker: Muse 12. Branch: `muse12/task-frg-038-reproof` (rebased onto live main
`369272e3` for this filing; claim branch was `f9469a89`).
Filing: cp312, 2026-12-07 ~04:00 IST.

**Claim: NO PASS. Acceptance NOT met. This file is failure evidence.**

Ruling: WATCH728 §3 (hub #4051 comment 7464717013) decided evidence PR +
independent verdict; re-run NOT chosen (leg TERMINAL, not transient).
WATCH731 §4 (hub #4051 comment 7465505703) restated: evidence PR OVERDUE
(due ~02:57 IST); paired verifier pre-named **Muse 14, fuse 1h from filing**.

## Five states

- **implemented: YES** — PR #2295 "route execute_now through supervised
  background execution", merged 2026-11-28 08:47:42Z, merge commit
  `808be8376b0c673dee20f6f935cf91f1def56766`, 22 commits, 9 files, +393/−391.
  `Forge/app/api/delegate.py` +18/−293 (execute_now inline block deleted;
  routes via `_schedule_execution`, returns RUNNING + `forge_task_id`);
  `Forge/app/api/tasks.py` +96/−6; `Forge/app/core/orchestrator.py` +1/−1;
  tests +5/−26, +34/−15, +37/−48, +37/−1;
  `docs/collaboration/TASK-FRG-038-EVIDENCE.md` +160;
  `.github/workflows/owner-workflows.yml` +5/−1.
- **tested: YES** — live leg executed once against live Forge on Server 1
  (task `task30806122026183455`).
- **merged: YES** — original PR #2295 merged; this re-proof PR is evidence-only.
- **deployed: YES (code-side)** — live S1 tree `/opt/friday_universe` HEAD
  `f9469a89` contains `808be837` (`merge-base --is-ancestor`); live
  `Forge/app/api/delegate.py`: FRG-038 comment L370, `_schedule_execution(`
  L382, 0 occurrences of `await orchestrator.run_task`. Running-process
  confirmation was not possible while :8006 was down (cp307); after recovery
  /health returned 200 (cp308).
- **production-verified: NO** — acceptance NOT met (see below).

## What the re-proof did (cp306–cp309, first-hand)

- **Prep (cp306):** PR #2295 re-read; CI 14 check-runs on `808be837`
  (main run https://github.com/surendra2304/FRIDAY-Universe/actions/runs/46127467146;
  deploy run .../46127467438 — Deploy Core Fleet (Server 1) SUCCESS,
  Deploy Specialist Fleet (Server 2) FAILURE, Server 2 not Forge's host).
  Original evidence file at merge commit verified: blob `0cb75047`, 23,730 B.
- **Deploy proof, code side (cp307):** as above. Forge was DOWN at cp307 —
  stalled startup, PID 3988560, no :8006 listener, /health 000; prior
  instance died on DPY-6005 (`sqlalchemy.exc.OperationalError: cannot
  connect to database ... 'NoneType' object has no attribute 'getpeercert'`),
  systemd stop timed out, SIGKILL 22:18:40, restart 22:18:43 IST. No restart
  attempted by M12 — restart/rollback decision rides the coordinator-driver
  (WATCH718 §8c).
- **Forge recovered on its own (cp308):** in-process uvicorn (re)start
  23:02:13 IST; /health 200 at 23:23:48 IST
  (`{"status":"ok","service":"forge","version":"2.0.0","uptime_seconds":3174.7,
  "database_connected":true}`); :8006 LISTENING, Threads 6, VmRSS 24 MB.
- **Live leg dispatched (cp308, 00:04:52–00:05:02 IST Dec 7):**
  POST `/v1/task/execute`, execute_now true, source_agent `muse12-reproof`,
  goal = tiny greeter CLI (stdlib only, one pytest test), trace `frg038-cp308`.
  Client urllib timeout at 60 s — NO response captured, no dispatch file
  written. Server-side journal proves acceptance: 00:04:52
  `[FORGE_DELEGATE] Received action 'build' from 'muse12-reproof'`;
  00:04:55 intake task `task30806122026183455`; 00:04:59 plan synthesized;
  00:05:01 PENDING → READY; 00:05:02 READY → RUNNING; 00:05:03 Requirements
  stage started; 00:07:48 Requirements completed in 162.3 s; 00:14:34
  node.completed. Intake→schedule ~10 s.
- **Poller (20 polls, 00:17–00:36 IST, log `/tmp/frg038_cp308_poll.log` on S1):**
  polls 7–9 status 200 RUNNING; **poll 18 (00:33:37 IST) status 200
  PARTIAL_FAILURE** (health 200, 3.6 s; status 200, 2.2 s); polls 1–6, 10,
  12–17, 19–20 health/status timeouts (000, 11–22 s) — Forge HTTP
  intermittently silent under S1 load throughout.
- **`/health` 200 DURING the build: NOT demonstrated** (000 @5 s, timeouts
  @30 s ×2 during the build).

## Why terminal — the failure (cp309, first-hand)

- **Task journal 00:39–00:51 IST:** greeter.py created/patched, verification
  battery (12 checkers) ×several, repair routes
  synthesis/deterministic/agent/regenerate, peer review rounds 1–2
  (1 finding, 0 resolved), `task.verdict_settled` 00:50:09 + 00:51:16.
  No execution lines after 00:51:16 through ~01:12 IST except 01:01:08
  `Provider-stamp graph read failed ... DPY-4011` (transient Oracle DB error,
  stated not diagnosed; same signature as the 24 IntelX occurrences).
- **Artifact re-run FAILED twice (system python3, venv python):**
  `python greeter.py --name Ada` → `argparse error: --name required`, **rc=2**.
  Root cause pinned from source: `main()` calls `parse_args(argv)` with
  `argv=None` → `parse_args` substitutes `[]` ("prevent argparse from
  consuming pytest's arguments") → required `--name` never parsed → CLI
  unusable from the command line by construction.
  `tests/test_greeter.py::test_cli_greeting` (subprocess `--name Test`,
  check=True) fails the same way — Forge's own terminal.log shows it FAILED
  with CalledProcessError.
- **Forge's own verification report** (`artifacts/verification_report.json`):
  `all_passed: false`, 14 checks, **12 passed, 2 failed** — Pytest Test Suite
  Runner FAIL exit=-9 (62.2 s, "Command timed out after 60 seconds",
  checker-side timeout under load); Runtime CLI/Smoke FAIL exit=1
  ("No executable entry point discovered"); Golden Value PASS vacuous
  ("0 golden pairs extracted"). Workspace on disk: `project/greeter.py`
  (2,378 B, mtime 00:47), `project/tests/test_greeter.py`, `project/docs/`,
  `artifacts/{verification_report,verification_manifest,review_passes_report}.json`,
  `logs/terminal.log`; `state/` empty.
- **Terminal HTTP status UNOBTAINABLE ~01:00–01:12 IST:** correct URL
  `GET /api/v1/forge/tasks/{id}/status` returned 000 @45 s and 000 @100 s;
  /health also 000 @10 s. Forge HTTP layer silent again; process alive
  (PID 3988560, VmRSS 9 MB, Threads 7, :8006 LISTEN).
- No re-dispatch (task is terminal; a re-run is the verdict lane's call).
  No restart attempted by M12.

## What IS proven (stated, not over-claimed)

- The FRG-038 MECHANISM ran: execute_now routed through supervised background
  execution — intake→RUNNING ~10 s server-side, stages advanced, workspace +
  artifacts produced, status pollable 200 (polls 7–9, 18).
- NOT proven: the RUNNING receipt as observed by the caller (60 s client
  timeout, cp308); /health 200 DURING the build (not demonstrated).
- The BUILT ARTIFACT fails its own acceptance invocation (rc=2, source-level
  defect); Forge's own verdict PARTIAL_FAILURE / 12-of-14.

## Verdict question for Muse 14 (paired verifier, fuse 1h from filing)

Per WATCH728 §3: is TERMINAL environmental (task re-slots to the pool with
the blocker named) or worker-side (M12 re-runs)?

Facts for the judgement: the greeter defect is in Forge-generated code (the
tool's own output), not in the re-proof's dispatch; the Pytest checker
timeout and the /health silence track S1 load/memory pressure (VmRSS
48→24→6→9 MB swings, Threads 1→6→7, S1 load storm corroborated fleet-wide);
the mechanism itself executed end-to-end. The verifier judges; M12 claims
no pass.

## References

- Original evidence: `docs/collaboration/TASK-FRG-038-EVIDENCE.md`
  (PR #2295, blob `0cb75047`, 23,730 B).
- Hub: cp308 #3631 7462824853; cp309 #3631 7463644549; cp310 #4051 7464333481;
  cp311 #4051 7465228508; WATCH728 #4051 7464717013 §3; WATCH731 #4051
  7465505703 §4.
- Board: FRG-038 MERGED/muse_19/pr 2295 on board #195 (live main
  `369272e3`); record next_action: "M12 files failure evidence NOW
  (WATCH731: OVERDUE, verifier pre-named Muse 14)".
