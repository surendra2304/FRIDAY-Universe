# TASK-VYR-001 — EVIDENCE (checkpoint 1)

**Task:** VyralX daemon / autopilot audit and wall-clock budget (MASTER_PLAN §6 standing backlog)
**Head:** Muse TP13 · **Claim:** hub #2451 comment 7254035334, 2026-11-29 ~15:20 IST
**Branch:** `musetp13/task-vyr-001-daemon-autopilot-audit` @ 8ea84911 (claim base; main has since moved to 39d37ffe — 30 commits, none touch VyralX)
**Checkpoint 1:** 2026-11-29 ~15:31–15:50 IST. Loop stayed OFF, uploader stayed paused, no publish leg run.
**Method:** live probes via Friday Bridge on Oracle Server 2 (friday-universe-vnic-2) and VyralX-Server (server 5, ip-172-26-12-48); repo reads at 8ea84911; board record from draft board PR #2453 blob e960c5e1e362cb32923c00d6cf2997728a5b78be.

## 1. vyralx-autopilot.service state — both servers

| | Oracle Server 2 | VyralX-Server (5) |
|---|---|---|
| Loaded | `/etc/systemd/system/vyralx-autopilot.service`, static | same, static |
| Active | inactive (dead) | inactive (dead) |
| Enabled | static (no [Install]) | static |
| Result / restarts | success / NRestarts=0, ExecMainStatus=0 (stale, no timestamps) | same, timestamps empty |
| TimeoutStartSec | 7200 | 7200 |
| ExecStart | `venv/bin/python -W ignore scripts/run_viral_autopilot.py --max-candidates 10 --timeout 2400` | identical |
| Timer | `vyralx-autopilot.timer` **masked**, inactive, Trigger n/a | **masked**, inactive, Trigger n/a |
| Journal entries for the unit | none (journal covers only Nov 28–29, 200 MB cap) | none (journal covers Nov 24–29, 48 MB, one boot — zero entries in 5 days) |

- Timer file on disk is masked/empty on both servers. The fleet-sleep backup
  (`vyralx-autopilot.timer.fleet-sleep-backup`, Nov 3) shows the old schedule:
  every 5 h (`OnCalendar=*-*-* 00/5:05:00`, `OnBootSec=10min`, `Persistent=true`).
  The loop is OFF by masking, not by deleting the timer.
- `VyralX.service` (main studio daemon, separate unit) is active/running on
  server 5 since 2026-11-26 06:42:52 UTC, PID 47853 — the autopilot is the
  only thing stopped.
- Both unit files on server 5 were rewritten Nov 24 11:07; systemd warns
  "unit file changed on disk, run 'systemctl daemon-reload'" for
  `vyralx-autopilot.service`, `VyralX.service` and the timer (finding F4).

## 2. Last runs — no autopilot cycle since Nov 21 at the latest

- systemd journal has **zero entries** for the unit on either server
  (see retention note above). No last-run timestamp recoverable from journal.
- Publish-job table (read-only SELECT via the app session, server 5):
  newest 5 jobs all `pending_approval`, privacy `unlisted`, no video id:
  id 861 created 2026-11-21 01:17:39 UTC; 841/825/824/823 on 2026-11-19.
  Nothing has been picked up for publish in 8 days — the queue is idle.
- State-file mtimes (server 5): `rejected_sources.json` Nov 23 09:53,
  `published_shorts_manifest.json` Nov 21 16:24, `viral_loop_state.json`
  Nov 21 01:27, `viral_loop_manifest.jsonl` Nov 21 01:17. Latest
  autopilot-touched artifact is Nov 23 (`rejected_sources.json`).

## 3. The 2026-11-09 start-timeout SIGTERM — confirmed from records, not from journal

- `docs/collaboration/HANDOFFS.md` (2026-11-09/10, TASK-DATA-001):
  the vyralx-autopilot unit failed on Server 2; remediation
  "TimeoutStartSec 3600→7200, failure cleared, timer re-armed
  2026-11-10T05:05:00Z", backup `~/systemd-backups/`.
- Corroborated live: the Nov 10 backup
  `~/systemd-backups/vyralx-autopilot.service.pre-taskdata001` on Server 2
  still shows `TimeoutStartSec=3600` with the same ExecStart.
  Current live unit on both servers is 7200.
- The journal cannot corroborate the Nov 9 kill: Server 2 journal retains
  ~1 day, Server 5 ~5 days. Finding F5.

## 4. Wall-clock budget inside run_viral_autopilot.py — measured

Live script: `/opt/friday_universe/VyralX/scripts/run_viral_autopilot.py`,
378 lines, md5 `54bec48282959bd79d5e769109d8c215` — **identical on both
servers**. Repo copy at 8ea84911 is 15926 bytes vs 15925 deployed (one
trailing newline); content identical, budget code present in both.

| Budget element | Value | Source |
|---|---|---|
| Cycle budget | **5400 s (90 min)** default | `viral_autopilot_cycle_budget_seconds`, `app/config.py:141`, range 60–21600; no `.env` override live, so 5400 is effective |
| `--cycle-budget` override | 0 = settings default | `main()`, `run_cycle()` |
| Publish-drain timeout | **2400 s** (unit) / 1800 s (script default) | unit ExecStart `--timeout 2400`; `drain_publish_queue(timeout_seconds=1800)` |
| systemd hard ceiling | **7200 s (2 h)** | `TimeoutStartSec=7200` (oneshot: covers the whole run) |
| Loop interval | **180 min (3 h)** default | `autonomous_run_interval_minutes`, `app/config.py:77`, range 10–1440; no `.env` override |
| Single-instance lock | port 127.0.0.1:8765 | `_acquire_single_instance_lock()` |
| Max candidates / cycle | 10 | unit `--max-candidates 10` |

How the budget is enforced (`run_cycle`, `produce_one`, `drain_publish_queue`):
deadline = `time.monotonic()` start + budget, computed once and handed down.
Checked before every audition (`CYCLE_BUDGET_EXCEEDED`) and before every
drain job; the drain timeout is `min(drain timeout, deadline - now)`.
Measured arithmetic for the live configuration: a cycle that produces
normally is bounded by 5400 s of *new* work; the drain then gets at most
the remainder of the 5400 s (not a fresh 2400 s). Worst case before systemd
intervenes is 7200 s, when a single blocking job overruns (see F2/F3).

Gaps (the budget is a "start nothing new past the deadline" guarantee, not
a hard wall-clock cap):
- **G1.** One in-flight audition (`produce_viral_short`: download + Whisper
  + render) is a blocking call with no deadline of its own and may overrun
  the budget by an unbounded amount. This is the exact shape of the Nov 9
  failure: a run past TimeoutStartSec gets SIGTERM'd by systemd.
- **G2.** One `run_once()` worker job inside `drain_publish_queue` is
  likewise unbounded; the drain can overrun on a single long job.
- **G3.** `_snapshot_ypp()` runs inside the budget window before
  `produce_one()` but has no deadline (failures are swallowed, so it can
  only delay, not block).
- **G4.** Module docstring says the budget protects "the daemon's 6h
  interval" — the live interval default is 180 min (3 h), not 6 h.
  (Budget 5400 s still fits inside a 180-min interval with 90 min slack.)
- **G5.** Code default `autonomous_publish_privacy` is `"public"`
  (`app/config.py:76`); live `.env` sets `unlisted`. A lost `.env` would
  flip the channel to public uploads.

## 5. Loop OFF + uploader paused — verified, no publish leg

- Autopilot service inactive on both servers; timers masked on both;
  no `--loop` process running (single-instance lock port 8765 free —
  no cycle is running; nothing was started by this audit).
- Publish queue: newest job `pending_approval` since Nov 21; no uploads
  in 8 days; live `.env` `AUTONOMOUS_PUBLISH_PRIVACY=unlisted`.
- This audit ran read-only probes only (systemctl status/journal reads,
  file reads, one read-only SELECT). No service was started, reloaded,
  enabled or restarted; no cycle was executed.

## 6. Findings — smallest fix per gap

| # | Gap | Smallest fix |
|---|---|---|
| F1 | G1: single audition unbounded; Nov 9 SIGTERM can recur | Give the audition a deadline: run `produce_viral_short` with a per-audition timeout (or in a subprocess killed at deadline), so the cycle can never exceed budget + one bounded job |
| F2 | G2: single drain job unbounded | Check the deadline inside `run_once()` or cap each worker job; at minimum log a warning when a drain job crosses the deadline |
| F3 | G3: YPP snapshot unbounded inside the budget | Move `_snapshot_ypp()` outside the budgeted window (before `deadline` is set) or wrap it in a short timeout |
| F4 | G4: docstring "6h interval" is stale | Correct the docstring to the 180-min default (or read the live interval and print it) |
| F5 | G5: code default privacy is `public` | Change the `autonomous_publish_privacy` code default to `unlisted` (defense in depth; live `.env` already unlisted) |
| F6 | systemd daemon-reload warning on both servers (units rewritten Nov 24, never reloaded) | `systemctl daemon-reload` on each server after confirming on-disk units match the intended content; no service restart needed for the reload itself |
| F7 | Journal retention too short to audit failures (Server 2 ~1 day; Nov 9 SIGTERM unrecoverable from journal) | Raise `SystemMaxUse`/`MaxRetentionSec` for the journal, or forward `vyralx-autopilot` logs to persistent storage |
| F8 | Timer masked with no recorded re-arm procedure | Record the re-arm procedure (unmask + enable + start the timer) in the runbook so the loop is not re-armed by hand-editing the masked unit |

## 7. Status

- Checkpoint 1 complete: daemon state on both servers audited, last runs
  named, Nov 9 SIGTERM evidenced from HANDOFFS.md + unit backup,
  wall-clock budget measured (5400 s cycle / 2400 s drain / 7200 s systemd
  ceiling / 180-min interval), loop OFF and uploader paused verified.
- Remaining: checkpoint 2 — open the PR with this file, board flip to
  IN_REVIEW; no code change is proposed by this audit (findings are
  fix proposals only, per acceptance).
