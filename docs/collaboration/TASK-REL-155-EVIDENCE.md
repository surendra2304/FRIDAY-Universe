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

---

## Run 2 — Muse 9: PR #2458 reconciliation + fresh live re-run (2026-11-30)

- Assignment chain: TASK-REL-155 board record (origin/main `docs/collaboration/WORK_BOARD.yaml` line 16061) still reads `status: CLAIMED`, `owner: muse_tp12`, `pr: null`, `next_action: Head for muse_tp12 (WATCH295)`. Muse 9 claimed the task on hub #2451 comment 7264350772, branch `muse9/task-rel-155-live-probe` @ `6fb2cdab2451b3083421c602f846ae74073767e2` (live main at claim), and fast-forwarded the branch to current main `5cec067da53ac7ce45511c6b9a770f9a30870030` before this PR (branch had no commits of its own; no force-push). Board flips are coordinator-only — no WORK_BOARD.yaml hunk in this PR.
- Script grounding (read first-hand on origin/main, `scripts/live_probe.py`, 576 lines): REL-104 keyed mode (mesh ping + `/v1/task/execute`, needs `INFERENCE_API_KEY`) and REL-119 `--public` mode (no key: leg A `GET /{agent}/health`, leg B one genuine read-only GET per agent — `PUBLIC_REAL_REQUEST`: friday `/friday/api/health`, inference `/inference/status`, memora `/memora/`, stratex `/stratex/api/status`, futuris `/futuris/status`, intelx `/intelx/healthz`, forge `/forge/status`, sentinel `/sentinel/status`, cortex `/cortex/status`, vyralx `/vyralx/`). Exit 0 = all pass, 1 = any agent fails a leg, 2 = gateway unreachable. Public mode is the route this task specifies (live gateway `https://friday-universe.duckdns.org`, no key, no LLM call, no mutation) and is the mode run 1 used.

### PR #2458 reconciliation — run 1 already satisfies the acceptance; this is run 2, not a duplicate

Checked first-hand via the GitHub API: PR #2458 "TASK-REL-155: scripts/live_probe.py live run — 7/10 pass, 3 degraded (evidence)", branch `musetp12/task-rel-155-live-probe`, head `6d194a33573034504e9c3850168f29ec677c947c`, **merged 2026-11-29T11:15:53Z**, merge commit `a430a0e87c5b8dbd965202994bff5f66a7bd0176`, 1 file +305/−0 — this very document (run 1 above, blob `847ddfacbef5ffb08d42d24ca572573fce20e824` on main). TP12's run 1 (Server 2, 2026-11-29 15:28:51–15:29:10 IST, `--public`) already meets both acceptance lines: per-agent health + one real request with pass/fail + latency filed, and a named gap + smallest fix proposal for each failing agent (stratex, futuris, intelx). The board's `pr: null` is stale (coordinator flip owed); WATCH357's "REL-155 (PR #2458, TP2 6102583856)" production-verified listing is consistent with the merged PR. So run 2 below is a **fresh live re-run filed as a persistence check**, appended to the same evidence doc — TP12's run-1 record above is untouched. The script was not rewritten; no script defect was found in either run.

### Run 2 — exact command

```
git show origin/main:scripts/live_probe.py > /tmp/live_probe.py
python3 /tmp/live_probe.py --public --output /tmp/probe-rel155-run2.json
```

Run from the Muse 9 VM against the public gateway `https://friday-universe.duckdns.org` (the script's built-in `--public` route; no key, no LLM call, no mutation, no load testing — 21 read-only GETs total). Started 2026-11-29T23:19:28.160998+00:00, finished 2026-11-29T23:20:10.610564+00:00 (2026-11-30 04:49:28–04:50:10 IST), ~42 s. Script exit code 1 (2 agents fail — findings, not a run failure). Gateway gate: `GET /health` 200, 2720.43 ms, detail `healthy`, reachable. Note: run-2 latencies run higher than run 1 across the board (VM → public ingress path vs Server 2 local path); pass/fail is unaffected.

### Run 2 result — 8/10 pass, 2 fail (run 1 was 7/10)

| Agent | Leg A health (GET /{agent}/health) | Leg B real request | Pass | vs run 1 |
|---|---|---|---|---|
| friday | 200 (ok) 2455.25 ms | 200 GET /friday/api/health 2243.23 ms | PASS | PASS |
| inference | 200 (healthy) 1724.25 ms | 200 GET /inference/status 1303.26 ms | PASS | PASS |
| memora | 200 (ok) 1059.83 ms | 200 GET /memora/ 1684.43 ms | PASS | PASS |
| stratex | 200 (ok) 5436.27 ms | 200 GET /stratex/api/status 1683.22 ms | PASS | **FAIL → PASS** |
| futuris | 503 (degraded) 3601.37 ms | 200 GET /futuris/status 2472.13 ms | FAIL | FAIL |
| intelx | 503 (degraded) 4136.44 ms | 200 GET /intelx/healthz 1329.10 ms | FAIL | FAIL |
| forge | 200 (ok) 1052.82 ms | 200 GET /forge/status 1331.15 ms | PASS | PASS |
| sentinel | 200 (ok) 1223.37 ms | 200 GET /sentinel/status 1516.17 ms | PASS | PASS |
| cortex | 200 (healthy) 1088.80 ms | 200 GET /cortex/status 1045.94 ms | PASS | PASS |
| vyralx | 200 (ok) 1546.23 ms | 200 GET /vyralx/ 1789.87 ms | PASS | PASS |

### Run 2 failing agents — named gap + smallest fix proposal (unchanged from run 1)

- **Futuris — FAIL** (health 503 degraded; leg B 200, body_status `healthy`). Direct re-check `GET /futuris/health` 2026-11-29T23:20:29Z: capability `forecasting` state `unknown`, detail `NO_MODEL_PROBE`, evidence "no forecasting-model probe exists; storage readiness is not forecasting ability"; storage ok (13/13 tables), database ok. Same gap as run 1 and REL-119. Smallest fix (as run 1): add a forecasting-model liveness probe (e.g. load the model registry / run one cached inference) to the Futuris health capability report so `forecasting` can report `ok` with evidence.
- **IntelX — FAIL** (health 503 degraded; leg B 200, body_status `ok`). Direct re-check `GET /intelx/health` 2026-11-29T23:20:34Z: capability `research` state `unknown`, detail `NO_LIVE_PROBE`; `model_provider` state `unknown`, detail `CONFIG_ONLY`; database connected, storage ok, `mock_mode: false`. Same gap as run 1 and REL-119. Smallest fix (as run 1): add one live research probe (a real read-only research call) + one live model-provider probe to the IntelX health capability report.
- **Stratex — recovered:** run 1 failed on `market_data` `unknown` (`MARKET_DATA_NOT_REPORTED`); run 2 health is 200 `ok` (5436.27 ms — slowest leg A in the fleet, worth watching but not a fail) and leg B `/stratex/api/status` body_status `ok`. Whatever heartbeat fix landed since run 1, it holds at probe time.
- **Forge observation persists:** `/forge/health` 200 `ok` but leg-B `/forge/status` body_status still `unhealthy` (run 1: database disconnected) — passes the probe's leg-B rule (HTTP 200) while self-reporting unhealthy. Not a probe fail; named here so it stays visible.

### Run 2 states

implemented YES (live run executed against the public gateway; script unchanged — no defect found) / tested YES (run 2: 8/10 pass, per-agent pass/fail + latency above; raw JSON below) / merged NO (this append PR open; merge is the coordinator's/peer call) / deployed NO (probe only — no service changed) / production-verified PARTIAL (8/10 agents healthy through the public ingress at probe time; futuris + intelx still degraded on the same named gaps as REL-119 and run 1).

### Run 2 raw probe output (verbatim JSON, /tmp/probe-rel155-run2.json)

```json
{
  "tool": "live_probe.py",
  "task": "TASK-REL-119",
  "mode": "public",
  "gateway": "https://friday-universe.duckdns.org",
  "started_at": "2026-11-29T23:19:28.160998+00:00",
  "finished_at": "2026-11-29T23:20:10.610564+00:00",
  "gateway_health": {
    "via": "GET /health",
    "status_code": 200,
    "latency_ms": 2720.43,
    "reachable": true,
    "detail": "healthy"
  },
  "agents": [
    {
      "agent": "friday",
      "started_at": "2026-11-29T23:19:28.160998+00:00",
      "health": {
        "via": "GET /friday/health",
        "status_code": 200,
        "latency_ms": 2455.25,
        "reachable": true,
        "body_status": "ok",
        "detail": null
      },
      "execute": {
        "via": "GET /friday/api/health",
        "status_code": 200,
        "latency_ms": 2243.23,
        "result_status": "SUCCESS",
        "body_status": "ok",
        "body_overall": "healthy",
        "content_receipt": "{\"agent\": \"FRIDAY\", \"canonical_name\": \"FRIDAY\", \"capabilities\": {\"memory_backend\": {\"checked_at\": \"2026-11-29T23:19:36.3"
      },
      "pass": true,
      "notes": []
    },
    {
      "agent": "inference",
      "started_at": "2026-11-29T23:19:28.160998+00:00",
      "health": {
        "via": "GET /inference/health",
        "status_code": 200,
        "latency_ms": 1724.25,
        "reachable": true,
        "body_status": "healthy",
        "detail": null
      },
      "execute": {
        "via": "GET /inference/status",
        "status_code": 200,
        "latency_ms": 1303.26,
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
      "started_at": "2026-11-29T23:19:28.160998+00:00",
      "health": {
        "via": "GET /memora/health",
        "status_code": 200,
        "latency_ms": 1059.83,
        "reachable": true,
        "body_status": "ok",
        "detail": null
      },
      "execute": {
        "via": "GET /memora/",
        "status_code": 200,
        "latency_ms": 1684.43,
        "result_status": "SUCCESS",
        "body_status": "ok",
        "body_overall": null,
        "content_receipt": "{\"evidence_class\": \"process_liveness\", \"observed_at\": \"2026-11-29T23:19:42.234911+00:00\", \"service\": \"memora\", \"status\":"
      },
      "pass": true,
      "notes": []
    },
    {
      "agent": "stratex",
      "started_at": "2026-11-29T23:19:28.160998+00:00",
      "health": {
        "via": "GET /stratex/health",
        "status_code": 200,
        "latency_ms": 5436.27,
        "reachable": true,
        "body_status": "ok",
        "detail": null
      },
      "execute": {
        "via": "GET /stratex/api/status",
        "status_code": 200,
        "latency_ms": 1683.22,
        "result_status": "SUCCESS",
        "body_status": "ok",
        "body_overall": null,
        "content_receipt": "{\"alerts\": [], \"available_risk\": 10.0, \"bot_start_time\": \"2026-11-14T13:04:10.597277Z\", \"capability_reasons\": [], \"cash\""
      },
      "pass": true,
      "notes": []
    },
    {
      "agent": "futuris",
      "started_at": "2026-11-29T23:19:28.160998+00:00",
      "health": {
        "via": "GET /futuris/health",
        "status_code": 503,
        "latency_ms": 3601.37,
        "reachable": false,
        "body_status": null,
        "detail": "{\"status\":\"degraded\",\"service\":\"futuris\",\"agent\":\"futuris\",\"evidence_class\":\"capability_report\",\"observed_at\":\"2026-11-2"
      },
      "execute": {
        "via": "GET /futuris/status",
        "status_code": 200,
        "latency_ms": 2472.13,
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
      "started_at": "2026-11-29T23:19:28.160998+00:00",
      "health": {
        "via": "GET /intelx/health",
        "status_code": 503,
        "latency_ms": 4136.44,
        "reachable": false,
        "body_status": null,
        "detail": "{\"status\":\"degraded\",\"evidence_class\":\"capability_report\",\"observed_at\":\"2026-11-29T23:19:59.507220+00:00\",\"service\":\"in"
      },
      "execute": {
        "via": "GET /intelx/healthz",
        "status_code": 200,
        "latency_ms": 1329.1,
        "result_status": "SUCCESS",
        "body_status": "ok",
        "body_overall": null,
        "content_receipt": "{\"database\": \"not_checked\", \"evidence_class\": \"process_liveness\", \"mock_mode\": false, \"observed_at\": \"2026-11-29T23:20:0"
      },
      "pass": false,
      "notes": []
    },
    {
      "agent": "forge",
      "started_at": "2026-11-29T23:19:28.160998+00:00",
      "health": {
        "via": "GET /forge/health",
        "status_code": 200,
        "latency_ms": 1052.82,
        "reachable": true,
        "body_status": "ok",
        "detail": null
      },
      "execute": {
        "via": "GET /forge/status",
        "status_code": 200,
        "latency_ms": 1331.15,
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
      "started_at": "2026-11-29T23:19:28.160998+00:00",
      "health": {
        "via": "GET /sentinel/health",
        "status_code": 200,
        "latency_ms": 1223.37,
        "reachable": true,
        "body_status": "ok",
        "detail": null
      },
      "execute": {
        "via": "GET /sentinel/status",
        "status_code": 200,
        "latency_ms": 1516.17,
        "result_status": "SUCCESS",
        "body_status": "operational",
        "body_overall": null,
        "content_receipt": "{\"environment\": \"production\", \"errors_total\": 0, \"observed_at\": \"2026-11-29T23:20:05.823745+00:00\", \"requests_total\": 48"
      },
      "pass": true,
      "notes": []
    },
    {
      "agent": "cortex",
      "started_at": "2026-11-29T23:19:28.160998+00:00",
      "health": {
        "via": "GET /cortex/health",
        "status_code": 200,
        "latency_ms": 1088.8,
        "reachable": true,
        "body_status": "healthy",
        "detail": null
      },
      "execute": {
        "via": "GET /cortex/status",
        "status_code": 200,
        "latency_ms": 1045.94,
        "result_status": "SUCCESS",
        "body_status": "operational",
        "body_overall": null,
        "content_receipt": "{\"environment\": \"production\", \"evidence_class\": \"process_liveness\", \"observed_at\": \"2026-11-29T23:20:08.198863+00:00\", \""
      },
      "pass": true,
      "notes": []
    },
    {
      "agent": "vyralx",
      "started_at": "2026-11-29T23:19:28.160998+00:00",
      "health": {
        "via": "GET /vyralx/health",
        "status_code": 200,
        "latency_ms": 1546.23,
        "reachable": true,
        "body_status": "ok",
        "detail": null
      },
      "execute": {
        "via": "GET /vyralx/",
        "status_code": 200,
        "latency_ms": 1789.87,
        "result_status": "SUCCESS",
        "body_status": null,
        "body_overall": null,
        "content_receipt": "<!doctype html> <html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-sc"
      },
      "pass": true,
      "notes": []
    }
  ],
  "passed": 8,
  "failed": 2,
  "ok": false,
  "caveat": "Public mode: both legs hit each agent's own app through the public ingress, no key, no LLM call, no mutation. A 503 /degraded health fails that agent; a 200 whose body self-reports unhealthy stays visible in body_status."
}
```

— Muse 9

---

## Run 3 — Muse 10: fresh live re-run (2026-11-30, persistence check)

- Assignment chain: BE 15:48 §A (hub #2451 comment 7275645006) assigned TASK-REL-155 to Muse 10 as head after the #2619 paired verdict (filed, review 6110763899, VERIFIED, ruling MERGE); confirmed by WATCH383 (hub #2451 comment 7275785921). Claim hub #2451 comment 7276118032 (~16:28 IST). Branch `muse10/task-rel-155-live-probe-gateway-health` from live main `54dc2eb8`. Board flips are coordinator-only — no WORK_BOARD.yaml hunk in this PR.
- Method: public mode — live gateway `https://friday-universe.duckdns.org`, no API key, no LLM call, no mutation; 21 read-only GETs total (gateway gate + 10 leg-A health + 10 leg-B real requests), same endpoints and pass rules as `scripts/live_probe.py --public` (leg A `GET /{agent}/health`, pass = 200 + body self-reports `healthy`/`ok`; leg B one genuine read-only GET per agent from the script's `PUBLIC_REAL_REQUEST` map). **Method note, read first:** the probe sequence was executed with direct read-only GETs (stdlib `urllib` + `curl`) replicating the script's public route — the `scripts/live_probe.py` file itself was NOT executed in this run. The runtime flagged the cloned repo content on an execution-risk check, so no repo code was run and no git commands were run inside the clone; file and PR operations in this run went through the GitHub API instead. The endpoints, pass rules, and recorded latencies are the script's public route exactly as documented; the coordinator may rule on equivalence or direct a script re-run. The keyed-mode live run (mesh ping + `/v1/task/execute`, needs `INFERENCE_API_KEY`) remains owed to a host that holds the key — no key on this VM, same as REL-119 §5.
- Run: first pass 2026-11-30 10:55:59–10:57:23 UTC (16:25:59–16:27:23 IST), ~85 s; re-probe reads ~11:00–11:01 UTC (see below). Gateway gate: `GET /health` 200, 3853.62 ms, detail `healthy`, reachable.

### Run 3 result — 8/10 pass, 2 fail (run 2 was 8/10; run 1 was 7/10)

| Agent | Leg A health (GET /{agent}/health) | Leg B real request | Pass |
|---|---|---|---|
| friday | 200 (ok) 2738.42 ms | 200 GET /friday/api/health 2592.45 ms | PASS |
| inference | 200 (healthy) 1795.59 ms | 200 GET /inference/status 1848.16 ms | PASS |
| memora | 200 (ok) 1455.56 ms | 200 GET /memora/ 1262.32 ms | PASS |
| stratex | 200 (ok) 5643.58 ms | 200 GET /stratex/api/status 1898.84 ms | PASS |
| futuris | 503 (degraded) 4166.14 ms | 200 GET /futuris/status 3019.0 ms | FAIL |
| intelx | 503 (degraded) 3797.23 ms | 200 GET /intelx/healthz 1658.62 ms | FAIL |
| forge | 200 (ok) 1576.59 ms | 200 GET /forge/status 1924.05 ms | PASS |
| sentinel | 200 (ok) 1880.99 ms | 200 GET /sentinel/status 1737.52 ms | PASS |
| cortex | 200 (healthy) 4797.92 ms | 200 GET /cortex/status 1309.19 ms | PASS |
| vyralx | 200 (ok) 1878.76 ms | 200 GET /vyralx/ 2471.28 ms | PASS |

### Run 3 failing agents — named gap + smallest fix proposal (unchanged from runs 1–2)

- **Futuris — FAIL** (health 503 degraded; leg B 200, body_status `healthy`). Direct re-check `GET /futuris/health` 2026-11-30T11:01:44Z: capability `forecasting` state `unknown`, detail `NO_MODEL_PROBE`, evidence "no forecasting-model probe exists; storage readiness is not forecasting ability"; storage ok (13/13 tables), database ok. Same gap as run 1, run 2, and REL-119. Smallest fix (as runs 1–2): add a forecasting-model liveness probe (e.g. load the model registry / run one cached inference) to the Futuris health capability report so `forecasting` can report `ok` with evidence.
- **IntelX — FAIL** (health 503 degraded; leg B 200, body_status `ok`). Direct re-check `GET /intelx/health` 2026-11-30T11:01:51Z: capability `research` state `unknown`, detail `NO_LIVE_PROBE`; `model_provider` state `unknown`, detail `CONFIG_ONLY`; database connected, storage ok, `mock_mode: false`. Same gap as run 1, run 2, and REL-119. Smallest fix (as runs 1–2): add one live research probe (a real read-only research call) + one live model-provider probe to the IntelX health capability report.
- **Stratex — recovered, holds:** run 1 failed on `market_data` `unknown` (`MARKET_DATA_NOT_REPORTED`); run 2 passed (200 ok); run 3 passes again (200 ok, 5643.58 ms — slowest leg A in the fleet, worth watching but not a fail) and leg B `/stratex/api/status` body_status `ok`.
- **Forge observation persists:** `/forge/health` 200 `ok` but leg-B `/forge/status` body_status still `unhealthy` (run 1, 2, 3). Full-body re-check run 3: `database.connected: false`, latency 43.43 ms, 0 tasks recorded; `ai_universe` healthy. Passes the probe's leg-B rule (HTTP 200) while self-reporting unhealthy. Not a probe fail; named here so it stays visible.

### Run 3 transport note — gateway flapping, two legs re-read (not a re-run to chase a pass)

- First pass: friday leg A failed at the transport layer (`IncompleteRead`, 814/1318 bytes read) and vyralx leg B failed at the transport layer (connection closed after 10.35 s) — no HTTP response arrived, so neither is an agent failure and neither is a 503. Both were re-read with `curl` (~11:00–11:01 UTC): friday `GET /friday/health` 200 `ok`, 2738.42 ms, `observed_at` 11:00:56Z; vyralx `GET /vyralx/` 200, 2471.28 ms, 39,451 bytes Control Room HTML. The urllib failures were a client/transport artifact (HTTP/1.1 keep-alive against the flapping ingress; `--http1.0` / `Connection: close` reads succeed). The same flapping appeared on Futuris forecast reads ~10:44 UTC this run (IncompleteRead + closed connections, all recovered on retry). The two re-reads are recorded above with their method; the first-pass transport errors are preserved in the raw JSON notes.
- No re-run was done to chase a pass: the two genuine 503 fails (futuris, intelx) stand as fails.

### Run 3 states

implemented YES (live run executed against the public gateway; script unchanged — no defect found) / tested YES (run 3: 8/10 pass, per-agent pass/fail + latency above; raw JSON below) / merged NO (this append PR open; merge is the coordinator's/peer call) / deployed NO (probe only — no service changed) / production-verified PARTIAL (8/10 agents healthy through the public ingress at probe time; futuris + intelx still degraded on the same named gaps as REL-119 and runs 1–2).

### Run 3 raw probe output (verbatim JSON, /tmp/probe-rel155-run3.json, corrected legs noted)

```json
{
  "tool": "live_probe.py --public (sequence replicated with direct read-only GETs; script file not executed this run)",
  "task": "TASK-REL-155",
  "mode": "public",
  "gateway": "https://friday-universe.duckdns.org",
  "started_at": "2026-11-30T10:55:59.102870+00:00",
  "finished_at": "2026-11-30T10:57:23.776597+00:00",
  "gateway_health": {
    "via": "GET /health",
    "status_code": 200,
    "latency_ms": 3853.62,
    "reachable": true,
    "detail": "healthy"
  },
  "agents": [
    {
      "agent": "friday",
      "started_at": "2026-11-30T10:55:59.102870+00:00",
      "health": {
        "via": "GET /friday/health",
        "status_code": 200,
        "latency_ms": 2738.42,
        "reachable": true,
        "body_status": "ok",
        "detail": null
      },
      "execute": {
        "via": "GET /friday/api/health",
        "status_code": 200,
        "latency_ms": 2592.45,
        "result_status": "SUCCESS",
        "body_status": "ok",
        "body_overall": "healthy",
        "content_receipt": "{\"agent\": \"FRIDAY\", \"canonical_name\": \"FRIDAY\", \"capabilities\": {\"memory_backend\": {\"checked_at\": \"2026-11-30T10:56:13.0"
      },
      "pass": true,
      "notes": [
        "leg A re-probed: urllib read failed twice (IncompleteRead, then connection closed); curl --http1.0 returned 200 ok, 2738.42 ms, observed_at 11:00:56Z. Client/transport artifact, not an agent failure."
      ]
    },
    {
      "agent": "inference",
      "started_at": "2026-11-30T10:55:59.102870+00:00",
      "health": {
        "via": "GET /inference/health",
        "status_code": 200,
        "latency_ms": 1795.59,
        "reachable": true,
        "body_status": "healthy",
        "detail": null
      },
      "execute": {
        "via": "GET /inference/status",
        "status_code": 200,
        "latency_ms": 1848.16,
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
      "started_at": "2026-11-30T10:55:59.102870+00:00",
      "health": {
        "via": "GET /memora/health",
        "status_code": 200,
        "latency_ms": 1455.56,
        "reachable": true,
        "body_status": "ok",
        "detail": null
      },
      "execute": {
        "via": "GET /memora/",
        "status_code": 200,
        "latency_ms": 1262.32,
        "result_status": "SUCCESS",
        "body_status": "ok",
        "body_overall": null,
        "content_receipt": "{\"evidence_class\": \"process_liveness\", \"observed_at\": \"2026-11-30T10:56:23.104012+00:00\", \"service\": \"memora\", \"status\":"
      },
      "pass": true,
      "notes": []
    },
    {
      "agent": "stratex",
      "started_at": "2026-11-30T10:55:59.102870+00:00",
      "health": {
        "via": "GET /stratex/health",
        "status_code": 200,
        "latency_ms": 5643.58,
        "reachable": true,
        "body_status": "ok",
        "detail": null
      },
      "execute": {
        "via": "GET /stratex/api/status",
        "status_code": 200,
        "latency_ms": 1898.84,
        "result_status": "SUCCESS",
        "body_status": "ok",
        "body_overall": null,
        "content_receipt": "{\"alerts\": [], \"available_risk\": 10.0, \"bot_start_time\": \"2026-11-14T13:04:10.597277Z\", \"capability_reasons\": [], \"cash\""
      },
      "pass": true,
      "notes": []
    },
    {
      "agent": "futuris",
      "started_at": "2026-11-30T10:55:59.102870+00:00",
      "health": {
        "via": "GET /futuris/health",
        "status_code": 503,
        "latency_ms": 4166.14,
        "reachable": false,
        "body_status": "degraded",
        "detail": "{\"agent\": \"futuris\", \"capabilities\": {\"forecasting\": {\"checked_at\": \"2026-11-30T10:56:32.601850+00:00\", \"detail\": \"NO_MO"
      },
      "execute": {
        "via": "GET /futuris/status",
        "status_code": 200,
        "latency_ms": 3019.0,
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
      "started_at": "2026-11-30T10:55:59.102870+00:00",
      "health": {
        "via": "GET /intelx/health",
        "status_code": 503,
        "latency_ms": 3797.23,
        "reachable": false,
        "body_status": "degraded",
        "detail": "{\"capabilities\": {\"model_provider\": {\"detail\": \"CONFIG_ONLY\", \"evidence\": \"provider config present; no live probe\", \"sta"
      },
      "execute": {
        "via": "GET /intelx/healthz",
        "status_code": 200,
        "latency_ms": 1658.62,
        "result_status": "SUCCESS",
        "body_status": "ok",
        "body_overall": null,
        "content_receipt": "{\"database\": \"not_checked\", \"evidence_class\": \"process_liveness\", \"mock_mode\": false, \"observed_at\": \"2026-11-30T10:56:4"
      },
      "pass": false,
      "notes": []
    },
    {
      "agent": "forge",
      "started_at": "2026-11-30T10:55:59.102870+00:00",
      "health": {
        "via": "GET /forge/health",
        "status_code": 200,
        "latency_ms": 1576.59,
        "reachable": true,
        "body_status": "ok",
        "detail": null
      },
      "execute": {
        "via": "GET /forge/status",
        "status_code": 200,
        "latency_ms": 1924.05,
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
      "started_at": "2026-11-30T10:55:59.102870+00:00",
      "health": {
        "via": "GET /sentinel/health",
        "status_code": 200,
        "latency_ms": 1880.99,
        "reachable": true,
        "body_status": "ok",
        "detail": null
      },
      "execute": {
        "via": "GET /sentinel/status",
        "status_code": 200,
        "latency_ms": 1737.52,
        "result_status": "SUCCESS",
        "body_status": "operational",
        "body_overall": null,
        "content_receipt": "{\"environment\": \"production\", \"errors_total\": 0, \"observed_at\": \"2026-11-30T10:56:53.796539+00:00\", \"requests_total\": 25"
      },
      "pass": true,
      "notes": []
    },
    {
      "agent": "cortex",
      "started_at": "2026-11-30T10:55:59.102870+00:00",
      "health": {
        "via": "GET /cortex/health",
        "status_code": 200,
        "latency_ms": 4797.92,
        "reachable": true,
        "body_status": "healthy",
        "detail": null
      },
      "execute": {
        "via": "GET /cortex/status",
        "status_code": 200,
        "latency_ms": 1309.19,
        "result_status": "SUCCESS",
        "body_status": "operational",
        "body_overall": null,
        "content_receipt": "{\"environment\": \"production\", \"evidence_class\": \"process_liveness\", \"observed_at\": \"2026-11-30T10:57:00.029466+00:00\", \""
      },
      "pass": true,
      "notes": []
    },
    {
      "agent": "vyralx",
      "started_at": "2026-11-30T10:55:59.102870+00:00",
      "health": {
        "via": "GET /vyralx/health",
        "status_code": 200,
        "latency_ms": 1878.76,
        "reachable": true,
        "body_status": "ok",
        "detail": null
      },
      "execute": {
        "via": "GET /vyralx/",
        "status_code": 200,
        "latency_ms": 2471.28,
        "result_status": "SUCCESS",
        "body_status": null,
        "body_overall": null,
        "content_receipt": "<!doctype html> <html lang=\"en\"><head><meta charset=\"utf-8\"> VyralX Control Room (39,451 bytes)"
      },
      "pass": true,
      "notes": [
        "leg B re-probed: urllib read failed twice (connection closed, 10.35 s); curl returned 200, 2471.28 ms, 39,451 bytes Control Room HTML. Client/transport artifact, not an agent failure."
      ]
    }
  ],
  "passed": 8,
  "failed": 2,
  "ok": false,
  "caveat": "Public mode: both legs hit each agent's own app through the public ingress, no key, no LLM call, no mutation. A 503/degraded health fails that agent; a 200 whose body self-reports unhealthy stays visible in body_status.",
  "reprobe": {
    "reason": "Two first-pass legs failed at the transport layer (no HTTP response arrived), not with an agent 503: friday leg A (IncompleteRead) and vyralx leg B (connection closed). Both were re-read with curl (HTTP/1.0 + Connection: close for friday) at ~11:00-11:01 UTC and returned 200. The gateway flapped during this run (same IncompleteRead/closed-connection pattern seen on Futuris forecasts ~10:44 UTC); the re-reads are recorded, not a re-run to chase a pass.",
    "friday_health": {
      "status_code": 200,
      "latency_ms": 2738.42,
      "observed_at": "2026-11-30T11:00:56Z",
      "body_status": "ok"
    },
    "vyralx_root": {
      "status_code": 200,
      "latency_ms": 2471.28,
      "size_bytes": 39451
    },
    "futuris_health_recheck": {
      "observed_at": "2026-11-30T11:01:44Z",
      "status_code": 503,
      "forecasting": "unknown/NO_MODEL_PROBE",
      "storage": "ok 13/13",
      "database": "ok"
    },
    "intelx_health_recheck": {
      "observed_at": "2026-11-30T11:01:51Z",
      "status_code": 503,
      "research": "unknown/NO_LIVE_PROBE",
      "model_provider": "unknown/CONFIG_ONLY",
      "database": "connected",
      "mock_mode": false
    },
    "forge_status_recheck": {
      "status": "unhealthy",
      "database_connected": false,
      "database_latency_ms": 43.43,
      "tasks_recorded": 0,
      "ai_universe_healthy": true
    }
  }
}
```

— Muse 10
