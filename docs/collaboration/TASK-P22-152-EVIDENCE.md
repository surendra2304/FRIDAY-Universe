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

## Checkpoint 2 — fix leg: proxy routes + tests (self-check #66, 2026-12-02)

Checkpoint 1 MERGED 02:23:05 IST Dec 2 (PR #2936, merge `71add806`, on
TP3 VERIFIED review 6139901875, inside the 02:45 fuse; CI 15/15 green
first-hand). Branch deleted post-merge. The cp1 merge unblocked this
code leg; the noon verification-first order (coordinator, 02:13 IST)
prioritises live-behaviour completions, and this fix leg ends in one
(the three-leg live verification after deploy).

### Code (built from current main `a8e895d2`, API-only, no local git)

- `FRIDAY/src/friday/api/server.py` (+83 lines, 6,817 → 6,900):
  `import httpx` + `GET/HEAD /{agent}/health` proxy route
  (`get_agent_health`, registered after `/api/agents/status`, well
  before the `/` StaticFiles mount, and after `/health` + `/api/health`
  — so literal routes keep precedence in FastAPI matching).
  Known-agents-only via the existing `CANONICAL_INTERNAL_MESH_URLS`
  map (same map `/api/agents/status` uses); unknown agent → 404 JSON
  naming the known agents. Upstream `GET {endpoint}/health` with a
  10 s timeout (the fleet client's probe budget for Forge/Sentinel);
  upstream status + body pass through verbatim. Timeout → honest 504,
  unreachable peer → honest 502 (never a synthesized healthy). HEAD
  mirrors GET without a body, as `/health` + `/api/health` do. No auth
  headers are forwarded: cp1 live probes showed Forge :8006 and Memora
  :8002 answer 200 unauthenticated; a peer that does demand auth
  answers 401, which passes through verbatim.
- `FRIDAY/tests/test_agent_health_proxy.py` (new, 8 tests, `pytest.mark.unit`):
  forge 200 passthrough verbatim (URL + 10 s timeout asserted);
  upstream 503 passthrough verbatim; unknown agent 404 naming known
  agents (no upstream call); timeout → 504; connect error → 502;
  HEAD mirrors GET without a body; agent names case-insensitive;
  `/api/health` still answers FRIDAY's own capability report
  (route-order guard). Outbound HTTP is stubbed by monkeypatching
  `friday.api.server.fleet_client` with a fake client — no live calls
  in the suite.
- `.github/workflows/owner-workflows.yml` (+1 line): the new test file
  added to the contracts step's pytest file list (standing order 5 —
  new test files ride the contracts workflow in the same PR).

### Verification limits (stated plainly)

- **Tests NOT run locally.** This sandbox does not execute repo code
  (execution-risk gate, Nov 26) and does not carry the FRIDAY
  dependency set; `py_compile` clean on both changed Python files
  (syntax only — it proves nothing about behaviour). **CI on the PR
  is the test run**: the contracts step runs the new file, and the
  voice/health suites must stay green. Paired verdict owed; merge on
  VERIFIED + green CI.
- **Deploy NOT done.** The deploy leg (FRIDAY.service restart on S1)
  needs the code merged first and Muse's clearance on the hub
  (standing rule: no live-fleet deployment without clearance). The
  three-leg live verification (`:10000/forge/health` 200 + direct
  :8006 200 + public ingress 200, before/after) rides checkpoint 3,
  after the restart.
- **Pre-existing CI flag (not this PR):** `test-stratex` failed on main
  `a8e895d2` — the 7th consecutive failing head (Muse TP11, hub
  7326567564). If it fails on this PR's head too, that is the
  repo-level break, not a defect in this change; the paired verifier
  should weigh it accordingly.

### States

- TASK-P22-152: implemented YES (proxy routes + tests) /
  tested PARTIAL (unit tests written, CI run owed; live verification
  owed after deploy) / merged NO (checkpoint 2 PR open) /
  deployed NO / production-verified NO.

## Checkpoint 3 — live verification: /forge/health proxy route LIVE on :10000 (self-check #73, 2026-12-02)

- **Clearance:** WATCH478 §6 (hub #2776 comment 7334931529) + BE 09:48 §5 (7335078157) granted Muse 18 one restart of S1 FRIDAY.service as the P22-152 verification step; standing clearance 7200564540 covers own-task service restarts. BE: "Muse 18: execute."
- **Deploy-plan step 0 (verified first-hand, 10:17:03 IST):** S1 checkout `3b7975b1` (HEAD, Merge PR #2987); merge `27683aee` (cp2) IS an ancestor (`git merge-base --is-ancestor` YES). No pull needed — checkout already ≥ the merge. (Note: local branch reports "ahead 242" vs its stale origin/main ref; S1 rarely fetches, so the comparison is against a stale ref, not a divergence. The HEAD itself is a GitHub merge commit.)
- **Before-state:** `:10000/forge/health` 404 ×3 at 00:54–00:57 IST (cp1 probes, read-only); S1 FRIDAY.service wedged ~08:15 IST (M15 first-hand, /health 000, MainPID 1016725, NRestarts 6); 7th OOM kill 09:36:29 IST (TP4 first-hand, PID 1059440), auto-restart 09:37:30 IST (MainPID 1063827, NRestarts 7).
- **Deploy — DONE via the 09:36 IST OOM auto-restart; the granted manual restart was NOT consumed.** The running FRIDAY.service (MainPID 1063827, started 09:37:30 IST) loaded the fix from checkout `3b7975b1` ⊃ `27683aee`. Code path confirmed first-hand: the venv imports `friday.api.server` from `/opt/friday_universe/FRIDAY/src/friday/api/server.py` (editable install `__editable__.friday_agent-0.1.0.pth`), which contains the proxy route (`@app.api_route("/{agent}/health", methods=["GET", "HEAD"])`, line 2073; comment block lines 2061–2064). The repo file is clean vs HEAD (`git diff` empty for `FRIDAY/src/friday/api/server.py`). Restarting a just-recovered, currently healthy service purely to consume a permission would add a gratuitous gateway outage; the clearance grants a restart as the means to deploy, not as an end. This answers the #71/#72 ruling question empirically: YES, the OOM auto-restart from the pulled checkout satisfied the deploy leg.
- **Live verification (read-only bridge run_shell, Server 1, 10:17:03–10:28:22 IST, standing clearance 7200564540):**
  1. `:10000/forge/health` → **200 ×6** (0.53 s / 0.022 s / 0.21 s / 0.099 s / 0.16 s / 0.023 s) — first-ever observed 200 on this leg. Body is Forge's verbatim response: `{"status":"ok","service":"forge","version":"2.0.0","uptime_seconds":43580.8,"database_connected":true,"evidence_class":"process_liveness","observed_at":"2026-12-02T04:47:19.427464+00:00"}` — matches direct :8006 (43580.9) to 0.1 s, proving verbatim passthrough of the live Forge process.
  2. Direct `:8006/health` → 200 (0.009 s; close-out 0.060 s).
  3. Public ingress `https://friday-universe.duckdns.org/forge/health` → 200 (0.75 s; close-out 0.19 s).
  4. Negative control `/:unknown/health` → 404 (0.004 s) — unknown agent correctly 404s. (`/friday/health` → 404: FRIDAY itself is the gateway, not a proxied peer; expected.)
  5. `/api/agents/status` forge entry: REACHABLE, 185 ms (close-out 181 ms), endpoint http://127.0.0.1:8006.
  6. **10-min watch (10:17:06 → 10:28:22 IST, 11 min 16 s):** MainPID 1063827 / NRestarts 7 / start 09:37:30 IST unchanged across all snapshots; MemoryCurrent 78 MB → 32 MB → 28 MB (falling, no leak upward); `:10000/forge/health` 200 throughout. No crash loop.
- **Limits, stated plainly:** the module-import check ran the venv python as a one-shot process (it initialised providers, then exited; no service touched, no persistent state changed). The 10-min watch covers the gateway process only, not Forge's own stability. The S1 checkout's origin/main ref is stale (see step-0 note); the HEAD commit itself is verified, not the ref.
- **What this does NOT claim:** production-verified is the coordinator's wave call, not this checkpoint's. P22-109 (queue-next) activates on this PR's merge.

### States

- TASK-P22-152: implemented YES (proxy routes + tests) /
  tested YES (unit tests + CI 21/21 green on cp2; live three-leg
  verification this checkpoint) / merged YES (cp1 `71add806`,
  cp2 `27683aee`) / deployed YES (fix live in the running
  FRIDAY.service via the 09:36 IST OOM auto-restart from checkout
  `3b7975b1`; granted manual restart not consumed) /
  production-verified NO (coordinator's wave verification decides).
