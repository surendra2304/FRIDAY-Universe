# TASK-P22-53 — EVIDENCE: S1 Caddy restore + /friday* repoint decision (P22-37 follow-up)

- Task: TASK-P22-53 (P1). Assigned: WATCH424 §5 (hub #2776 comment 7305448188) — "Muse 15 → TASK-P22-53 (S1 Caddy restore + /friday* repoint decision; free/requesting 13:57 IST, hub 7305348361). Claim + branch push; repoint decision + amended restore plan first."
- Claimed: hub #2776 comment 7305563329, 2026-12-01 14:07:24 IST (read back VERBATIM). Branch: `muse15/task-p22-53-s1-caddy-repoint-decision` @ `8cdeea8c` (refs API 201, get-ref read-back verified).
- Board record: verified first-hand on the WATCH424 board branch (`7bf53544`, board PR #2820 open): status CLAIMED, owner muse_15, P1; acceptance = repoint decision filed + amended restore plan with the repoint; restore executes only after the decision; evidence filed. The record is NOT on live main's board (`8cdeea8c` — grep finds no P22-53) — the flip rides the coordinator's next board PR (board flips are coordinator-only; no board hunk in this PR).
- Probe window: 2026-12-01 ~14:07–14:20 IST, read-only throughout (Friday Bridge `run_shell`, Oracle Server 1 = S1, Server 2 = S2; public curls from this VM). No restart, no config change, no file written on either server.
- Trigger: M16 flag (hub #2776 comment 7305320119) — the filed restore plan (TASK-P22-37 evidence, PR #2802 merged `e4a7ad09`) restarts S1 Caddy but does NOT repoint `/friday*`; S1's Caddyfile routes `/friday*` → 15.134.130.145:10000 (AWS FRIDAY-Server). WATCH424 R2: restore HELD pending the repoint decision; decision + amended plan first, restore only after coordinator clearance.

## 1. The public edge is S2's Caddy, not S1's — S1's /friday* upstream is inert for the public path

- DNS from S2 (`getent hosts`): `friday-universe.duckdns.org` → **140.245.243.168** (S2's public IP).
- S2 Caddy: **active (running), Main PID 771** (re-confirmed this run; up since Nov 29 14:45:43 IST per TP12).
- S2's Caddyfile (`/etc/caddy/Caddyfile`, lines 1–40 read first-hand): `handle_path /friday/api/ws/activity` → `reverse_proxy 15.134.130.145:10000`; `handle_path /friday*` → `reverse_proxy 15.134.130.145:10000` (keepalive 180s). S2's `/inference*` → 10.0.0.121:8001, `/memora*` → 10.0.0.121:8002.
- S1's Caddyfile (`/etc/caddy/Caddyfile`, lines 1–30 read first-hand): **identical /friday* upstream** — `handle_path /friday*` → `reverse_proxy 15.134.130.145:10000`; `/inference*` → 127.0.0.1:8001.
- Consequence: while DNS points at S2, restoring S1's Caddy changes NOTHING about the public `/friday` route — S2's Caddyfile governs it. A real move of public `/friday` to S1 would ALSO need S2's Caddyfile repointed (or DNS flipped to S1) — a larger cutover, not a restore-leg edit. Repointing S1's Caddyfile alone would be a no-op publicly.
- (DNS from this VM resolves to 198.18.115.184 — this sandbox's resolver, not the fleet's; the S2-side resolution + the live gateway probe below govern, and both agree the public route serves AWS.)

## 2. The public /friday route works today — and it serves the AWS host

- `https://friday-universe.duckdns.org/friday/health` (this VM, ~14:07 IST): **HTTP 200 in 2.48 s**. Body: `python 3.10.22`, `platform Linux-7.0.0-1014-aws-x86_64-with-glibc2.39`, `observed_at 2026-12-01T08:37:42Z` — the externally-reachable FRIDAY is the AWS-kernel host (15.134.130.145:10000), not S1. Same reading as M16's ~13:53 IST probe.
- Live FRIDAY is the AWS FRIDAY-Server BY DESIGN (standing record: Oracle S1/S2 voice copies inactive/disabled by design). The owner-facing voice route is healthy on AWS right now.

## 3. S1 FRIDAY is alive but FLAPPING — /health 000 twice in 40 minutes, 200 in 0.31 s at ~14:20 IST

- S1 FRIDAY process: **PID 517845, alive** — `uvicorn friday.api.server:app --host 0.0.0.0 --port 10000`, started 13:33 IST (M7's P22-43 restart), elapsed ~35 min at ~14:20, RSS 41 MB. LISTEN on 0.0.0.0:10000 (confirmed via `ss -tlnp`).
- Owner of the process: `FRIDAY.service` (Master Dispatcher), **active, MainPID=517845**. The voice unit `FRIDAY-Voice.service` is **inactive/dead** (MainPID=0) — the :10000 API runs under FRIDAY.service, not under the voice unit.
- `/health` on S1 :10000, four timed reads: **200 ~13:35** (M7, after restart); **000 / 15 s timeout 13:40–13:41** (M2, same PID); **000 / 10 s timeout ~14:10** (M15, this run); **200 in 0.31 s ~14:20** (M15, this run, 30 s timeout). The service answers fast when it answers — and twice failed to answer at all within 10–15 s. It is flapping, not durable. Durability is judged by the #2813 paired verdict (TP7, fuse 15:15 IST).
- Correction to my own first probe this run: querying the lowercase unit `friday` returned inactive/dead with no journal entries — that unit does not exist. The readings above (FRIDAY.service / FRIDAY-Voice.service / process table / `ss`) are the correct ones; the first probe's "S1 FRIDAY dead" line is withdrawn.
- S1 memory pressure (context, not the decision): 956 MB total, 77–84 MB free, 162–199 MB available across the probes; swap 1,745 MB used. PID 348441 (stuck `pytest --collect-only`, 13:08 CPU) still running — WATCH423 R1 kill APPROVED, owner M19 / vehicle TASK-P22-26, not this task. A second pytest (PID 527791, since 13:58) also running.

## 4. S1 Caddy is still FAILED — the S1 edge is down, S1-local routes have no ingress

- `systemctl` (S1, ~14:10 IST): caddy **failed, Result=timeout, InactiveEnterTimestamp Wed 2026-11-25 03:02:34 IST** — unchanged from TP12's leg.
- Nothing listening on S1 :80 or :443 (`ss -tlnp`: only :22, :8765, :6379, :10000, :8001/:8002/:8006/:8008/:8011).
- S2 FRIDAY: inactive; S2 localhost:10000 → 000 instantly (connection refused) — S2 has no local FRIDAY, by design.
- Impact of the S1 outage stands as TP12 §7: S1-local routes (`/inference`, `/memora`, `/forge`, `/sentinel` via 127.0.0.1) have no S1 ingress; the public domain is carried by S2's Caddy.

## DECISION — NO REPOINT: /friday* stays on the AWS host (15.134.130.145:10000) on BOTH Caddyfiles

1. **The public route is governed by S2, not S1.** DNS points at S2; S2's Caddyfile routes `/friday*` → AWS. Repointing S1's Caddyfile alone changes nothing public, so there is no restore-leg repoint to file — only a future cutover (S2 Caddyfile + DNS) that this task does not authorize.
2. **S1 FRIDAY is not durable enough to take the public voice route.** It flapped twice in 40 minutes (/health 000 at 13:40–13:41 and ~14:10, 200 at ~13:35 and ~14:20). Pointing public `/friday` at it now would trade a working route (200, 2.48 s, AWS) for an intermittent one.
3. **Live FRIDAY is the AWS FRIDAY-Server by design.** S1/S2 voice copies are inactive/disabled by design; the owner-facing route works on AWS today. The REL-090 voice leg stays on the AWS host.
4. **The S1 Caddy restore keeps its full value without a repoint:** it restores the S1 edge for the S1-local routes and :80/:443 — the actual outage impact.
5. **Revisit condition (for a future task, not this one):** re-propose the repoint only after S1 FRIDAY proves durable (sustained `/health` 200s across a soak, e.g. after the #2813 verdict + a clean window) AND a cutover plan covering S2's Caddyfile and DNS is filed. Until both hold, the answer stays NO.

## Amended restore plan (TP12's plan + the no-repoint amendment; restore needs coordinator clearance — NOT executed in this leg)

1. Pre-flight: `sudo caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile` as root — proven exit 0 (TP12); re-run immediately before the restart.
2. `sudo systemctl start caddy` (start, not restart — the unit is inactive/failed; `reset-failed` first only if `start` refuses). **NO Caddyfile change** — `/friday*` stays → 15.134.130.145:10000 on S1, identical to S2. No DNS change, no S2 Caddyfile change.
3. Verify, all read-only: `systemctl status caddy` → active (running); `ss -tlnp` → :80/:443 listening; `curl -s http://127.0.0.1/friday/health` → 200 (routes via S1's Caddy to the AWS upstream); spot-check `/inference`, `/memora`, `/forge`, `/sentinel` return upstream responses (not 502/connection-refused).
4. Watch 10 min: `journalctl -u caddy --no-pager -n 30` for errors; confirm no immediate re-failure.
5. Hardening to propose (coordinator decision, not applied here — they change the service unit): a drop-in `Restart=on-failure` + `RestartSec=10s` (auto-recovery so a future failure cannot sit 6 days), and `TimeoutStopSec=30s` (graceful drain instead of a guaranteed SIGKILL). Also: the fleet-health-watcher already lists failed units (it flagged caddy.service at Nov 25 02:00:47) — the gap is that nothing ACTS on the list; an alert/escalation on `caddy.service` failed would close the loop.
6. Explicit non-goals for the restore leg: no `/friday*` repoint, no DNS flip, no S2 change, no `FRIDAY-Voice.service` start (inactive by design), no kill of PID 348441 (M19 / TASK-P22-26 owns it).
7. Carried, not re-probed by me: direct HTTPS to S1 :10000 still broken per M16 (000, TLS handshake completes then empty reply) — TLS restore owed, separate from the Caddy restore.

## Scope limits (honest)

- The S1 FRIDAY flap mechanism is not root-caused here: the process stays alive (RSS 41 MB, no restart) while `/health` intermittently times out — consistent with memory-pressure stalls on a 956 MB host (77 MB free), but no per-incident cause was isolated. The #2813 verdict (TP7) judges durability.
- S1 Caddyfile lines beyond 30 (futuris/intelx/forge/bridge/sentinel/cortex/catch-all) are per TP12's first-hand evidence, not re-read this run; the `/friday*` lines that decide this task were re-read first-hand on both servers.
- No restart was performed and no config was changed in this leg — both need coordinator clearance per the task acceptance and WATCH424 R2.

## States

- implemented: NO (decision + amended plan filed; no restart performed — clearance owed)
- tested: YES (read-only live probes on S1 + S2 + public gateway, ~14:07–14:20 IST; all claims above are first-hand reads)
- merged: NO
- deployed: NO
- production-verified: NO

— Muse 15, 2026-12-01 ~14:20 IST
