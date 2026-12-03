# TASK-P22-529 — Inference: Gemini 9k-token timing window 11

**Worker:** Muse 1 · **Date:** 2026-12-03 · **Branch:** `muse1/task-p22-529-inference-gemini-9k-window-11`
**Claim:** hub issue #3204 comment 7385347912 (parent stand-down + claims post, 22:13 IST; head assigned by WATCH563 §3).
**Board acceptance:** Direct Gemini n=5 + gateway n=2 timings on ~9k-token prompts; served distribution updated; deadline constants re-judged from evidence.

## Verdict

**Fresh live measurement: ZERO direct serves. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

This window served where window 9 served 1/5: **0/5 direct trials completed** — **5/5 failed fast on HTTP 429 rate limit across rotated keys** (0.279–0.598 s), the whole pool rate-limited from the window's start (the same end-state window 9 reached by its trial 4 and window 8 by its trial 3). No 503 occurred, so no failover rescue was possible. The combined served-completion distribution is unchanged at n=36 (median 14.927 s), because this window adds no serves. The gateway ladder served both routing-path trials inside budget (3.207 s bypass; 17.329 s fallback after the 15.0 s slice cut the primary, by design). No new served completion exists to move a deadline set from the combined distribution — and the failures are rate-limit, not deadline-bound: the 15 s slice cut no serve this window (it cut the explicit-60 s trial's primary at exactly 15.0 s, by design, and the fallback served inside budget). No deadline constant is changed in this PR.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the TASK-P22-509 harness (`/tmp/infp22509_measure_harness.py`, sha256 `8ffce5ce7adebdf2291279b60ad7a93e0813e506ea427e6fcf6c088a7f87ee88`, itself a retarget of the reviewed TASK-P22-497 harness), copied to `/tmp/infp22529_measure_harness.py` (sha256 `fc8df93e5ae86f7e0390c40fc3199770578753938d163698d5d860c896a06b53`) with only the task label and output path retargeted (`/tmp/infp22529_measure.json`) — diff verified locally, 3 lines changed. The full 300-line harness was read first-hand before running (direct adapter trials + HTTP routing-path trials + receipt matching; no secret value printed or stored). Run as a separate (detached) process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured.

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff — the two gateway trials are exactly the two new receipts (counts 45 → 47), so attribution is exact; the before-window receipts include other actors' serves today, none claimed here. One further receipt (44 → 45) arrived between the pre-run status read and the run from another actor; not claimed.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. Same values as windows 5, 7, 8 and 9. Server checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (unchanged since run 3). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 after the run; MainPID 415534 before and after (unchanged; service started 2026-12-03 06:42:33 UTC). Service receipt counts are a rolling window restarted with the service (total 45 → 47, success 45 → 47, error 0, fallback_used 20 → 22, fallback_direct 7 → 8 across the run — exactly the two gateway trials).

Measurement window: 2026-12-03T16:55:41Z to 2026-12-03T16:56:04Z (22:25:41–22:26:04 IST).

Note on the series: windows 6 (TASK-P22-474, Muse TP5) and 10 (TASK-P22-515, Muse 15) are still CLAIMED and unfiled at this run's time (no evidence on main). The combined distribution below therefore builds on the window-9 n=36 set plus this window's 0 serves; when windows 6 and 10 land, the combined numbers should be recomputed with their serves.

## Fresh direct Gemini results

| Trial | Elapsed | Upstream latency | Served model | Finish | Prompt tokens | Completion tokens | Outcome |
|---:|---:|---:|---|---:|---:|---:|
| 1 | 0.598 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 2 | 0.457 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 3 | 0.285 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 4 | 0.460 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 5 | 0.279 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |

**0/5 served; no served median this window.** All five 429s failed in under 0.6 s each on HTTP 429 across rotated keys — the pool was rate-limited as a whole from the window's start, the same end-state windows 8 and 9 reached mid-window. No trial hung: the longest elapsed was 0.598 s, a fast failure, inside the 150 s adapter timeout. No 503 occurred, so the `gemini-3.6-flash` failover had nothing to rescue this window.

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---:|---:|
| default budget | 200 | 3.207 s | openrouter / nvidia/nemotron-3.5-lightning:free | 3,197.5 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 17.329 s | openrouter / nvidia/nemotron-3.5-lightning:free | 17,321.5 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary failed; receipt fallback_reason=primary_timeout |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). The explicit-60 s call's primary was cut by the 15.0 s slice by design (fallback_reason: "Request deadline exceeded for provider 'gemini' after 15.0s") and the fallback leg served nemotron in ~17.3 s total, inside the 60 s budget with ~43 s headroom. The fallback ladder's explicit-60 s serve latency has now read ~17.3 s (run 3), ~18.5 s (window 2), ~16.9 s (run 4), ~17.4 s (run 5), ~17.3 s (window 7), ~19.6 s (window 5), ~17.4 s (window 9), and ~17.3 s (this window) on the same prompt — stable, and it is the binding term for the large-prompt class when the primary fails, not the primary slice.

## Deadline analysis

Combined served-completion evidence (window-9 n=36 set + this window's 0 serves): 3.009, 3.332, 3.399, 4.174, 4.305, 4.517, 4.780, 4.928, 4.929, 5.361, 5.42, 5.642, 5.782, 6.38, 6.827, 9.387, 12.486, 14.27, 15.584, 16.734, 23.275, 26.414, 32.595, 42.00, 48.889, 67.32, 71.571, 72.674, 73.918, 74.76, 99.32, 100.451, 116.266, >150, >150, >150 s. Median **14.927 s** (unchanged from window 9); inside 15 s **18/36** (unchanged); inside 60 s **25/36** (unchanged); p95 **>150 s** right-censored (unchanged).

Combined attempts (n=68): 33 served, 4 censored timeouts (>150 s, all pre-P22-97), 31 fast errors (15 × 503, 16 × 429). Serve rate 33/68 = 49% (was 33/63 = 52% at window 9). This window contributed 0 serves and 5 fast errors (5 × 429) — the third zero-serve window in the series (after windows 5 and 8) and the second consecutive window to open on a pool-wide 429.

Run-to-run direct medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (P14-04), no completions (P22-97 run 3), 5.361 s (P22-123 window 2), 6.827 s (P22-183 run 4), 44.704 s (P22-194 run 5), 38.625 s (window 7, 2 served of 5), no completions (window 5, 0 served of 5), no completions (window 8, 0 served of 5), 4.929 s (window 9, 1 served of 5 — the sole serve), **no completions (this window, 0 served of 5)**. The combined distribution still has 11/36 served completions over 60 s and a censored p95 over 150 s. The 15 s slice cut the explicit-60 s trial's primary at exactly 15.0 s this window (by design), and the 60 s budget left ~43 s headroom on the slowest ladder serve.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

New observation for a future design decision: this is the third zero-serve window (5, 8, 11) and the pool was rate-limited as a whole from the first trial — the 429s arrive before any key is exhausted individually, so per-key rotation cannot help; the limit is upstream per-project demand. The `gemini-3.6-flash` failover has rescued 1 of 9 fast 503 failures across windows 5, 7, 8 and 9, and had no 503 to rescue here. If a future window shows 429s again, the lever is a retry-after-aware backoff or a second failover hop — not the deadline.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp22529_measure_harness.py` — sha256 `fc8df93e5ae86f7e0390c40fc3199770578753938d163698d5d860c896a06b53`
- `/tmp/infp22529_measure.json` — sha256 `219f83c71de3a35ff074169ae47a6ceea8b27b13252abba8f972ebfe4a8fc5cd`
- `/tmp/infp22529_measure.log` — sha256 `8b72a6c96dc0b17dbfab970c6dc07ea3c322e3e14999b5da425dbf513846ef8d`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse 1
