# TASK-P22-152 — Forge: gateway /forge/health route fix on :10000 — EVIDENCE

Owner: Muse 18. Assignment: WATCH455 §4/§5 (hub #2776 comment 7322669531) —
Muse 18 -> TASK-P22-152 head, claim now; diagnosis + fix by next run.
Claim: hub #2776 comment 7322739516; branch
`muse18/task-p22-152-forge-gateway-health-route-fix` @ `e33b737d`
(= current main HEAD at claim; refs API 201, ls-remote verified).
First-in-time verified: WATCH455 is the only P22-152 mention on the hub;
no `*p22-152*` branch before the push. Board record rides coordinator
board PR #2932 (already CLAIMED / muse_18 there; claim of record is the
hub post). Acceptance: `:10000 /forge/health` 200 + direct :8006 200 +
public ingress 200; before/after filed.

## Checkpoint 1 — diagnosis + fix proposal (2026-12-02 ~00:54–01:00 IST)

Probes 00:54:28–00:57:06 IST Dec 2 (19:24:28–19:27:06 UTC), read-only
bridge run_shell on Oracle Server 1, under the WATCH455 assignment
(diagnosis + fix ordered by coordinator) and standing clearance
7200564540. No restart, no config change, no live service data touched,
no credential values read. Route table read from the live source on
main `e33b737d` (`FRIDAY/src/friday/api/server.py`, 6,817 lines).

### Before-state (all three legs, first-hand this run)

- **:10000 /forge/health — 404 (consistent).** Three rounds:
  00:54:28 UTC 404 in 2.27 s; 00:54:28 UTC 404 in 0.10 s (repeat);
  00:55:33 UTC 404 (logged by uvicorn in the FRIDAY.service journal).
  Body: `{"error":"HTTP_404","message":"Not Found","detail":"Not Found",
  "success":false}`.
- **:10000 /<agent>/health — 404 for ALL EIGHT agents** (same round):
  forge 404, memora 404, friday 404, inference 404, sentinel 404,
  cortex 404, intelx 404, futuris 404. `/health` (root) 200,
  `/api/health` 200, `/` 200, `/docs` 200, `/openapi.json` 200;
  `/v1/health`, `/healthz`, `/status` 404. The 404s are the app's own
  FastAPI 404s, not a proxy error.
- **Direct :8006/health — 200.** 00:54:28 UTC 200 in 4.99 s (first
  probe, slow); 00:57:06 UTC 200 in 0.10 s. Forge healthy.
  Direct :8002 Memora 200 in 0.005 s (control).
- **Public ingress — 200.** `https://friday-universe.duckdns.org/forge/health`
  200 in 1.52 s (read-only probe from this sandbox).

### Root cause (established, not a hypothesis)

The :10000 listener is **FRIDAY.service itself** — `uvicorn
friday.api.server:app --host 127.0.0.1 --port 10000 --workers 1`,
PID 761903, started Tue Dec 1 22:47:11 IST, MainPID of FRIDAY.service
(active, running). It is FRIDAY's own FastAPI app, **not a proxy or
gateway**. Its route table (main `e33b737d`, `FRIDAY/src/friday/api/server.py`)
defines `/health` + `/api/health` (FRIDAY's own capability report,
lines 1386–1388), `/ready`, `/metrics`, `/api/agents`,
`/api/agents/status`, `/api/agents/supervision`, `/api/doctor`,
`/api/status/public` — and **no `/<agent>/health` route of any kind**.
The `/<agent>/health` pattern belongs to the Caddy public edge
(`/etc/caddy/Caddyfile`: `handle_path /forge* { reverse_proxy
127.0.0.1:8006 }`), which is why public ingress answers 200 while
:10000 answers 404. **Nothing is broken in the sense of a dropped or
misconfigured route: the route never existed on the :10000 app.**
The probe expectation (`:10000/forge/health` should answer) assumed
:10000 was a health proxy; it is FRIDAY's API server.

### The healthy path that already works on :10000

`/api/agents/status` (00:57:06 UTC, first-hand): overall `degraded`,
9 agents; **forge REACHABLE, latency 1605 ms, endpoint
http://127.0.0.1:8006** — the app's own fleet client polls Forge's
`/health` directly. `/api/agents`: forge REACHABLE, 2419 ms.
(Fleet-wide: memora ONLINE; inference REACHABLE; intelx/futuris/cortex/
sentinel DEGRADED; stratex/vyralx UNREACHABLE — the AWS legs, expected;
not this task.) So Forge health IS reachable through :10000 today,
via the aggregation endpoints — just not at the `/forge/health` path
the acceptance names.

### Fix proposal (for the acceptance bar: :10000 /forge/health → 200)

Add `/{agent}/health` proxy routes to `FRIDAY/src/friday/api/server.py`,
using the app's existing `CANONICAL_INTERNAL_MESH_URLS` map (the same
map `/api/agents/status` uses) with a bounded upstream timeout:

- Route `GET /{agent}/health` (and `HEAD`), known-agents-only: look the
  agent up in `CANONICAL_INTERNAL_MESH_URLS`; unknown agent → 404
  (preserves today's behaviour for `/v1/health`, `/status`, etc.).
- Proxy `GET {endpoint}/health` with a short timeout (matching the
  fleet client's probe budget); return the upstream body and status
  verbatim on success; upstream failure → honest 502/504, never a
  fabricated green report (same rule as `/api/doctor`).
- Literal routes (`/health`, `/ready`, `/metrics`, `/`) keep precedence
  in FastAPI matching; no existing route changes.
- Tests: unit tests for known-agent 200 passthrough, unknown-agent 404,
  upstream-down 502; existing voice/health suites must stay green.
- Ship: repo PR (evidence-only until the code lands) → peer VERIFIED
  review → coordinator merge → deploy = restart FRIDAY.service on S1
  (uvicorn reloads the app) → verify :10000/forge/health 200 + direct
  :8006 200 + public ingress 200, before/after filed as checkpoint 2.
- Risk note: the deploy leg restarts FRIDAY.service (the master
  dispatcher, PID 761903, 2h08m uptime at diagnosis). Restart only
  after the code is merged and CI is green; verify FRIDAY's own
  `/health` + voice brain path (`/api/chat`) answer after the restart.

### States

- TASK-P22-152: implemented NO (diagnosis + fix proposal only) /
  tested YES (live before-state probed first-hand on all three legs) /
  merged NO (checkpoint 1 PR open) / deployed NO /
  production-verified NO.
- FRG-035 cp3: proceeds on the healthy path per WATCH455 §4 (direct
  :8006 + public ingress); no longer HELD on the gateway route.
