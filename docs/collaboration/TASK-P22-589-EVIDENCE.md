# TASK-P22-589 — Inference: Gemini 9k-token timing window 12

**Worker:** Muse 1 · **Date:** 2026-12-04 · **Branch:** `muse1/task-p22-589-inference-gemini-9k-window-12`
**Claim:** hub issue #3204 comment 7401032089 (09:46:54 IST; head assigned by WATCH588 §3).
**Board acceptance:** Direct Gemini n=5 + gateway n=2 timings on ~9k-token prompts; served distribution updated; deadline constants re-judged from evidence.

## Verdict

**Fresh live measurement: ZERO direct serves. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

This window served where window 9 served 1/5: **0/5 direct trials completed** — **5/5 failed fast on HTTP 429 rate limit across rotated keys** (0.277–0.748 s), the whole pool rate-limited from the window's start (the same end-state windows 8, 9, 10 and 11 reached). No 503 occurred, so no failover rescue was possible. The combined served-completion distribution is unchanged at n=36 (median 14.927 s), because this window adds no serves. The gateway ladder served both routing-path trials inside budget (3.03 s bypass; 17.11 s fallback after the 15.0 s slice cut the primary, by design). No new served completion exists to move a deadline set from the combined distribution — and the failures are rate-limit, not deadline-bound: the 15 s slice cut no serve this window (it cut the explicit-60 s trial's primary at exactly 15.0 s, by design, and the fallback served inside budget). No deadline constant is changed in this PR.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the TASK-P22-509 harness (`/tmp/infp22509_measure_harness.py`, sha256 `8ffce5ce7adebdf2291279b60ad7a93e0813e506ea427e6fcf6c088a7f87ee88`, itself a retarget of the reviewed TASK-P22-497 harness), via the window-11 retarget (`/tmp/infp22529_measure_harness.py`, sha256 `fc8df93e5ae86f7e0390c40fc3199770578753938d163698d5d860c896a06b53`), copied to `/tmp/infp22589_measure_harness.py` (sha256 `d28ebbbf00585df9a38d6a8d4c60f914a9e824d24d1c583a827e7f5c37bc0e20`) with only the task label and output path retargeted (`/tmp/infp22589_measure.json`) — diff verified locally, 3 lines changed. The full 300-line harness was read first-hand before running (direct adapter trials + HTTP routing-path trials + receipt matching; no secret value printed or stored). Run as a separate (detached) process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured.

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff — the two gateway trials are exactly the two new receipts (counts 26 → 28), so attribution is exact; no interloper receipt arrived during the window. One receipt note: the pre-run `/status` read and the first trial's before-read agree at 26, so the window is clean.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. Same values as windows 5, 7, 8, 9, 10 and 11. Server checkout `d26746300` (Merge PR #3550; moved since window 11's `2c69befd`). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 after the run; MainPID 479087 before and after (unchanged; service started 2026-12-03 23:12:52 UTC — restarted since window 11, receipt window reset with it). Service receipt counts are a rolling window restarted with the service (total 26 → 28, success 26 → 28, error 0, fallback_used 11 → 13, fallback_direct 0 → 1 across the run — exactly the two gateway trials).

Measurement window: 2026-12-04T04:18:24Z to 2026-12-04T04:18:47Z (09:48:24–09:48:47 IST).

Note on the series: windows 6 (TASK-P22-474) and 10 (TASK-P22-515) have now landed on main since window 11 filed — both 0/5 direct serves. The combined-attempts count below is recomputed from the window-9 base (n=63) plus windows 6, 10, 11 and 12 (5 fast errors each); windows 6, 10 and 11 each filed against the window-9 base, so their filed n=68 figures must not be added to each other.

## Fresh direct Gemini results

| Trial | Elapsed | Upstream latency | Served model | Finish | Prompt tokens | Completion tokens | Outcome |
|---:|---:|---:|---|---:|---:|---:|
| 1 | 0.748 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 2 | 0.293 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 3 | 0.495 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 4 | 0.277 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 5 | 0.489 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |

**0/5 served; no served median this window.** All five 429s failed in under 0.75 s each on HTTP 429 across rotated keys — the pool was rate-limited as a whole from the window's start, the same end-state windows 8, 9, 10 and 11 reached. No trial hung: the longest elapsed was 0.748 s, a fast failure, inside the 150 s adapter timeout. No 503 occurred, so the `gemini-3.6-flash` failover had nothing to rescue this window.

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---:|---:|
| default budget | 200 | 3.03 s | openrouter / nvidia/nemotron-3.5-lightning:free | 3,020.7 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 17.11 s | openrouter / nvidia/nemotron-3.5-lightning:free | 17,104.1 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary failed; receipt fallback_reason=primary_timeout |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). The explicit-60 s call's primary was cut by the 15.0 s slice by design (fallback_reason: "Request deadline exceeded for provider 'gemini' after 15.0s") and the fallback leg served nemotron in ~17.1 s total, inside the 60 s budget with ~43 s headroom. The fallback ladder's explicit-60 s serve latency has now read ~17.3 s (run 3), ~18.5 s (window 2), ~16.9 s (run 4), ~17.4 s (run 5), ~17.3 s (window 7), ~19.6 s (window 5), ~19.1 s (window 6), ~17.4 s (window 9), ~17.2 s (window 10), ~17.3 s (window 11), and ~17.1 s (this window) on the same prompt — stable, and it is the binding term for the large-prompt class when the primary fails, not the primary slice.

## Deadline analysis

Combined served-completion evidence (window-9 n=36 set + windows 6, 10, 11 and 12's 0 serves — UNCHANGED): 3.009, 3.332, 3.399, 4.174, 4.305, 4.517, 4.780, 4.928, 4.929, 5.361, 5.42, 5.642, 5.782, 6.38, 6.827, 9.387, 12.486, 14.27, 15.584, 16.734, 23.275, 26.414, 32.595, 42.00, 48.889, 67.32, 71.571, 72.674, 73.918, 74.76, 99.32, 100.451, 116.266, >150, >150, >150 s. Median **14.927 s** (unchanged from windows 9, 10 and 11); inside 15 s **18/36** (unchanged); inside 60 s **25/36** (unchanged); p95 **>150 s** right-censored (unchanged).

Combined attempts (n=83): 33 served, 4 censored timeouts (>150 s, all pre-P22-97), 46 fast errors (16 × 503, 30 × 429). Serve rate 33/83 = 40% (was 33/63 = 52% at window 9; the filed n=68 figures in windows 10 and 11 each counted only their own 5 errors on the window-9 base — reconciled here: 63 + 5 + 5 + 5 + 5 = 83). This window contributed 0 serves and 5 fast errors (5 × 429) — the sixth zero-serve window in the series (after windows 5, 6, 8, 10 and 11) and the third consecutive window to open on a pool-wide 429.

Run-to-run direct medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (P14-04), no completions (P22-97 run 3), 5.361 s (P22-123 window 2), 6.827 s (P22-183 run 4), 44.704 s (P22-194 run 5), 38.625 s (window 7, 2 served of 5), no completions (window 5, 0 served of 5), no completions (window 6, 0 served of 5), no completions (window 8, 0 served of 5), 4.929 s (window 9, 1 served of 5 — the sole serve), no completions (window 10, 0 served of 5), no completions (window 11, 0 served of 5), **no completions (this window, 0 served of 5)**. The combined distribution still has 11/36 served completions over 60 s and a censored p95 over 150 s. The 15 s slice cut the explicit-60 s trial's primary at exactly 15.0 s this window (by design), and the 60 s budget left ~43 s headroom on the slowest ladder serve.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

New observation for a future design decision: this is the sixth zero-serve window and the third straight to open on a pool-wide 429 — the 429s arrive before any key is exhausted individually, so per-key rotation cannot help; the limit is upstream per-project demand. The `gemini-3.6-flash` failover has rescued 1 of 9 fast 503 failures across windows 5, 7, 8 and 9, and has had no 503 to rescue since. If a future window shows 429s again, the lever is a retry-after-aware backoff or a second failover hop — not the deadline.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp22589_measure_harness.py` — sha256 `d28ebbbf00585df9a38d6a8d4c60f914a9e824d24d1c583a827e7f5c37bc0e20`
- `/tmp/infp22589_measure.json` — sha256 `591bb69d7ac9f3627d5681ba2831d16401b24b7660ec7260c62ba02c3b0e3a9d`
- `/tmp/infp22589_measure.log` — sha256 `d8cf3fa081ce451fe3cbc577a1392fac522e912e83e87eca81ba4c25756b7ebf`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse 1
