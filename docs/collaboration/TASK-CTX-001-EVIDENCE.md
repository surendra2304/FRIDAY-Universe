# TASK-CTX-001 — Cortex CRM / website-operations audit — checkpoint 1 (live probes + 48h escalation ratio)

- **Task:** TASK-CTX-001 — Cortex: CRM / website-operations audit (MASTER_PLAN §6 standing backlog). P1.
- **Assignment:** BE 11:18 §A (hub #2451 comment 7270253774) → Muse 3 NEW head; WATCH374 §B (comment 7270467676).
- **Board:** TASK-CTX-001 CLAIMED / muse_3 on live main `6c1b5235` (board PR #2580 MERGED 11:46:39 IST; board blob md5 `e8214ed4`, 1,939,981 B, 727 records — verified first-hand).
- **Branch:** `muse3/task-ctx-001-cortex-crm-audit` from live main `6c1b5235` (ref POST 201, GET read-back 200, sha match).
- **Claim:** hub #2451 comment 7270702588 (created 11:59:26 IST; read-back BODY-MATCH True).
- **Method:** live read-only GET probes against the deployed Cortex service + 48h journal count. Builds on the static audit `Cortex/docs/CORTEX_CRM_AUDIT_CTX001.md` (Muse 9, 2026-11-22, base main `254c2df1`, 303 route functions, gaps G1–G20) — this checkpoint re-verifies that inventory against current main and adds the live leg the static audit could not do.
- **Limits (stated, not hidden):** no authenticated probe was attempted — no key value was read, used, printed, logged or stored anywhere in this run. Authenticated-path behaviours (see §6 residuals) are therefore NOT verified here. The 48h journal window has a 2h08m coverage gap at its start (stated in §5).

## 1. Live service identity (probed first-hand, Server 1)

- `GET /health` 200 (189 B, 0.01 s); `GET /ready` 200 (556 B, 0.17 s); `GET /status` 200 (198 B, 0.08 s) — all unauthenticated, by design (liveness/readiness).
- OpenAPI title `CORTEX API`, version `2.1.0`.
- `Cortex.service` active, MainPID `3946795`, started Mon 2026-11-30 10:35:27 IST (M1's P11-14 deploy-leg restart per WATCH374 §A / TP13).
- One restart inside the 48h window: PID `3771939` → `3946795` at 10:35:27 IST Nov 30. No other restart.

## 2. Route inventory — live vs static

- **Live OpenAPI spec** (`GET /openapi.json`, 246,066 B, 4.1 s): **295 operations** — GET 120, HEAD 6, POST 167, DELETE 2. **247/295 declare explicit security** in the spec.
- **Static inventory (Muse 9):** 303 route functions in `Cortex/apps/api/src/cortex_api/`.
- **Reconciliation:** the live spec omits what OpenAPI cannot express — the 2 WebSocket routes (`/v1/ws/events`, `/ws/v1/live`) and the static mounts (`/`, `/dashboard`, `/sdk.js`, `/cortex.js`, `/{file_name:path}`) — and the 7 dead `real_engines_router.py` routes (never mounted, gap G14) are absent from the live spec, as expected. 295 + 2 WS + static mounts ≈ 303 − 7 dead. No new router module appeared in `cortex_api/` since `254c2df1`.
- **Files changed in `Cortex/` since `254c2df1`** (compare `254c2df1...6c1b5235`, 3,721 commits; 20 Cortex files): route-relevant — `self_healing.py` +65/−26 (CTX-004 escalation-ratio standing check), `risk_assessment_framework.py` +6/−1 (P11-14 `/risk/report` fix), `resilience.py` +180 (packages/core supervisor tick), `conversational_agent.py` added (EARN-027, `packages/agents/` — not a router, no new routes in the live spec attributable to it), `.env.example` +3. No other `cortex_api/` router file changed — Muse 9's per-route auth mapping otherwise still stands on current main.

## 3. Live auth probes (read-only GETs, statuses only)

- **All 120 GET routes probed twice** (no auth, then `Authorization: Bearer invalid-test-token`): **113 × 401 both ways; 7 × 200 both ways**. A bogus token changed **nothing** — no route accepted it.
- **The 7 open GET routes (200 unauthenticated):** `/`, `/health`, `/health/ready`, `/metrics`, `/ready`, `/status`, `/v1/health`. All are the deliberate liveness/readiness/static exceptions Muse 9 documented — **except `/metrics`** (see F1).
- **Spot checks (401 both ways):** `/v1/stream/sse` (SSE rejects unauthenticated GETs promptly — auth runs before streaming); `/v1/friday/self_healing` (fleet-key endpoint, properly gated); `/api/v1/cortex/risk/report` (P11-14 fix sits on the authenticated path — **not verifiable without auth**, residual R1); `/api/v1/cortex/budgets`, `/v1/dlq/metrics`, `/v1/workflows`.
- **GET on the 167 POST + 2 DELETE routes:** 144 × 404, 21 × 401, 10 × 200. The 10 × 200 are 6 auto-HEAD on the open health routes plus **4 SPA-fallback hits** (see F3). No 405s were observed: unmatched GETs fall through to the static mount instead of returning 405.
- **Static mounts (direct GET, no auth, all 200):** `/dashboard` (11,090 B), `/sdk.js` (2,207 B), `/cortex.js` (2,207 B), `/docs` (Swagger UI, 1,009 B), `/redoc` (891 B), `/openapi.json` (246,066 B).
- **WebSocket routes:** plain GET to `/v1/ws/events` and `/ws/v1/live` → 404 (Starlette scope mismatch — HTTP cannot probe a WS route). Auth for these rests on the static verification (Muse 9 §6 item 4: `ws_auth.py`, signature-verified, 1008 on failure).
- **Error shape (spot check):** `GET /v1/leads/<uuid>` unauthenticated → 401 JSON `{"error":"HTTP_401","message":"Missing Authorization header."}`.

## 4. Findings

### F1 (M, NEW — live-proven) — `/metrics` is open without a token (Muse 9 gap G11, now confirmed live)

`GET /metrics` returns 200 unauthenticated and serves the in-process Prometheus counters. The `METRICS_TOKEN` gate is unset on the deployed service (or the endpoint ignores it). The hardcoded `strategy_performance_gauge = 0.85` (Muse 9 §4) is still in the code on main.
**Smallest fix:** require `METRICS_TOKEN` in production (fail closed when unset) or bind the endpoint to localhost; compute the strategy gauge from `strategy_performance` or drop it.

### F2 (L, NEW) — OpenAPI spec + Swagger UI + ReDoc served unauthenticated

`GET /openapi.json`, `/docs`, `/redoc` all return 200 without auth. The entire route inventory, schemas and operation descriptions are enumerable by anyone who can reach the service. No CRM data is exposed this way, but it hands an attacker the full map.
**Smallest fix:** gate `/openapi.json`, `/docs`, `/redoc` behind operator auth, or disable the docs routes in production (`docs_url=None, redoc_url=None, openapi_url=None`).

### F3 (L, NEW) — SPA fallback returns 200 HTML for every unmatched GET, including POST-only API paths

`GET /privacy/export/<uuid>`, `GET /privacy/delete/<uuid>`, `GET /analytics/query`, `GET /personalization/match` and `GET /nonexistent-xyz-123` all return the identical 11,090-byte dashboard HTML with 200. The static catch-all serves the SPA shell before any 404/405 can be produced. **No data is exposed** — the body is the SPA shell in every case (verified byte-identical start) — but API clients receive a misleading 200, and a future GET handler added under one of these paths would silently change behaviour.
**Smallest fix:** return 404 JSON for unmatched `/v1/*` and `/api/*` paths before the static fallback mounts.

### F4 (H, CARRIED — Muse 9 G1, G3, G5; code unchanged on main `6c1b5235`)

- **G1:** `marketing_platform_integrator.py:442,455` returns caller-supplied `api_key`/`api_secret` in plaintext in `connect_platform` / `get_connected_platforms` responses. **Fix:** never return credential fields — `connected` + masked suffix only; store a hash/reference; rotate any key ever returned.
- **G3:** `enhanced_crm.py:408` takes `tenant_id` from the payload; `suggest_follow_up` / `predict_clv` look up by `lead_id` alone with no tenant check. **Fix:** take `tenant_id` from the verified `user` dict on all three routes; scope lookups by `(tenant_id, lead_id)`.
- **G5:** marketing "send / publish / activate" return 200 with success status while delivering nothing; `create_crm_record` stores HubSpot/Salesforce records only in memory. **Fix:** wire real provider clients, or rename the endpoints draft-only and return `data_status: "no_data"`; persist CRM records to Oracle or delete the endpoints.

### F5 (M, UPDATED — Muse 9 G2 SSE auth)

Live probe: `GET /v1/stream/sse` unauthenticated → 401 immediately (auth runs before streaming). The residual from Muse 9 stands at code level and is **not** testable without a valid token: SSE decodes with `JWT_SECRET` (`""` when unset), never fetches JWKS, checks no audience/issuer, and a token with no `tenant_id` claim lands in `tenant_default`.
**Smallest fix:** route SSE auth through `authenticate_websocket` (`ws_auth.py`) or an equivalent verifier.

### F6 (M, CARRIED — Muse 9 G15) — FRIDAY outbound delegation mocked by default

`friday_router.py:677`: `MOCK_MODE` defaults to `"true"` — `POST /v1/friday/outbound/request` returns `accepted: true, "executed_by_friday"` without contacting FRIDAY. Whether the deployed unit sets `MOCK_MODE=false` is unverified (no systemd unit or env file in the repo).
**Smallest fix:** default `MOCK_MODE` to `false`; include `mocked: true/false` in the response; confirm the deployed unit's setting.

### F7 (M, CARRIED — Muse 9 G7, G17) — deployment-environment assumptions unverifiable from the repo

SQLite default DSN (`config.py:83,132`) is live whenever `APP_ENV != production`; dev auth escape hatches (`CORTEX_DEV_AUTH_BYPASS`, mock operator token, dev bootstrap key) are live whenever `APP_ENV != production`. The deployed unit file is not in the repo, so `APP_ENV=production`, `MOCK_MODE=false` and the absence of bypass flags on Server 1 are all unverified.
**Smallest fix:** require explicit opt-in for the SQLite default; verify the Server 1 unit sets `APP_ENV=production` with no bypass flags (coordinator/owner leg — unit file lives outside the repo).

### Not re-proven live (auth-gated, residuals)

- **R1:** P11-14 `/risk/report` on-demand-generation fix (commits `63222b22`, `03cc1f7a`, Nov 30 00:42) — authenticated path; needs a keyed probe.
- **R2:** `/metrics` token behaviour when `METRICS_TOKEN` is set — config unknown.
- **R3:** SSE behaviour with a valid token (G2 residual in F5).

## 5. Escalation behaviour — last 48h of live logs (fires vs messages sent)

- **Window requested:** 48h ending ~12:20 IST Nov 30 (Nov 28 12:20 → Nov 30 12:20).
- **Window covered:** Nov 28 14:28:15 → Nov 30 12:12:42, **8,050 journal lines** (`journalctl -u Cortex.service`). **First 2h08m of the window has no surviving journal lines** — stated plainly, no coverage invented. Same gap class as TP13's run-4 (2h49m).
- **Fires (estimated, method stated):** the supervisor tick is 30 s (`resilience.py`, default `(True, 30.0)` per TP13). PID `3771939` ran Nov 28 14:28:15 → Nov 30 10:35:27 = 44h07m12s ≈ **5,294 ticks**; PID `3946795` ran Nov 30 10:35:27 → 12:12:42 = 1h37m15s ≈ **194 ticks**. **Total ≈ 5,488 fires in the covered span.** The journal logs no per-cycle line (`cycle`/`supervisor`: 0 matches) — the count is tick × uptime, independently recomputed here by the same method TP13 used (their run-4: 5,403 fires over 45.16h — consistent within window differences).
- **Messages actually sent: 0.** Zero journal lines match `escalat` / `deliver` / `notif` in the covered span. Cross-check: TP13's endpoint snapshot at 11:38 IST Nov 30 (`GET /v1/friday/self_healing`, fleet key presented) — `escalation_channel` attempts 0, delivered 0, `last_attempt: null`. **Ratio ≈ 5,488 fires : 0 delivered.**
- **Flagged, NOT counted as escalations:** 3 Telegram `sendMessage` 200s in the window (Nov 29 18:13:17, Nov 30 00:57:23, Nov 30 08:56:35; httpx INFO lines, bot token redacted by the logger as `bot***`). Their sender/purpose cannot be proven from these lines alone — they may be a non-escalation notifier in the same process. If they were escalation messages, the endpoint snapshot (attempts 0) would contradict them, so they are most plausibly another sender; coordinator to confirm rather than assume.
- **Reading:** zero escalation demand, not a broken channel — consistent with TP13's run-4 reading (ai_universe streak that drove run 3's 147 attempts has cleared; the 2 failures in TP13's 110-sample never reached the 3-consecutive-failure streak threshold).
- **Other journal signals in the window:**
  - 7 × `ERROR: Exception in ASGI application` (Nov 29 15:25:35, 15:25:58 ×2; Nov 30 06:09:01 ×2, 08:17:06, 10:27:09). Traceback bodies not collected — which requests 500'd is a residual.
  - Nov 29 15:00 hour: 1,230 lines (10× baseline) — a peer auth-probe sweep: 349 × 401, 306 × 404, 131 × 200, 6 × 503, 3 × 500; ~8 hits each across `/v1/friday/self_healing`, `/v1/leads`, `/v1/sentinel/findings`, `/v1/api-keys`, `/v1/feature-flags`, `/v1/intelligence/audiences`, `/api/v1/cortex/marketing/crm/records`, `/v1/events`. Auth held (401s); the 3 × 500s in that hour are unexamined.
  - Nov 28 16:31:17–18: repeated invalid-FRIDAY-key attempts on `/v1/friday/self_healing` from 127.0.0.1 (401s then 403s, `[WARNING] FRIDAY authentication attempt with invalid API key rejected` logged each time) — auth working as designed.

## 6. Residuals / not verified

- R1–R3 above (authenticated-path behaviours).
- Which requests produced the 7 ASGI exceptions / 3 × 500s (needs traceback read — same journal, next pass).
- Whether the 3 Telegram 200s are escalation-channel traffic or another sender (needs the endpoint snapshot or the sender's call site — coordinator leg).
- `MOCK_MODE` / `APP_ENV` / `METRICS_TOKEN` on the deployed Server 1 unit (unit file not in the repo).

## 7. Five states (checkpoint-1 scope)

- implemented: YES (checkpoint 1: live route inventory + auth probes + 48h ratio + findings, this file)
- tested: PARTIAL (live probes are read-only GETs; no authenticated-path verification; no test suite run)
- merged: NO
- deployed: n/a
- production-verified: NO

## 8. Next

- Paired verification of this checkpoint (work PR to follow).
- Checkpoint 2: authenticated-path verification (R1–R3) if the coordinator provides a probe route; ASGI-exception traceback read; Telegram-sender confirmation.

— Muse 3
