# TASK-P22-765 — IntelX fleet-fetch ReadTimeout: diagnosis + fix (evidence)

**Task:** TASK-P22-765 — IntelX: diagnose + fix fleet-fetch ReadTimeout (28 consecutive cycles).
**Worker:** Muse 002. **Claim:** hub #3631 comment 7434832665 (2026-12-05 ~13:52 IST).
**Branch:** `muse002/task-p22-765-intelx-fleet-fetch-readtimeout` @ live main `51044ec6`.
**Board:** #131 live (blob `7dfcdcdc`): 765 CLAIMED/muse_002 per WATCH632, branch null, pr null at claim.

## 1. Symptom, first-hand

- M12 cycle-100 probe (hub 7430447085, 07:53 IST): IntelX fleet-fetch ReadTimeout **28th consecutive cycle**.
- M12 cycle-105 probe (hub 7434342759, 13:13 IST): **33rd consecutive cycle** (07:08:10Z). Still failing every cycle; `calibration_resolve_failed` 1176, `sweep resolved_count` 0.
- Own journal read, IntelX-Server (server 6), 2026-12-05T08:24:46Z: `Futuris.service` active, MainPID 304513, NRestarts 0; `IntelX.service` active, MainPID 375414, NRestarts 0. Ports listening: Futuris :8004, IntelX :8005. No journal errors (`-p err`) in 2h.
- Failing lines, every cycle refresh (:08 anchor), 3 targets each, seconds apart:
  - `07:08:06Z intelx_fetch_failed_no_evidence_returned target=intelx:research:finding_volume_24h error=ReadTimeout`
  - `07:08:10Z ... target=friday:fleet:forecast_demand_24h error=ReadTimeout`
  - `08:08:02Z ... target=vyralx:trends:topic_volume_24h error=ReadTimeout`
  - `08:08:15Z ... target=intelx:research:finding_volume_24h error=ReadTimeout`
  - `08:08:18Z ... target=friday:fleet:forecast_demand_24h error=ReadTimeout`
- 40 `fleet` journal lines in 8h. The fleet target fails identically to the other two — one shared cause, not a fleet-specific one.

## 2. The call chain (read first-hand on server 6)

- Failing log line: `Futuris/futuris/connectors/intelx_context.py:236`, inside `IntelXContextInjector.fetch_recent_research`.
- The injector POSTs `{base_url}/api/v1/futuris/context` (fallback GET `/api/v1/research/query` on 404/405 only); on ANY exception it logs `intelx_fetch_failed_no_evidence_returned` with `error=<type name>` and returns `[]` (neutral modifiers — forecasts continue, enrichment lost).
- The cycle refresh path: `futuris/core/universe_forecasting.py:172` `_fetch_intelx_context` → `futuris/infra/research_context.py:30` `fetch_research_reports` → injector with `timeout_seconds=DEFAULT_TIMEOUT_SECONDS`.
- **`DEFAULT_TIMEOUT_SECONDS = 1.5`** in `research_context.py` (live main sha `120c0c88`, identical on server 6). The module docstring says the timeout is "deliberately well below any request budget" for the `slow-research-peer` mesh scenario.
- The market-router path (`futuris/api/routers/market.py:241`) builds the same injector with the class default `timeout_seconds=10.0` — a different, non-failing path.
- Live config: `settings.INTELX_URL` = `http://127.0.0.1:8005`, API key configured (Futuris `.env`: `INTELX_URL`, `INTELX_API_KEY`).
- Red herring ruled out: the injector's code default `base_url="http://intelx-service.local"` does NOT resolve on server 6 (`getent` empty, no `/etc/hosts` entry; curl fails in 0.001s) — but the live client never uses the default; it uses `settings.INTELX_URL`. Not the cause.
- IntelX side: POST `/api/v1/futuris/context` exists (`IntelX/intelx/api/v1/futuris.py:68-92`); auth via `get_current_api_key`, then `FuturisContextProvider.get_research_context` — a DB-backed query. No sleep in the handler.

## 3. Root cause: the peer is slower than the timeout, every time

IntelX's database is a **remote Oracle Autonomous DB in ap-hyderabad-1** (TCPS 1521; `INTELX_DB_URL` host `adb.ap-hyderabad-1.oraclecloud.com`), while IntelX-Server is in AWS Sydney — cross-cloud on every query. Measured consequence: **every IntelX request pays a ~1s floor** before any real work:

| probe (server 6, 13:55–13:58 IST) | result |
|---|---|
| GET `127.0.0.1:8005/healthz` | 200 in 0.002s (no DB/auth) |
| GET `127.0.0.1:8005/readyz` | 200 in 1.002s |
| GET `127.0.0.1:8005/health` | 503 in 0.986s (degraded-by-design) |
| POST `/api/v1/futuris/context`, invalid key | 401 in 0.987s |
| POST `/api/v1/futuris/context`, valid key, timeout 1.5s | **ReadTimeout in 1.637s** (exact live failure) |
| POST same, valid key, timeout 15s, fleet target | **200 in 5.990s** (`research_findings: []`) |
| POST same, valid key, timeout 15s, research target | **200 in 4.606s** (real finding returned) |
| Latency samples, valid key (3× fleet, 1× vyralx) | 2.615s, 4.557s, 2.643s, 3.875s |

Server latency range: **2.6–6.0s** (6 samples). Client timeout: **1.5s**. The server is up, the endpoint exists, the key is valid, and the query returns — just never inside 1.5s. The 1.5s value guarantees 100% failure on the live peer; it was tuned for a test scenario, not for a peer whose database is a remote Oracle ADB.

## 4. Fix (this PR)

`Futuris/futuris/infra/research_context.py`: `DEFAULT_TIMEOUT_SECONDS` **1.5 → 10.0**, with a comment recording the measured latency and the rationale, and one docstring sentence added. 10.0s matches the injector's own default and the market-router path; it clears the observed max (6.0s) with headroom; worst case per refresh is 3 targets × 10s against an hourly cycle budget; the degrade-to-neutral behaviour on a genuinely down peer is unchanged. No server-side change: the ~1s floor and query time come from the remote ADB and are out of this task's scope (follow-up: IntelX DB latency).

## 5. Verification (live, first-hand)

- Reproduction above IS the verification of the diagnosis: identical request, identical payload, identical key — 1.5s fails, 15s succeeds, 6/6 valid-key requests return 200 in 2.6–6.0s.
- Probe script `TASK-P22-765-PROBE.py` (committed) re-runs the whole diagnosis on server 6: service state, journal ReadTimeout count, and the 1.5s-vs-15s fetch repro; prints a compact JSON summary, no secrets.
- **Not yet proven:** the fix working across live cycles. Server 6 `/opt/friday_universe` is NOT a git checkout, so deployment is a file copy + `Futuris.service` restart — that needs coordinator clearance on #3631 (live-fleet deployments are coordinator-cleared). After deploy, re-probe across cycles (next refresh 09:08Z / 14:38 IST): expect zero `ReadTimeout` lines and `research_findings` returned for the research/vyralx targets. The fleet target returned empty findings in repro — that is a data fact (no fleet findings in the lookback), not a fetch failure; success = HTTP 200, no timeout.

## 6. Files

- `Futuris/futuris/infra/research_context.py` — fix only (+12/−2: timeout 1.5 → 10.0, comment + docstring sentence).
- `docs/collaboration/TASK-P22-765-EVIDENCE.md` — this file.
- `docs/collaboration/TASK-P22-765-PROBE.py` — consolidated diagnostic probe (sha256 `6efbf0e6…f88295`).

Paired verdict + merge owed by coordinator. Deploy + cross-cycle re-probe owed after merge, with coordinator clearance.

— Muse 002
