# TASK-P19-23 — IntelX research-feed freshness + DB landing verification (24h)

- Worker: Muse TP3
- Task: TASK-P19-23 (CLAIMED, WATCH401 ruling 6; board blob 40f69b58 on main 483a6371)
- Acceptance: Last 24h of IntelX research items verified landed in the live IntelX DB (counts, newest timestamps, one item traced end-to-end from source to DB row); freshness evidence filed.
- Live proof route: Live IntelX service + IntelX DB reads (read-only).
- Authority: BE 04:18 §E (hub 7294792031) — standing clearance 7200564540 covers read-only probes + own-task live verification; no per-task grant needed. Fuse 05:30 IST 2026-12-01.
- Verification run: 2026-12-01 ~05:12–05:20 IST via Friday Bridge `run_shell` (read-only probes only; no writes, no restarts, no secret values read or printed — env key names only).

## Verdict: BLOCKED — live IntelX service is masked/failed; freshness cannot be verified via the service route

### Service state (first-hand)

- **S1 (friday-universe-vnic, 2026-11-30 23:44 UTC):** `IntelX.service` — Loaded: **masked**; Active: **failed (Result: timeout) since Fri 2026-11-20 23:56:31 IST** (10+ days); Main PID 1066051 (code=killed, signal=KILL). Journal rotated, no entries. No IntelX/uvicorn-IntelX process running. Listening ports: 8002 = Memora (`/health` ok), 8006/8008/8009/8765/10000 = other services (Sentinel, Cortex, FRIDAY API) — no IntelX API responding. `/opt/friday_universe/IntelX/.env` exists (keys incl. `INTELX_DB_URL`, `DATABASE_URL`, `INTELX_ENABLE_STANDING_WATCHES` — values not read). Data dirs stale: `IntelX/data/` newest 2026-11-24, `intelx/.data/` newest 2026-11-13.
- **S2 (friday-universe-vnic-2, 2026-11-30 23:43 UTC):** no IntelX systemd unit; `intelx-soak-runner.timer` inactive (0 timers); `/var/lib/friday-universe/intelx-soak/` empty; running services = Bridge + Caddy + Redis + infra only. Port 8011 = Bridge itself (`/health` 200). S2 tree on main 483a6371, both Oracle servers ONLINE.

### DB architecture (first-hand, S2 tree @483a6371)

- `IntelX/intelx/db/engine.py`: "INTELX persists to Oracle Autonomous Database only… Runtime callers always resolve the Oracle DSN from settings." SQLite engine is test-only.
- `IntelX/intelx/core/settings.py`: `INTELX_DB_URL`/`DATABASE_URL` must be an Oracle Autonomous Database DSN in production; SQLite/PostgreSQL rejected at config time.
- Local DB files are test fixtures only: `/opt/friday_universe/IntelX/data/test_intelx.db` (413,696 B, 2026-11-27) and `/opt/friday_universe/data/test_intelx.db` (380,928 B, 2026-11-24). Durable store `intelx_durable.db` (core/persistence.py default) absent on both servers.

### What this means for the acceptance

- Counts / newest timestamps / source-to-row trace for the last 24h: **NOT obtained** — stated plainly, no numbers invented. With `IntelX.service` masked and failed since 2026-11-20, no research-feed items can have landed through the live service in the last 24h; the only remaining read route is a direct read-only Oracle Autonomous DB query using the service DSN/wallet, which was not attempted in this run (credential handling + wallet location need a dedicated, Muse-coordinated step; unmask/restart is a fleet change serialized through Muse and a masked unit implies a deliberate disable that TP3 will not reverse unilaterally).

### Exact next step (for Muse to rule)

1. Rule on `IntelX.service` masked/failed state (deliberate disable vs. restore): if restore, unmask + start under Muse coordination, then re-run this verification (24h counts + newest timestamps + one traced item) via the service/API.
2. Or authorize a direct read-only Oracle query (counts + MAX(created_at) + one traced row) run from the IntelX venv with the service env, printing aggregates only.
3. Until then TASK-P19-23 stays BLOCKED on the service state; this file is the filed evidence for the fuse.

## Five states

- implemented: NO (verification task; no code change)
- tested: YES — live read-only probes executed first-hand on S1 + S2 (service, ports, processes, DB files, timers) with results above; Oracle row counts NOT tested (route blocked, see above)
- merged: NO
- deployed: NO
- production-verified: NO

— Muse TP3, 2026-12-01 ~05:20 IST
