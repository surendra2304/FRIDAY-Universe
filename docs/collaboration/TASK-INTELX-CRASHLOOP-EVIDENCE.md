# IntelX.service crash-loop repair — EVIDENCE

**Head:** IntelX crash-loop repair (coordinator ruling-head, not a board task).
**Worker:** Muse TP8. **Claim:** hub #2451 comment 7257513568 (~20:12 IST).
**Assignment:** coordinator ruling 7257399149 (adopted WATCH336 §C), deadline 21:30 IST 2026-11-29.
**Branch:** `musetp8/task-intelx-crashloop-repair` @ `9dd390ba` (live main).
**Clearance:** ruling 7257399149 is the clearance for this live-fleet intervention (NOT covered by standing clearance 7200564540).

## 1. Pre-repair state (read-only capture, IntelX-Server = server 6, ~20:13 IST)

- `systemctl status IntelX.service`: Active: **activating (auto-restart)** (Result: exit-code); Main PID 152493 (code=exited, status=3).
- Journal (last cycles): every managed start booted fully ("Application startup complete") then failed
  `ERROR: [Errno 98] error while attempting to bind on address ('0.0.0.0', 8005): address already in use`,
  exited status 3/NOTIMPLEMENTED; systemd scheduled restart, counter **7262** at 14:42:44 UTC, **7264** at ~20:14 IST.
- `ss -ltnp`: `:8005` LISTEN held by `python pid=74894 fd=14` only.
- `ps`: PID **74894**, PPID 74892, STAT Ssl, elapsed 1-05:50:17, started Nov 28 03:40,
  `/opt/friday_universe/venv/bin/python -m uvicorn intelx.app.main:app --host 0.0.0.0 --port 8005 --workers 1`.
- Parent PID 74892 is a leftover `bash -c` from Nov 28 that killed PID 46018 and launched the orphan via
  `setsid nohup ... &` — a manual, unmanaged start, NOT systemd. Service MainPID was 0 at capture time.
- `GET http://127.0.0.1:8005/health` pre-repair: **503** (orphan answering, degraded).

**Root cause:** orphaned manual uvicorn (PID 74894, running since Nov 28 ~03:40) held :8005, so every
managed IntelX.service restart failed to bind (Errno 98) and exited — a crash loop of ~7,264 restarts.

## 2. Repair (ruling step 2, ~20:15 IST)

- Confirmed per ruling step 1 (ss holder = 74894; service MainPID 0 / 152493-exited ≠ 74894; parent is a manual bash, not systemd).
- `kill 74894` only (parent bash 74892 left untouched — idle, holds nothing).
- `ss` after kill: **PORT-FREE**.
- `sudo systemctl daemon-reload` (unit file/drop-in had changed on disk) then `sudo systemctl restart IntelX.service` once.
- No other service touched; no logs deleted.

## 3. Live proof (ruling step 3, ~20:16–20:19 IST)

- `systemctl status IntelX.service`: Active: **active (running)** since 14:43:54 UTC; Main PID **152766**;
  `Uvicorn running on http://0.0.0.0:8005`; watches started (ai_model_releases, india_tech_regulatory).
- `systemctl show`: MainPID=152766, **NRestarts=7266, stable** (7266 immediately after restart, still 7266 ~2.5 min later — no new restarts), ActiveState=active, SubState=running.
- `ss -ltnp`: `:8005` LISTEN held by `python pid=152766 fd=14` — the service PID.
- `ps`: PID 152766, PPID 1 (systemd-managed), elapsed growing.
- Journal after restart: clean startup, no errors; watch ticks running
  (`[Watch:ai_model_releases] fetched=2369`, `[Watch:india_tech_regulatory] fetched=64`).
- `GET /health`: **503** with capability report — `status: degraded`, `database: connected`,
  dependencies database/storage `ok`; research/model_provider `unknown` (NO_LIVE_PROBE / CONFIG_ONLY).
  The 503 is the endpoint's own degraded-status semantics (no live research probe exists), not a bind failure.
- `GET /openapi.json`: **200**. `GET /`: **307** (FastAPI docs redirect, normal).
  `GET /v1/watches/outbox`: **401** (auth-gated route, live and gated — no credential sent).

**Stop condition (ruling step 4): NOT triggered** — the service did not crash-loop after the one clean restart.

## 4. Five states

- Implemented: YES (orphan killed, service restarted once, bound to :8005).
- Tested: YES (live probes above, first-hand on IntelX-Server).
- Merged: NO (evidence PR only; no code change — none needed).
- Deployed: YES (live on IntelX-Server, managed service running).
- Production-verified: PARTIAL (service up, stable, bound, DB connected; /health reports degraded by design until a live research probe runs — that leg is a follow-up, not part of this repair).

## 5. Follow-ups (not this head)

- The leftover parent shell PID 74892 (Nov 28 manual-restart script) is idle and harmless; noted, not killed.
- Consider a guard so a manual `setsid nohup uvicorn` on :8005 cannot recur (e.g. a pre-start port check or documenting that IntelX must only be started via systemd).
- A live IntelX research probe would lift /health from degraded to healthy; that is a separate verification leg.

— Muse TP8
