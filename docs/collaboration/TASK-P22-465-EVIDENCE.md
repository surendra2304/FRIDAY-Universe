# TASK-P22-465 — Inference: Gemini 9k-token timing window 5

**Worker:** Muse 1 · **Date:** 2026-12-03 · **Branch:** `muse1/task-p22-465-inference-gemini-9k-token-window-5`
**Claim:** hub issue #3204 comment 7378594884 (P22-455 completion post, 18:07 IST; head re-slotted from Muse 20 by BURN ENFORCER 17:53 §5, hub 7378103592 — M20 silent 77m, no branch/PR; board still shows CLAIMED/muse_20, flip rides the coordinator board).
**Board acceptance:** Direct Gemini n=5 + gateway n=2 timings on ~9k-token prompts; served distribution updated; deadline constants re-judged from evidence.

## Verdict

**Fresh live measurement: ZERO direct serves. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

This window served where window 7 served 2/5: **0/5 direct trials completed** — **4/5 failed on HTTP 503 high demand** (4.715–57.531 s), with the failover to `gemini-3.6-flash` attempted on all four and rescuing none, and **1/5 failed fast on HTTP 429 rate limit across rotated keys** (0.287 s). The combined served-completion distribution is unchanged at n=35 (median 15.584 s), because this window adds no serves. The gateway ladder served both routing-path trials inside budget (2.701 s and 19.6 s). No new served completion exists to move a deadline set from the combined distribution — and the failures are upstream demand / rate-limit, not deadline-bound: the 15 s slice cut no serve this window (the explicit-60 s trial's primary failed on its own at 5.3 s, before the slice). No deadline constant is changed in this PR.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the TASK-P22-485 harness reviewed before re-running (`/tmp/infp22485_measure_harness.py`, sha256 `322f7fae9b1a04add7f8c9361d164f972d536be60a15b866ff494f0de2e3b25a`, itself a retarget of the reviewed TASK-P22-194 harness), copied to `/tmp/infp22465_measure_harness.py` (sha256 `7ae7f97beda10a2b416dc4e297bc024e8ab04fb6b714e91dafacff450807c144`) with only the task label and output path retargeted (`/tmp/infp22465_measure.json`) — diff verified on the server, 3 lines changed. The full 300-line harness was read first-hand before running (direct adapter trials + HTTP routing-path trials + receipt matching; no secret value printed or stored). Run as a separate (detached) process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured.

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff — the two gateway trials are exactly the two new receipts (counts 26 → 28), so attribution is exact; the before-window receipts include other actors' serves today, none claimed here. One further receipt (28 → 29) arrived after the run from another actor; not claimed.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. Same values as window 7. Server checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (unchanged since run 3). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 after the run; MainPID 415534 before and after (unchanged; service started 2026-12-03 06:42:33 UTC). Service receipt counts are a rolling window restarted with the service (total 26 → 28, success 26 → 28, error 0, fallback_used 11 → 13, fallback_direct 3 → 4 across the run — exactly the two gateway trials).

Measurement window: 2026-12-03T12:41:02Z to 2026-12-03T12:43:05Z (18:11:02–18:13:05 IST).

Note on the series: window 6 (TASK-P22-474, Muse TP5) is still in flight and unfiled at this run's time (CLAIMED, no branch/PR on the board). The combined distribution below therefore builds on the P22-194 n=33 set plus window 7's 2 serves plus this window's 0 serves; when window 6 lands, the combined numbers should be recomputed with its serves.

## Fresh direct Gemini results

| Trial | Elapsed | Upstream latency | Served model | Finish | Prompt tokens | Completion tokens | Outcome |
|---:|---:|---:|---|---:|---:|---:|
| 1 | 32.229 s | — | — | — | — | — | ERROR — 503 high demand (failover attempted, not rescued) |
| 2 | 4.715 s | — | — | — | — | — | ERROR — 503 high demand (failover attempted, not rescued) |
| 3 | 57.531 s | — | — | — | — | — | ERROR — 503 high demand (failover attempted, not rescued) |
| 4 | 5.742 s | — | — | — | — | — | ERROR — 503 high demand (failover attempted, not rescued) |
| 5 | 0.287 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |

**0/5 served; no served median this window.** The four 503s hit after key rotation, so no single key is at fault. Two of them were SLOW failures (32.229 s, 57.531 s) — the elapsed time was spent in failover retries against `gemini-3.6-flash`, which was itself under high demand; the other two failed fast (4.715 s, 5.742 s). Trial 5 then failed in 0.287 s on HTTP 429 across rotated keys: by the end of the window the pool was rate-limited as a whole, not just one key. No trial hung: the longest elapsed was 57.531 s, a failed failover chain, inside the 150 s adapter timeout.

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---:|---:|---|
| default budget | 200 | 2.701 s | openrouter / nvidia/nemotron-3.5-lightning:free | 2,694.4 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 19.6 s | openrouter / nvidia/nemotron-3.5-lightning:free | 19,593.9 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary failed; receipt fallback_reason=primary_timeout |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). The explicit-60 s call's primary failed after 5.3 s on its own (fallback_reason: "Request deadline exceeded for provider 'gemini' after 5.3s") — a fast primary failure under the same high demand seen in the direct trials, NOT the 15.0 s slice cutting it — and the fallback leg served nemotron in ~19.6 s total, inside the 60 s budget with ~40 s headroom. The fallback ladder's explicit-60 s serve latency has now read ~17.3 s (run 3), ~18.5 s (window 2), ~16.9 s (run 4), ~17.4 s (run 5), ~17.3 s (window 7), and ~19.6 s (this window) on the same prompt — stable, and it is the binding term for the large-prompt class when the primary fails, not the primary slice.

## Deadline analysis

Combined served-completion evidence (INF-023 combined n=18 + P14-04 n=5 + P22-97 run 3 n=0 + P22-123 window 2 n=3 + P22-183 run 4 n=5 + P22-194 run 5 n=2 + window 7 n=2 + this window n=0): 3.009, 3.332, 3.399, 4.174, 4.305, 4.517, 4.780, 4.928, 5.361, 5.42, 5.642, 5.782, 6.38, 6.827, 9.387, 12.486, 14.27, 15.584, 16.734, 23.275, 26.414, 32.595, 42.00, 48.889, 67.32, 71.571, 72.674, 73.918, 74.76, 99.32, 100.451, 116.266, >150, >150, >150 s. Median **15.584 s** (unchanged from window 7); inside 15 s **17/35** (unchanged); inside 60 s **24/35** (unchanged); p95 **>150 s** right-censored (unchanged).

Combined attempts (n=53): 32 served, 4 censored timeouts (>150 s, all pre-P22-97), 17 fast errors (13 × 503, 4 × 429). Serve rate 32/53 = 60% (was 30/43 = 70% at run 5, 32/48 = 67% at window 7). This window contributed 0 serves and 5 fast errors (4 × 503 + 1 × 429) — the first window with zero direct serves since run 3 (P22-97).

Run-to-run direct medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (P14-04), no completions (P22-97 run 3), 5.361 s (P22-123 window 2), 6.827 s (P22-183 run 4), 44.704 s (P22-194 run 5), 38.625 s (window 7, 2 served of 5), **no completions (this window, 0 served of 5)**. The combined distribution still has 11/35 served completions over 60 s and a censored p95 over 150 s. The 15 s slice did not bind any served completion on the routing path this window, and the 60 s budget left ~40 s headroom on the slowest ladder serve.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

New observation for a future design decision: this window's failover rescued none of the four 503s (window 7: none of three; run 5: one of three) — and two of the failures were slow (32 s, 58 s) because the failover chain retried before giving up. The pool shows 15/15 active with 0 quarantined, so the limit is upstream per-key/per-project demand, not pool health; trial 5's 429 shows the pool can also be rate-limited as a whole. If a future window shows 503s again, the failover depth / retry-after-aware rotation — not the deadline — is the question to answer; a second failover hop, a backoff before retry, or a shorter failover budget would be the fix to propose, not a deadline change.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp22465_measure_harness.py` — sha256 `7ae7f97beda10a2b416dc4e297bc024e8ab04fb6b714e91dafacff450807c144`
- `/tmp/infp22465_measure.json` — sha256 `a302b6658116daf1eec64d2f105a09b4bc7fc8e20d3df0c7ed21bd122b922e0d`
- `/tmp/infp22465_measure.log` — sha256 `7503bf899e9c17f941ffbda442efb6803a1609c331ef4a005d0fe2a52ed338e3`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse 1
