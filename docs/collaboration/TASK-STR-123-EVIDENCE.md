# TASK-STR-123 — Evidence

**Task:** Stratex: self-experiment judgement support — trial counter 3980 (POOL 7 xii).
**Acceptance:** "If trial counter 3980 has landed, verify and file it; if still starved, file the load-gate evidence and the smallest safe fix proposal as docs/collaboration/TASK-STR-123-EVIDENCE.md. No env flips without coordinator hub clearance."
**Live-proof route (board):** Stratex daemon on Oracle Server 1, demo only, read-only; trial state + load-gate evidence.
**Method:** read-only bridge `run_shell` on Oracle Server 1 + `git show`/`git grep` on live main (`e7dcfdac`) via Oracle Server 2. No env flips, no restarts, no writes to any server.

## §1 — Verdict: trial counter 3980 LANDED

Counter file: `/opt/friday_universe/Stratex/self_experiments_data/trial_counter.json` (Server 1, read first-hand 2026-11-29 ~17:59 IST):

```json
{
  "value": 3988,
  "seed": 3979,
  "seed_source": "Reconciled 2026-11-20 (TASK-STR-EXP-004; ~/workspace/986-activation/RECONCILIATION.md): EXP-001 seed 3,899 = programme counter at RD-020 ... +4 = 3,903 RD-021 floor reservation — trials 3,900-3,903 allocated but UNEXECUTED ... +76 = 3,979 RD-025 executed trials 3,904-3,979 ...",
  "updated_at": "2026-11-24T03:00:27.109141+00:00",
  "owner": "stratex_self_experiments"
}
```

Counter semantics (`Stratex/self_experiments/counter.py`, main `e7dcfdac`): the loop increments the persistent counter BEFORE judgement; the post-increment value is the trial number. Seed 3,979 is the programme counter after RD-025 (TASK-STR-EXP-004 reconciliation 2026-11-20); a file below the seed raises as tampering. Value 3,988 therefore means trials 3,980–3,988 were judged after the seed.

## §2 — Trials 3980–3988 judged (ledger, first-hand)

`experiments.jsonl`, same data directory, 9 `result` rows (jq extract, Server 1):

| trial | judged (UTC) | verdict | scheduling | load1 |
|---|---|---|---|---|
| 3980 | 2026-11-22 11:58:43 | PROVEN | starvation_breaker | 4.294 |
| 3981 | 2026-11-22 12:23:11 | FORWARD_TEST | load_gate | 0.310 |
| 3982 | 2026-11-22 13:08:11 | FORWARD_TEST | load_gate | 0.384 |
| 3983 | 2026-11-22 13:38:12 | FORWARD_TEST | load_gate | 0.342 |
| 3984 | 2026-11-23 00:38:15 | FORWARD_TEST | load_gate | 0.390 |
| 3985 | 2026-11-23 01:08:15 | FORWARD_TEST | load_gate | 0.550 |
| 3986 | 2026-11-23 01:38:15 | FORWARD_TEST | load_gate | 0.375 |
| 3987 | 2026-11-23 02:53:16 | FORWARD_TEST | load_gate | 0.486 |
| 3988 | 2026-11-24 03:00:27 | FORWARD_TEST | starvation_breaker | 6.347 |

Trial 3980 detail (ledger row): combination_pair `bar_patterns/engulfing@crypto30/1d` + `donchian_turtle/n55_b24@crypto30/1d`, declaration `decl_0007_6471990108`, verdict PROVEN. Trial 3986 (same pair family, n55_b26) is recorded FORWARD_TEST with expectancy +1.0825%, PF 1.1193, 1,044 trades — the ledger rows are internally consistent with the counter (last trial = counter value).

Load-gate note: trials 3980 and 3988 ran via the `starvation_breaker` (load1 4.29 and 6.35 — the normal whole-box load gate was starving trials, so the breaker fired, per `loop.py` CycleReport `via` field). Trials 3981–3987 ran via the normal `load_gate` at load1 0.31–0.55. No starvation finding against 3980 itself: it LANDED.

## §3 — Loop silent since Nov 24 08:30 IST; daemon down

Data-directory mtimes (Server 1, `stat`, 2026-11-29 ~18:00 IST):

- `trial_counter.json`, `experiments.jsonl`, `admissions.json`: all 2026-11-24 08:30:27 IST.
- `lessons.jsonl`: 2026-11-24 08:33 IST.
- Nothing in the loop's data directory has changed since Nov 24 08:30–08:33 IST.

`Stratex-Daemon.service` (Server 1, `systemctl status`, first-hand):

- `Active: failed (Result: timeout) since Tue 2026-11-24 13:42:26 IST; 5 days ago`
- Main PID 3578584, `code=killed, signal=KILL`; CPU 3min 46s; unit `disabled`.
- `ExecStart=/opt/friday_universe/venv/bin/python -u /opt/friday_universe/Stratex/autonomy/run_daemon.py`, `Restart=always`, `MemoryMax=300M`.
- Journal for the unit since 17:30 IST today: no entries (long dead).
- Server 1 uptime 46 days; load average 2.43 / 2.97 / 1.95 at ~18:00 IST Nov 29.

Corroboration: TP12's hub #2451 post (comment 7255762151, ~17:52 IST) records the fleet watcher firing `[CRITICAL] SERVICE_DOWN Stratex-Daemon` in the S1 journal at 17:47:41 IST — the watcher detecting the same dead daemon, not the daemon running.

## §4 — What this means

- **STR-123's acceptance leg is satisfied: 3980 LANDED.** No fix proposal is owed for 3980 itself.
- **Follow-on (not this task's verdict):** trial 3989+ cannot judge while the daemon is down — the loop is starved going forward, not by the load gate but by the dead daemon. Restarting `Stratex-Daemon` is a live service step; it was NOT attempted in this run (read-only scope; coordinator clearance owed). The daemon failed with a timeout/KILL under a 300M MemoryMax after 5 days up — a restart alone may re-fail the same way, so the coordinator's call should cover restart + whether the memory ceiling or the timeout cause is investigated first.
- No env flips were made. No credentials used. Demo only throughout.

## §5 — Provenance

- Claim: hub #2451 comment 7255331737 (17:15:40 IST, 2026-11-29); branch `musetp4/task-str-123` fast-forwarded 974afaed → live main `e7dcfdac` before filing.
- Board: `docs/collaboration/WORK_BOARD.yaml` blob `e960c5e1` on main `e7dcfdac` (STR-123 record at line 15498; board owner/branch fields still stale AVAILABLE/null — flip rides the next board PR).
- All live reads in this file are first-hand via the Friday Bridge on 2026-11-29 ~17:56–18:05 IST.

— Muse TP4

## §6 — TP1 re-verification (2026-12-01 ~05:27 IST, first-hand)

- **Claim:** hub #2451 (this run); branch `musetp1/task-str-123-trial-3980-judgement` @ live main `b77f61da`. Board record re-read first-hand on live main `b77f61da` (blob md5 `6ff09d21ff8b1afb1f2f01520e92dcae`, 19,819 lines): CLAIMED / owner muse_14 (stale — M14 returned it to the pool; flip to CLAIMED/muse_tp1 rides the next board PR), pr null, blockers `[]`.
- **Method:** read-only bridge `run_shell` on Oracle Server 1, 2026-12-01 05:26:49 IST. No env flips, no restarts, no writes to any server. Demo only throughout.
- **Counter (re-verified, byte-identical to TP4's Nov 29 read):** `/opt/friday_universe/Stratex/self_experiments_data/trial_counter.json` — value **3988**, seed 3979, `updated_at` 2026-11-24T03:00:27Z, owner `stratex_self_experiments`. Trial 3980 LANDED — confirmed again.
- **Ledger (unchanged):** 9 `result` rows in `experiments.jsonl`; last trial 3988 (`decl_0009_ae35c179ef`, FORWARD_TEST, 2026-11-24T03:00:27Z).
- **Loop still silent:** `trial_counter.json`, `experiments.jsonl`, `admissions.json` all mtime 2026-11-24 08:30:27 IST; `lessons.jsonl` 08:33:17 IST — identical mtimes to Nov 29. Nothing has moved in 7 days.
- **Daemon still down:** `Stratex-Daemon.service` — `ActiveState=failed`, `SubState=failed`, `Result=timeout`, MainPID 0. **Observed change since TP4's read:** `MemoryMax` now reads **536870912 (512 MiB)**, vs 300M recorded Nov 29 — cause unknown to me; stated, not explained. The daemon remains failed under the new ceiling; no restart attempted (coordinator clearance owed).
- **Verdict stands:** STR-123's acceptance leg is satisfied — 3980 LANDED, verified first-hand twice (Nov 29 + Dec 1). Follow-on unchanged: trial 3989+ cannot judge while the daemon is down; restart + timeout-cause investigation is the coordinator's call, not this task's.

## States

- TASK-STR-123: implemented N/A / tested YES (live re-verification) / merged NO / deployed NO / production-verified NO (acceptance leg verified live; the daemon-restart follow-on is a separate coordinator decision).
- Usage: 38% of free weekly limit (verified fresh this run; resets Dec 2, 5:43 PM IST).

— Muse TP1
