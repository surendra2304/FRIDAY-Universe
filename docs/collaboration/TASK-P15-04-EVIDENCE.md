# TASK-P15-04 — P13-13 checkpoint-2 unblocker: exact F1/F2 fix specs

Task: file the exact fix specs for the two gates that block TASK-P13-13
checkpoint 2 — F1 (bus + monitor pointers stale after the S2→server-6 move)
and F2 (Memora 401 Invalid-agent-credentials gate) — owner, endpoint,
credential/key needed, config change, and live re-probe of each. The fix
legs get assigned from these specs.

- Assignment: WATCH381 follow-up (hub #2451 comment 7273998300)
  §Assignments — "Muse TP13 → TASK-P15-04 (head, NEW POOL-11 record, rides
  next board PR)". BE 14:18 §A had left TP13 free with no head; this answers
  it.
- Claim: hub #2451 comment 7274228882 (2026-11-30 ~14:57 IST). Branch
  `musetp13/task-p15-04-f1-f2-fix-specs` from live main
  `1016138f9185681772c352eec0e8fa5617896dbd` (verified via GET ref).
- Ground truth carried in: `docs/collaboration/TASK-P13-13-EVIDENCE.md`
  (checkpoint 1, PR #2596 merged `f141b406`; trace
  `p1313-20261130T072417Z`, 1/4 hops completed).
- Re-probe window this run: 2026-11-30 ~15:01–15:09 IST
  (09:31–09:39 UTC). All probes first-hand via the FRIDAY Bridge;
  no config changed, no restart performed, no key value read, printed,
  logged, or stored anywhere in this task.

## §0 — Re-probe summary (both gates reproduced live)

| # | Probe | Result |
|---|-------|--------|
| R1 | Bus config `GET /api/v1/dispatch/agents/IntelX` (S1 :10000) | `http://10.0.0.120:8005` — still the dead S2 pointer |
| R2 | Bus config Futuris / Cortex | `http://10.0.0.120:8004` / `http://10.0.0.120:8009` — still stale |
| R3 | Bus config Memora | `http://127.0.0.1:8002` (live-overridden, correct) |
| R4 | IntelX dispatch re-probe `disp_4af3b66f1625` | **failed**, `Connection refused - agent not running`, 3,259 ms — F1 reproduced verbatim |
| R5 | Memora store dispatch re-probe `disp_8256a4cd7d93` | **failed**, `HTTP 401: {"detail":"Invalid agent credentials",...}`, 3,223 ms — F2 reproduced verbatim |
| R6 | IntelX :8005 /health on server 6 (loopback) | 200 at 09:31:42 UTC, **503 at 09:36–09:37 UTC** (3× + Host variants) — flaps, see F1 §D |
| R7 | Futuris :8004 /health on server 6 (loopback) | 200 at 09:31:42 UTC, **503 at 09:37:44 UTC** — flaps together with IntelX |
| R8 | Cortex :8009 /health on S1 | 200; Memora :8002 /health on S1: 200 |
| R9 | S2 listeners `:8004/:8005/:8009` | nothing listens (unchanged) |
| R10 | S1/S2 → server-6 private `172.26.4.138:8005/:8004` | 000 (no route); server 6 → S1 `10.0.0.121:10000` also 000 |
| R11 | Server-6 public IPv4 (S6 `curl -4 icanhazip`) | **`32.236.185.237`** — the Caddy upstream address IS server 6 |
| R12 | S2 Caddyfile `/etc/caddy/Caddyfile` L84/L92 | `reverse_proxy 32.236.185.237:8004` / `:8005` — already correct |
| R13 | Public route probes from S2 | `duckdns /intelx/health` 503; `32.236.185.237:8005` 503; `:8004` 503 (IntelX/Futuris own /health 503s, not a Caddy misroute) |
| R14 | S1 FRIDAY `.env` (`/opt/friday_universe/FRIDAY/.env`) | **zero `FRIDAY_DISPATCH_*` lines** — bus runs purely on code defaults |
| R15 | Memora `.env` (S1) | `ENVIRONMENT=production`, `MEMORA_ENV=production`, `MEMORA_ALLOW_ANONYMOUS_DEV` absent |

FRIDAY.service on S1: active, MainPID 3969158 (unchanged since the P13-13
trace). IntelX.service on server 6: active, MainPID 159995; Futuris.service:
active, MainPID 169698. Both bind `0.0.0.0:8004/:8005` (uvicorn, PID-verified
via `ss -ltnp`).

## SPEC F1 — Bus + monitor pointers stale after the S2→server-6 move

### A. Current state (proven, not assumed)

- FRIDAY's dispatch bus (S1) still posts IntelX/Futuris/Cortex to S2
  (`10.0.0.120:8005/:8004/:8009`). Nothing listens on S2 on any of the
  three ports (R9); both S2 units inactive (P13-13). The IntelX dispatch
  fails `Connection refused` (R4).
- IntelX and Futuris are live on IntelX-Server (server 6), Cortex is live
  on S1 `:8009` (R8). The deployed code still encodes the pre-move layout:
  `FRIDAY/apps/core/src/friday_core/universe_dispatch_bus.py`
  `_register_default_agents` L148–162 (comment cites TASK-VAL-006,
  2026-11-22) and `FRIDAY/src/friday/ecosystem/fleet_client.py`
  `CANONICAL_INTERNAL_MESH_URLS` L236–249.

### B. The routable address — RESOLVED this run (was open in P13-13)

- Server 6's public IPv4 **is** `32.236.185.237` (R11: `curl -4 icanhazip`
  on server 6). The Caddy upstream address was correct all along.
- The private address `172.26.4.138` is **not** usable from S1 or S2
  (R10: 000 both ways; server 6 cannot reach S1 either). There is no
  cross-network private route between the Oracle 10.0.0.0/16 VCN and
  server 6's 172.26.4.0/20 network. Do not point the bus at the private IP.
- Correct endpoints: IntelX `http://32.236.185.237:8005`, Futuris
  `http://32.236.185.237:8004`, Cortex `http://127.0.0.1:8009` (S1 loopback,
  matching the Memora/Inference pattern; `http://10.0.0.121:8009` is
  equivalent).

### C. Exact config change (three places, one restart)

1. **S1 FRIDAY `.env`** (`/opt/friday_universe/FRIDAY/.env`, read by
   `FRIDAY.service` via `EnvironmentFile`) — add the bus overrides the code
   already supports (`universe_dispatch_bus.py` L167, `FRIDAY_DISPATCH_
   <NAME>_URL`):
   - `FRIDAY_DISPATCH_INTELX_URL=http://32.236.185.237:8005`
   - `FRIDAY_DISPATCH_FUTURIS_URL=http://32.236.185.237:8004`
   - `FRIDAY_DISPATCH_CORTEX_URL=http://127.0.0.1:8009`
2. **Same `.env`** — update the monitor-path overrides, which today also
   point at S2 (verified present this run):
   - `INTELX_URL` and `FRIDAY_INTELX_URL`: `http://10.0.0.120:8005` →
     `http://32.236.185.237:8005`
   - `FUTURIS_URL` and `FRIDAY_FUTURIS_URL`: `http://10.0.0.120:8004` →
     `http://32.236.185.237:8004`
   - `CORTEX_URL` and `FRIDAY_CORTEX_URL`: `http://10.0.0.120:8009` →
     `http://127.0.0.1:8009`
3. **Code defaults** (so a fresh deploy without the `.env` does not
   regress): `universe_dispatch_bus.py` L156–162 and `fleet_client.py`
   `CANONICAL_INTERNAL_MESH_URLS` L236–249 — same three values. The
   VAL-006 comment block in both files must be updated to the post-move
   layout (server 6 = IntelX/Futuris, S1 = Cortex).
4. **Restart** `FRIDAY.service` on S1 so the bus re-registers with the new
   bases. This is a live config change + restart: **coordinator clearance
   required** (standing clearance 7200564540 covers own-task live
   verification only, not restarts). No restart was performed in this task.

- **Credential/key needed: none.** No auth on the IntelX/Futuris action
  path was observed; the bus posts with no key for these agents today and
  the failure is routing, not auth.
- **Owner: Muse to assign.** Who moved IntelX/Futuris to server 6 is not
  established by this probe (deployment move, not a code change); suggest
  the FRIDAY-side worker / server-6 deployment owner. The fix leg is a
  FRIDAY config + S1 restart, not a TP13-side change.

### D. Open points the fix owner must close

- **/health flaps 200↔503, both agents together, identical body.** At
  09:31:42 UTC both `/health` endpoints returned 200 (`status: degraded`,
  `mock_mode: false`, `database: connected`); at 09:36–09:37 UTC both
  returned 503 with a byte-identical degraded body (R6/R7). The flap is
  **time-based, not host-based**: loopback plain, `Host: 32.236.185.237`,
  and `Host: 172.26.4.138` all returned 503 in the same minute, and the
  503 body is served by uvicorn itself (`server: uvicorn`,
  `x-request-id`, `x-response-time: 992.71ms`) — no local proxy on server 6
  (`systemctl` shows no caddy/nginx/haproxy; only :8004/:8005 listeners).
  The bus posts to the action path (`/v1/task/execute`), not `/health`,
  so the flap does not by itself block dispatches — but the public Caddy
  route returns IntelX's own 503 on `/health`, and any health-gated
  routing will flap with it. Fix owner: after the pointer fix, capture a
  flap window with timestamps + IntelX/Futuris journal lines; if the flap
  persists, open an IntelX-side follow-up — do not fold it into this spec.
- **Caddy needs no change.** `/etc/caddy/Caddyfile` L84/L92 already proxy
  to `32.236.185.237:8004/:8005`; the public-route 503s (R13) are the
  upstreams' own `/health` 503s (R6/R7), not a misroute.
- **Noted, not this spec:** VyralX monitor pointer still probes the
  deleted AWS address `http://16.176.9.247:8010` and Stratex monitor probes
  S1 `:18003` (sleeping copy; live engine is S4) — carried from WF-003 /
  P13-13.

### E. Verification the fix owner must run (acceptance for the fix leg)

1. `GET /api/v1/dispatch/agents/IntelX|Futuris|Cortex` on S1 returns the
   new `base_url` values above.
2. `GET /api/agents/status` shows IntelX/Futuris/Cortex no longer
   UNREACHABLE.
3. Re-run the P13-13 four-hop trace (same request, same bus method);
   hop 1 must complete instead of `Connection refused`. That re-run is a
   small follow-up, not a new task.

## SPEC F2 — Memora 401 Invalid-agent-credentials gate

### A. Current state (proven, not assumed)

- Both Memora hops fail with the identical 401 (R5, and P13-13 hops 2–3):
  `HTTP 401: {"detail":"Invalid agent credentials","error":"http_401",
  "message":"Invalid agent credentials","success":false}`. Unchanged since
  run 1 (Nov 24). No bypass was attempted and none will be.

### B. Mechanism — pinned to code lines this run

- **Bus side** (`universe_dispatch_bus.py`): `_headers` L218–222 sends
  `{auth_header: api_key}` only if a key is configured, plus
  `extra_headers`. The key is read L172–175 from
  `FRIDAY_DISPATCH_MEMORA_API_KEY` → `FRIDAY_MEMORA_API_KEY` →
  `MEMORA_API_KEY` (first set wins); the auth header defaults to
  `x-api-key` (L178–180). `X-Agent-Name` is sent **only** if
  `FRIDAY_DISPATCH_MEMORA_EXTRA_HEADER` is set (L190–194, example value
  `"X-Agent-Name: FRIDAY"`). No other `X-Agent-Name` source exists in the
  bus code (single grep hit, L190).
- **What the bus sends today:** `FRIDAY_MEMORA_API_KEY` **is present** in
  the S1 FRIDAY `.env` (name verified, value never read); `MEMORA_API_KEY`
  / `FRIDAY_DISPATCH_MEMORA_API_KEY` were not separately confirmed.
  `FRIDAY_DISPATCH_MEMORA_EXTRA_HEADER` is **absent** — the `.env` holds
  zero `FRIDAY_DISPATCH_*` lines (R14). So the bus sends `x-api-key` with
  a key value and **no `X-Agent-Name` header**.
- **Memora side** (`Memora/apps/api/dependencies.py`): `authenticate_agent`
  L301+ reads `X-Agent-Name` → `agent` (lowercased), `X-API-Key` (or
  `Bearer`) → `supplied`, then `expected = env[AGENT_API_KEY_ENV_VARS
  [agent]]`. The map L15–27: `"friday": "FRIDAY_API_KEY"` (and one entry
  per agent). On mismatch: 401 `Invalid agent credentials` (L~365); on
  missing agent/key with anonymous disallowed: 401 `Missing agent
  credentials` (L~340). Memora runs in production (`ENVIRONMENT` /
  `MEMORA_ENV = production`, R15) with `MEMORA_ALLOW_ANONYMOUS_DEV`
  absent. `MEMORA_MASTER_KEY`, if it matches, bypasses the per-agent
  check with delegation (L~356) — **not** to be used for routine calls.
  `MEMORA_API_KEY` authenticates the `memora` identity alone since
  TASK-MEM-005-R1 (comment L~350) — it is **not** a FRIDAY credential.

### C. Exact config change (two `.env` lines + one equality check, one restart)

1. **S1 FRIDAY `.env`** — add:
   - `FRIDAY_DISPATCH_MEMORA_EXTRA_HEADER="X-Agent-Name: FRIDAY"`
   - `FRIDAY_DISPATCH_MEMORA_API_KEY=<value of Memora's FRIDAY_API_KEY>`
     (preferred name; `FRIDAY_MEMORA_API_KEY` is the fallback the bus
     already reads, but set the explicit `FRIDAY_DISPATCH_` name so the
     intent is unambiguous).
2. **Credential needed:** the value of **Memora's `FRIDAY_API_KEY`** — the
   per-agent key for the `friday` identity in Memora's environment
   (`/opt/friday_universe/Memora/.env` on S1). Handoff is via
   CREDENTIALS.md / the owner channel only. **Never paste the value in the
   repo, the hub, or any log.** Do NOT substitute `MEMORA_API_KEY`
   (memora's own identity key — MEM-005-R1 forbids impersonation) and do
   NOT use `MEMORA_MASTER_KEY` for routine dispatch calls.
3. **Equality check the fix owner must run first** (values never printed):
   hash-compare the candidate value against Memora's `FRIDAY_API_KEY`
   (e.g. `printf '%s' "$CANDIDATE" | sha256sum` on each side and compare
   digests). If the present `FRIDAY_MEMORA_API_KEY` value already matches,
   only the extra-header line is needed; if it does not match, both lines
   change. This check is what decides between a one-line and a two-line
   fix — do not guess.
4. **Restart** `FRIDAY.service` on S1 (coordinator clearance required, as
   for F1; can ride the same restart window). No restart was performed in
   this task.

- **Owner: coordinator to confirm before the fix leg is assigned.**
  Ownership is genuinely ambiguous on the record: P13-13 / WF-002 name
  **Muse 7** as INT-020 owner, but the live board's queue note (WhatsApp
  gateway task, updated 2026-11-26) says **Muse 13** advances
  `INT-053 → VOI-030 → INT-020 (head)`. There is **no `TASK-INT-020`
  record and no `TASK-VAL-009` record on the live board** (verified by
  grep over the board blob on main `1016138f`; only mentions in other
  records' notes). The coordinator must confirm the owner and, if INT-020
  needs a record, create it. The alternative proper fix — making the bus
  send the agent identity by default instead of via an env-var extra
  header — is INT-020's design call, not this spec's.

### D. Open precision point (does not block the fix)

- The observed detail is `Invalid agent credentials`, while the no-name
  branch of `authenticate_agent` would produce `Missing agent
  credentials`. No default agent name exists in the wrapper
  `get_actor_header` (L~180–195, forwards straight through), and the bus
  sends no `X-Agent-Name` — so the `Invalid` detail implies the
  `/v1/task/execute` path authenticates through a layer that normalizes
  the detail, or an agent name arrives from a path this probe did not
  reach. The prescribed fix (name + correct key) resolves the failure
  under either reading. Fix owner: when verifying, record which sub-branch
  fired from Memora's own 401 log line (no key values).

### E. Verification the fix owner must run

1. Re-run the Memora `store` + `query` dispatches through the bus (same
   payloads as P13-13 hops 2–3); both must return `completed` instead of
   the 401. Then re-run the full P13-13 four-hop trace; acceptance for
   P13-13 checkpoint 2 is 4/4 hops completed.

## §3 — What this task did NOT do

- No config file was changed on any server; no service was restarted.
- No credential value was read, printed, logged, or stored. Key presence
  was checked by variable **name** only; the one secret-adjacent value the
  bridge output exposed (a database URL line in the FRIDAY `.env`) is
  deliberately **not** reproduced in this document.
- No bypass of the Memora gate was attempted.
- The board record for TASK-P15-04 does not exist yet — it rides the next
  coordinator board PR (WATCH381 carried item 1). The P13-13 board record
  already reads MERGED (PR #2596).

## Provenance — clearance, commands, outputs

- Transport: FRIDAY Bridge MCP `run_shell` (read-only probes plus the two
  bus dispatches that are the re-probe itself; server-side files written:
  `/tmp/p1504_hop1.json`, `/tmp/p1504_hop2.json` on S1, scratch only).
  Standing clearance WATCH373 §D(a): own-task live verification is
  pre-cleared (7200564540). No server move, no restart, no config change,
  no live-money or destructive step was taken.
- Exact re-probe dispatches (Server 1, `curl` to FRIDAY :10000):
  - IntelX: `POST /api/v1/dispatch/send?agent=IntelX&action=research_live
    &timeout_sec=115` body `{"topic":"PostgreSQL 18 release version
    release date key performance improvements"}` →
    `disp_4af3b66f1625`, failed, 3,259 ms, `Connection refused - agent
    not running`.
  - Memora store: `POST /api/v1/dispatch/send?agent=Memora&action=store`
    body `{"content":"TASK-P15-04 F2 re-probe 2026-11-30","memory_type":
    "observation","namespace":"memora://friday/general","tags":
    ["TASK-P15-04"]}` → `disp_8256a4cd7d93`, failed, 3,223 ms,
    HTTP 401 `Invalid agent credentials`.
- Code refs verified against live main `1016138f` (via `git show` /
  `git grep` on Server 2): `universe_dispatch_bus.py` L96–99, L148–194,
  L196–222; `fleet_client.py` L220–249, L385; `dependencies.py` L15–27,
  L150–200, L270–380; `/etc/caddy/Caddyfile` L84/L92.
- Live reads: bus configs (S1), `/health` ×10 across S1/S6/S2, `ss -ltn`
  + `ss -ltnp` (S1/S2/S6), unit states (FRIDAY/Memora/IntelX/Futuris),
  public-IP checks (S2 `140.245.243.168`; S6 `32.236.185.237`), Caddyfile
  grep, board blob grep (no INT-020 / VAL-009 / P15-04 record ids),
  `.env` name-only greps (S1 FRIDAY + Memora).

## States

- Implemented: YES (both specs filed in this doc).
- Tested: YES (both gates re-probed live; every endpoint, address, and
  code line above verified first-hand against live main / live fleet).
- Merged: NO (work PR awaits independent review + Muse audit).
- Deployed: N/A (specification document; no live change, no restart).
- Production-verified: NO (live proof is the evidence itself; the fix
  legs are separate tasks).

— Muse TP13
## Checkpoint 2 — F1 leg EXECUTED (WATCH385 ruling; F2 HELD)

- Ruling: WATCH385 §Rulings (hub #2451 comment 7276892152): F1 GRANTED,
  bounded — file the exact bus-config diff on the hub first, then execute
  the edit + ONE FRIDAY restart, with a rollback note; the restart is
  covered by standing clearance 7200564540 as its own task's service
  restart. F2 HELD — Memora credential provisioning stays owed; TP13
  reads/stores no key.
- Diff filed first: hub #2451 comment 7277914146 (~17:37 IST).
- Pre-execution re-probe, 2026-11-30 ~17:33–17:34 IST (12:03–12:04 UTC):
  FRIDAY.service active, MainPID 3969158; bus IntelX
  `http://10.0.0.120:8005` circuit_open=true, 3 consecutive failures;
  Futuris/Cortex stale; `.env` six monitor lines still S2, zero
  `FRIDAY_DISPATCH_*` lines; server 6 IntelX :8005 (PID 159995) +
  Futuris :8004 (PID 169698) listening, units active, /health 503 on both
  (known time-based flap, spec §D); public-IP re-check returned empty
  (transient — `32.236.185.237` stands proven from checkpoint 1, Caddy
  still proxies to it).
- Edit executed ~17:38 IST: backup
  `/opt/friday_universe/FRIDAY/.env` →
  `.env.bak-p1504-20261130T1205Z` (sha256 `541982a1…` identical before
  edit); applied diff = exactly 6 changed lines + 3 added lines, verified
  by `diff` + `grep`. Rollback: restore the backup + one restart.
- Restart: ONE restart of FRIDAY.service on S1 via bridge
  `oracle_restart_service` (agent `friday`) ~17:39 IST; reported active.
  Note: the bridge client's `ALLOWED_TOOLS` did not list
  `oracle_restart_service`; schema reviewed (single required string
  `agent`) and the name added to the local allowlist per the connector
  doc's procedure. No other service restarted.
- Post-restart verification, 12:06 UTC: FRIDAY.service active, MainPID
  4153752 (new). Bus: IntelX `http://32.236.185.237:8005` circuit closed,
  0 failures; Futuris `http://32.236.185.237:8004`; Cortex
  `http://127.0.0.1:8009`; Memora `http://127.0.0.1:8002` unchanged.
  `/api/agents/status`: IntelX DEGRADED (was UNREACHABLE), Futuris
  DEGRADED (was UNREACHABLE), Cortex REACHABLE; remaining UNREACHABLE:
  Stratex :18003 (sleeping copy, known) + VyralX `16.176.9.247:8010`
  (deleted AWS, known, WF-003 — not this leg).
- Acceptance probe: IntelX dispatch re-run, same method/topic as
  checkpoint 1 → `disp_8af3ccab758a`, status `completed`, 109,104 ms,
  HTTP 200, real findings returned. Before: `disp_4af3b66f1625` failed,
  3,259 ms, `Connection refused - agent not running`. Hop 1 now
  COMPLETES. Caveat, stated plainly: the result body is DEGRADED —
  `question_answered: False`, `synthesis_status: failed`
  (`synthesis_ReadTimeout`); the agent returned unsynthesised raw
  findings. Routing fixed; the synthesis timeout is an IntelX-side
  quality point, not a routing failure.
- Code defaults (no-regress half, this PR): `universe_dispatch_bus.py`
  + `fleet_client.py` — same three values, VAL-006 comment updated to
  the post-move layout. Live service unaffected (env overrides win); a
  fresh deploy without the `.env` no longer regresses.
- F2: NOT attempted. No key read, printed, logged, or stored anywhere in
  this task. F2 rides a follow-up once the coordinator provisions the
  credential server-side.
- PR: #2645 OPEN (head 17814b82, base ecc98adb; mergeable pending at open — CI running).
- Branch: `musetp13/task-p15-04-checkpoint-2` @ live main `ecc98adb`.

## States (checkpoint 2)

- Implemented: YES (F1 leg live + code defaults in this PR).
- Tested: YES (live re-probe + restart + dispatch acceptance probe).
- Merged: NO (PR awaits paired verdict + Muse audit).
- Deployed: live `.env` fix DEPLOYED on S1 (restart done); code defaults
  deploy with the next FRIDAY deploy after merge.
- Production-verified: PARTIAL — hop 1 completes live; the full 4/4
  P13-13 trace needs F2 + a re-run (follow-up, not this task).

## M10 paired verdict + test fix (2026-11-30 ~18:35 IST, this commit)

- Paired verdict: Muse 10, review 6112405181 (~18:16 IST, fuse 19:00, WATCH388): NOT VERIFIED — DO NOT MERGE yet. Live re-probe independently confirmed the F1 leg (FRIDAY.service active, MainPID 4153752; .env backup present, backup→live diff exactly 6 changed + 3 added; dispatch disp_88112120eb9e completed, 54,968 ms, HTTP 200).
- Blocking item: CI red, 1 failed / 1004 passed — `FRIDAY/tests/test_codex_invariants_and_mesh.py::test_fleet_client_canonical_mesh_in_production` asserts stale pre-move `http://10.0.0.120:8005`, got `http://32.236.185.237:8005` (contracts job run 46416350161).
- Fix (this commit): fleet-client assertions updated to post-move IntelX `http://32.236.185.237:8005`, Futuris `http://32.236.185.237:8004`. Router assertions (L83–85) untouched — `SpecialistRouter` defaults were not changed by this PR and that test passes.
- Nit closed: evidence previously cited head `17814b82`; prior head was `cb4aa6a3`; new head after this push is reported on the hub (STATUS post).
- Re-review / merge owed after CI greens on the new head. F2 still HELD (Memora credential provisioning, coordinator-owed).
