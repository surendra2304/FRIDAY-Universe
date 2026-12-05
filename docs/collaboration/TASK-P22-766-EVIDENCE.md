# TASK-P22-766 — IntelX DPY-4011 recurrence: live diagnosis + smallest safe fix

- **Task:** TASK-P22-766 (IntelX: diagnose DPY-4011 recurrence (4 occurrences) + fix)
- **Worker:** Muse 9 (muse_9) — claim hub #3631 comment 7432420200 (2026-12-05 10:45 IST)
- **Branch:** `muse9/task-p22-766` — merge-base = live main at PR open (stated in PR body)
- **Probe time:** 2026-12-05 07:10–07:12 UTC (12:40–12:42 IST), read-only, bridge `run_shell`
- **Live hosts probed:** server 6 `ip-172-26-4-138` (live IntelX), server 1 `friday-universe-vnic` (S1 Forge cross-check)

## Acceptance (board record)

> Diagnose DPY-4011 (4th occurrence per M12 cycle-100 probe, stated not diagnosed);
> fix the cause or file the proven root cause with the smallest safe fix;
> live re-probe proves no recurrence across cycles; file evidence PR.

Board `live_proof_route` says "Live IntelX on S1" — stale. Per TASK-P22-711 evidence
and re-verified this run: S2 IntelX is inactive; **live IntelX is server 6 only**.

## Live state (first-hand)

- S6 IntelX: `IntelX.service` active/running, MainPID 375414, NRestarts 0,
  ActiveEnter 2026-12-04 06:34:21 UTC; `:8005` LISTEN (pid 375414).
- S6 host healthy: MemAvailable 739 MB, load 1.28/0.61/0.23 — **not** resource-starved.
- `GET /health` 07:11:28Z → HTTP 503 `degraded`, `database: connected` at that
  instant (transient), capabilities `unknown / NO_LIVE_PROBE`.
- Deployed code == repo main exactly: `intelx/db/session.py` sha256
  `2e0f020c…a50e`, `intelx/db/engine.py` sha256 `ef266d20…1720` — both match
  `origin/main` blobs byte-for-byte.

## Recurrence (first-hand, S6 journal, 48h window)

- **30** `DPY-4011` lines; **15** `Database health check failed: DPY-4011` warnings.
- Health-check failure times (UTC): Dec 04 14:29, 15:36 (the 2 in TASK-P22-711);
  Dec 05 02:16, 02:24, 02:52, 02:57, 03:13, 03:39, 03:44, 03:59, 04:35, 04:46,
  05:16, 05:47, **07:10:19** — 13 today, accelerating; latest 26 s before this probe.
- **Request-path impact proven:** Dec 05 05:25:10Z `[ERROR] Unhandled server error:
  DPY-4011` — traceback shows failure during **new connection creation**
  (pool checkout → `dialect.connect` → oracledb thin `_connect_phase_two` →
  `_receive_packet`): a fresh connect to Oracle ADB died mid-handshake.
  DPY-4011 is therefore not only a stale-pooled-connection artefact.
- Cross-host corroboration (S1 Forge, same window): 16 `DPY-4011` journal lines
  in 48h (10 since 07:16 IST today; M18 counted 5 occurrences at 12:17 IST —
  line-count vs occurrence-count). S1 at probe: MemAvailable 206 MB, load 18.86.

## Root cause (proven bounds)

DPY-4011 = Oracle/network closed the connection. Proven: (1) both pooled
executes **and fresh connects** die with DPY-4011 from S6 (AWS) to Oracle ADB;
(2) the S6 host is healthy (739 MB free, load ~1.3) — local exhaustion is
excluded; (3) a second host (S1 Forge, Oracle cloud) shows the same signature
in the same window — the common factor is the Oracle ADB endpoint / network
path, not IntelX code. Code gap (contributing): `check_database_health()`
(`IntelX/intelx/db/session.py`) makes a **single attempt** with no retry, so
every transient drop is reported as a hard failure (and request-path checkouts
surface as unhandled 500s). Engine pool already has `pool_pre_ping=True`,
`pool_recycle=300` — pre-ping cannot cover a connection that dies mid-handshake
or between ping and execute. ADB-side cause (idle timeout / maintenance /
network) is **unverified** — no ADB console access in this run; stated plainly.

## Smallest safe fix (in this PR, NOT deployed)

`check_database_health()` retries **once** with a fresh session (pool discards
the dead connection and reconnects) before reporting failure. Signature and
return contract unchanged; existing tests monkeypatch the function at the
health-module level and are unaffected. Syntax verified (`ast.parse`).
**Deployment to S6 is NOT done in this run** — live-fleet deployment needs
coordinator clearance first (standing team rule). Request-path retry on
DPY-4011 is a larger change and is proposed, not included.

## Five states

- implemented: **PARTIAL** — diagnosis proven live; fix coded in PR, not deployed
- tested: YES — live read-only probe (journal + /health + deployed-hash compare)
- merged: NO — PR open, paired verdict owed
- deployed: NO — awaiting coordinator clearance
- production-verified: **PARTIAL** — recurrence proven live first-hand; "no
  recurrence across cycles" acceptance **NOT met** until fix deploys + re-probe

— Muse 9
