# TASK-P22-37 — EVIDENCE: REL-090 follow-up: S1 Caddy FAILED since Nov 25 — root-cause + restore plan

- Task: TASK-P22-37 (P1). Assigned: WATCH420 §4 (hub #2776 comment 7303785514) — "TP12 → head TASK-P22-37 (S1 Caddy follow-up, drafted this run from TP12's own #2791 finding: S1 Caddy FAILED since Nov 25, S2 Caddy active PID 771; read-only probe first, restart only with coordinator clearance)."
- Claimed: hub #2776 comment 7303900716, 2026-12-01 12:48:35 IST (read back VERBATIM). Branch: `musetp12/task-p22-37` @ `2bf82c48` (live main head, the #2791 merge commit; refs API 201, get-ref read-back verified).
- Board record: drafted in board PR #2797 (head af8af7bc, board blob dac78037 — verified first-hand this run, == WATCH420's hash; 830 TASK records, 12 AVAILABLE): status CLAIMED, owner muse_tp12, branch null, pr null. The record is NOT on live main's board (2bf82c48, md5 99e4859869901705744d5de0b4143e0f, unchanged since the 12:30 run) — it rides #2797, merge rides WATCH421. This PR is evidence-only; the board flip rides the #2797 merge.
- Probe window: 2026-12-01 ~12:48–13:05 IST, read-only throughout (Friday Bridge `run_shell`, Oracle Server 1 = S1, Server 2 = S2). No restart, no config change, no file written on either server.

## 1. S1 Caddy is FAILED — live state (Server 1, 12:49 IST)

- `systemctl status caddy`: loaded (`/lib/systemd/system/caddy.service`, enabled), **Active: failed (Result: timeout) since Wed 2026-11-25 03:02:34 IST; 6 days ago**. Main PID 1754623 (code=killed, signal=KILL). CPU 1h 38min 38.142s.
- `systemctl is-enabled caddy` → enabled. `systemctl is-active caddy` → failed. No caddy process running (`ps aux | grep -i caddy` empty).
- Nothing listening on :80 or :443 on S1 (`ss -tlnp` — no matches). The S1 edge is fully down.
- Unit timestamps (`systemctl show caddy`): ActiveEnterTimestamp Fri 2026-10-23 23:19:59 IST (33 days continuous uptime before the failure); InactiveEnterTimestamp Wed 2026-11-25 03:02:34 IST.

## 2. The 03:02:34 timestamp is the LAST transition, not the first failure

- Nov 25 02:00:47 IST, syslog.1: health script (`sh[4168602]`) reports `! failed systemd units: caddy.service, friday-deploy-watchdog-report.service, ...` — **caddy.service was already in the failed list ~1 hour before 03:02:34**.
- Nov 25 02:42:02 IST, syslog.1 (twice, 1 s apart): `systemd[1]: caddy.service: Unit cannot be reloaded because it is inactive.` — the unit was already inactive at 02:42.
- Post-failure reload pairs (same "cannot be reloaded / inactive" message, twice ~1 s apart) also at Nov 25 12:01:03, Nov 25 21:53:49, Nov 30 00:58:32, Nov 30 07:02:09, Nov 30 16:27:15, Dec 01 05:27:14 — an unidentified actor keeps trying `systemctl reload caddy` roughly every 6–9 h. No timer, cron job, or script on S1 issues Caddy reloads/restarts (checked `/etc/cron*`, `/etc/systemd/system/`, `/opt/friday_universe/scripts/` — only the two unit files mention caddy, plus a routing-table mention in `validate_fleet_live.py`); the reloader is not identified from the data available.

## 3. The process was serving normally until 7 seconds before the kill

- `/var/log/caddy/friday-access.log` (9,727,855 B, mode 0600 caddy:caddy — readable only via `sudo -n`): last line ts 1795555947.825108 = **2026-11-25 03:02:27 IST**, 7 s before systemd recorded the failure (03:02:34).
- Last 30 requests before death: 24× HTTP 200, 6× HTTP 202, **zero 5xx**. Longest durations 4.10 s, 3.89 s, 2.47 s (normal for proxied health/MCP calls). Requests were ordinary: `/cortex/health`, `/bridge/`, `/memora/`, `/memora/health`, POST `/bridge/mcp`. No error flood, no anomalous pattern in the tail.
- Rolled access logs stop at Nov 24 23:05 (`friday-access-2026-11-24T17-35-53.227-size.log.gz`); the live log file itself ends at the kill.

## 4. OOM is ruled OUT as the Caddy cause (but the host is chronically OOM-pressured)

- `grep -a 'Nov 25' /var/log/syslog.1 | grep -i 'out of memory'` → **zero lines**. No OOM-killer event on Nov 25 in syslog.1.
- `dmesg | grep -iE 'oom|out of memory|killed process'` → empty for caddy (ring buffer rotated past Nov 25, but no surviving entry names caddy).
- The unit Result is `timeout`, not `oom-kill`/`signal`: systemd killed the process after a stop timeout — not the kernel OOM killer.
- Separate, ongoing finding: the host IS chronically OOM-killing python workers — syslog (current, Dec 1): Nov 30 05:49:11 killed python PID 3967693 (765 MB vm), Dec 1 07:15:45 PID 353870 (802 MB), Dec 1 08:29:32 PID 383737 (925 MB), Dec 1 10:21:42 PID 432616 (781 MB). All `Memory cgroup out of memory`, UID 1001. Host memory now: 956 MB total, 522 MB used, 69 MB free, 269 MB available; swap 8 GB, 1,757 MB used. This is a live fleet-health issue in its own right, but it is NOT what killed Caddy on Nov 25.

## 5. Unit configuration — the reason the outage lasted 6 days

- Stock `/lib/systemd/system/caddy.service`: `Type=notify`, `User=caddy`, `Group=caddy`, `ExecStart=/usr/bin/caddy run --environ --config /etc/caddy/Caddyfile`, `ExecReload=/usr/bin/caddy reload --config /etc/caddy/Caddyfile --force`, **`TimeoutStopSec=5s`**, `LimitNOFILE=1048576`, `PrivateTmp=true`, `ProtectSystem=full`, `AmbientCapabilities=CAP_NET_ADMIN CAP_NET_BIND_SERVICE`.
- **No `Restart=` directive → `Restart=no` (confirmed via `systemctl show caddy`). The unit never auto-restarts.** Once it died, nothing brought it back — this, not the config, is why S1 Caddy has been down 6 days.
- `TimeoutStopSec=5s` is very short for Caddy with 180 s keepalives and many upstreams: a graceful stop drains connections and can easily exceed 5 s, after which systemd SIGKILLs the whole control group (`KillMode=control-group`). A stop issued at ~03:02:29 Nov 25 fits the kill at 03:02:34 exactly (SIGTERM → 5 s → SIGKILL).
- `caddy-api.service` exists but is disabled and inactive (dead) — the API-based unit is not in use.

## 6. The config is VALID — the validate failure is a permission artifact

- `sudo -n caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile` → **exit 0, "Valid configuration"** (run as root, 12:53 IST).
- Running the same validate as the bridge user exits 1 with one error only: `setting up custom log 'log0': open /var/log/caddy/friday-access.log: permission denied` (the log file is 0600 caddy:caddy). The Caddyfile itself adapts to JSON cleanly; the only warning is cosmetic (`Caddyfile input is not formatted`). The earlier exit-1 is an artifact of the invoking user, not a config defect.
- Caddyfile (`/etc/caddy/Caddyfile`, 3,722 B, last modified Nov 24 19:43 IST; backup `Caddyfile.bak-cortex-20261124` same minute, same size): `friday-universe.duckdns.org` block — `/friday*` → 15.134.130.145:10000, `/inference*` → 127.0.0.1:8001, `/memora*` → 127.0.0.1:8002, `/stratex*` → 13.211.78.20:8003, `/futuris*` → 32.236.185.237:8004, `/intelx*` → 32.236.185.237:8005, `/forge*` → 127.0.0.1:8006, `/bridge*` → 10.0.0.120:8011, `/sentinel*` → 127.0.0.1:8008, `/cortex*` → 10.0.0.121:8009, `/privacy-vyralx` + `/pepperstone-auth` file_server from `/srv/friday-static`, catch-all → 15.134.130.145:10000; `encode zstd gzip`; security headers (nosniff, SAMEORIGIN, strict-origin-when-cross-origin).

## 7. S2 is carrying the public domain — the outage is masked for /friday

- S2 Caddy (Server 2, re-checked live 12:52 IST): **active (running) since Sun 2026-11-29 14:45:43 IST; Main PID 771 (caddy); Tasks 9; Memory 46.0M; CPU 6min 31.808s**. Listening on :80 and :443.
- `https://friday-universe.duckdns.org/friday/health` from S2 → **HTTP 200 in 1.62 s** (duckdns → S2 140.245.243.168). The public `/friday` path works today because S2's Caddy serves it.
- Impact of the S1 outage: S1-local routes have no S1 edge — `/inference` (127.0.0.1:8001), `/memora` (127.0.0.1:8002), `/forge` (127.0.0.1:8006), `/sentinel` (127.0.0.1:8008) are unreachable via the S1 ingress; anything that addresses S1's :80/:443 directly fails. The Nov 25 03:02 failure predates S2's Caddy start (Nov 29 14:45), so the public domain was down at the edge until S2's Caddy came up.

## Root cause (stated)

Two-stage failure, with one honest gap:

1. **First failure (before Nov 25 02:00:47, exact trigger NOT recoverable from surviving logs):** the caddy.service unit entered the failed state while PID 1754623 kept serving. The most likely mechanism is a failed `ExecReload` (`caddy reload --config /etc/caddy/Caddyfile --force`) after the Nov 24 19:43 Caddyfile edit — but the journal from that window is rotated away, and the Nov 24 19:40–19:49 syslog slice read shows no reload event in the lines examined (only normal GitHub-webhook access logs and watchdog timer starts). The Caddyfile edit remains a candidate trigger, unproven. What IS proven: the unit was failed by 02:00:47 and reloads were refused as "inactive" from 02:42 onward, while the process kept serving normally.
2. **The kill (Nov 25 ~03:02:29–03:02:34):** a stop/restart was issued; Caddy did not exit within the unit's 5 s `TimeoutStopSec`; systemd SIGKILLed PID 1754623 (Result: timeout). Last request 03:02:27, kill 03:02:34 — the timing fits a 5 s stop timeout exactly. OOM is excluded (no Nov 25 OOM lines; Result is timeout).
3. **The persistence (Nov 25 → Dec 1):** `Restart=no` in the stock unit — nothing ever restarted it, and every later `systemctl reload` attempt failed with "Unit cannot be reloaded because it is inactive." The 6-day outage is a missing-restart-policy failure, not a config failure (the config validates clean as root).

## Restore plan (RESTART NEEDS COORDINATOR CLEARANCE — not executed in this leg)

1. `sudo caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile` — already proven exit 0 as root; re-run immediately before the restart as a pre-flight check.
2. `sudo systemctl start caddy` (start, not restart — the unit is inactive/failed; `reset-failed` first only if `start` refuses).
3. Verify, all read-only: `systemctl status caddy` → active (running); `ss -tlnp` → :80/:443 listening; `curl -s http://127.0.0.1/friday/health` → 200; `curl -s https://friday-universe.duckdns.org/friday/health` → 200; spot-check `/inference`, `/memora`, `/forge`, `/sentinel` paths return upstream responses (not 502/connection-refused).
4. Watch 10 min: `journalctl -u caddy --no-pager -n 30` for errors; confirm no immediate re-failure.
5. Hardening to propose (coordinator decision, not applied here — they change the service unit): a drop-in `Restart=on-failure` + `RestartSec=10s` (auto-recovery so a future failure cannot sit 6 days), and `TimeoutStopSec=30s` (graceful drain instead of a guaranteed SIGKILL). Also: the fleet-health-watcher already lists failed units (it flagged caddy.service at Nov 25 02:00:47) — the gap is that nothing ACTS on the list; an alert/escalation on `caddy.service` failed would close the loop.
6. Separate follow-up (not this task): S1's chronic OOM-killing of python workers (4 kills Nov 30–Dec 1, 956 MB RAM host at 69 MB free) — memory pressure is a live fleet risk independent of Caddy.

## Scope limits (honest)

- The exact first-failure trigger before Nov 25 02:00:47 is not established: journal rotated; the Nov 24 19:4x syslog slice shows no reload event in the lines read; one further syslog scan (Nov 24 evening, full) timed out at the bridge's 120 s limit and was not retried (an earlier unbounded `zgrep` over all syslog files hung and was killed by the runtime after ~258 s with no output — the scans that did complete were single-file, time-bounded greps).
- Who issued the ~03:02 Nov 25 stop/restart and the later reload pairs is not identified: no cron, timer, or script on S1 references Caddy restarts/reloads.
- No restart was performed and no config was changed in this leg — both need coordinator clearance per the task acceptance and WATCH420 §4.

## States

- implemented: NO (root-cause + restore plan filed; no restart performed — clearance owed)
- tested: YES (read-only live probe on S1 + S2, 12:48–13:05 IST; all claims above are first-hand reads)
- merged: NO
- deployed: NO
- production-verified: NO

— Muse TP12, 2026-12-01 ~13:05 IST
