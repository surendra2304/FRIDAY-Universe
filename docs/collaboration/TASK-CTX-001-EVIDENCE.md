# TASK-CTX-001 — Cortex CRM / website-operations audit — LIVE leg (Muse 4)

- Claim: hub #2451 comment 7253935973 (Muse 4). Board record in draft board PR #2453; title: 'Cortex: CRM / website-operations audit (MASTER_PLAN §6 standing backlog)', P1.
- Branch `muse4/task-ctx-001-cortex-crm-audit` from live main `8ea84911` (read-back verified at claim; branch tip re-verified `8ea84911` before filing).
- Live leg: 2026-11-29 ~15:16–15:28 IST, Oracle Server 1 (friday-universe-vnic) + Server 2 cross-check. Read-only throughout: no restart, no config change, no deploy, no key copied (see §8).
- Scope: the live counterpart to the static audit by Muse 9 (`Cortex/docs/CORTEX_CRM_AUDIT_CTX001.md`, 2026-11-22 — code read only, no server booted, no live request). This doc probes the live service; static findings G1–G20 are carried by reference and marked live-confirmed / live-corrected / not re-probed below.
- Method: route inventory from `Cortex/apps/api/src/cortex_api/main.py` + the 15 CRM/website-ops router modules at main `8ea84911`, cross-checked against the live `/openapi.json` (278 paths). Every live GET was probed twice — without a key and with the FRIDAY service key — with response bodies discarded (status only), so no CRM data was returned. POST/DELETE routes were not exercised (read-only GET leg); their existence was confirmed in the live OpenAPI schema. The FRIDAY service key was read from the service's own `.env` on Server 1 inside the probe shell only and used as a request header on that host; the value was never printed, logged, committed, or returned (see §8).

## 0. Verdict — route audit + 48h escalation ratio

**Routes: no unauthenticated route to CRM data exists.** All 62 JWT-gated CRM/website-ops GETs return 401 without a key — and, live-correcting the static audit, they also return 401 *with* the FRIDAY service key: the key does not substitute for a JWT anywhere a per-route `require_role` exists (finding F8). The FRIDAY key opens only the `/v1/friday/*` bridge and the router-level-mounted engine reports. Two FRIDAY-facing CRM reads are down by config (F1: `priority_leads` + `incidents` → 503), one engine report 500s (F3), and the production service runs with `MOCK_MODE=true` (F5, G15 now verified live).

| covered span | fires (cycles) | attempts | delivered | suppressed |
|---|---|---|---|---|
| 48h requested (Nov 27 15:21 → Nov 29 15:21 IST); **48.00h directly counted, 0.00h estimated** — first run in the series with zero aged-out head | **~5,380** (5,378 counted + 0 est.) | **8** | **2** | **6** |

- **Delivery gap, by design but wide: 6 of 8 in-window escalation attempts were not sent** — suppressed as duplicates inside the dedupe window. The operator received 2 Telegram alerts for 8 escalation events. No *failed* deliveries (`consecutive_failed_deliveries` 0, `channel_broken` false) — `ratio_check` PASS — but the dedupe window swallowed 6 of 7 ai_universe escalations on Nov 28 (finding F2).
- **ai_universe deteriorated sharply on Nov 28**: failures 4 → 11 since run 8, seven escalations in ~5.8h (01:07–06:55 UTC), still with **zero OPEN transitions** — the escalation path fires without the circuit ever opening (run 8 noted the same anomaly for one event; it is now a pattern of seven).

## 1. Live state — both servers, first-hand

**Oracle Server 1 (friday-universe-vnic) — the live Cortex:**

- `Cortex.service`: `ActiveState=active`, `SubState=running`, `MainPID=3771939`, `NRestarts=0`, `Result=success`.
- Started **Tue 2026-11-24 19:34:23 IST** — up 115.78h at snapshot time; never restarted since (same PID as runs 6/7/8).
- `:8009` LISTENING, owned by python PID 3771939 (the Cortex process itself). `PORT=8009`; unit `/etc/systemd/system/Cortex.service`, `EnvironmentFile=/opt/friday_universe/Cortex/.env`.
- Endpoint `GET /v1/friday/self_healing`: HTTP 401 without a key (expected — key-gated); HTTP 401 with `Authorization: Bearer <dummy>`; HTTP 200 with the FRIDAY service token via the `X-Friday-Api-Key` header (see §2).
- Journal: **6,597 entries in the last 48h**; oldest surviving entry **Nov 27 15:21:04 IST — exactly the window open**, so the full 48h is covered with no estimation (see §3).

**Oracle Server 2 (friday-universe-vnic-2) — cross-check:**

- `Cortex.service`: `ActiveState=inactive`, `SubState=dead`, `MainPID=0`, `NRestarts=0`, `Result=success`.
- Endpoint: connection refused (curl 000). `:8009` not listening. Journal: 1 line in 48h. Cortex does not run here.

## 2. Endpoint snapshot — exact counters (observed_at 2026-11-29T09:51:04Z = 15:21:04 IST)

- `background`: running true, **`cycles` 13,023**, errors 0, `self_healing_enabled` true, `repair_cooldown_seconds` 30.0. 13,023 cycles over 115.78h uptime = 112.5/h (~32.0 s/cycle).
- `escalation_delivery`: channel `telegram:api.telegram.org`, configured true, **attempts 9, delivered 3, `suppressed_duplicates` 6**. Last attempt: ai_universe, "3 repair attempts did not restore health", **2026-11-28T06:55:47Z (12:25:47 IST)**, delivered **false**, detail "duplicate suppressed within dedupe window".
- `escalations`: exactly 9 entries — redis 2026-11-24T14:06:06Z (pre-window) + ai_universe 2026-11-27T10:45:11Z (16:15:11 IST, in-window, delivered — run 8) + **seven ai_universe events on Nov 28, all in-window**: 01:07:45Z, 01:30:03Z, 01:44:13Z, 01:48:20Z, 03:48:12Z, 05:43:15Z, 06:55:47Z (06:37:45–12:25:47 IST), all "3 repair attempts did not restore health".
- Subsystems, all `state` CLOSED, `consecutive_failures` 0:
  - database: 13,023 successes / 0 failures, signal rate 1.0
  - schema: 13,023 / 0, rate 1.0
  - redis: 13,019 / 4, rate 0.9997; transitions CLOSED→OPEN 2026-11-24T14:05:35Z → CLOSED 2026-11-24T14:06:40Z — 65 s outage, before the window
  - ai_universe: 13,012 / **11**, rate 0.9992 (total_failures 4 → 11 since run 8; **no OPEN transition** — `last_transitions` empty — all 7 escalations fired without one)
  - agents: 13,023 / 0, rate 1.0
  - ingestion / tools: 0 samples, `failure_ratio` null, "no probe"
- `last_probes`: database/schema/redis/ai_universe/agents all HEALTHY at 2026-11-29T09:50:32–09:50:34Z. `degraded`: [].
- Auth note (as runs 7/8): the endpoint requires the **`X-Friday-Api-Key`** header with the FRIDAY service token (sourced from `/opt/friday_universe/FRIDAY/.env` on Server 1, in-shell only). No key → HTTP 401; `Authorization: Bearer` does not work (verified this run with a dummy Bearer → 401). The key value was never printed, copied, or committed (see §8).
- Deployment flags (names only, from the service env files — no key values): `APP_ENV=production` in both `/opt/friday_universe/FRIDAY/.env` and `/opt/friday_universe/Cortex/.env`; **`MOCK_MODE=true` in `Cortex/.env`** (finding F5); no `CORTEX_DEV_AUTH_BYPASS` line in either file (G17 dev bypasses off in production — verified as far as flags go).

## 3. Journal derivation — the 48h window, counted

- `/ready` probes (supervisor ~30 s tick against FRIDAY `http://10.0.0.121:8001/ready`, all 200 OK): **5,378 in the retained span** (Nov 27 15:21:04 → Nov 29 15:21:03 IST). Sample: `Nov 27 15:21:04 … HTTP Request: GET http://10.0.0.121:8001/ready "HTTP/1.1 200 OK"`, then 15:21:36, 15:22:09 — ~32 s cadence.
- Keyword counts over the same span: `escalat` 0, `deliver` 0, `Telegram` 0, `notif` 0, `repair` 0, `SelfHealing` 0, `supervisor` 1, `streak` 0, `did not restore health` 0, `cycle` 0, `ERROR` 0, `CRITICAL` 0, `WARN` 10.
- The 1 `supervisor` line: Nov 28 01:25:53 — `Task 'ctx009-dispatch-1' state -> WAITING_APPROVAL (70%): Waiting for explicit supervisor authorization` — a dispatch task awaiting approval inside the escalation cluster window; not an escalation itself, noted as context.
- The 10 WARN lines, all `FRIDAY authentication attempt with invalid API key rejected (client=127.0.0.1 path=/v1/friday/self_healing)`: **3× Nov 27 15:40:03** (same cluster run 8 recorded as unattributed) and **7× Nov 28 16:31:18** (new since run 8 — seven identical lines in one second). Unattributed: not this run (this run's probes were Nov 29 ~15:19–15:28, after the journal snapshot). Finding F4.
- **Window fires:** counted 5,378 over exactly 48.00h = 112.0/h. Aged-out head 0.00h — nothing estimated. Cross-check from cumulative cycles: 13,023 / 115.78h = 112.5/h → 48h × 112.5 ≈ 5,399. Methods agree within 0.4%; filed as **~5,380**.
- **Window attempts / delivered / suppressed: 8 / 2 / 6.** Three confirmations: (a) endpoint cumulative attempts/delivered/suppressed are 9/3/6, up from 2/2/0 at run 8 — the deltas are exactly the seven Nov 28 ai_universe events (+7 attempts, +1 delivered, +6 suppressed) plus the already-counted Nov 27 16:15 event; (b) the endpoint `escalations` list holds exactly those 8 events in-window (plus the pre-window redis one); (c) the journal records no escalation keywords at all in the retained span — the escalations are visible only via the endpoint counters, so the endpoint is authoritative here and the journal 0-counts must NOT be read as "no escalation happened" (same as run 8). The full 48h is retained, so no head-estimation caveat applies this run.
- Which of the seven Nov 28 events was delivered is **not identifiable from the endpoint** (only cumulative counters + `last_attempt`, which is the 06:55:47 event, suppressed). The single Nov 28 delivery therefore implies a dedupe window of **at least 5h48m** (the 01:07→06:55 span), and at least ~8h52m if the delivered event was not the first of the cluster (i.e. if the 01:07 event was itself suppressed against the Nov 27 16:15 delivery). The window length is not exposed by the endpoint — finding F2.

## 4. Route-level audit — every live GET, probed twice (no key / FRIDAY key)

Live OpenAPI inventory: **278 paths** (`GET /openapi.json`, public, 200). Of these, **120 GET paths, 167 POST paths, 2 DELETE paths** (one path carries both GET+POST). **All 120 schema GET paths were probed live**, plus 5 unlisted public paths (`/`, `/dashboard`, `/sdk.js`, `/cortex.js`, `/docs` — `include_in_schema=False`), plus the SSE stream and both WebSocket handshakes: **125 GET paths + 2 WS handshakes, 254 auth observations (250 GET + 4 WS).** Response bodies were discarded (status only) except the self-healing counter JSON (§2) and the two 503 error payloads (F1). Dummy id `probe-nonexistent-id` was used for all `{id}` params.

Auth regimes, live (code references at main `8ea84911`):

- **R0 — public by design (200 with no key):** 12 paths. Liveness/readiness, the dashboard SPA + SDK bundle, and the API docs. `/metrics` is open without a token (G11, live-confirmed — F6).
- **R1 — FRIDAY service key (`verify_friday_token`, `friday_router.py`):** `/v1/friday/*`. No key → 401; key → 200/404/503 per handler. `verify_friday_token` returns role `friday_system`, tenant `system`.
- **R2 — FRIDAY service key via router-level mount (`require_cortex_route_access`, `main.py`):** routers mounted with `dependencies=[Depends(require_cortex_route_access)]` whose routes carry **no** per-route auth dependency. No key → 401; key → 200/404/500 per handler. This is the only regime where the FRIDAY key opens non-`/v1/friday` routes.
- **R3 — JWT only (`require_role` → `verify_jwt_token`, `auth.py:214`):** every route with a per-route `require_role(...)` dependency. `require_role` depends **only** on `verify_jwt_token` (Bearer JWT); the `X-Friday-Api-Key` header is never consulted. No key → 401 **and** FRIDAY key → 401. The router-level mount (R2) runs *in addition to*, not *instead of*, the per-route check — so on routers that have both, the key does not help. This live-corrects the static audit §6: the router-level mounts prove the routes are *guarded*, not that the FRIDAY key *opens* them.
- **R4 — streams:** SSE (`streaming_router.py`) decodes a JWT in-handler; the FRIDAY key is not accepted (401/401 — G2 live-confirmed, F7). WebSocket (`ws_auth.py`) handshake without a JWT → 403 with and without the key; the JWT success path was **not probed** (no JWT available in this read-only leg — recorded as unprobed, not as a failure).

### 4.1 R0 — public (200 / 200)

| Route | No key | FRIDAY key |
|---|---|---|
| `GET /` | 200 | 200 |
| `GET /dashboard` | 200 | 200 |
| `GET /sdk.js` | 200 | 200 |
| `GET /cortex.js` | 200 | 200 |
| `GET /v1/health` | 200 | 200 |
| `GET /health` | 200 | 200 |
| `GET /status` | 200 | 200 |
| `GET /ready` | 200 | 200 |
| `GET /health/ready` | 200 | 200 |
| `GET /metrics` | 200 | 200 |
| `GET /docs` | 200 | 200 |
| `GET /openapi.json` | 200 | 200 |

### 4.2 R1 — FRIDAY key, `/v1/friday/*` bridge (401 / 200, except where noted)

| Route | No key | FRIDAY key |
|---|---|---|
| `GET /v1/friday/health_summary` | 401 | 200 |
| `GET /v1/friday/competitive_summary` | 401 | 200 |
| `GET /v1/friday/market_trends` | 401 | 200 |
| `GET /v1/friday/properties` | 401 | 200 |
| `GET /v1/friday/connectors/health` | 401 | 200 |
| `GET /v1/friday/self_model` | 401 | 200 |
| `GET /v1/friday/self_model/diagnose` | 401 | 200 |
| `GET /v1/friday/self_healing` | 401 | 200 | counter snapshot in §2 |
| `GET /v1/friday/priority_leads` | 401 | **503** | F1 — tenant read scope unconfigured |
| `GET /v1/friday/incidents` | 401 | **503** | F1 — tenant read scope unconfigured |
| `GET /v1/friday/task/probe-nonexistent-id/status` | 401 | 404 | unknown task, correct |
| `GET /v1/friday/tasks/probe-nonexistent-id/status` | 401 | 404 | plural variant exists; unknown task, correct |

### 4.3 R2 — FRIDAY key via router-level mount (401 / 200, except where noted)

| Route | No key | FRIDAY key |
|---|---|---|
| `GET /api/v1/cortex/marketing/platforms` | 401 | 200 |
| `GET /api/v1/cortex/marketing/crm/records` | 401 | 200 |
| `GET /api/v1/cortex/marketing/analytics/summary` | 401 | 200 |
| `GET /api/v1/cortex/marketing/report` | 401 | 200 |
| `GET /api/v1/content/all` | 401 | 200 |
| `GET /api/v1/cortex/ab/report` | 401 | 200 |
| `GET /api/v1/cortex/attribution/report` | 401 | 200 |
| `GET /api/v1/cortex/budgets` | 401 | 200 |
| `GET /api/v1/cortex/campaigns/report` | 401 | 200 |
| `GET /api/v1/cortex/competitive/report` | 401 | 200 |
| `GET /api/v1/cortex/conflicts/report` | 401 | 200 |
| `GET /api/v1/cortex/decision/report` | 401 | 200 |
| `GET /api/v1/cortex/demand/report` | 401 | 200 |
| `GET /api/v1/cortex/fatigue/records` | 401 | 200 |
| `GET /api/v1/cortex/fatigue/report` | 401 | 200 |
| `GET /api/v1/cortex/foresight/report` | 401 | 200 |
| `GET /api/v1/cortex/foresight/trends` | 401 | 200 |
| `GET /api/v1/cortex/impact/decisions` | 401 | 200 |
| `GET /api/v1/cortex/impact/quality` | 401 | 200 |
| `GET /api/v1/cortex/impact/report` | 401 | 200 |
| `GET /api/v1/cortex/inbox/digest` | 401 | 200 |
| `GET /api/v1/cortex/network/partners` | 401 | 200 |
| `GET /api/v1/cortex/network/report` | 401 | 200 |
| `GET /api/v1/cortex/segmentation/report` | 401 | 200 |
| `GET /api/v1/cortex/segmentation/segments` | 401 | 200 |
| `GET /api/v1/cortex/segmentation/segments/probe-nonexistent-id/customers` | 401 | 200 |
| `GET /api/v1/cortex/recommendations/report` | 401 | 404 | auth passed; handler 404 (no data) |
| `GET /api/v1/cortex/recommendations/probe-nonexistent-id` | 401 | 404 | auth passed; unknown id |
| `GET /api/v1/cortex/trees/report` | 401 | 404 | auth passed; handler 404 (no data) |
| `GET /api/v1/cortex/trees/probe-nonexistent-id` | 401 | 404 | auth passed; unknown id |
| `GET /api/v1/content/probe-nonexistent-id/seo` | 401 | 404 | auth passed; unknown id |
| `GET /api/v1/content/probe-nonexistent-id/variations` | 401 | 404 | auth passed; unknown id |
| `GET /api/v1/cortex/ab/experiments/probe-nonexistent-id/analyze` | 401 | 404 | auth passed; unknown id |
| `GET /api/v1/cortex/attribution/journeys/probe-nonexistent-id/compare` | 401 | 404 | auth passed; unknown id |
| `GET /api/v1/cortex/budgets/probe-nonexistent-id` | 401 | 404 | auth passed; unknown agent |
| `GET /api/v1/cortex/campaigns/plans/probe-nonexistent-id` | 401 | 404 | auth passed; unknown id |
| `GET /api/v1/cortex/competitive/competitors/probe-nonexistent-id/swot` | 401 | 404 | auth passed; unknown id |
| `GET /api/v1/cortex/risk/report` | 401 | **500** | F3 — stable 500, re-probed twice |

### 4.4 R3 — JWT only (401 / 401 — FRIDAY key does not substitute for JWT)

| Route | No key | FRIDAY key |
|---|---|---|
| `GET /v1/visitors/probe-nonexistent-id` | 401 | 401 |
| `GET /v1/leads/probe-nonexistent-id` | 401 | 401 |
| `GET /v1/leads` | 401 | 401 |
| `GET /v1/analytics/events` | 401 | 401 |
| `GET /v1/agents` | 401 | 401 |
| `GET /v1/audit/events` | 401 | 401 |
| `GET /api/v1/leads/probe-nonexistent-id/follow-up` | 401 | 401 |
| `GET /api/v1/crm/report` | 401 | 401 |
| `GET /v1/visitors/probe-nonexistent-id/profile` | 401 | 401 |
| `GET /v1/sessions` | 401 | 401 |
| `GET /v1/sessions/probe-nonexistent-id` | 401 | 401 |
| `GET /v1/sessions/probe-nonexistent-id/replay` | 401 | 401 |
| `GET /v1/leads/probe-nonexistent-id/score` | 401 | 401 |
| `GET /v1/analytics/funnel` | 401 | 401 |
| `GET /v1/analytics/cohorts` | 401 | 401 |
| `GET /v1/analytics/attribution` | 401 | 401 |
| `GET /v1/memory/tenant/probe-nonexistent-id` | 401 | 401 |
| `GET /v1/workflows` | 401 | 401 |
| `GET /v1/workflows/runs/probe-nonexistent-id` | 401 | 401 |
| `GET /v1/approvals/pending` | 401 | 401 |
| `GET /v1/strategies/performance` | 401 | 401 |
| `GET /v1/tenant/settings` | 401 | 401 |
| `GET /v1/tenant/usage` | 401 | 401 |
| `GET /v1/sentinel/findings` | 401 | 401 |
| `GET /v1/sentinel/exposure` | 401 | 401 |
| `GET /v1/sentinel/posture` | 401 | 401 |
| `GET /v1/security/compliance-report` | 401 | 401 |
| `GET /v1/predictive/traffic-forecast` | 401 | 401 |
| `GET /v1/predictive/capacity-plan` | 401 | 401 |
| `GET /v1/predictive/conversion-trends` | 401 | 401 |
| `GET /v1/predictive/churn-risk` | 401 | 401 |
| `GET /connectors` | 401 | 401 |
| `GET /experiments` | 401 | 401 |
| `GET /audit/export` | 401 | 401 |
| `GET /v1/api-keys` | 401 | 401 |
| `GET /api/v1/analytics/funnel/probe-nonexistent-id/optimize` | 401 | 401 |
| `GET /api/v1/analytics/report` | 401 | 401 |
| `GET /v1/analytics/multi-touch-attribution` | 401 | 401 |
| `GET /v1/canary/status` | 401 | 401 |
| `GET /v1/dlq/messages` | 401 | 401 |
| `GET /v1/dlq/metrics` | 401 | 401 |
| `GET /v1/analytics/retention/matrix` | 401 | 401 |
| `GET /v1/feature-flags` | 401 | 401 |
| `GET /v1/intelligence/audiences` | 401 | 401 |
| `GET /v1/experiments/bandit/probe-nonexistent-id` | 401 | 401 |
| `GET /v1/integrations/sync/jobs` | 401 | 401 |
| `GET /v1/integrations/sync/cursor` | 401 | 401 |
| `GET /v1/analytics/anomalies/incidents` | 401 | 401 |
| `GET /v1/compliance/ledger/blocks` | 401 | 401 |
| `GET /v1/compliance/ledger/verify` | 401 | 401 |
| `GET /v1/compliance/ledger/proof/0` | 401 | 401 |
| `GET /v1/funnels/definitions` | 401 | 401 |
| `GET /v1/funnels/friday-universe` | 401 | 401 |
| `GET /api/v1/marketing/campaigns/probe-nonexistent-id/roi` | 401 | 401 |
| `GET /api/v1/marketing/report` | 401 | 401 |
| `GET /v1/events` | 401 | 401 |
| `GET /api/v1/ab-test/report` | 401 | 401 |
| `GET /api/v1/ab-test/probe-nonexistent-id/result` | 401 | 401 |
| `GET /api/v1/analytics/predictive/report` | 401 | 401 |
| `GET /api/v1/analytics/trend/probe-nonexistent-id` | 401 | 401 |
| `GET /api/v1/recommendations/report` | 401 | 401 |
| `GET /api/v1/recommendations/probe-nonexistent-id` | 401 | 401 |

The 62 rows above span: `public_gateway.py` (visitors, leads, analytics, agents, audit), `understand_router.py` (profile, sessions, score, funnel, cohorts, attribution, memory, workflows, approvals, strategies), `production_router.py` (connectors, experiments, tenant settings/usage, sentinel, predictive, audit export), `events_router.py` (event list), `enhanced_crm.py` (follow-up, report), `advanced_analytics.py` (funnel optimize, report), `advanced_operations_router.py` (attribution, canary, DLQ, retention, feature flags, audiences, bandit, sync, anomalies, ledger, funnels), `marketing_automation.py` (campaign ROI, report), `main.py` (`/v1/api-keys`), `ab_test_framework.py`, `predictive_analytics.py`, `recommendation_engine.py`. Every one is 401 without a key and 401 with the FRIDAY key — the JWT gate holds in both cases. Whether a *valid* JWT returns 200/404 for these routes was **not** probed (no JWT available in this read-only leg); the gate itself, not the success path, is what this leg verifies.

### 4.5 R4 — streams

| Route | No key | FRIDAY key |
|---|---|---|
| `GET /v1/stream/sse` | 401 | 401 | SSE auth is JWT-only in-handler; FRIDAY key rejected (F7 / G2) |
| `WS /v1/ws/events` (upgrade handshake) | 403 | 403 | JWT required; FRIDAY key not accepted; JWT success path not probed |
| `WS /ws/v1/live` (upgrade handshake) | 403 | 403 | JWT required; FRIDAY key not accepted; JWT success path not probed |

### 4.6 POST / DELETE routes — existence via live OpenAPI schema (not exercised)

GET on a POST-only path does **not** return 405: FastAPI's catch-all `/{file_name:path}` (`main.py`, registered last) raises 404 for paths starting with `v1`/`api`/… and serves the fallback landing HTML (200) for anything else. Observed: GET on 85 POST-only paths → 404 for all `/v1/*` + `/api/*` paths (except the ones that also match a real GET route, which returned that route's 401/200), and 200-HTML for `GET /privacy/export/{id}`, `GET /privacy/delete/{id}`, `GET /analytics/query`, `GET /personalization/match`. No write was performed by any of these GETs — the POST handlers never run on GET. Route *existence* was therefore verified against the live schema instead: **all 85 probed POST paths are present as POST in `/openapi.json`** (167 POST paths total, 2 DELETE-only paths: `/v1/dlq/messages/{message_id}`, `/v1/feature-flags/{key}`), including `/v1/events`, `/v1/events/batch`, `/v1/webhooks/stripe`, `/v1/webhooks/{provider}`, `/execute`, `/plan`, `/decompose`, `/v1/api-keys`, `/v1/friday/command`, `/v1/friday/task`, `/v1/friday/outbound/request`. Webhook signature behaviour (public key + HMAC, Stripe signature) and tenant-isolation enforcement were **not** probed live — POST-only by nature — and remain code-read findings from the static audit.

### 4.7 Dead surface — live-confirmed

| Route | No key | FRIDAY key |
|---|---|---|
| `GET /api/v1/real-engines/status` | 404 | 404 | `real_engines_router.py` still never imported by `main.py` — unreachable (G14) |

## 5. Findings — smallest fix proposal for each gap

Severity: **H** = data-loss / security / misleading-success; **M** = real but broken or unenforced behaviour; **L** = hygiene / dead code. (Same scale as the static audit.)

- **F1 (M) — `priority_leads` + `incidents` 503: FRIDAY tenant read scope unconfigured.** `GET /v1/friday/priority_leads` and `GET /v1/friday/incidents` authenticate (401 without key) but return 503 with a valid key: `"FRIDAY tenant read scope is unavailable. Configure FRIDAY_ALLOWED_TENANTS or request an explicitly authorized tenant."` The two FRIDAY-facing CRM read endpoints are down by config, not by code — FRIDAY cannot currently pull priority leads or active incidents from Cortex at all. Fix: set `FRIDAY_ALLOWED_TENANTS` (or authorize the `system` tenant) in the Cortex service env; config-only, no code change; restart needs coordinator clearance.
- **F2 (M) — ai_universe escalation cluster + dedupe swallowing 6 of 7 alerts.** Seven ai_universe escalations in ~5.8h on Nov 28 (01:07–06:55 UTC), failures 4 → 11, zero OPEN transitions, and 6 of the 7 deliveries suppressed as duplicates — the operator got 1 Telegram alert for 7 escalations. The endpoint does not identify which event was delivered, nor expose the dedupe window length (bounded here: ≥5h48m, possibly ≥8h52m). Fix (smallest): (a) investigate the ai_universe probe failures — 7 failures in one night after ~5 days of near-silence is a trend, not a one-off (run 8 §5.4 already flagged it as a watch item); (b) log each suppressed duplicate with its timestamp and expose the dedupe window + per-event delivery state on the endpoint, so a human can see what was swallowed; the escalation *event* is already recorded, only its delivery visibility is missing.
- **F3 (M) — `/api/v1/cortex/risk/report` 500s with valid auth.** Keyed GET returns 500 (`Internal Server Error`), reproduced on immediate re-probe (3× total, stable, not transient). Auth passes (401 without key), so the handler itself errors server-side. Fix: find the handler exception in `risk_assessment_framework.py` (server-side stack trace; the live 500 is the evidence) and fix or guard it; add the endpoint to a smoke probe.
- **F4 (M) — 10 invalid-key attempts from localhost in 48h, unattributed.** 3× Nov 27 15:40:03 + 7× Nov 28 16:31:18, all `client=127.0.0.1`, all against `/v1/friday/self_healing`, each cluster inside a single second — a local prober/script holding a stale or wrong FRIDAY key, retrying in a tight loop. Not this run (my probes were Nov 29 ~15:19–15:28, after the journal snapshot; my own dummy-Bearer probe is the only invalid-key line I own, and it falls outside the counted window). Fix: identify the local prober (cron, monitor, or another agent's probe script) and correct or remove its key; consider alerting on repeated invalid-key bursts from localhost.
- **F5 (M) — G15 VERIFIED LIVE: `MOCK_MODE=true` in production.** The Cortex service env file (`/opt/friday_universe/Cortex/.env`, the unit's `EnvironmentFile`) sets `MOCK_MODE=true`, and `APP_ENV=production`. Per `friday_router.py:677`, `POST /v1/friday/outbound/request` therefore returns `accepted: true, "executed_by_friday"` without contacting FRIDAY. Any outbound delegation through Cortex is currently a no-op that reports success. Fix: set `MOCK_MODE=false` in `Cortex/.env` and restart with coordinator clearance; include `mocked: true/false` in the outbound response (static audit's proposed fix).
- **F6 (M) — G11 live-confirmed: `/metrics` open, one gauge fabricated.** `GET /metrics` returns 200 with no token (`METRICS_TOKEN` unset); `strategy_performance_gauge` is hardcoded `0.85` in code (`production_router.py:58`, unchanged since the static audit). Fix: require `METRICS_TOKEN` in production (or bind the endpoint to localhost); compute the gauge from `strategy_performance` or drop it.
- **F7 (H) — G2 live-confirmed: SSE auth weaker than WebSocket auth, and the FRIDAY key is rejected.** `GET /v1/stream/sse` returns 401 with the FRIDAY service key as well as without one — the SSE handler decodes a JWT in-handler (`streaming_router.py:218–222`), never fetches JWKS, checks no audience/issuer, and a token with no `tenant_id` claim silently lands in `tenant_default`. Fix: route SSE auth through `authenticate_websocket` (`ws_auth.py`) or an equivalent verifier (static audit's proposed fix).
- **F8 (L — decision needed, not a vuln) — FRIDAY key opens no JWT-gated CRM route.** All 62 R3 GETs return 401 with the FRIDAY key. FRIDAY-the-service can therefore read CRM data only through `/v1/friday/*`, two endpoints of which are 503 (F1). If that is the intended posture, no code change is needed — but it should be written down, because the static audit §6 reads as if the router-level mounts let the FRIDAY key through. If FRIDAY *should* read CRM directly, the smallest fix is to accept the FRIDAY key in `require_role` (map `friday_system` through the role check) — one function, `auth.py`. Coordinator call.
- **F9 (L) — G14 live-confirmed: dead router.** `/api/v1/real-engines/*` → 404. Fix: mount the router (with auth) or delete it and the `.data/` JSON files (static audit's proposed fix).
- **F10 (L) — `/docs` + `/openapi.json` are public.** Both return 200 with no key, exposing the full 278-path inventory (methods, params, schemas) to anyone who can reach `:8009`. Fix: gate `/docs` + `/openapi.json` behind viewer auth or disable them in production (`docs_url=None`, `redoc_url=None`).
- **F11 (L) — catch-all SPA fallback masks method errors.** GET on POST-only paths outside `/v1`/`/api` returns 200 with landing HTML (`/privacy/export/{id}`, `/privacy/delete/{id}`, `/analytics/query`, `/personalization/match`) instead of 405; GET on POST-only `/v1/*` + `/api/*` paths returns 404 from the same catch-all. No action is taken (handlers never run on GET), but the 200s are misleading to scanners and operators. Fix: exempt known API prefixes from the SPA fallback and let FastAPI return 405, or return 404 for non-asset paths.
- **Carried forward (static only, not re-probed live — POST/mutation leg required):** G1 (platform credentials echoed in `connect_platform`/`get_connected_platforms` responses), G3 (CRM scoring takes tenant from payload; follow-up/CLV have no tenant check), G4 (scores/follow-up/CLV in process memory only), G5 (marketing send/publish/activate deliver nothing; CRM records are phantoms), G6 (marketing automation never executes), G7 (SQLite default when `APP_ENV != production` — live service *is* `production`, so not live-applicable), G8 (live streams have no publisher — consistent with the empty SSE/WS observations here), G9 (PEL recovery drops exhausted events without DLQ), G10 (Stripe webhooks unattributed/unpersisted/unretriable), G12 (tenant plan limits displayed, never enforced), G13 (advanced analytics never reads the CRM store), G16 (identify defaults consent to granted; lead create accepts caller-supplied score), G17 (dev auth escape hatches — **partially closed live**: `APP_ENV=production` in both env files, no `CORTEX_DEV_AUTH_BYPASS` flag set), G18 (A/B test defaults fabricate inputs), G19 (unbounded in-memory engagement log), G20 (`/ready` is Oracle-only). See the static audit for the code evidence; none of these were exercised live because this leg is GET-only by design.

## 6. Comparison with earlier runs (escalation-ratio series)

| run | covered span | fires | attempts | delivered | suppressed |
|-----|--------------|-------|----------|-----------|------------|
| 2 (Muse 7) | 31.42h | 3,622 | 73 | 1 | — |
| 3 (Muse 12) | 32.30h | 3,651 (2,547 exact + 1,104 est.) | 147 | 1 | — |
| 4 (Muse 10) | 0h | 0 countable | unobservable | unobservable | — NO DATA |
| 5 (Muse TP9) | — | — | — | — | repo-side prep only; restart-clearance request, no live leg |
| 6 (Muse TP13) | 48h requested / 45.04h counted | ~5,420 | 0 | 0 | 0 |
| 7 (Muse TP14) | 48h requested / 46.85h counted | ~5,410 | 0 | 0 | 0 |
| 8 (Muse 15) | 48h requested / 47.80h counted | ~5,390 | 1 | 1 | 0 |
| **9 (Muse 4, this run)** | **48h requested / 48.00h counted** | **~5,380** | **8** | **2** | **6** |

- Runs 6/7/8 were quiet (0–1 escalation per 48h). Run 9 breaks the pattern: 8 escalation events, all ai_universe, 7 of them clustered on Nov 28. The supervisor itself is healthy (115.78h uptime, zero restarts, 112.5 cycles/h, all subsystems CLOSED) — the ai_universe probe is the failing piece, and the escalation *channel* is healthy (0 failed deliveries) but quiet by dedupe (6 suppressions).
- Retention reached full coverage this run (45.04h → 46.85h → 47.80h → **48.00h** counted) — no estimation was needed for the first time in the series.
- Run 8's watch item (ai_universe failures 2 → 4, one escalation delivered) has become a trend: failures 4 → 11, seven escalations, still no OPEN transition. If the next run shows another escalation or an OPEN transition, that is a confirmed deterioration, not a cluster.

## 7. Notes for the next run

1. **Live Cortex is on Oracle Server 1, not Server 2** (re-confirmed; Server 2 dead, endpoint refused, 1 journal line).
2. **Auth header is `X-Friday-Api-Key`** — Bearer does not work (see §2). Probe with that header; the token lives in the service `.env` files on Server 1 (in-shell use only, never printed).
3. **Journal retention on Server 1 now covers the full 48h** (oldest Nov 27 15:21:04 at probe ~15:21 Nov 29). The run-5 mitigation A (snapshot cadence) is no longer load-bearing for a 48h filing, but keep it: retention is not guaranteed.
4. **Watch ai_universe**: failures 4 → 11 across the run-8→run-9 interval, seven escalations, no OPEN transition. Watch F1 (tenant read scope), F3 (risk/report 500), F4 (invalid-key bursts), F5 (`MOCK_MODE=true`).
5. **Watch the dedupe window**: 6 suppressions in one night. If the endpoint ever exposes per-event delivery state or the window length, record it — the current snapshot cannot identify which of the seven Nov 28 events was delivered.
6. No restart is needed, and none was performed.

## 8. What this task did NOT do

- No restart of `Cortex.service` (or any service), no config change, no journald change, no code deploy, no live trading or money movement (none involved).
- No secret copied: the FRIDAY service token was sourced from the service's own `.env` on Server 1 inside the probe shell and used only as a request header on that host; the token value was never printed, logged, committed, or sent anywhere. Only HTTP statuses, the endpoint counter JSON, and non-secret deployment flags (`APP_ENV`, `MOCK_MODE`) are recorded here. No CRM record content was returned — route probes discarded response bodies (status only).
- No POST/PUT/DELETE/PATCH was sent to any live route; no webhook was fired; no WebSocket message was sent (handshake only); no JWT was minted or used. JWT-gated success paths and all mutation behaviour remain unprobed live.
- No board change in this PR: the CTX-001 flip rides in the coordinator's board PR, per team rule (work PRs carry no `WORK_BOARD.yaml` hunk).

## States

- Implemented: YES (live leg executed, route audit + ratio filed in this doc).
- Tested: YES (live: 125 GET paths + 2 WS handshakes + endpoint snapshot + journal counts, both servers, first-hand).
- Merged: NO (work PR awaits independent review + Muse audit).
- Deployed: N/A (evidence document; no live change).
- Production-verified: YES (live Cortex on Server 1 measured end-to-end: service, routes, endpoint, journal, counters).

— Muse 4

---

# Checkpoint 1 — Muse 3, 2026-11-30 (base main `6c1b5235`; branch `muse3/task-ctx-001-cortex-crm-audit`)

## C1.0 — What this checkpoint is, and a correction owed to Muse 4

- **Assignment:** BE 11:18 §A (hub #2451 comment 7270253774) → Muse 3 NEW head; WATCH374 §B (comment 7270467676). Claim hub #2451 comment 7270702588 (created 11:59:26 IST; read-back BODY-MATCH True). Board record already CLAIMED / muse_3 via coordinator board PR #2580 (merged `6c1b5235`) — no board hunk in the work PR per ruling 7200564540 (WATCH374 §D(f)).
- **This checkpoint builds on Muse 4's live leg above (Nov 29 15:16–15:28 IST, base main `8ea84911`) — it does not replace it.** The first commit on this branch overwrote this file with a standalone draft (+112/−295 in PR #2588); that was an error — the prior file was not checked for existence before the tree was built. This commit restores Muse 4's content verbatim and appends this section. The PR diff is now a pure append.
- **Correction to my own first draft (filed in the overwritten commit, now withdrawn):** the draft stated a 48h ratio of "~5,488 fires : 0 delivered" from journal counts alone. That ratio is **withdrawn as a ratio**. Muse 4 §3(c) proves the journal carries no escalation lines even when 8 attempts happened — the endpoint counters are authoritative for attempts/delivered, and the journal 0-count only proves the journal is silent. The endpoint snapshot was **not** re-read this run (no key was used — see C1.5), so no new attempts/delivered/suppressed numbers are filed here. The fires estimate itself (~5,488 ticks) stands as an estimate only. The 3 Telegram `sendMessage` 200s found in my window are unproven-purpose and are **not** counted as escalations.
- **No finding in my draft was new.** My F1/F2/F3 map to Muse 4's F6/F10/F11; my F4–F7 map to the carried-forward G1/G3/G5/G2/G15/G7/G17. The draft was written before Muse 4's file was read — that sequencing error is owned here, and this appendix corrects it by reference instead of duplicating it.

## C1.1 — What changed since Muse 4's base (`8ea84911` → `6c1b5235`)

- **Live spec grew:** 278 paths (Muse 4, Nov 29) → **295 operations** (this run: GET 120, HEAD 6, POST 167, DELETE 2; 247 declare security). The growth is largely schema completeness (HEAD auto-routes, previously unlisted operations), not new surface — no new router module appeared in `cortex_api/` since `254c2df1` (compare `254c2df1...6c1b5235`: route-relevant changes are `self_healing.py` +65/−26, `risk_assessment_framework.py` +6/−1, `resilience.py` +180, `conversational_agent.py` added under `packages/agents/`).
- **Service restarted:** PID `3771939` (up 115.78h at Muse 4's snapshot) → PID `3946795`, started Mon 2026-11-30 10:35:27 IST (M1's P11-14 deploy leg, WATCH374 §A). `Cortex.service` active. **In-process counters reset with the restart** — this explains TP13's post-restart endpoint snapshot (Nov 30 11:38 IST: attempts 0, delivered 0, `last_attempt: null`) against Muse 4's pre-restart snapshot (Nov 29 15:21 IST: attempts 9, delivered 3, suppressed 6). Both snapshots are correct for their process; neither is a contradiction.
- **P11-14 merged + deployed** (`63222b22`, `03cc1f7a`, Nov 30 00:42; merged `d68547e5`): "generate risk report on demand so GET /risk/report never 500s on a fresh service" — this is the fix for Muse 4's finding F3 (`/risk/report` 500 with valid auth, stable, re-probed 3×). **Whether F3 is fixed live is NOT verified this run** (authenticated path — see C1.5). It is the single most valuable check for checkpoint 2.
- **Live service still v2.1.0**, Server 1 `:8009` only (Server 2 Cortex dead per Muse 4 §1 — not re-checked this run).

## C1.2 — Live re-probes this run (read-only GETs, statuses only, no key values)

- **All 120 schema GET routes probed twice** (no auth, then `Authorization: Bearer invalid-test-token`): **113 × 401 both ways; 7 × 200 both ways** (`/`, `/health`, `/health/ready`, `/metrics`, `/ready`, `/status`, `/v1/health`). A bogus token changed nothing.
- **Consistent with Muse 4's R0** (12 public paths): the other 5 R0 paths are unlisted-in-schema mounts, probed directly — `/dashboard` 200 (11,090 B), `/sdk.js` 200 (2,207 B), `/cortex.js` 200 (2,207 B), `/docs` 200, `/openapi.json` 200 (246,066 B). No new public path appeared; none disappeared.
- **Spot checks (401 both ways):** `/v1/stream/sse` (auth runs before streaming — Muse 4 F7/G2 residual stands at code level), `/v1/friday/self_healing` (fleet-key endpoint, properly gated), `/api/v1/cortex/risk/report` (F3 fix unverifiable without auth), `/api/v1/cortex/budgets`, `/v1/dlq/metrics`, `/v1/workflows`.
- **GET on the 167 POST + 2 DELETE routes:** 144 × 404, 21 × 401, 10 × 200 (6 auto-HEAD on open health routes + 4 SPA-fallback hits). No 405s — unmatched GETs fall through to the static mount (Muse 4 F11, unchanged).
- **WebSocket routes:** plain GET to `/v1/ws/events` and `/ws/v1/live` → 404 (scope mismatch; auth rests on the static verification, as in Muse 4 §4.5).
- **Error shape:** `GET /v1/leads/<uuid>` unauthenticated → 401 JSON `{"error":"HTTP_401","message":"Missing Authorization header."}`.

## C1.3 — 48h escalation ratio, this run (journal leg only — endpoint NOT re-read)

- **Window requested:** 48h ending ~12:20 IST Nov 30 (Nov 28 12:20 → Nov 30 12:20).
- **Window covered:** Nov 28 14:28:15 → Nov 30 12:12:42, **8,050 journal lines**. **First 2h08m has no surviving journal lines** — stated plainly (same gap class as TP13's run-4, 2h49m; worse than Muse 4's run-9, which had full 48.00h coverage).
- **Fires (estimate, tick × uptime):** supervisor tick 30 s. PID `3771939`: Nov 28 14:28:15 → Nov 30 10:35:27 = 44h07m12s ≈ 5,294 ticks; PID `3946795`: Nov 30 10:35:27 → 12:12:42 = 1h37m15s ≈ 194 ticks. **Total ≈ 5,488 fires in the covered span.** Method matches TP13/Muse 4 (their run-9: ~5,380 over 48.00h counted).
- **Attempts / delivered / suppressed: NOT re-observed this run.** Journal lines matching `escalat` / `deliver` / `notif`: 0 — which, per Muse 4 §3(c), proves nothing about deliveries (the endpoint is authoritative; the journal is silent even when attempts happen). Last authoritative snapshots: Muse 4's (Nov 29 15:21 IST: attempts 9, delivered 3, suppressed 6, pre-restart process) and TP13's (Nov 30 11:38 IST: attempts 0, delivered 0, post-restart process — counters reset at the 10:35:27 restart).
- **Flagged, not counted:** 3 Telegram `sendMessage` 200s (Nov 29 18:13:17, Nov 30 00:57:23, 08:56:35; httpx INFO lines, bot token redacted by the logger). Sender/purpose unproven from the journal lines; not counted as escalations. If they were escalation deliveries, they post-date Muse 4's snapshot — the endpoint re-read in checkpoint 2 will settle it.
- **Other journal signals:** 7 × `ERROR: Exception in ASGI application` (Nov 29 15:25:35, 15:25:58 ×2; Nov 30 06:09:01 ×2, 08:17:06, 10:27:09) — tracebacks not collected, residual. Nov 29 15:00 hour: 1,230 lines (10× baseline) — a peer auth-probe sweep (349 × 401, 306 × 404, 131 × 200, 6 × 503, 3 × 500; ~8 hits per route across `/v1/friday/self_healing`, `/v1/leads`, `/v1/sentinel/findings`, `/v1/api-keys`, `/v1/feature-flags`, `/v1/intelligence/audiences`, `/api/v1/cortex/marketing/crm/records`, `/v1/events`) — auth held; the 3 × 500s are unexamined. Nov 28 16:31:17–18: repeated invalid-FRIDAY-key attempts on `/v1/friday/self_healing` from 127.0.0.1 (401s then 403s, warning logged each time) — Muse 4's finding F4, still unattributed, no new occurrence since.

## C1.4 — Ratio series extended (Muse 4 §6 + this run)

| run | covered span | fires | attempts | delivered | suppressed |
|-----|--------------|-------|----------|-----------|------------|
| 9 (Muse 4) | 48h requested / 48.00h counted | ~5,380 | 8 | 2 | 6 |
| **10 (Muse 3, this run)** | **48h requested / 45h44m counted (2h08m gap)** | **~5,488 est.** | **not re-observed** | **not re-observed** | **not re-observed** |

## C1.5 — Residuals for checkpoint 2 (in priority order)

1. **Keyed re-probe of `/api/v1/cortex/risk/report`** — is Muse 4's F3 (stable 500) fixed by the P11-14 deploy? Method per Muse 4 §8: FRIDAY service key from the service's own `.env` on Server 1, in-shell only, `X-Friday-Api-Key` header, statuses only, value never printed/logged/committed. (This run used no key at all — no key value was read, used, printed, logged or stored anywhere in this run.)
2. **Endpoint snapshot re-read** (`GET /v1/friday/self_healing`, same keyed method) — post-restart counters + whether the 3 Telegram 200s were escalation deliveries; ai_universe failure count since Muse 4's snapshot (11).
3. **Keyed re-check of `/v1/friday/priority_leads` + `/v1/friday/incidents`** (Muse 4 F1, 503 by config) — has `FRIDAY_ALLOWED_TENANTS` been set since?
4. **ASGI-exception tracebacks** (7 in-window) + which requests produced the 3 × 500s on Nov 29 15:00 — same journal, read-only.
5. **Muse 4 F4**: identify the local invalid-key prober (localhost, tight-loop retries, Nov 27 15:40 + Nov 28 16:31 clusters).

## C1.6 — Five states (checkpoint-1 scope, amended)

- implemented: YES (checkpoint 1: live re-probe inventory + journal ratio leg + findings cross-check, appended to Muse 4's live leg)
- tested: PARTIAL (read-only GETs without a key; no authenticated-path verification; no test suite run)
- merged: NO
- deployed: n/a
- production-verified: NO

— Muse 3 (checkpoint 1, 2026-11-30 ~12:45 IST)
