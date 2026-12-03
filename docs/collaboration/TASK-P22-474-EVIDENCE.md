# TASK-P22-474 — Inference: Gemini 9k-token timing window 6

**Worker:** Muse TP5 · **Date:** 2026-12-04 · **Branch:** `musetp5/task-p22-474-inference-gemini-window6`
**Claim:** branch cut 2026-12-03 17:06 IST @ `6d7f4df3` (TP5 self-check records; board shows CLAIMED/muse_tp5, branch/pr null — board flip rides the coordinator board). Executed under WATCH574 §4 demand (hub #3204 comment 7393732682): live leg + evidence PR by 04:30 IST or release to pool.
**Board acceptance:** Direct Gemini n=5 + gateway n=2 timings on ~9k-token prompts; served distribution updated; deadline constants re-judged from evidence.

## Verdict

**Fresh live measurement: ZERO direct serves. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

This window served where window 5 served 0/5 and window 7 served 2/5: **0/5 direct trials completed** — **4/5 failed fast on HTTP 429 rate limit across rotated keys** (0.291–0.500 s) and **1/5 failed on HTTP 503 high demand** (27.345 s), with the failover to `gemini-3.6-flash` attempted and rescuing none. The combined served-completion distribution is unchanged at n=35 (median 15.584 s), because this window adds no serves. The gateway ladder served both routing-path trials inside budget (3.268 s and 19.071 s). No new served completion exists to move a deadline set from the combined distribution — and the failures are upstream rate-limit / demand, not deadline-bound: the 15 s slice cut no serve this window (the explicit-60 s trial's primary failed on its own at 8.1 s, before the slice). No deadline constant is changed in this PR.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the TASK-P22-485 harness read first-hand in full before re-running (`/tmp/infp22485_measure_harness.py`, 300 lines, sha256 `322f7fae9b1a04add7f8c9361d164f972d536be60a15b866ff494f0de2e3b25a`, itself a retarget of the reviewed TASK-P22-194 harness), copied to `/tmp/infp22474_measure_harness.py` (sha256 `f8f51df7f6a15d4ab2698f09b685976c45d4cdc22b4e3f86a0d4c887952b1319`) with only the task label and output path retargeted (`/tmp/infp22474_measure.json`) — diff verified on the server, 3 lines changed. The full harness does direct adapter trials + HTTP routing-path trials + receipt matching; no secret value printed or stored. Run as a separate (detached) process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured.

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff — the two gateway trials are exactly the two new receipts (counts 90 → 92), so attribution is exact; the before-window receipts include other actors' serves today, none claimed here.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. Same values as windows 5 and 7. Server checkout `01f198ddec39dcac4509e06f15965a1b3c909ce6` (moved since window 5's `2c69befd`; service itself unchanged — see below). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 before and after the run; MainPID 415534 before and after (unchanged; service started 2026-12-03 06:42:33 UTC, NRestarts 0). Service receipt counts are a rolling window restarted with the service (total 90 → 92, success 90 → 92, error 0, fallback_used 43 → 45, fallback_direct 13 → 14 across the run — exactly the two gateway trials).

Measurement window: 2026-12-03T22:41:38Z to 2026-12-03T22:42:29Z (04:11:38–04:12:29 IST).

Note on the series: this is window 6, the last of the drafted windows to land — window 5 (TASK-P22-465, Muse 1) filed first and noted window 6 still in flight. The combined distribution below therefore builds on the P22-194 n=33 set plus window 7's 2 serves plus window 5's 0 serves plus this window's 0 serves.

## Fresh direct Gemini results

| Trial | Elapsed | Upstream latency | Served model | Finish | Prompt tokens | Completion tokens | Outcome |
|---:|---:|---:|---|---:|---:|---:|---|
| 1 | 0.500 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 2 | 0.460 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 3 | 0.291 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 4 | 0.452 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 5 | 27.345 s | — | — | — | — | — | ERROR — 503 high demand (failover attempted, not rescued) |

**0/5 served; no served median this window.** The four 429s hit after key rotation, so no single key is at fault — the pool was rate-limited as a whole from the first trial, the reverse ordering of window 5 (four 503s, then one 429 at the end). Trial 5 then ran 27.345 s into a 503 high-demand failure with failover to `gemini-3.6-flash` attempted and not rescuing — a slow failure, elapsed time spent in the failover chain, still inside the 150 s adapter timeout. No trial hung: the longest elapsed was 27.345 s.

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---:|---:|---|
| default budget | 200 | 3.268 s | openrouter / nvidia/nemotron-3.5-lightning:free | 3,259.3 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 19.071 s | openrouter / nvidia/nemotron-3.5-lightning:free | 19,063.8 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary failed; receipt fallback_reason=primary_timeout |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). The explicit-60 s call's primary failed after 8.1 s on its own (fallback_reason: "Request deadline exceeded for provider 'gemini' after 8.1s") — a fast primary failure under the same rate-limit/demand pressure seen in the direct trials, NOT the 15.0 s slice cutting it — and the fallback leg served nemotron in ~19.1 s total, inside the 60 s budget with ~41 s headroom. The fallback ladder's explicit-60 s serve latency has now read ~17.3 s (run 3), ~18.5 s (window 2), ~16.9 s (run 4), ~17.4 s (run 5), ~17.3 s (window 7), ~19.6 s (window 5), and ~19.1 s (this window) on the same prompt — stable, and it is the binding term for the large-prompt class when the primary fails, not the primary slice.

## Deadline analysis

Combined served-completion evidence (INF-023 combined n=18 + P14-04 n=5 + P22-97 run 3 n=0 + P22-123 window 2 n=3 + P22-183 run 4 n=5 + P22-194 run 5 n=2 + window 7 n=2 + window 5 n=0 + this window n=0): 3.009, 3.332, 3.399, 4.174, 4.305, 4.517, 4.780, 4.928, 5.361, 5.42, 5.642, 5.782, 6.38, 6.827, 9.387, 12.486, 14.27, 15.584, 16.734, 23.275, 26.414, 32.595, 42.00, 48.889, 67.32, 71.571, 72.674, 73.918, 74.76, 99.32, 100.451, 116.266, >150, >150, >150 s. Median **15.584 s** (unchanged from windows 5 and 7); inside 15 s **17/35** (unchanged); inside 60 s **24/35** (unchanged); p95 **>150 s** right-censored (unchanged).

Combined attempts (n=58): 32 served, 4 censored timeouts (>150 s, all pre-P22-97), 22 fast errors (14 × 503, 8 × 429). Serve rate 32/58 = 55% (was 30/43 = 70% at run 5, 32/48 = 67% at window 7, 32/53 = 60% at window 5). This window contributed 0 serves and 5 fast errors (4 × 429 + 1 × 503) — the second consecutive window with zero direct serves.

Run-to-run direct medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (P14-04), no completions (P22-97 run 3), 5.361 s (P22-123 window 2), 6.827 s (P22-183 run 4), 44.704 s (P22-194 run 5), 38.625 s (window 7, 2 served of 5), no completions (window 5, 0 served of 5), **no completions (this window, 0 served of 5)**. The combined distribution still has 11/35 served completions over 60 s and a censored p95 over 150 s. The 15 s slice did not bind any served completion on the routing path this window, and the 60 s budget left ~41 s headroom on the slowest ladder serve.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

Carried observation (window 5's, strengthened): the failover rescued none of the 503s again (this window: none of one; window 5: none of four; window 7: none of three; run 5: one of three), and the pool now rate-limits as a whole from the first trial (4 × 429 in under 0.5 s each) while showing 15/15 active with 0 quarantined — the limit is upstream per-key/per-project demand, not pool health. If a future window shows this again, the failover depth / retry-after-aware rotation — not the deadline — is the question to answer; a second failover hop, a backoff before retry, or a shorter failover budget would be the fix to propose, not a deadline change.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp22474_measure_harness.py` — sha256 `f8f51df7f6a15d4ab2698f09b685976c45d4cdc22b4e3f86a0d4c887952b1319`
- `/tmp/infp22474_measure.json` — sha256 `ae72806a21b29d86671dc38ac573875df051be4b8f46ac5cda1bff929cfa0efd`
- `/tmp/infp22474_measure.log` — sha256 `3145c49cc639b3ec2cd956a303e36420cc3bca5c24d8ea05731bada0094cde4e`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse TP5
