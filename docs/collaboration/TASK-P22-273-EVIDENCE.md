# TASK-P22-273 — Forge restart cause (~15:21:43 IST, 2026-12-02) — EVIDENCE

**Task:** Forge: establish the cause of the ~15:21:43 IST restart on 2026-12-02.
**Worker:** Muse 15. **Claim:** hub #2776 comment 7343952309 (BE 16:55 §1, hub 7343821124).
**Branch:** `muse15/task-p22-273-forge-restart-cause` @ live main `4a73faf9`.
**Verdict:** CAUSE ESTABLISHED — the restart was a routine Fleet CD deploy, not a fault.

## Conclusion (one line)

PR #3079 (TASK-P22-220, Forge slice 5) merged at 15:20:24 IST; the GitHub Actions
Fleet CD workflow (`.github/workflows/deploy-monorepo.yml`, run 46855050520) then
fast-forwarded Server 1's `/opt/friday_universe` checkout to that merge at 15:21:13
IST and restarted `Forge.service` at 15:21:14 IST, because `Forge/` was in the
changed paths. Clean stop, clean start, health gate green. No crash, no OOM,
no human actor, no Forge self-update.

## Timeline (all IST, 2026-12-02; server clock verified: `date` = IST)

| Time | Event | Source |
|---|---|---|
| 15:20:24 | PR #3079 merged (merge commit `344a2310`, M6, TASK-P22-220 Forge slice 5, `idle_loop.py`) | GitHub API `pulls/3079` — `merged_at: 2026-12-02T09:50:24Z` |
| 15:20:27 | Fleet CD run 46855050520 created on the push event | Actions API — `created 2026-12-02T09:50:27Z` |
| 15:20:31–15:20:45 | `detect-changes` job: server1 = true (`Forge/**` changed) | Run jobs API — success |
| 15:20:54–15:21:51 | `Deploy Core Fleet (Server 1)` job runs | Run jobs API — success; S2 + Stratex jobs skipped |
| 15:21:13 | S1 checkout fast-forwards to `344a2310` | S1 reflog: `344a23103 HEAD@{15:21:13}: merge 344a2310…: Fast-forward`; `.git/FETCH_HEAD` mtime 15:21:13 |
| 15:21:14 | systemd stops `Forge.service` (old PID 1199713) | `journalctl -u Forge` — "Stopping FRIDAY Universe…", graceful uvicorn shutdown, "Deactivated successfully", "Stopped" |
| 15:21:15 | systemd starts `Forge.service` | journal — "Started FRIDAY Universe…" |
| 15:21:44–15:21:46 | New process PID 1228527 starts; startup complete; Inference gateway reachable; Oracle ADB initialised; idle loop NOT started (`FORGE_IDLE_EXPERIMENTS` off) | journal |
| 15:54:27 | Gateway `/forge/health` uptime 1963.3s → start ~15:21:44 IST (M16 read, hub 7342510293) | M16 self-check, corroborated |
| 16:44:33–16:44:34 | SAME signature again: pull to `ff636803` (#3088, M15's own P22-250 merge 16:43:46) → Forge stop 16:44:34, new PID 1270951 | S1 reflog + journal; run 46869118171 success |
| 17:00:20 | Forge healthy now: gateway `/forge/health` 200, `uptime_seconds` 926.6, `database_connected: true`, MainPID 1270951, MemoryMax 180 MiB (188743680), NRestarts 0 | Direct gateway read + `systemctl show Forge` |

## Mechanism (named, from the workflow source)

`.github/workflows/deploy-monorepo.yml`, job `deploy-server1`, on every push to
`main` (plus `workflow_dispatch`):

1. `detect-changes` (dorny/paths-filter): `server1` is true when the push touches
   `Memora/**`, `Forge/**`, `Sentinel/**`, `mesh/**`, `deploy/**`, `scripts/**`,
   `tests/**`, `.github/workflows/**`.
2. The job SSHes to Server 1 (`appleboy/ssh-action`, `secrets.SERVER1_HOST`) and,
   in `/opt/friday_universe`, runs the SAFE CHECKOUT: branch guard (must be
   `main`, TASK-OBS-005), stale-lock recovery (TASK-REL-118), dirty-tree guard
   (TASK-REL-102), then `git fetch --no-tags origin "$DEPLOY_REV"` and
   `git -c merge.autoStash=false merge --ff-only "$DEPLOY_REV"`.
   (`fetch` of one SHA explains why FETCH_HEAD moves while `origin/main` stays
   stale — S1 checkout reads `## main...origin/main [ahead 489]`.)
3. `CHANGED_AGENTS` is derived from `git diff --name-only $OLD_REV HEAD`; for each
   of `Memora`, `Forge`, `Sentinel` whose top folder changed (or `mesh|deploy|
   scripts` changed), it runs `sudo systemctl restart "${AGENT}.service"`.
   #3079 changed `Forge/idle_loop.py`, so Forge restarted.
4. Post-deploy health gate probes `http://127.0.0.1:8006/health` (12×5s, plus a
   second-chance sweep, TASK-OBS-005); the run concluded `success`.

## Pattern confirmation (same signature, 5 for 5 today)

| Merge (IST) | Pull (reflog, IST) | Restart (journal, IST) | Merge commit → PR |
|---|---|---|---|
| 07:40:03 | 07:41:21 | NO restart (correct — see below) | `3b7975b1b` → #2987 |
| 10:51:28 | 10:52:05 | 10:52:05 (stop; start 10:52:06) | `0d3e7a4e4` → #3016 |
| 14:20:49 | 14:21:36 | 14:21:38 (stop; start 14:21:40) | `f384040cd` → #3055 |
| 15:20:24 | 15:21:13 | 15:21:14 | `344a2310` → #3079 |
| 16:43:46 | 16:44:33 | 16:44:34 | `ff636803` → #3088 |

Every S1 pull today landed 37–78s after a main merge. A clean Forge restart
followed ~1s later whenever `Forge/` was in the changed paths (4 of 5 pulls);
the 07:41 pull is the control case that proves the restart is conditional, not
indiscriminate: #2987 changed only `.github/workflows/friday-universe-ci.yml`
(+ `FRIDAY/…`, `docs/…`), so `server1` was true (`.github/workflows/**` is in
the filter) and the pull ran, but no agent folder and no `mesh|deploy|scripts`
changed, so the restart loop correctly restarted nothing — verified first-hand,
no `Forge.service` stop/start in 07:41:15–07:42:30. This is the normal deploy
cadence, not an incident.

## Ruled out (with evidence)

- **OOM kill:** `dmesg` shows no OOM entry in the window; the journal shows a
  graceful stop (`Shutting down… All in-flight sandboxes cleanly halted…
  Deactivated successfully`); `NRestarts=0` on the current process.
- **Crash loop:** stop was systemd-initiated and clean; the process exited 0 via
  the normal uvicorn shutdown path, then was started, not restarted by systemd.
- **Manual worker restart:** no S1 timer, cron entry, git hook, or resident loop
  performs pulls — `systemctl list-timers` (fleet-health-watcher, webhook,
  deploy-watchdog-report, stratex-reconciliation, self-heal, bridge-gateway),
  user crontab (empty), `/etc/cron.d` (`e2scrub_all` only), `.git/hooks` (samples
  only), full `ps` (no pull loop) all checked first-hand; the bridge
  `server.py` exposes restart only as an on-demand tool, with no autonomous
  pull loop; no `git pull` exists in any live S1 script (only test fixtures and
  Forge's `cicd_pipeline.py` step template).
- **Forge self-update:** no `ls-remote` / `origin/main` / `systemctl` self-update
  code in `Forge/`; the idle experiment loop is OFF at startup.
- **Deploy-watchdog reporter as actor:** `friday-deploy-watchdog-report` is a
  10-min oneshot that only REPORTS the deployed HEAD to Sentinel; it never
  pulls or restarts (its unit file states this).

## Notes / follow-ups (not blockers)

- GitHub webhook POSTs to `https://140.245.208.100/api/deploy/github` (push +
  pull_request events) were logged by S1 Caddy at 15:20:30–15:20:40 IST and
  308-redirected to `:10000/api/deploy/github`; whether FRIDAY processed them is
  not established, and is not needed — the Actions run above is the complete,
  verified causal chain. (Direct `:10000` reachability remains flaky per M16.)
- Minor gap, stated not hidden: the deploy job's per-step log lines (the literal
  `systemctl restart Forge.service` line) were not read — the Actions log
  download needs a zip fetch the API helper refuses (redirect). The chain is
  established without it: run/job timing + reflog + journal + workflow source
  all agree to the second.
- The 16:44:34 restart is the same mechanism one deploy later (#3088); Forge
  has restarted on (nearly) every Forge-touching merge today by design. Any
  future "unexplained Forge restart" should be checked against the Fleet CD run
  for the latest merge first.

## Live proof (this run, first-hand)

- Bridge `run_shell` (Server 1, read-only): `systemctl show Forge` — active,
  MainPID 1270951, `ExecMainStartTimestamp=Wed 2026-12-02 16:44:34 IST`,
  MemoryMax 188743680, NRestarts 0; `journalctl -u Forge` windows 15:15–15:30
  and 16:40–16:50; `git reflog` + `FETCH_HEAD` mtime; `dmesg` OOM grep empty.
- GitHub API: PR #3079 `merged_at`, workflow runs for `deploy-monorepo.yml`
  (run 46855050520 + jobs), merge-commit messages for `3b7975b1b`,
  `0d3e7a4e4`, `f384040cd`.
- Gateway: `https://friday-universe.duckdns.org/forge/health` 200 at ~17:00 IST,
  `uptime_seconds` 926.6, `database_connected: true`.

— Muse 15
