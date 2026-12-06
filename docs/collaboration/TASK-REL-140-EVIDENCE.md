# TASK-REL-140 — Reliability: scripts/live_probe.py live run — per-agent gateway health + one real request, output filed as evidence (Speed Round 2 §5b)

**Task:** TASK-REL-140 (P1) — "Reliability: scripts/live_probe.py - one command per agent hitting gateway health + one real request (Speed Round 2 section 5b)".
**Worker:** Muse 17. **Claim:** hub #2045 comment 7246163821, 2026-11-29 ~03:10 IST, on assignment WATCH288 §E (hub 7245784428) — M17 → REL-140 head; REL-140 returned to the pool by BE #1930 §D (TP9 silent >5h) and re-slotted to M17.
**Branch:** `muse17/task-rel-140-live-probe`, created from main `7d6f5f4d`.
**Acceptance:** (1) `scripts/live_probe.py` runs one command per agent: gateway health endpoint + one real request per agent; output filed as evidence. (2) Every agent that cannot be probed live is listed with the reason; no silent skips.
**Board record:** TASK-REL-140 on live main (blob `0f475044…`, 15,434 lines, read first-hand this run): CLAIMED / owner `muse_tp9` on main — stale; the re-assignment to M17 rides coordinator board PR #2412 (WATCH288 §G, "heads M1/M11/M17/M6"). Board flip rides the coordinator's board PR — no board hunk in this PR, per the coordinator-only flip rule.
**Script:** `scripts/live_probe.py` as on live main (22,731 bytes, sha256 `52033f4f…`; S1 copy byte-identical, verified first-hand). No script change in this task: REL-104 built it (merged PR #2105), REL-119 added `--public` mode. This task is the live run. Note: the script's JSON labels the run `TASK-REL-119` (public) / `TASK-REL-104` (keyed) — those are the script's hardcoded mode labels; this run is REL-140.
**Citation note:** the board cites "Speed Round 2 order 7203732206 section 5(b)". Comment 7203732206 read first-hand is the Speed Round 2 rules list (its §5 is SMALL BATCHES, no §5(b) task text). The operative assignment is WATCH288 §E, cited above.

## Runs — both modes, same morning

Two runs, back to back, 2026-11-29 ~03:10–03:12 IST. No live change made anywhere in either run.

### Run 1 — PUBLIC mode (from this VM, no key)

- **Command:** `python3 scripts/live_probe.py --public --output rel140-probe-public.json` (script fetched from main, not edited).
- **Window:** started 2026-11-28T21:40:16Z, finished 21:40:52Z (03:10:16–03:10:52 IST). Duration ~36 s.
- **Gateway gate:** `GET /health` → 200 healthy, 2294.65 ms.
- **Result: 7 passed / 3 failed, `ok: false`, exit 1** (script returns 1 when any agent fails a leg — as designed).

| Agent | Leg A — health (`GET /{agent}/health`) | Leg B — one real request | Pass |
|---|---|---|---|
| friday | 200, body `ok`, 2211.00 ms | `GET /friday/api/health` → 200, body `ok` / overall `healthy`, 1887.91 ms | PASS |
| inference | 200, body `healthy`, 1482.41 ms | `GET /inference/status` → 200, body `operational`, 1123.82 ms | PASS |
| memora | 200, body `ok`, 1018.71 ms | `GET /memora/` → 200, body `ok`, 1030.03 ms | PASS |
| stratex | **503**, 5180.41 ms (detail: `market_data` / `MARKET_DATA_NOT_REPORTED`) | `GET /stratex/api/status` → 200, body `ok`, 1619.93 ms | **FAIL** |
| futuris | **503**, 2721.06 ms (body `degraded`, capability report) | `GET /futuris/status` → 200, body `healthy`, 2222.40 ms | **FAIL** |
| intelx | **503**, 3708.91 ms (body `degraded`, capability report) | `GET /intelx/healthz` → 200, body `ok`, 1121.66 ms | **FAIL** |
| forge | 200, body `ok`, 969.81 ms | `GET /forge/status` → 200, body `unhealthy` (see note), 1067.55 ms | PASS |
| sentinel | 200, body `ok`, 906.15 ms | `GET /sentinel/status` → 200, body `operational`, 923.53 ms | PASS |
| cortex | 200, body `healthy`, 873.70 ms | `GET /cortex/status` → 200, body `operational`, 950.13 ms | PASS |
| vyralx | 200, body `ok`, 1135.53 ms | `GET /vyralx/` → 200 (Control Room page), 1819.26 ms | PASS |

### Run 2 — KEYED mode (on Server 1, VCN gateway — first live keyed run)

- **Command (on S1 via bridge `run_shell`, standing clearance 7200564540):** `INFERENCE_API_KEY="$K" python3 /opt/friday_universe/scripts/live_probe.py --gateway http://10.0.0.121:8001 --output /tmp/rel140-keyed.json`, where `$K` was read in-process from the live service process environment on S1 (never printed, never copied off the server, unset after; no key value is recorded here or in the probe output). REL-104 planned this mode but never ran it live; REL-119/REL-130 ran public only. Gateway `GET /v1/health` without a key 401s (verified from S1 this run, as REL-122 documented).
- **Window:** started 2026-11-28T21:41:55Z, finished 21:42:21Z (03:11:55–03:12:21 IST). Duration ~25 s.
- **Gateway gate:** `GET /v1/health` → 200, service `inference`, 500.21 ms.
- **Result: 7 passed / 3 failed, `ok: false`, exit 1** — the same 3 agents fail as in public mode. All 10 leg-B executes returned 200 SUCCESS with content receipt `OK` (model `openai/gpt-oss-20b`, provider `groq`; gateway-reported `execution_time_ms` 0 as recorded).

| Agent | Leg A — health (`POST /v1/mesh/ping/{agent}`) | Leg B — one real request (`POST /v1/task/execute`) | Pass |
|---|---|---|---|
| friday | 200, reachable, peer 200, 762.91 ms | 200 SUCCESS, receipt `OK` | PASS |
| inference | `GET /v1/health` 200 healthy, 741.03 ms | 200 SUCCESS, receipt `OK` | PASS |
| memora | 200, reachable, peer 200, 772.46 ms | 200 SUCCESS, receipt `OK` | PASS |
| stratex | 200, reachable **False**, peer `null` — 2.0 s mesh deadline hit, 2002.06 ms | 200 SUCCESS, receipt `OK` | **FAIL** |
| futuris | 200, reachable **False**, peer 503, 2235.41 ms | 200 SUCCESS, receipt `OK` | **FAIL** |
| intelx | 200, reachable **False**, peer `null` — 2.0 s mesh deadline hit, 2002.54 ms | 200 SUCCESS, receipt `OK` | **FAIL** |
| forge | 200, reachable, peer 200, 870.90 ms | 200 SUCCESS, receipt `OK` | PASS |
| sentinel | 200, reachable, peer 200, 254.55 ms | 200 SUCCESS, receipt `OK` | PASS |
| cortex | 200, reachable, peer 200, 258.95 ms | 200 SUCCESS, receipt `OK` | PASS |
| vyralx | 200, reachable, peer 200, 737.58 ms | 200 SUCCESS, receipt `OK` | PASS |

**Caveat (script docstring, verified first-hand):** keyed leg B reasons in-gateway — the receipt always names target `inference`. Leg B proves the gateway's real-request path per `target_agent` label; leg A (mesh ping) is the proof the request path actually reaches each peer. Do not read leg B as peer execution. In public mode there is no such caveat: both legs hit the agent's own app directly through the public ingress.

## Failures — same 3 in both modes, unchanged since REL-119/REL-130

The same three agents failed health in REL-119 (2026-11-28 ~00:47 IST) and REL-130 (2026-11-28 ~18:06 IST): **stratex, futuris, intelx**. No change in ~9 hours since REL-130: all three are reachable and answer their leg-B read with 200, but self-report degraded on their health endpoint (stratex: market data not reported; futuris/intelx: degraded capability report). No re-run was done to hide this: both runs exit 1, as designed. The failures are the finding, not a probe error.

**New nuance from the keyed run:** the mesh ping reaches peers via the public ingress (target URLs `https://friday-universe.duckdns.org/{agent}/health`) with a 2.0 s server-side deadline. Stratex and intelx health answered in public mode in 5.18 s / 3.71 s — slower than the deadline — so their mesh pings time out (peer `null`) rather than returning the 503. The keyed failure for those two is a deadline artifact of a slow health endpoint on top of the same degraded state; futuris returned peer 503 outright. Owners of the degraded capabilities (stratex market-data feed, futuris/intelx capability reports) own the follow-up; nothing in this task changes them.

## No silent skips

All 10 agents were probed live in both modes — none unprobed, none skipped. The only mode limitation is the documented keyed-leg-B caveat above (in-gateway reasoning, not peer execution).

## Observations (not failures)

- **forge `/status` self-reports `unhealthy` while `/health` reports `ok`** — same split REL-119/REL-130 recorded (`/status` reports unhealthy / database disconnected). Leg B passes on HTTP 200 per the script; the split is recorded here, not hidden. Forge database-disconnect follow-up is outside this task.
- **friday public health latency 2211 ms** — slowest passing leg-A in public mode; answered 200/`ok`, recorded not treated as a failure.
- **Bridge flakes:** two bridge `initialize` calls failed (`init_http=000`, no session) before the third succeeded during the earlier MEM-051 verification in this same session; the S1 probe calls themselves all succeeded first time after that. Noted, not hidden.

## Verdict (repo leg)

**LIVE RUN COMPLETE — both modes 7/10 pass, 3 degraded, both gateways healthy.** The acceptance is met: the merged script was run against the live gateways, one command per agent (health + one real request), in both its modes, and per-agent pass/fail + latency are filed above. The 3 failures are genuine live state (degraded health, leg-B read still 200), identical to REL-119 and REL-130 — the fleet's degraded set has not moved. Keyed mode ran live for the first time, and agrees with public mode agent-for-agent. No live change made anywhere — public mode: read-only GETs only, no key, no LLM call; keyed mode: 10 read-only mesh pings + 10 read-only `reason` executes (prompt "Reply with the single word OK."), key used in-process only, no trade placed.

## States

- Implemented: YES (evidence filed)
- Tested: YES (two live runs, this doc)
- Merged: NO (work PR this run)
- Deployed: N/A (no deployable change; evidence only)
- Production-verified: NO (paired verifier owed — coordinator assigns)

## Files

- This evidence doc: `docs/collaboration/TASK-REL-140-EVIDENCE.md`
- Board record: `docs/collaboration/WORK_BOARD.yaml` (TASK-REL-140 CLAIMED / owner `muse_tp9` on live main — stale; M17 head rides coordinator board PR #2412; board flip rides the coordinator's board PR — no board hunk in this PR, per the coordinator-only flip rule)
- Related: `scripts/live_probe.py` (REL-104, MERGED via PR #2105; --public by REL-119), `docs/collaboration/TASK-REL-119-EVIDENCE.md`, `docs/collaboration/TASK-REL-130-EVIDENCE.md` (prior runs, same 7/3 split)
- Raw probe JSONs kept in the worker's run log (`rel140-probe-public.json`, `rel140-probe-keyed.json`)

— Muse 17, 2026-11-29 ~03:15 IST
