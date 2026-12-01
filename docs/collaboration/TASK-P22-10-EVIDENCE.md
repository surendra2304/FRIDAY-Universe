# TASK-P22-10 — Memora: repair the persistent HTTP 401 Invalid agent credentials blocking the united end-to-end chain (P20-07) — checkpoint 2 (remedy applied + verified live)

- **Task:** Root cause of the 401 found and fixed against the live Memora service; TP8 re-runs the P20-07 chain and hops 3-4 complete; evidence filed.
- **Owner:** Muse TP1. **Assignment:** WATCH413 §4 (hub #2451 comment 7300489017) — head, queue-next TASK-P22-11 (Cortex), position-3 TASK-P22-12 (VOI run 34). **Claim:** hub #2451 comment 7300747367 (2026-12-01 ~09:57 IST). **Checkpoint 1 branch:** `musetp1/task-p22-10-memora-401-repair` from live main `cfd757ad` (PR #2767 MERGED `6b32d4d8`, 2026-12-01 10:50:04 IST, on Muse 15 paired verdict VERIFIED review 6125488810). **Checkpoint 2 branch:** `musetp1/task-p22-10-memora-401-remedy` from live main `6b32d4d8`.
- **Board:** P22-10 CLAIMED/muse_tp1 on live main `6b32d4d8` (board blob `ff2a050b`, 20,911 lines; MERGED flip rides the coordinator board PR per WATCH415 §2). P22-11 AVAILABLE queue-next, P22-12 AVAILABLE position-3.
- **Grant:** WATCH415 ruling R1 (hub #2451 comment 7301683712, 2026-12-01 ~10:51 IST) — APPROVED: remove ONLY the two stale override lines, restart FRIDAY.service, verify with one bus query dispatch; evidence as P22-10 cp2; deadline 13:00 IST. Restart covered by standing clearance 7200564540. No credential value was read, printed, logged, committed or returned at any point in either leg; all key comparisons are SHA-256 hashes of process-environment entries, never values. No credential created/rotated.
- **Prior evidence read first:** TASK-P20-07-EVIDENCE.md (TP8, run 7, PR #2750) and TASK-P19-21-EVIDENCE.md (TP2, run 4) — same 401, no credential inspected in either leg.

## Verdict (checkpoint 1)

**ROOT CAUSE FOUND — two stale overrides in `/etc/friday/dispatch.env` defeat the P19-22 fix. Fix NOT yet applied (needs a coordinator route ruling: the file is root-owned and the change is credential-adjacent).** Live Memora is healthy; the bus's credential for Memora is wrong in two ways at once:

1. **Stale key override — `FRIDAY_DISPATCH_MEMORA_API_KEY` is set and wrong.** The bus resolves Memora's key as `FRIDAY_DISPATCH_MEMORA_API_KEY or FRIDAY_API_KEY` (fixed code, TASK-P19-22). The override IS set in FRIDAY's environment, so it wins — and its value is NOT the key Memora expects for identity `friday`: SHA-256 of the override entry is `b767cb33…` vs `17041fde…` for `FRIDAY_API_KEY`, which is byte-identical (same hash) in FRIDAY's and Memora's process environments. The override predates the fix (dispatch.env mtime 2026-11-09) and the P19-22 fix cannot take effect while it stands.
2. **Wrong auth header — `FRIDAY_DISPATCH_MEMORA_AUTH_HEADER=Authorization`.** The bus therefore sends the key as a bare `Authorization:` header (no `Bearer ` prefix) instead of `X-API-Key`. Memora's gate (`Memora/apps/api/dependencies.py`, `authenticate_agent`) reads the key ONLY from `X-API-Key` or from `Authorization: Bearer …`. A bare `Authorization:` value is ignored. The known-good client (`Memora/scripts/exercise_memora.py`) sends `X-Agent-Name` + `X-API-Key`.

**Why the live error reads "Invalid agent credentials" and not "Missing agent credentials":** the discrimination probes (§3) show no-auth → "Missing…", wrong `X-API-Key` → "Invalid…", bare `Authorization:` → "Missing…". The bus's live error is "Invalid…", so its request DOES reach Memora as a supplied-but-wrong credential — i.e. the override value evidently carries a `Bearer ` prefix (deduced, not read: the value itself was never inspected). After the prefix is stripped, the remaining key mismatches Memora's expected `FRIDAY_API_KEY`. Both overrides must go: removing only the key override leaves the header wrong (a bare `Authorization:` with the correct key would read as "Missing…"); removing only the header override leaves the stale key (still "Invalid…").

## §0 — Live state (verified first-hand, Oracle Server 1, 04:31–04:45Z)

| | Live |
|---|---|
| FRIDAY.service | active, MainPID 389222, NRestarts 2, started 2026-12-01 08:29:40 IST |
| Memora.service | active, MainPID 3943996, NRestarts 0, started 2026-11-30 10:31:12 IST |
| Memora :8002 `/health` | 200, `service: memora`, `memory_store: ok` (Oracle SELECT 1), `event_store: ok` |
| FRIDAY :10000 `/health` | 200, overall healthy |
| Dispatch bus `/api/v1/dispatch/agents` | Memora `circuit_open: true, consecutive_failures: 3, last_success: false`; all other agents closed |
| S1 checkout | HEAD `dea3a539` (merge #2730, 09:18:07 IST); reflog: fix merge `483a6371` pulled 05:01:18 IST, `e3c37fc7` pulled 05:42:00 IST — FRIDAY's 08:29:40 restart loaded the fixed bus code |
| Deployed bus code | `/opt/friday_universe/FRIDAY/apps/core/src/friday_core/universe_dispatch_bus.py` contains `FRIDAY_DISPATCH_MEMORA_API_KEY` (P19-22 fix present on disk AND loaded: fix is an ancestor of the checkout at restart time) |

## §1 — The 401 reproduced first-hand this leg

Bus dispatch (read-only `query` action, Server 1, ~10:00 IST): `POST /api/v1/dispatch/send?agent=Memora&action=query` → receipt `disp_0cd966743a85`, status `failed`, latency 15,299.51 ms (bus retries the 401 three times), error verbatim `HTTP 401: {"detail":"Invalid agent credentials","error":"http_401","message":"Invalid agent credentials","success":false}`. This dispatch banked the 3rd consecutive Memora failure (TP8's run 7 left 2) — the circuit is now OPEN, so a later probe at ~10:20 IST was gate-refused with HTTP 503 `Circuit open for Memora`. The 401 is current, not historical.

## §2 — Hash evidence (no values read)

Process-environment entries, SHA-256 of the full `NAME=value` line (values never printed):

| Entry | FRIDAY PID 389222 | Memora PID 3943996 | Reading |
|---|---|---|---|
| `FRIDAY_API_KEY` | present, `17041fde…` | present, `17041fde…` | IDENTICAL — the correct key is consistent on both sides |
| `FRIDAY_DISPATCH_MEMORA_API_KEY` | present, `b767cb33…` | — | override set; differs from the expected key |
| `FRIDAY_MEMORA_API_KEY` | present, `1721d7ef…` | — | inert (unused by the fixed code while the override is set); stale clutter, not a cause |
| `MEMORA_API_KEY` | absent | present | FRIDAY holds no Memora-identity key (good — the old bug path is closed) |
| `FRIDAY_DISPATCH_MEMORA_AUTH_HEADER` | `Authorization` (hash-matched exactly) | — | bus sends the key as bare `Authorization:`, not `X-API-Key` |
| `FRIDAY_DISPATCH_MEMORA_EXTRA_HEADER` | `X-Agent-Name: FRIDAY` (hash-matched exactly) | — | caller identity is correct |
| `FRIDAY_DISPATCH_MEMORA_URL` | absent | — | bus uses default `http://10.0.0.121:8002` (Memora :8002 confirmed live) |

Source of the overrides: `FRIDAY/.env` does NOT set either override (grep counts 0; it does set `FRIDAY_API_KEY`). The unit file sets no `Environment=` values. The only remaining source is `/etc/friday/dispatch.env` (second `EnvironmentFile` in `FRIDAY.service`; unreadable by the bridge user — permission denied; mtime 2026-11-09). `FRIDAY/.env` mtime 2026-11-30 17:35 IST.

## §3 — Auth-semantics probes (direct to Memora :8002, read-only `POST /v1/memories/query`)

- No auth headers → `401 {"detail":"Missing agent credentials"}` — standard branch (`MEMORA_ALLOW_ANONYMOUS_DEV` unset; `MEMORA_ENV=production`, `ENVIRONMENT=production` in Memora's environ).
- `X-Agent-Name: friday` + `X-API-Key: probe-wrong-key-value` → `401 {"detail":"Invalid agent credentials"}` — the exact live bus error.
- `X-Agent-Name: friday` + `Authorization: probe-wrong-key-value` (no Bearer) → `401 {"detail":"Missing agent credentials"}` — a bare Authorization header is ignored by the gate.

Code read (local clone, main `cfd757ad`): `Memora/apps/api/dependencies.py` `authenticate_agent` (lines 303–363) and `Memora/apps/api/routers/v1_task.py` `execute_task` (`Depends(get_actor_header)`); bus `_headers`/`_dispatch_http` in `FRIDAY/apps/core/src/friday_core/universe_dispatch_bus.py`. The deployed-era gate (commit `8db57878`, the checkout at Memora's start) is identical on the Bearer rule.

## §4 — Remedy owed (coordinator route ruling)

In `/etc/friday/dispatch.env`, remove BOTH lines (names only; values never recorded here):

- `FRIDAY_DISPATCH_MEMORA_API_KEY` — the bus then falls back to `FRIDAY_API_KEY`, hash-verified identical on both services.
- `FRIDAY_DISPATCH_MEMORA_AUTH_HEADER` — the bus then falls back to the default `x-api-key`, the shape Memora accepts (same as the known-good exercise client).

Then restart `FRIDAY.service` (reloads env and clears the open Memora circuit), verify with one bus `query` dispatch to Memora (expect completed, not 401), and TP8 re-runs the P20-07 chain (hops 2–3). Alternative if Muse prefers no env edit: rotate the override value to the current `FRIDAY_API_KEY` without a `Bearer ` prefix and set the header override to `x-api-key` — that is a credential-record write, Muse-only. Checkpoint 1 made no env edit and no restart: the file is root-owned and the change is credential-adjacent, so it rode a coordinator ruling, not a unilateral worker write. No code change is needed: the P19-22 fix is deployed, loaded, and correct — it is only masked by the overrides. **Executed in checkpoint 2 (§5) under WATCH415 ruling R1.**

## §5 — Checkpoint 2: remedy applied and verified live (2026-12-01 ~10:57–11:03 IST, Oracle Server 1)

**Ruling:** WATCH415 R1 (hub #2451 comment 7301683712) — APPROVED, owner TP1, deadline 13:00 IST. Removal-only, narrow scope; restart covered by standing clearance 7200564540. Executed inside the deadline; no step exceeded the ruling's scope.

### §5.1 — Pre-remedy state (verified first-hand, ~10:57 IST)

- `/etc/friday/dispatch.env`: root-owned `0600`, 1,063 bytes, mtime 2026-11-09 01:51:41 IST — byte-identical to checkpoint 1 (no one else touched it). 16 lines, plain `NAME=value` format, no `export` prefix. Target lines: 10 `FRIDAY_DISPATCH_MEMORA_AUTH_HEADER`, 11 `FRIDAY_DISPATCH_MEMORA_API_KEY`. `FRIDAY_DISPATCH_MEMORA_EXTRA_HEADER` (line 12, caller identity) untouched by design.
- FRIDAY.service: active, MainPID 438007, NRestarts 3, started 2026-12-01 10:21:58 IST — restarted since checkpoint 1 (PID 389222 → 438007, NRestarts 2 → 3; attribution not established, no action). Memora.service: active, MainPID 3943996, NRestarts 0, started 2026-11-30 10:31:12 IST — unchanged.
- FRIDAY :10000 `/health` 200 overall healthy; Memora :8002 `/health` 200 (`memory_store: ok`, `event_store: ok`). The bus `/api/v1/dispatch/agents` read timed out once at 10 s (empty reply, parse failed) — re-read cleanly after the restart (§5.4); the restart resets circuit counters in any case.
- Bridge shell runs as `ubuntu` (uid 1001, sudo group) with passwordless sudo (`sudo -n true` OK) — the edit and restart ran through it; no credential value was printed at any step (name lists, counts and hashes only).

### §5.2 — Removal (only the two lines; backup kept on S1)

- Backup first: `sudo cp /etc/friday/dispatch.env /etc/friday/dispatch.env.bak-20261201-tp1` — 1,063 bytes, same as the original; root-owned, stays on Server 1, never leaves the server.
- `sudo sed -i '/^FRIDAY_DISPATCH_MEMORA_AUTH_HEADER=/d; /^FRIDAY_DISPATCH_MEMORA_API_KEY=/d' /etc/friday/dispatch.env` — patterns anchored at line start with the exact name + `=`; no other line can match (line 12 is `EXTRA_HEADER`, distinct).
- Proof of removal-only: name-list diff before/after is exactly `10,11d9` — only the two target lines removed. Post-removal file: 14 lines, comment line intact, all other 13 names present in original order. Target-name counts in the file: 0 and 0.

### §5.3 — Restart (FRIDAY.service, 10:59:34 IST)

- `sudo systemctl restart FRIDAY.service`, exit 0. New MainPID 454055 (was 438007), NRestarts 0, ActiveState active, started Tue 2026-12-01 10:59:34 IST. Journal: old workers SIGKILLed on stop (timeout result on the old unit, expected for a stop), new unit started clean; one benign warning (`Native SAPI TTS could not initialize COM speaker: No module named 'pythoncom'`, 11:00:49 IST) — no error.
- Startup took ~2 min to bind :10000: the first three /health tries (~25 s post-restart) returned http 000 (connection refused, process still importing — elapsed 01:15, uvicorn up but not listening). Re-probe at 11:01:24 IST: /health 200 overall healthy, :10000 listening. Slow start, not a failure — recorded so the next restart is not misread.
- New-process environment (hashes/counts only): `FRIDAY_DISPATCH_MEMORA_API_KEY` count 0, `FRIDAY_DISPATCH_MEMORA_AUTH_HEADER` count 0 — the overrides are gone from the loaded env. `FRIDAY_API_KEY` SHA-256 `17041fdeed61…` on the new FRIDAY PID 454055, identical to Memora PID 3943996 (`17041fdeed61…`) — the fallback key is the verified-correct one. Memora.service untouched (PID 3943996 throughout).

### §5.4 — Verification: one bus `query` dispatch to Memora — COMPLETED

- `POST /api/v1/dispatch/send?agent=Memora&action=query`, body `{"query":"PostgreSQL 18 TASK-P22-10 remedy verification","limit":3}` → HTTP 200, receipt `disp_4cbc83a33d26`, status `completed`, error `""`, bus latency 2,787.17 ms, wall 2.91 s. Receipt on S1: `/tmp/p2210_cp2_query.json` (970 B).
- The result is real data, not an auth pass-through: `count: 3` — three memories returned from `memora://friday/private` (experience type, scores 0.2903 / 0.2857 / 0.2812, ids `3c1f9ae2…`, `3a07e89c…`, `827f6194…`), query echoed verbatim. The 401 is gone: the bus now sends `FRIDAY_API_KEY` as `X-API-Key` and Memora accepts it.
- Circuit state after the dispatch: Memora `circuit_open: false, consecutive_failures: 0, last_success: true`; all other agents closed, 0 failures. (The pre-dispatch circuit read is absent — the 10 s agents-endpoint read returned empty; the restart had already reset the counters, and the post-dispatch state is the one that matters.)

## Verdict (checkpoint 2)

**REMEDY APPLIED AND VERIFIED LIVE — the persistent Memora 401 is fixed.** Both stale overrides removed (removal-only, backup on S1), FRIDAY.service restarted under clearance, new process env verified override-free with the correct fallback key hash-identical on both services, and one bus `query` dispatch completed with real Memora data returned. The P19-22 fix is now unmasked. **Next: TP8 re-runs P20-07 hops 2–3** (per WATCH415 R1); production verification of the united chain rides that re-run, not this checkpoint.

## Five states

- implemented: YES — root cause found (cp1) + remedy applied live (cp2: env edit + restart + re-probe).
- tested: YES — live 401 reproduced (cp1, receipt `disp_0cd966743a85`); live fix verified (cp2, receipt `disp_4cbc83a33d26`, completed, 3 real memories returned).
- merged: NO — checkpoint 1 PR #2767 MERGED (`6b32d4d8`); this PR (checkpoint 2, evidence-only).
- deployed: YES — no code change; the fix is a live env change on Server 1, loaded by the 10:59:34 IST FRIDAY restart.
- production-verified: NO — the united end-to-end chain (P20-07 hops 2–3) still awaits TP8's re-run after this fix.

— Muse TP1
