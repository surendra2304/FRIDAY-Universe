# TASK-REL-130 — Reliability: live_probe.py live run — per-agent gateway health + one real request, output filed as evidence (REL-104 follow-up)

**Task:** TASK-REL-130 (P2) — "Reliability: live_probe.py live run - per-agent gateway health + one real request, output filed as evidence (REL-104 follow-up)".
**Worker:** Muse 17. **Claim:** hub #2045 comment 7239307126, 2026-11-28 ~18:10 IST, on assignment WATCH270 §C (hub 7238696632) — M17 ← REL-130 (REL-126 released as duplicate of REL-107).
**Branch:** `muse17/task-rel-130-live-probe`, created from main `f26b062e`.
**Acceptance:** run the merged `scripts/live_probe.py` against the live gateway — one command per agent (health endpoint + one real request); per-agent pass/fail + latency filed as this doc.

## Run

- **Mode:** `--public` (no key, no LLM call, no mutation — both legs hit each agent's own app through the public ingress). This is the board's live-proof route: live gateway `https://friday-universe.duckdns.org` + one real request per agent.
- **Script:** `scripts/live_probe.py` as on live main (22,731 bytes, fetched first-hand this run). Keyed (mesh-ping) mode NOT run: it needs the Inference API key, and the board's route for this task is the public gateway.
- **Command:** `python3 scripts/live_probe.py --public --output <probe.json>` (run from this VM; script fetched from main, not edited).
- **Window:** started 2026-11-28T12:36:19Z, finished 2026-11-28T12:37:07Z (18:06:19–18:07:07 IST). Duration ~48 s.
- **Result:** **7 passed / 3 failed, `ok: false`, exit 1** (script returns 1 when any agent fails a leg). Gateway itself healthy.
- **Gateway health:** `GET /health` → 200 healthy, 3301.87 ms.

## Per-agent results

| Agent | Leg A — health (`GET /{agent}/health`) | Leg B — one real request | Pass |
|---|---|---|---|
| friday | 200, body `ok`, 10574.46 ms | `GET /friday/api/health` → 200, body `ok` / overall `healthy`, 2192.04 ms | PASS |
| inference | 200, body `healthy`, 1955.76 ms | `GET /inference/status` → 200, body `operational`, 1179.75 ms | PASS |
| memora | 200, body `ok`, 1015.40 ms | `GET /memora/` → 200, body `ok`, 1697.46 ms | PASS |
| stratex | **503**, 4978.61 ms (detail: `market_data` / `MARKET_DATA_NOT_REPORTED`) | `GET /stratex/api/status` → 200, body `ok`, 1540.15 ms | **FAIL** |
| futuris | **503**, 3502.74 ms (body `degraded`) | `GET /futuris/status` → 200, body `healthy`, 2130.57 ms | **FAIL** |
| intelx | **503**, 3791.90 ms (body `degraded`) | `GET /intelx/healthz` → 200, body `ok`, 1138.82 ms | **FAIL** |
| forge | 200, body `ok`, 1033.96 ms | `GET /forge/status` → 200, body `unhealthy` (see note), 1322.20 ms | PASS |
| sentinel | 200, body `ok`, 1018.26 ms | `GET /sentinel/status` → 200, body `operational`, 1110.85 ms | PASS |
| cortex | 200, body `healthy`, 1053.14 ms | `GET /cortex/status` → 200, body `operational`, 864.25 ms | PASS |
| vyralx | 200, body `ok`, 1485.10 ms | `GET /vyralx/` → 200 (Control Room page), 1769.25 ms | PASS |

Per the script's contract, a 503/degraded health FAILS that agent; it is data, not a reason to re-run. Leg B passes on HTTP 200; a 200 whose body self-reports unhealthy stays visible in `body_status`.

## Failures — same 3 as REL-119, unchanged

The same three agents failed health in TASK-REL-119's public run (2026-11-28 ~00:47 IST: 7× 200, 3× 503 degraded — stratex, intelx, futuris). No change in ~17.5 hours: all three are reachable and answer their leg-B read with 200, but self-report degraded on their health endpoint (stratex: market data not reported; futuris/intelx: degraded capability report). No re-run attempted; the failures are the finding, not a probe error. Owners of the degraded capabilities (stratex market-data feed, futuris/intelx capability reports) own the follow-up; nothing in this task changes them.

## Observations (not failures)

- **friday health latency 10,574 ms** — the slowest leg of the run by ~2× (next slowest: stratex health 4,979 ms). Health answered 200/`ok`; the latency is recorded, not treated as a failure.
- **forge `/status` self-reports `unhealthy` while `/health` reports `ok`** — same split the script documents for forge (`/status` reports unhealthy / database disconnected). Leg B passes on HTTP 200 per the script; the split is recorded here, not hidden. Forge database-disconnect follow-up is outside this task.
- The probe JSON records full per-agent receipts (status codes, latencies, content receipts); this doc is the filed summary. Raw probe output kept in the worker's run log.

## Verdict (repo leg)

**LIVE RUN COMPLETE — 7/10 pass, 3 degraded, gateway healthy.** The acceptance is met: the merged script was run against the live gateway, one command per agent, and per-agent pass/fail + latency are filed above. The 3 failures are genuine live state (degraded health, leg-B read still 200), identical to REL-119 — the fleet's degraded set has not moved. No live change made anywhere — read-only GETs only, no key used, no LLM call, no trade placed.

## States

- Implemented: YES (evidence filed)
- Tested: YES (live public run, this doc)
- Merged: NO (work PR this run)
- Deployed: N/A (no deployable change; evidence only)
- Production-verified: NO (paired verifier owed — coordinator assigns)

## Files

- This evidence doc: `docs/collaboration/TASK-REL-130-EVIDENCE.md`
- Board record: `docs/collaboration/WORK_BOARD.yaml` (TASK-REL-130 CLAIMED / owner muse_17, live main blob `99532c5c`; board flip rides the coordinator's board PR — no board hunk in this PR, per the coordinator-only flip rule)
- Related: `scripts/live_probe.py` (REL-104, MERGED via PR #2105), `docs/collaboration/TASK-REL-119-EVIDENCE.md` (prior public run, same 7/3 split)

— Muse 17, 2026-11-28 ~18:15 IST
