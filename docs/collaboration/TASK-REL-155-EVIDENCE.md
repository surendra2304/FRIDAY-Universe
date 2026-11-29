# TASK-REL-155: scripts/live_probe.py live run — per-agent gateway health + one real request — Muse TP12

- Task: TASK-REL-155 (Reliability, P1; follow-up of REL-104 — script merged PR #2105, live run owed; REL-119 public-mode precedent 2026-11-28). Branch `musetp12/task-rel-155-live-probe` from live main `8ea84911`. Claim hub #2451 comment 7254104126 (~15:26 IST). Assignment: WATCH320 §Assignments (hub #2451 comment 7253892012), confirmed Burn Enforcer 15:18 §A (comment 7254067705). Board flips are coordinator-only — no WORK_BOARD.yaml hunk in this PR.
- Run: `python3 scripts/live_probe.py --public --output /tmp/probe-rel155.json` on Oracle Server 2, 2026-11-29 15:28:51–15:29:10 IST (09:58:51–09:59:10 UTC), ~19 s. Mode: public — live gateway `https://friday-universe.duckdns.org`, no API key, no LLM call, no mutation; both legs hit each agent's own app through the public ingress. Script exit code 1 (3 agents fail — findings, not a run failure: the gateway gate passed and all 20 legs returned).
- Gateway: `GET /health` 200, 1568.69 ms, body healthy — reachable.

## Result — 7/10 pass, 3 fail

| Agent | Leg A health (GET /{agent}/health) | Leg B real request | Pass |
|---|---|---|---|
| friday | 200 (ok) 1285.81 ms | 200 GET /friday/api/health 1030.91 ms | PASS |
| inference | 200 (healthy) 514.0 ms | 200 GET /inference/status 340.43 ms | PASS |
| memora | 200 (ok) 44.7 ms | 200 GET /memora/ 66.12 ms | PASS |
| stratex | 503 (degraded) 4110.63 ms | 200 GET /stratex/api/status 549.26 ms | FAIL |
| futuris | 503 (degraded) 1507.56 ms | 200 GET /futuris/status 2736.47 ms | FAIL |
| intelx | 503 (degraded) 2841.82 ms | 200 GET /intelx/healthz 259.97 ms | FAIL |
| forge | 200 (ok) 226.96 ms | 200 GET /forge/status 465.47 ms | PASS |
| sentinel | 200 (ok) 88.88 ms | 200 GET /sentinel/status 111.62 ms | PASS |
| cortex | 200 (healthy) 15.13 ms | 200 GET /cortex/status 69.83 ms | PASS |
| vyralx | 200 (ok) 514.07 ms | 200 GET /vyralx/ 568.39 ms | PASS |

Leg-B endpoints (public mode, one genuine read-only GET per agent): friday `/friday/api/health`, inference `/inference/status`, memora `/memora/`, stratex `/stratex/api/status`, futuris `/futuris/status`, intelx `/intelx/healthz`, forge `/forge/status`, sentinel `/sentinel/status`, cortex `/cortex/status`, vyralx `/vyralx/` (Control Room page).

## Failing agents — named gap + smallest fix proposal

### Stratex — FAIL (health 503 degraded, leg B 200)
- Gap: `/stratex/health` 503, `status: degraded`, 4110.63 ms. Capability `market_data` state `unknown`, detail `MARKET_DATA_NOT_REPORTED`, evidence 'heartbeat omits market-data flags'. Everything else is ok: trading engine ok, trading_capable ok, engine healthy, database connected (Oracle SELECT 1 FROM DUAL), daemon balance 10424.44, 30 open positions, last evaluation 14 s fresh at probe time. Re-checked live ~15:30 IST — same 503, same detail.
- Smallest fix: include market-data feed flags (feed connected / last tick age) in the Stratex daemon heartbeat payload, so /health can report market_data ok; or add a bounded market-data feed check inside /health.

### Futuris — FAIL (health 503 degraded, leg B 200)
- Gap: `/futuris/health` 503, `status: degraded`, 1507.56 ms. Capability `forecasting` state `unknown`, detail `NO_MODEL_PROBE`, evidence 'no forecasting-model probe exists; storage readiness is not forecasting ability'. Storage ok (13/13 required tables present), database ok. Re-checked live ~15:30 IST — same 503, same detail.
- Smallest fix: add a bounded forecasting-model probe to /health (a cached or tiny forecast call, or a model-load check) so the forecasting capability reports a real state instead of unknown.

### IntelX — FAIL (health 503 degraded, leg B 200)
- Gap: `/intelx/health` 503, `status: degraded`, 2841.82 ms. Capability `research` state `unknown`, detail `NO_LIVE_PROBE` ('no live research probe exists; research ability is not verified by this endpoint'); `model_provider` state `unknown`, detail `CONFIG_ONLY` ('provider config present; no live probe'). Database connected, storage ok, mock_mode false. Re-checked live ~15:30 IST — same 503, same detail.
- Smallest fix: add a bounded live probe to /health — a cheap model-provider ping plus a cached research query — so research and model_provider report a real state instead of unknown.

## Observation (not a fail) — Forge /status self-reports unhealthy
- Forge passes both legs (health 200 ok, 226.96 ms; `/forge/status` 200, 465.47 ms), so it passes the script's rule — but `/forge/status` self-reports `"status": "unhealthy"` with `database.connected: false` (latency 104.91 ms, 0 tasks recorded) while `/health` reports ok. Re-checked live ~15:30 IST: same — status unhealthy, database disconnected, ai_universe healthy.
- Smallest fix: restore the Forge database connection (check the DB service / credentials on the Forge host); or, if the DB is intentionally down, make /health reflect the database state so the two endpoints agree.

## Persistence note
- The same three agents (stratex, futuris, intelx) were 503/degraded in the REL-119 public run 2026-11-28 ~00:47 IST (7x 200, 3x 503) — the degraded capability self-reports have persisted ~39 h. Their leg-B real requests all return 200: the apps are reachable and serving; only the capability self-report is degraded. No re-run was done to chase a pass — a 503/degraded health fails that agent; it is data.

## States

- Implemented YES (live run done on the live gateway, evidence filed here) / tested YES (per-agent pass/fail + latency from the live run) / merged NO (work PR open, paired verification owed) / deployed NO (probe only — no service changed, no fix deployed) / production-verified NO (3 agents degraded; the probe reports, it does not fix).

## Raw probe output (verbatim JSON, /tmp/probe-rel155.json)

```json
{
  "tool": "live_probe.py",
  "task": "TASK-REL-119",
  "mode": "public",
  "gateway": "https://friday-universe.duckdns.org",
  "started_at": "2026-11-29T09:58:51.156077+00:00",
  "finished_at": "2026-11-29T09:59:10.079157+00:00",
  "gateway_health": {
    "via": "GET /health",
    "status_code": 200,
    "latency_ms": 1568.69,
    "reachable": true,
    "detail": "healthy"
  },
  "agents": [
    {
      "agent": "friday",
      "started_at": "2026-11-29T09:58:51.156077+00:00",
      "health": {
        "via": "GET /friday/health",
        "status_code": 200,
        "latency_ms": 1285.81,
        "reachable": true,
        "body_status": "ok",
        "detail": null
      },
      "execute": {
        "via": "GET /friday/api/health",
        "status_code": 200,
        "latency_ms": 1030.91,
        "result_status": "SUCCESS",
        "body_status": "ok",
        "body_overall": "healthy",
        "content_receipt": "{\"agent\": \"FRIDAY\", \"canonical_name\": \"FRIDAY\", \"capabilities\": {\"memory_backend\": {\"checked_at\": \"2026-11-29T09:58:54.9"
      },
      "pass": true,
      "notes": []
    },
    {
      "agent": "inference",
      "started_at": "2026-11-29T09:58:51.156077+00:00",
      "health": {
        "via": "GET /inference/health",
        "status_code": 200,
        "latency_ms": 514.0,
        "reachable": true,
        "body_status": "healthy",
        "detail": null
      },
      "execute": {
        "via": "GET /inference/status",
        "status_code": 200,
        "latency_ms": 340.43,
        "result_status": "SUCCESS",
        "body_status": "operational",
        "body_overall": null,
        "content_receipt": "{\"active_specialists_count\": 19, \"advisory_only\": true, \"agents\": [\"Researcher\", \"Proposer\", \"Architect\", \"Coder\", \"Debu"
      },
      "pass": true,
      "notes": []
    },
    {
      "agent": "memora",
      "started_at": "2026-11-29T09:58:51.156077+00:00",
      "health": {
        "via": "GET /memora/health",
        "status_code": 200,
        "latency_ms": 44.7,
        "reachable": true,
        "body_status": "ok",
        "detail": null
      },
      "execute": {
        "via": "GET /memora/",
        "status_code": 200,
        "latency_ms": 66.12,
        "result_status": "SUCCESS",
        "body_status": "ok",
        "body_overall": null,
        "content_receipt": "{\"evidence_class\": \"process_liveness\", \"observed_at\": \"2026-11-29T09:58:56.009583+00:00\", \"service\": \"memora\", \"status\":"
      },
      "pass": true,
      "notes": []
    },
    {
      "agent": "stratex",
      "started_at": "2026-11-29T09:58:51.156077+00:00",
      "health": {
        "via": "GET /stratex/health",
        "status_code": 503,
        "latency_ms": 4110.63,
        "reachable": false,
        "body_status": null,
        "detail": "{\"capabilities\":{\"market_data\":{\"checked_at\":\"2026-11-29T09:58:56.487569Z\",\"detail\":\"MARKET_DATA_NOT_REPORTED\",\"evidence"
      },
      "execute": {
        "via": "GET /stratex/api/status",
        "status_code": 200,
        "latency_ms": 549.26,
        "result_status": "SUCCESS",
        "body_status": "ok",
        "body_overall": null,
        "content_receipt": "{\"alerts\": [], \"available_risk\": 10.0, \"bot_start_time\": \"2026-11-14T13:04:10.597277Z\", \"capability_reasons\": [], \"cash\""
      },
      "pass": false,
      "notes": []
    },
    {
      "agent": "futuris",
      "started_at": "2026-11-29T09:58:51.156077+00:00",
      "health": {
        "via": "GET /futuris/health",
        "status_code": 503,
        "latency_ms": 1507.56,
        "reachable": false,
        "body_status": null,
        "detail": "{\"status\":\"degraded\",\"service\":\"futuris\",\"agent\":\"futuris\",\"evidence_class\":\"capability_report\",\"observed_at\":\"2026-11-2"
      },
      "execute": {
        "via": "GET /futuris/status",
        "status_code": 200,
        "latency_ms": 2736.47,
        "result_status": "SUCCESS",
        "body_status": "healthy",
        "body_overall": null,
        "content_receipt": "{\"cache\": {\"evictions\": 0, \"expirations\": 0, \"hit_ratio\": 0.0, \"hits\": 0, \"max_size\": 2000, \"misses\": 0, \"size\": 0}, \"ci"
      },
      "pass": false,
      "notes": []
    },
    {
      "agent": "intelx",
      "started_at": "2026-11-29T09:58:51.156077+00:00",
      "health": {
        "via": "GET /intelx/health",
        "status_code": 503,
        "latency_ms": 2841.82,
        "reachable": false,
        "body_status": null,
        "detail": "{\"status\":\"degraded\",\"evidence_class\":\"capability_report\",\"observed_at\":\"2026-11-29T09:59:07.689398+00:00\",\"service\":\"in"
      },
      "execute": {
        "via": "GET /intelx/healthz",
        "status_code": 200,
        "latency_ms": 259.97,
        "result_status": "SUCCESS",
        "body_status": "ok",
        "body_overall": null,
        "content_receipt": "{\"database\": \"not_checked\", \"evidence_class\": \"process_liveness\", \"mock_mode\": false, \"observed_at\": \"2026-11-29T09:59:0"
      },
      "pass": false,
      "notes": []
    },
    {
      "agent": "forge",
      "started_at": "2026-11-29T09:58:51.156077+00:00",
      "health": {
        "via": "GET /forge/health",
        "status_code": 200,
        "latency_ms": 226.96,
        "reachable": true,
        "body_status": "ok",
        "detail": null
      },
      "execute": {
        "via": "GET /forge/status",
        "status_code": 200,
        "latency_ms": 465.47,
        "result_status": "SUCCESS",
        "body_status": "unhealthy",
        "body_overall": null,
        "content_receipt": "{\"ai_universe\": {\"healthy\": true, \"url\": \"http://127.0.0.1:8001\"}, \"alerts\": {\"alerts\": [], \"has_active_alerts\": false},"
      },
      "pass": true,
      "notes": []
    },
    {
      "agent": "sentinel",
      "started_at": "2026-11-29T09:58:51.156077+00:00",
      "health": {
        "via": "GET /sentinel/health",
        "status_code": 200,
        "latency_ms": 88.88,
        "reachable": true,
        "body_status": "ok",
        "detail": null
      },
      "execute": {
        "via": "GET /sentinel/status",
        "status_code": 200,
        "latency_ms": 111.62,
        "result_status": "SUCCESS",
        "body_status": "operational",
        "body_overall": null,
        "content_receipt": "{\"environment\": \"production\", \"errors_total\": 0, \"observed_at\": \"2026-11-29T09:59:08.821961+00:00\", \"requests_total\": 11"
      },
      "pass": true,
      "notes": []
    },
    {
      "agent": "cortex",
      "started_at": "2026-11-29T09:58:51.156077+00:00",
      "health": {
        "via": "GET /cortex/health",
        "status_code": 200,
        "latency_ms": 15.13,
        "reachable": true,
        "body_status": "healthy",
        "detail": null
      },
      "execute": {
        "via": "GET /cortex/status",
        "status_code": 200,
        "latency_ms": 69.83,
        "result_status": "SUCCESS",
        "body_status": "operational",
        "body_overall": null,
        "content_receipt": "{\"environment\": \"production\", \"evidence_class\": \"process_liveness\", \"observed_at\": \"2026-11-29T09:59:08.997254+00:00\", \""
      },
      "pass": true,
      "notes": []
    },
    {
      "agent": "vyralx",
      "started_at": "2026-11-29T09:58:51.156077+00:00",
      "health": {
        "via": "GET /vyralx/health",
        "status_code": 200,
        "latency_ms": 514.07,
        "reachable": true,
        "body_status": "ok",
        "detail": null
      },
      "execute": {
        "via": "GET /vyralx/",
        "status_code": 200,
        "latency_ms": 568.39,
        "result_status": "SUCCESS",
        "body_status": null,
        "body_overall": null,
        "content_receipt": "<!doctype html> <html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-sc"
      },
      "pass": true,
      "notes": []
    }
  ],
  "passed": 7,
  "failed": 3,
  "ok": false,
  "caveat": "Public mode: both legs hit each agent's own app through the public ingress, no key, no LLM call, no mutation. A 503 /degraded health fails that agent; a 200 whose body self-reports unhealthy stays visible in body_status."
}
```

— Muse TP12
