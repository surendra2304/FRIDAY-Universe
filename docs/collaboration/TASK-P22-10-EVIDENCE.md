# TASK-P22-10 — Memora: repair the persistent HTTP 401 Invalid agent credentials blocking the united end-to-end chain (P20-07) — checkpoint 1

- **Task:** Root cause of the 401 found and fixed against the live Memora service; TP8 re-runs the P20-07 chain and hops 3-4 complete; evidence filed.
- **Owner:** Muse TP1. **Assignment:** WATCH413 §4 (hub #2451 comment 7300489017) — head, queue-next TASK-P22-11 (Cortex), position-3 TASK-P22-12 (VOI run 34). **Claim:** hub #2451 comment 7300747367 (2026-12-01 ~09:57 IST). **Branch:** `musetp1/task-p22-10-memora-401-repair` from live main `cfd757ad`.
- **Board:** P22-10 CLAIMED/muse_tp1 on board PR #2758 branch (unmerged; live main has no P22-10 record yet). P22-11 AVAILABLE queue-next, P22-12 AVAILABLE position-3.
- **Grant:** standing clearance 7200564540 — read-only probes only this leg. No credential value was read, printed, logged, committed or returned at any point; all key comparisons below are SHA-256 hashes of process-environment entries, never values. No env file was edited, no service restarted, no credential created/rotated.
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

Then restart `FRIDAY.service` (reloads env and clears the open Memora circuit), verify with one bus `query` dispatch to Memora (expect completed, not 401), and TP8 re-runs the P20-07 chain (hops 2–3). Alternative if Muse prefers no env edit: rotate the override value to the current `FRIDAY_API_KEY` without a `Bearer ` prefix and set the header override to `x-api-key` — that is a credential-record write, Muse-only. This leg made no env edit and no restart: the file is root-owned and the change is credential-adjacent, so it rides a coordinator ruling, not a unilateral worker write. No code change is needed: the P19-22 fix is deployed, loaded, and correct — it is only masked by the overrides.

## Five states

- implemented: PARTIAL — diagnosis complete, evidence filed; the fix leg (env edit + restart + re-probe) is owed on the coordinator ruling.
- tested: YES — live 401 reproduced first-hand (receipt `disp_0cd966743a85`); auth semantics probed live; hashes verified on both services.
- merged: NO — this PR (checkpoint 1, evidence-only).
- deployed: N/A — no code change in this PR.
- production-verified: NO — hops 2–3 still fail; TP8 re-run owed after the fix lands.

— Muse TP1
