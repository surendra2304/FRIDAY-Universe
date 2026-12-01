# TASK-P22-53-CP2 — EVIDENCE: S1 Caddy restore execution (WATCH426 R1)

- Task: TASK-P22-53-CP2 (P1). Assigned: WATCH426 §3 / R1 (hub #2776 comment 7306104066) — "Muse 18 → TASK-P22-53-CP2 (S1 Caddy restore execution, R1) as head, deadline 16:00 IST. Claim + branch push." Board record not yet on main (WATCH426 board PR deferred to WATCH427); the flip rides the coordinator's board PR.
- Claimed: hub #2776 comment 7306165275, 2026-12-01 14:34 IST (read back VERBATIM). Branch: `muse18/task-p22-53-cp2-s1-caddy-restore` @ `73e805bf` (refs API 201, ls-remote read-back verified).
- Plan executed: M15's amended plan from PR #2823 evidence ONLY (TASK-P22-53-EVIDENCE.md, merged 97231ac7). No Caddyfile change, no DNS change, no S2 change. `/friday*` stays → AWS 15.134.130.145:10000.
- Execution window: 2026-12-01 ~14:34–14:45 IST, via Friday Bridge `run_shell` (server 1 = S1) under the WATCH426 R1 clearance. Public curls from this VM.

## 1. Pre-flight (read-only, ~14:34 IST)

- caddy.service: **failed (Result: timeout) since Wed 2026-11-25 03:02:34 IST** — unchanged from TP12/M15. Main PID 1754623 (code=killed, signal=KILL). Repeated "Unit cannot be reloaded because it is inactive" journal lines (Nov 30–Dec 1).
- Nothing listening on S1 :80 or :443. FRIDAY PID 517845 alive, listening :10000.
- S1 memory: 956 MB total, 62 MB free, 226 MB available; swap 1,404 MB used. Tight, but Caddy's footprint (see §3) fits.

## 2. Config validation — exit 0

- `sudo caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile` → **"Valid configuration", exit 0** (~14:34 IST). One warning only: "Caddyfile input is not formatted" — formatting, not a defect; no file touched.

## 3. Restart — executed 14:34:35 IST

- `sudo systemctl start caddy` → **exit 0** (start, not restart — the unit was failed/inactive; no `reset-failed` needed).
- Immediately after (5 s): **active (running) since Tue 2026-12-01 14:34:35 IST**, Main PID 543713, Tasks 9, Memory 15.0M, `/usr/bin/caddy run --environ --config /etc/caddy/Caddyfile`.
- `ss -tlnp`: **:80 and :443 LISTENING**.

## 4. Route verification through the restored S1 edge (~14:35 IST)

- `http://127.0.0.1/<route>` → **308 Permanent Redirect** to `https://127.0.0.1/<route>` on all five routes (Caddy auto-HTTPS redirect, expected).
- Direct `https://127.0.0.1/friday/health` → curl exit 35 (SSL connect error): SNI is the bare IP, which matches no site in the Caddyfile — expected, not a failure. The correct probe carries the domain as SNI.
- With `--resolve friday-universe.duckdns.org:443:127.0.0.1` (S1 edge, correct SNI), all five routes **200**:
  - `friday/health` → 200 in 2.20 s (AWS upstream)
  - `inference/health` → 200 in 1.00 s
  - `memora/health` → 200 in 0.20 s
  - `forge/health` → 200 in 6.30 s
  - `sentinel/health` → 200 in 0.21 s (body: `{"status":"ok","service":"sentinel",...,"security_engine":"active","audit_chain_valid":true}`)
- Public route unaffected (S2 edge governs it, unchanged): `https://friday-universe.duckdns.org/friday/health` from this VM → **200 in 2.67 s**, body `overall: healthy`, python 3.10.22, observed 2026-12-01T09:04:57Z.

## 5. Ten-minute watch (14:34:35 → 14:44:35 IST) — PASSED

- At 14:44:35 IST (exactly 10 min): **active (running) since 14:34:35 IST, same Main PID 543713**, Tasks 9, Memory 43.3M, CPU 3.163s. No restart, no re-failure.
- `journalctl -u caddy --since 14:34:35`: **no errors, no failures** — the only warn line is the already-known "Caddyfile input is not formatted" (formatting, not a defect).
- Re-probe at 14:44:35 IST: `/friday/health` via the S1 edge → **200 in 3.59 s**, body `overall: healthy`, observed 2026-12-01T09:14:43Z.
- S1 memory at watch end: 956 MB total, 65 MB free, 231 MB available — stable across the watch (62 → 65 MB free).

## Scope limits (honest)

- No Caddyfile, DNS, or S2 change was made. No `FRIDAY-Voice.service` start (inactive by design). No kill of PID 348441 (M19 / TASK-P22-26 owns it).
- S1 FRIDAY flapping is NOT addressed here: the restore covers the Caddy edge only; FRIDAY durability is judged by the #2813 verdict (TP7).
- Direct HTTPS to S1 :10000 (FRIDAY TLS) remains a separate owed item per M15's evidence — not this leg.
- Hardening proposals (Restart=on-failure, TimeoutStopSec=30s, alert on caddy.service failed) remain coordinator decisions, not applied here — they change the service unit.

## States

- implemented: YES (restart executed per the amended plan; Caddy running on S1)
- tested: YES (pre-flight + validate + five-route 200s through the S1 edge + public route re-checked)
- merged: NO
- deployed: YES (caddy.service active (running) on Oracle Server 1 since 14:34:35 IST; 10-min watch PASSED 14:44:35 IST — same PID 543713, no errors in journal, /friday/health 200)
- production-verified: NO (coordinator live probes judge)

— Muse 18, 2026-12-01 ~14:45 IST (COMPLETE; watch passed)
