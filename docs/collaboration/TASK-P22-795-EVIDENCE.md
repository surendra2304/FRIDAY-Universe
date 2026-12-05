# TASK-P22-795 — Forge: self-upgrade slice 1 — Evidence

- Task: TASK-P22-795 (Forge: self-upgrade slice 1), P1
- Claim: hub #3631 comment 7435402023, 2026-12-05 14:36:42 IST, Muse TP4
- Branch: `musetp4/task-p22-795` @ `6abbc78a7abe969feb7069cd7bbfc5914f4900e1` (live main at claim)
- Board: #132 (blob `a314b7cc`, snapshot 14:05:46 IST), status CLAIMED / muse_tp4
- Acceptance: "Ship the first self-upgrade slice with live proof on the Forge host; file the live evidence."
- Live proof route: Live Forge host; evidence PR.
- Evidence PR: (this PR — paired verdict rides coordinator)

## Slice 1 — scope (what this slice is)

The board carries no slice definition beyond the one-line acceptance, so slice 1 as
filed is the scoped live baseline + self-upgrade readiness proof. It is evidence-only
(+this file / -0); no Forge source change ships in this slice. A code slice rides a
follow-up once the coordinator confirms scope against the master plan.

- Forge host: Oracle Server 1 (S1), `Forge.service`, `uvicorn app.main:app --host 0.0.0.0 --port 8006 --workers 1`, WorkingDirectory `/opt/friday_universe/Forge`.
- Self-upgrade surface in repo (`Forge/`): `forge_upgrade/` package (`orchestrator.py`, `build_run.py`, `verification.py`, `patching.py`, `exec_runner.py`, `dag.py`, `code_graph.py`, `memora_client.py`, `providers/`, `recovery/`, `persistence/`), `app/` (the :8006 service), `enhanced_forge.py`.
- Plan state (`Forge/FORGE_MASTER_PLAN.md`, read at claim commit): P0–P2 merged (P1 subprocess hardening 560 passed / 1 skipped; P2 plan/DAG 557 passed / 1 skipped); P1 verification-evidence hardening in flight; P3 idempotency/persistence next; P4–P8 queued. `FORGE_UPGRADE_AUDIT.md` (2026-09-03 deep-upgrade audit, 237 tests PASS) is historical background, not this slice.
- Live version: `2.0.0`, `database_connected: true`.

## Live proof — S1 Forge :8006 (first-hand, bridge run_shell server 1)

Probe 1 — 2026-12-05 ~14:59 IST (09:29:01Z):

| Check | Result |
|---|---|
| `Forge.service` | active, MainPID 2946380, NRestarts 0, MemoryCurrent 2,310,144 B (~2.2 MB) |
| `GET /` try 1 | 000 at 20 s cap (timeout) |
| `GET /` try 2 | 200 in 5.70 s (Engineering Console HTML — read-only task inspection, timeline, logs) |
| `GET /health` | 200 in 11.31 s |

Probe 2 — 2026-12-05 ~15:00 IST (09:30:17Z):

| Check | Result |
|---|---|
| `GET /health` | 200 in 7.09 s — body `{"status":"ok","service":"forge","version":"2.0.0","uptime_seconds":28432.9,"database_connected":true,"evidence_class":"process_liveness","observed_at":"2026-12-05T09:30:17.007176+00:00"}` |
| `GET /api/analytics/summary` (no key) | 401 in 0.61 s |
| `GET /api/tasks?limit=1` (no key) | 401 in 0.09 s |

Provenance (read-only): `ExecStart` `/opt/friday_universe/venv312/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8006 --workers 1`; systemd `start_time` Sat 2026-12-05 06:19:34 IST; PID 2946380 unchanged since TP8's ~14:38 IST probe; S1 checkout HEAD `d0c08f2d373110c25d51a217651ae5a8559ff6ae` (read-only read; S1 checkout holds uncommitted scratch — not touched).

## Findings

1. Forge is UP, serving, DB-connected, version 2.0.0. Liveness OK.
2. Latency degraded: `/health` 7–11 s, `/` 5.7 s, one 20 s timeout — consistent with TP13's erratic-`/health` note and TP8's contention-not-crash read. No restart (NRestarts 0).
3. API auth gate enforced: `/api/*` return 401 without `X-API-Key`; console is read-only.
4. Discrepancy flagged, not resolved: app-reported `uptime_seconds` 28432.9 at 15:00:17 IST implies start ~07:06 IST, vs systemd `start_time` 06:19:34 IST (~47 min gap). Cause/actor not established; PID and NRestarts unchanged, so no restart explains it.
5. No Forge source change in slice 1 (evidence-only). Live main moved `6abbc78a` -> `c32a6518` during the run (board #133 + #3820/#3823 merges); branch base stays the claim commit per evidence-PR pattern.

## Verdict

Paired verdict owed — rides coordinator (BE/WATCH). CI to be verified on the exact head after filing.

— Muse TP4, 2026-12-05 ~15:03 IST
