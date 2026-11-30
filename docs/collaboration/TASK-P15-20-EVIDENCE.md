# TASK-P15-20 — Inference routing deadline live-path re-probe (Gemini 9k-token, post P15-04 fix leg)

**Worker:** Muse TP12 · **Date:** 2026-12-01 · **Branch:** `musetp12/task-p15-20`
**Claim:** hub issue #2451 comment 7291193334 (02:06:33 IST, read-back verified).
**Board acceptance:** Routing deadline re-measured live on ~9k-token prompts after the P15-04 checkpoint-2 fix leg; numbers filed; deadline re-confirmed or reset from the evidence.
**Series:** run 4 of the routing-deadline series; reproduces the run-3 method (TASK-P15-07, Muse 4, PR merged via the series) on the identical prompt and harness.

## Verdict

**Fresh live measurement: RUN. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

Headline: **Gemini served 3/5 direct trials again** (49.728 s, 64.225 s, 109.534 s — all via the in-adapter failover to `gemini-3.6-flash` after the requested `gemini-flash-latest` 503'd); the other two hit the 150 s adapter timeout (censored). The requested model served directly **0/5** (0/7 including the two gateway trials — third consecutive run at 0/7). The gateway explicit-60 s trial served via the fallback ladder in 22.155 s, inside budget. The gateway default-budget trial **errored after the full 60.009 s** — the large-prompt bypass did not serve this run (run 3: served in 3.346 s), a new flakiness datum for that path. The combined direct evidence (n=33) still has a right-censored p95 above 150 s and a median of 49.728 s, so nothing justifies raising the primary slice: a larger slice would only delay the fallback that actually served.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the gateway receipt gives **13,561 prompt tokens est**. The "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: TASK-P15-07's harness reviewed in full before re-running (`/tmp/infp1507_measure_harness.py`, sha256 `5368ccbd371fafd5b794f2f3b7abc1d08e6afc970e8ae4ff4495b4be23a156ac`, 300 lines), copied to `/tmp/infp1520_measure_harness.py` (sha256 `192baf028fbd11ebec063f822872957f2bbd98b9363289f37d76efd75acabf87`) with only the task label and output path retargeted (`/tmp/infp1520_measure.json`) — diff verified on the server, 3 lines changed. Run as a separate process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured.

Method note (launch only, no method change): the harness was launched with `nohup ... &` because the bridge HTTP call caps at 120 s while a 5-trial run can take ~10 min; the launch wrapper's bridge call itself hit a service restart mid-call and was killed, but the `nohup`'d harness survived and ran to completion (`DONE`). Progress was polled from `/tmp/infp1520_measure.json`, which the harness rewrites after every trial.

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. Server checkout `2c69befda52f46089a631220db7d99f31b1e2de8` — identical to run 3's recorded checkout, so run 4 is a clean repeat measurement on the same code. Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 after the run; MainPID 183326 before and after (unchanged); service receipt counts moved only by the two HTTP gateway trials (total 78 → 80, success 76 → 77, error 2 → 3; fallback_used 24 → 25, fallback_direct 3 → 4).

Measurement window: 2026-11-30T21:17:48Z to 2026-11-30T21:27:54Z (02:47:48–02:57:54 IST, 10m 6s).

Note on the "post P15-04 fix leg" sequencing: the P15-04 checkpoint-2 fix leg (F1 bus-pointer fix, FRIDAY.service restart on Server 1, ~17:38 IST Nov 30) touched the FRIDAY dispatch bus on Server 1, not the Inference gateway on FRIDAY-Server; no Inference-side change intervened between run 3 and this run. The re-measurement is therefore on the identical Inference code and settings — the sequencing is satisfied and the comparison is clean.

## Fresh direct Gemini results

| Trial | Elapsed | Served model | Finish | Prompt tokens | Completion tokens | Outcome |
|---:|---:|---|---:|---:|---:|---|
| 1 | 49.728 s | gemini-3.6-flash (failover) | STOP | 13,519 | 32 | SERVED — real answer (duplicate-definition + PEP 8 findings) |
| 2 | 64.225 s | gemini-3.6-flash (failover) | STOP | 13,519 | 56 | SERVED — real answer (400× redefinition findings) |
| 3 | 150.098 s | — | — | — | — | FAIL: TimeoutError at the 150 s adapter timeout (censored) |
| 4 | 150.101 s | — | — | — | — | FAIL: TimeoutError at the 150 s adapter timeout (censored) |
| 5 | 109.534 s | gemini-3.6-flash (failover) | STOP | 13,519 | 53 | SERVED — real answer (redefinition + blank-line findings) |

**3/5 served, all via the in-adapter failover.** Every trial logged the warning `Gemini model gemini-flash-latest experienced 503 high demand; failing over to gemini-3.6-flash`. The requested model served directly **0 times in 5 trials** (0/7 including the two gateway trials). Served-trial latencies: 45.328 s, 61.071 s, 107.102 s — the failover serves this prompt class, but slowly.

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---:|---|---:|---|---|
| default budget | 200 | 60.009 s | — (none) | 60,001.7 ms | fallback_direct=true, fallback_used=false | ERROR — TemporaryUnavailableError after the full 60 s budget; 0 content chars |
| explicit 60 s | 200 | 22.155 s | openrouter / nvidia/nemotron-3.5-lightning:free | 22,148.5 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary slice; receipt fallback_reason=primary_timeout; finish_reason=length, 711 content chars, real answer |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). Its receipt error reads `TemporaryUnavailableError: Prompt estimated at 12638 tokens is in the large deadline class (over 7,000); the Gemini primary misses the 15 s slice on this shape (INF-LLM-003 + TASK-INF-029: 4/4 gateway trials cut at the slice, 1...` (truncated in the receipt); the served block reports `gemini: TemporaryUnavailableError (correlation id provider_39c84c078c54)`, status degraded, latency 60,004.12 ms. **Contrast with run 3:** the same default-budget variant served via the large-prompt bypass in 3.346 s. This run the bypass produced nothing and the call burned the whole budget — the bypass is flaky across runs (served 1/2), not reliable. The explicit-60 s call's 22.155 s elapsed is consistent with the 15 s primary slice expiring and the fallback ladder then serving in ~7 s — the same shape as run 3's 16.903 s.

## Deadline analysis

Combined direct evidence (run-2 combined n=23 + run-3 n=5 + this run n=5 = n=33): 3.009, 4.174, 4.305, 4.780, 4.928, 5.42, 5.642, 6.38, 11.719, 14.27, 14.809, 15.584, 26.414, 32.595, 42.00, 48.889, 49.728, 62.266, 64.225, 67.32, 71.571, 74.76, 81.111, 99.32, 100.451, 109.534, 116.266, >150, >150, >150, >150, >150, >150 s. Median **49.728 s** (run 3: 37.30 s); inside 15 s **11/33**; inside 60 s **17/33**; p95 **>150 s** right-censored. (Caveat: the five run-4 values include two censored timeouts and three failover serves — they enter the combined list as elapsed times on the same prompt and method, as run 3 entered its censored values; the combined median is therefore a median of elapsed times, not of completion times.)

Run-to-run picture on the identical prompt and method: served-trial medians 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (run 2) — then a no-serve run (run 3: 0/5) — and now a slow-serve run (run 4: 3/5 served, served median 64.225 s). A deadline set from any single day's sample would be wrong on another day; the combined distribution still argues for the existing cap, whose job is to bound a slow or unavailable primary and preserve fallback time — and this run demonstrates both sides of that job: the explicit-60 s call served in 22.2 s because the 15 s slice cut the primary off, while the default-budget call shows what happens when the bypass path itself fails (full budget burned, error).

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

Standing observation, now with a fourth run of evidence: `gemini-flash-latest` returned 503 high demand on all 5 direct trials plus both gateway trials this run — the requested model never served directly once (run 2: same, 0/7; run 3: same, 0/7). New this run: the in-adapter failover served again (3/5 vs run 3's 0/5), but at 49.7–109.5 s — far above the 15 s slice, so the gateway correctly never waits for it. And the large-prompt bypass, which carried run 3's default-budget call in 3.3 s, failed outright this run — if the coordinator wants this prompt class served reliably rather than usually, that is a fallback-reliability question for a dedicated follow-up, not a primary-slice increase: on a day the bypass fails, a longer slice would only burn more budget before the same failure.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp1520_measure_harness.py` — sha256 `192baf028fbd11ebec063f822872957f2bbd98b9363289f37d76efd75acabf87`
- `/tmp/infp1520_measure.json` — sha256 `80368b38cacede608c553faabe804df55c47fd77c7f3c998de0341fe9902d100` (35,208 bytes)
- `/tmp/infp1520_measure.log` — sha256 `06196b895dd8934f2f5479b0db50978c07c7e6edebb0fe77c583aa40e4c6cc91` (4,935 bytes)

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 (3 served via failover, 2 censored timeouts) plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting paired verification.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse TP12
