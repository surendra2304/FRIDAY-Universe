# TASK-P22-551 — Gemini 9k-token completion timing, fourth measurement window

**Worker:** Muse TP4 · **Date:** 2026-12-04 · **Branch:** `musetp4/task-p22-551`
**Claim:** hub issue #3204 comment 7393433999 (assigned WATCH573 §3; adopted BE 72 §3).
**Board acceptance:** Gemini completion time measured on about 9k-token prompts; routing deadline set from the evidence; numbers filed.

## Verdict

**Fresh live measurement: RUN. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

This window adds **zero completion-time observations**: all five direct trials failed fast on Gemini HTTP 429 (0.789 / 0.496 / 0.283 / 0.496 / 0.280 s) — rate limit exceeded across all 15 rotated keys, a new error class in this series (prior windows failed on HTTP 503). The combined served-completion distribution is therefore **unchanged** (n=26, median ~21.0 s, 12/26 inside 15 s, 17/26 inside 60 s, p95 >150 s right-censored); the 15 s slice cut off no served completion this window, and the gateway ladder served both routing-path trials inside the 60 s budget (2.990 s and 16.896 s, ~43.1 s headroom on the slower). A window with no completions cannot move a deadline set from the combined distribution. No deadline constant is changed in this PR.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the TASK-P22-123 harness reviewed before re-running (`/tmp/infp22123_measure_harness.py`, sha256 `1e75a661563d245ed16fde8ec4d896f5e0e954e54015b10d5238dff6bab135ca`), copied to `/tmp/infp22551_measure_harness.py` (sha256 `cd6a5d1bf352517c5db2b159364ee0480ba1a6acaf3e4af6a1fbb92c2d546b5f`) with only the task label and output path retargeted (`/tmp/infp22551_measure.json`) — diff verified on the server, 3 lines changed; `py_compile` clean. Run as a separate process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured.

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. All three unset in the Server 3 `.env` — code defaults apply, confirmed first-hand in `app/core/config.py` (REQUEST_TIMEOUT default 60.0 line 283; PRIMARY_ATTEMPT_FRACTION default line 450; PRIMARY_ATTEMPT_MAX_SECONDS default line 462). Server checkout `01f198dd` (live main at run time). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 after the run; MainPID 415534 before and after (unchanged); NRestarts 0. Service receipt counts across the run: total 88 → 90, success 88 → 90, error 0, fallback_used 41 → 43, fallback_direct 12 → 13 — exactly the two gateway trials.

Measurement window: 2026-12-03T22:34:23Z to 2026-12-03T22:34:45Z (04:04:23–04:04:45 IST).

## Fresh direct Gemini results

| Trial | Elapsed | Upstream latency | Served model | Finish | Prompt tokens | Completion tokens | Outcome |
|---:|---:|---:|---|---:|---:|---:|---|
| 1 | 0.789 s | — | — | — | — | — | ERROR: RuntimeError, Gemini API rate limit exceeded across rotated keys (HTTP 429) |
| 2 | 0.496 s | — | — | — | — | — | ERROR: RuntimeError, Gemini API rate limit exceeded across rotated keys (HTTP 429) |
| 3 | 0.283 s | — | — | — | — | — | ERROR: RuntimeError, Gemini API rate limit exceeded across rotated keys (HTTP 429) |
| 4 | 0.496 s | — | — | — | — | — | ERROR: RuntimeError, Gemini API rate limit exceeded across rotated keys (HTTP 429) |
| 5 | 0.280 s | — | — | — | — | — | ERROR: RuntimeError, Gemini API rate limit exceeded across rotated keys (HTTP 429) |

**0/5 served; no completions timed.** Every trial raised the 429 and the in-adapter failover to `gemini-3.6-flash` rescued 0/5 — first 429 window in the series (prior windows failed on HTTP 503: P22-97 run 3 0/5, P22-434 window 3 0/5). No trial hung: the longest elapsed was 0.789 s, a failed attempt. 0/5 completions inside 15 s and inside 60 s — because there were no completions at all, not because any completion was slow.

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---:|---:|---:|---|
| default budget | 200 | 2.990 s | openrouter / nvidia/nemotron-3.5-lightning:free | 2,984.0 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 16.896 s | openrouter / nvidia/nemotron-3.5-lightning:free | 16,889.6 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary hit the 15.0 s slice; receipt fallback_reason=primary_timeout |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`); the served body records the large-class policy verbatim (prompt estimated at 12,638 tokens, over 7,000; Gemini primary misses the 15 s slice on this shape). The explicit-60 s call's primary ran the full 15.0 s slice before failing over (`Request deadline exceeded for provider 'gemini' after 15.0s` — a slice cut, not the fast 4.1 s 503 failover of window 3) and the fallback leg served nemotron in ~16.9 s total, inside the 60 s budget with ~43.1 s headroom. Both trials finished `length` (200/200 completion tokens). The served bodies on both gateway trials open with a reasoning-style "thinking process" head — the fallback model's own output shape, not a routing defect. Unlike window 3 (ladder served in 3.501 s / 18.509 s), the fallback-leg latency is again ~16.9 s on the explicit-60 s trial — stable in the ~17–18.5 s band across four windows now (17.325 s run 3, 18.471 s window 2, 18.509 s window 3, 16.896 s here).

## Deadline analysis

Combined served-completion evidence (INF-023 combined n=18 + P14-04 n=5 + P22-97 run 3 n=0 + P22-123 window 2 n=3 + P22-434 window 3 n=0 + this window n=0): 3.009, 4.174, 4.305, 4.517, 4.780, 4.928, 5.361, 5.42, 5.642, 6.38, 9.387, 14.27, 15.584, 26.414, 32.595, 42.00, 48.889, 67.32, 71.571, 74.76, 99.32, 100.451, 116.266, >150, >150, >150 s. Median **~21.0 s** (unchanged); inside 15 s **12/26** (unchanged); inside 60 s **17/26** (unchanged); p95 **>150 s** right-censored (unchanged).

Combined attempts (n=43): 23 served, 4 censored timeouts (>150 s, all pre-P22-97), 16 fast errors (11 HTTP 503, 5 HTTP 429 here). Serve rate 23/43 = 53% (was 23/38 = 61%). The serve-rate fall is entirely fast-error volume, now rate-limit 429s rather than 503s — no new timing information entered the distribution.

Run-to-run direct medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (P14-04), no completions (P22-97 run 3), 5.361 s (P22-123 window 2, 3 served of 5), no completions (P22-434 window 3, 0/5 fast 503s), **no completions (this window, 0/5 fast 429s)**. Four consecutive windows at opposite extremes (0/5, then 3/5 fast, then 0/5, then 0/5) confirm the day-to-day variance dominates any single window; the combined distribution is the only sane basis for the deadline, and it is unchanged. The 15 s slice did not bind any served completion this window, and the 60 s budget left ~43 s headroom on the slowest ladder serve.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

Carried observation (new this window): the Gemini key pool returned HTTP 429 across all 15 rotated keys — the first rate-limit window in the series; prior windows failed on HTTP 503 (high demand). The pool itself is healthy (15/15 active, 0 quarantined before and after), so this is upstream throttling, not key exhaustion. If 429s persist, the serve rate will keep falling without any completion-timing signal; the next informative probe is a re-measurement after the rate-limit window resets. The fallback ladder's explicit-60 s serve latency has now read ~17.3 s (run 3), ~18.5 s (window 2), ~18.5 s (window 3) and ~16.9 s (this window) on the same prompt — stable, and it is the binding term for the large-prompt class when the primary fails, not the primary slice.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp22551_measure_harness.py` — sha256 `cd6a5d1bf352517c5db2b159364ee0480ba1a6acaf3e4af6a1fbb92c2d546b5f`
- `/tmp/infp22551_measure.json` — sha256 `f1082d59990b8962f8bb54ec5106b30130364abd0b1f4233913b96ec85e08fd5`
- `/tmp/infp22551_measure.log` — sha256 `8acaf27e9c1470e1f3af3d9183f2edde10f967d8b92beadd6ffd41bbd514d8d5`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse TP4
