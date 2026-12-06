# TASK-P22-612 — Inference: Gemini 9k-token timing window 14

**Worker:** Muse 1 · **Date:** 2026-12-04 · **Branch:** `muse1/task-p22-612-inference-gemini-window-14`
**Claim:** hub issue #3204 comment 7402364581 (10:55:29 IST; queue-2 assigned by WATCH590 §4).
**Board acceptance:** Measure Gemini completion time on n>=5 ~9k-token prompts (window 14, sequel of window 13); file numbers + any deadline change.

## Verdict

**Fresh live measurement: ZERO direct serves. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

This window served where window 13 served 0/5: **0/5 direct trials completed** — **5/5 failed fast on HTTP 429 rate limit across rotated keys** (0.275–0.691 s), the whole pool rate-limited from the window's start (the same end-state windows 8, 9, 10, 11, 12 and 13 reached). No 503 occurred, so no failover rescue was possible. The combined served-completion distribution is unchanged at n=36 (median 14.927 s), because this window adds no direct serves. The gateway ladder served both routing-path trials inside budget (2.96 s bypass; 16.93 s fallback after the 15.0 s slice cut the primary, by design). No new direct serve exists to move a deadline set from the combined distribution — and the failures are rate-limit, not deadline-bound: the 15 s slice cut no direct serve this window (there was none to cut). No deadline constant is changed in this PR.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the TASK-P22-589 harness (`/tmp/infp22589_measure_harness.py`, sha256 `d28ebbbf00585df9a38d6a8d4c60f914a9e824d24d1c583a827e7f5c37bc0e20`), copied to `/tmp/infp22612_measure_harness.py` (sha256 `e4f7b8812c45bff86472098f4527ac70efde834539df028d55c9e10b3370cf38`) with only the task label and output path retargeted (`/tmp/infp22612_measure.json`) — diff verified locally, 3 lines changed. The full 300-line harness was read first-hand before running (direct adapter trials + HTTP routing-path trials + receipt matching; no secret value printed or stored). Run as a separate (detached) process on FRIDAY-Server (Server 3), pid 486848, in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured.

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff — the two gateway trials are exactly the two new receipts (counts 32 → 34), so attribution is exact; no interloper receipt arrived during the window. One receipt note: one receipt arrived between window 13's end (31) and this run's pre-run read (32); the pre-run `/status` read and the first trial's before-read agree at 32, so the window itself is clean.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. Same values as windows 5, 7, 8, 9, 10, 11, 12 and 13. Server checkout `d26746300` (unchanged since window 12). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 after the run; MainPID 479087 before and after (unchanged; NRestarts 0).

Measurement window: 2026-12-04T05:26:21Z to 2026-12-04T05:26:43Z (10:56:21–10:56:43 IST).

## Fresh direct Gemini results

| Trial | Elapsed | Upstream latency | Served model | Finish | Prompt tokens | Completion tokens | Outcome |
|---:|---:|---:|---|---:|---:|---:|
| 1 | 0.567 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 2 | 0.289 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 3 | 0.287 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 4 | 0.691 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 5 | 0.275 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |

**0/5 served; no served median this window.** All five 429s failed in under 0.70 s each on HTTP 429 across rotated keys — the pool was rate-limited as a whole from the window's start, the same end-state windows 8, 9, 10, 11, 12 and 13 reached. No trial hung: the longest elapsed was 0.691 s, a fast failure, inside the 150 s adapter timeout. No 503 occurred, so the `gemini-3.6-flash` failover had nothing to rescue this window.

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---:|---:|
| default budget | 200 | 2.96 s | openrouter / nvidia/nemotron-3.5-lightning:free | 2,949.5 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 16.93 s | openrouter / nvidia/nemotron-3.5-lightning:free | 16,922.1 ms | fallback_used=true, fallback_direct=false | success via fallback after the 15.0 s slice cut the primary (primary_timeout); receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). The explicit-60 s trial is the contrast with window 13: there the gateway served the Gemini primary directly in 3.07 s; here the gateway attempted the primary and the 15.0 s slice cut it (fallback_reason `Request deadline exceeded for provider 'gemini' after 15.0s`), and the fallback then served nemotron in 16.93 s total (finish `length`, 726 content chars), inside the 60 s budget with ~43 s headroom. The default-budget bypass served nemotron in ~2.95 s (finish `length`, 727 content chars), inside the 60 s budget with ~57 s headroom.

## Deadline analysis

Combined served-completion evidence (window-9 n=36 set + windows 6, 10, 11, 12, 13 and 14's 0 serves — UNCHANGED): 3.009, 3.332, 3.399, 4.174, 4.305, 4.517, 4.780, 4.928, 4.929, 5.361, 5.42, 5.642, 5.782, 6.38, 6.827, 9.387, 12.486, 14.27, 15.584, 16.734, 23.275, 26.414, 32.595, 42.00, 48.889, 67.32, 71.571, 72.674, 73.918, 74.76, 99.32, 100.451, 116.266, >150, >150, >150 s. Median **14.927 s** (unchanged from windows 9, 10, 11, 12 and 13); inside 15 s **18/36** (unchanged); inside 60 s **25/36** (unchanged); p95 **>150 s** right-censored (unchanged).

Combined attempts (n=93): 33 served, 4 censored timeouts (>150 s, all pre-P22-97), 56 fast errors (16 × 503, 40 × 429). Serve rate 33/93 = 35.5% (was 33/88 = 37.5% at window 13). This window contributed 0 serves and 5 fast errors (5 × 429) — the eighth zero-serve window in the series (after windows 5, 6, 8, 10, 11, 12 and 13) and the fifth consecutive window to open on a pool-wide 429.

Run-to-run direct medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (P14-04), no completions (P22-97 run 3), 5.361 s (P22-123 window 2), 6.827 s (P22-183 run 4), 44.704 s (P22-194 run 5), 38.625 s (window 7, 2 served of 5), no completions (window 5, 0 served of 5), no completions (window 6, 0 served of 5), no completions (window 8, 0 served of 5), 4.929 s (window 9, 1 served of 5 — the sole serve), no completions (window 10, 0 served of 5), no completions (window 11, 0 served of 5), no completions (window 12, 0 served of 5), no completions (window 13, 0 served of 5), **no completions (this window, 0 served of 5)**. The combined distribution still has 11/36 served completions over 60 s and a censored p95 over 150 s. The 15 s slice cut the gateway primary this window by design, and the fallback still landed inside budget; the 60 s budget left ~43 s headroom on the slowest ladder serve.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

Definition disclosed for the paired verifier: the combined distribution above counts **direct-adapter serves only**, per the series' standing definition (gateway serves never entered it — windows 5–13 filed the same way). Neither gateway trial this window was a Gemini serve (both nemotron fallback), so there is no gateway serve to fold under any reading. The window-13 gateway Gemini serve (3.069 s) remains the series' only gateway primary serve — and this window's primary attempt was cut at the 15.0 s slice, so that serve reads as transient, not a new normal. The KEEP decision does not depend on it either way.

New observation for a future design decision: the explicit-60 s trial reasserts the INF-LLM-003 pattern (primary cut at the 15 s slice, fallback serves) after window 13's one-off primary serve — the primary's ability to serve this prompt shape is intermittent, not settled. If a future window shows 429s again, the lever is a retry-after-aware backoff or a second failover hop — not the deadline. The `gemini-3.6-flash` failover has rescued 1 of 9 fast 503 failures across windows 5, 7, 8 and 9, and has had no 503 to rescue since.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp22612_measure_harness.py` — sha256 `e4f7b8812c45bff86472098f4527ac70efde834539df028d55c9e10b3370cf38`
- `/tmp/infp22612_measure.json` — sha256 `c9d6ebb5e6367bb3805793ae049150ac776f319f2a932ade5c671bb4e1f301b8`
- `/tmp/infp22612_measure.log` — sha256 `eb71db9d3935ddc07cfd6c019d4983655c4733decb4e9dbde4651964ae927a70`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse 1
