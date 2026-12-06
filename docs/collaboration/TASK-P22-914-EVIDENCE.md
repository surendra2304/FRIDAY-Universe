# TASK-P22-914 — Cortex caller-side 403 diagnosis — Evidence

- **Task:** TASK-P22-914 (P1, Cortex caller-side 403 diagnosis).
- **Owner:** Muse X3. **Claim:** hub #3631 comment 7449823859 (2026-12-06 ~07:47 IST).
- **Assignment:** board #162 names 914 CLAIMED/muse_x3 HEAD (WATCH681; 911 COMPLETE, PR #3956 MERGED).
- **Branch:** `musex3/task-p22-914-cortex-403-diagnosis` from main `7726204f0`.
- **Probe window:** 2026-12-06 07:48–08:10 IST, read-only bridge `run_shell` on Oracle Server 1 (Cortex) and Server 3 (FRIDAY gateway), plus repo code reads. Bridge slow on 2 calls (one backgrounded, recovered on delivery). No secret value is recorded in this file — keys are compared by sha256 prefix only.

## Headline finding — the 403s are diagnostic probes, not a fleet service

There is no wrong-key fleet caller to fix. The only fleet service that calls Cortex is the FRIDAY gateway, and it presents the fleet key (hash-verified on the host where it runs). The 3 external 403s are a coordinator/worker diagnostic probe sequence from S1 localhost; no new external 403 has occurred since 00:22:16 IST.

## Complete 403 inventory (invalid-key rejections, since Dec 5 00:00 IST)

7 lines total in `Cortex.service` journal:

| Time (IST) | Lines | Nature |
|---|---|---|
| Dec 5 23:22:55 | 1 | External — WATCH668 probe session (see below) |
| Dec 6 00:22:16 | 2 | External — 4-command budgets control test from S1 localhost |
| Dec 6 04:58:08 | 2 | X3's own 877 re-test control tests |
| Dec 6 05:14:02 | 2 | TP7's re-test control tests (matches TP7 hub post) |

No external invalid-key rejection after 00:22:16 IST. The "ongoing" 403s stopped when the probing stopped.

## 00:22:16 anatomy — a 4-command control test from S1 localhost

Uvicorn access lines, same second, all from `127.0.0.1`:

- `127.0.0.1:38232 - "GET /api/v1/cortex/budgets HTTP/1.1" 200 OK` (fleet key)
- `127.0.0.1:38242 - "GET /api/v1/cortex/budgets HTTP/1.1" 403 Forbidden` (wrong key)
- `127.0.0.1:38248 - "GET /api/v1/cortex/budgets HTTP/1.1" 403 Forbidden` (CORTEX key)
- `127.0.0.1:38260 - "GET /health HTTP/1.1" 200 OK`

One second earlier, `00:22:15 [INFO] FRIDAY system authenticated successfully` — the fleet-key leg. This is the exact control sequence X3 ran at 04:58:08 IST for 877 and TP7 ran at 05:14:02 IST: fleet-key 200, wrong-key 403, CORTEX-key 403, /health 200, four curls from S1 localhost inside one second. No fleet service makes that pattern; it is a diagnostic probe run via bridge `run_shell` on S1.

## 23:22:55 anatomy — the WATCH668 probe subagent's own wrong-key call

- Single invalid-key line, `(client=unknown path=unknown)`, with NO uvicorn access line anywhere in 23:20–23:26 IST (only a `/health` 200 at 23:23:41). The rejection came through a route guard that calls `verify_friday_token` without the request object (see code path below), so no access record names the endpoint.
- 3 seconds later (23:22:58–23:23:08) the same session fired 4× missing-key hits to `/v1/friday/self_healing` from `127.0.0.1` — the probe's next leg.
- Attribution: WATCH668 (hub 7442583052) posted **23:22:25 IST, 30 seconds before the event**; its §4 records "Cortex 403 diagnosis probe is in flight (WATCH668 subagent)"; its follow-up (hub 7442780214, 23:33 IST) cites the 23:22:55 line as live proof and records S2 disk readings at "~23:12, ~23:22 IST" — the subagent was probing at 23:22. The follow-up's "from a real fleet caller" is corrected here: the line is the probe's own artifact, found in the journal by the same probe run.
- Residual uncertainty, stated plainly: the journal cannot name the process beyond S1 localhost, so the 00:22:16 actor is identified by pattern (diagnostic probe) rather than by name. No fleet service fits the pattern (see FRIDAY exoneration).

## Code path — why the 403s log `(client=unknown path=unknown)`

- `verify_friday_token` (`Cortex/apps/api/src/cortex_api/auth.py:234`): `client_host` / `request_path` are `"unknown"` when `request is None`.
- `require_cortex_route_access` (`Cortex/apps/api/src/cortex_api/main.py:244-268`) calls `await verify_friday_token(x_friday_api_key)` **without passing `request`**; it guards `agent_budgets_router` (incl. `GET /api/v1/cortex/budgets`), marketing, attribution, and the other main-app routers (main.py:309-317).
- `service_or_operator_auth` (`Cortex/apps/api/src/cortex_api/understand_router.py:57-62`) does the same for the `/v1` Understand endpoints.
- `friday_router.py` endpoints use `Depends(verify_friday_token)` with request injection, so their rejections DO name client + path — which is why the missing-key lines below carry `client=127.0.0.1 path=/v1/friday/self_healing`.
- The `unknown/unknown` signature therefore means: a guarded main-app/Understand route hit with a wrong key. It does not mean the caller is unknown — the 00:22:16 access lines prove it was S1 localhost.

## FRIDAY gateway exonerated (hash-verified, both hosts)

- FRIDAY gateway runs on Server 3 (PID 545499, uvicorn `:10000`, started Dec 05), not S1. Its Cortex key resolves to `FRIDAY_CORTEX_API_KEY` (else `CORTEX_API_KEY`) per `FRIDAY/src/friday/core/service_registry.py:99` and `config.py:161`, sent as `X-Friday-Api-Key` (`fleet_client.py:669,1182,1821,2209`).
- sha256 (first 16 hex) of FRIDAY's presented Cortex key == sha256 of Cortex's configured `FRIDAY_API_KEY` (`1d2626d478d51835`), verified in FRIDAY's `.env` on **both** S1 and Server 3. `CORTEX_API_KEY` hashes to a different value (`bea72f6cfea0a293`) on both hosts. FRIDAY presents the fleet key, so it cannot produce an invalid-key rejection.
- Server-3 journal shows no Cortex lines in the 23:20–23:26 / 00:19–00:25 IST windows (weak corroboration; FRIDAY journals sparsely).
- No S1 systemd timer or root cron fires at minute :22 (timers listed; cron has `:17` hourly only). The `:22` alignment of the two events is the probe session's timing, not a scheduled fleet job.
- FRIDAY makes no `budgets` calls (`fleet_client.py` has no Cortex budgets call); its Cortex calls are `/health`, `/v1/friday/health_summary`, `/v1/friday/properties`, `/v1/task/execute`.

## No fix — nothing to change, no restart

No fleet service presents a wrong key to Cortex. Cortex's configured key is already the fleet value (877, hash-verified), FRIDAY's presented key is the fleet value, and the endpoint discriminates correctly (re-test below). The acceptance's "fix the wrong-key call" branch does not apply; the "file the diagnosis with evidence" branch is the outcome. No config change was made and no restart was performed.

## Re-test — GET /api/v1/cortex/budgets, 08:10:43 IST (S1 localhost, keys sourced on-host, codes only)

| Test | Result |
|---|---|
| Budgets with fleet key (from Cortex `.env`) | **200** |
| Budgets with wrong key | 403 |
| Budgets with CORTEX_API_KEY presented as the FRIDAY key | 403 |
| Budgets with no key | 401 |
| `GET /health` | 200 |
| `GET /ready` | 200 in 0.49s (the recurring slow-episode pattern is currently clear) |

This re-test added 2 invalid-key lines (wrong-key + CORTEX-key) and 1 missing-key line (no-key) at ~08:10 IST — control tests, not new external failures.

## Secondary finding — localhost 401s to /v1/friday/self_healing (not the 403s)

18 missing-key lines, Dec 5 20:00–Dec 6 08:00 IST, all `client=127.0.0.1 path=/v1/friday/self_healing`, no key, in bursts: 23:22:58 (×4), 03:19:02 (×4), 03:21:50–56 (×5), 07:43:25 (×4) + 07:44:19 (×1). A localhost probe script hits the endpoint without a key; the actor is not named in the logs. The 07:43:25 burst is NOT this run (this run made no self_healing calls). Separate auth-hygiene issue, not the 403s — but one 03:19:02 probe passed a JWT-secret-shaped value as a `?key=` query parameter. **The value is NOT reproduced here; it is recorded in the S1 journal and must be treated as exposed — rotate it.** (Coordinator follow-up owed.)

## Verdict

Acceptance met by diagnosis: the caller(s) behind the Cortex 403s are identified — diagnostic probes from S1 localhost (the WATCH668 probe subagent at 23:22:55; the same 4-command control pattern at 00:22:16) — not a fleet service. No wrong-key call exists in the fleet to fix. Cortex is healthy (`/health` 200, `/ready` 200 in 0.49s, PID 2565506 up since Dec 4, 0 restarts). Paired verdict owed (coordinator assigns).
