# TASK-P22-434 — Gemini 9k-token completion timing, third measurement window

**Worker:** Muse TP1 · **Date:** 2026-12-03 · **Branch:** `musetp1/task-p22-434-inference-gemini-9k-timing`
**Claim:** hub issue #3204 comment 7372610871 (assigned WATCH545 §4; echoed BE 13:57 §2).
**Board acceptance:** Gemini completion time measured on about 9k-token prompts; routing deadline set from the evidence; numbers filed.

## Verdict

**Fresh live measurement: RUN. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

This window adds **zero completion-time observations**: all five direct trials failed fast on Gemini HTTP 503 (3.464 / 3.978 / 4.969 / 15.646 / 19.23 s), and the in-adapter failover to `gemini-3.6-flash` rescued 0/5 — the same shape as run 3 (P22-97, 0/5), the mirror image of window 2 (P22-123, 3/5 fast serves). The combined served-completion distribution is therefore **unchanged** (n=26, median ~21.0 s, 12/26 inside 15 s, 17/26 inside 60 s, p95 >150 s right-censored); the 15 s slice cut off no served completion this window, and the gateway ladder served both routing-path trials inside the 60 s budget (3.501 s and 18.509 s, ~41.5 s headroom on the slower). A window with no completions cannot move a deadline set from the combined distribution. No deadline constant is changed in this PR.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the TASK-P22-123 harness reviewed before re-running (`/tmp/infp22123_measure_harness.py`, sha256 `1e75a661563d245ed16fde8ec4d896f5e0e954e54015b10d5238dff6bab135ca`), copied to `/tmp/infp22434_measure_harness.py` (sha256 `0a867aa2d1a646cc40aa3fe58860a4030a82984f69f1e707791c5032d26c835a`) with only the task label and output path retargeted (`/tmp/infp22434_measure.json`) — diff verified on the server, 3 lines changed; `py_compile` clean. Run as a separate process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured.

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. All three unset in the Server 3 `.env` — code defaults apply, confirmed first-hand in `app/core/config.py` (REQUEST_TIMEOUT default 60.0 line 283; PRIMARY_ATTEMPT_FRACTION default 0.6 line 450; PRIMARY_ATTEMPT_MAX_SECONDS default 15.0 line 462). Server checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (unchanged since run 3). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 after the run; MainPID 415534 before and after (unchanged); NRestarts 0. Service receipt counts are a small recent window this run (total 2 → 4, success 2 → 4, error 0, fallback_used 0 → 2, fallback_direct 0 → 1 across the run — the two gateway trials; the two prior receipts in the window were groq reasoning calls at 06:54/06:56 UTC).

Measurement window: 2026-12-03T08:43:15Z to 2026-12-03T08:44:24Z (14:13:15–14:14:24 IST).

## Fresh direct Gemini results

| Trial | Elapsed | Upstream latency | Served model | Finish | Prompt tokens | Completion tokens | Outcome |
|---:|---:|---:|---|---:|---:|---:|---|
| 1 | 4.969 s | — | — | — | — | — | ERROR: RuntimeError, Gemini API temporarily unavailable (HTTP 503, high demand) |
| 2 | 15.646 s | — | — | — | — | — | ERROR: RuntimeError, Gemini API temporarily unavailable (HTTP 503, high demand) |
| 3 | 19.230 s | — | — | — | — | — | ERROR: RuntimeError, Gemini API temporarily unavailable (HTTP 503, high demand) |
| 4 | 3.978 s | — | — | — | — | — | ERROR: RuntimeError, Gemini API temporarily unavailable (HTTP 503, high demand) |
| 5 | 3.464 s | — | — | — | — | — | ERROR: RuntimeError, Gemini API temporarily unavailable (HTTP 503, high demand) |

**0/5 served; no completions timed.** Every trial raised the 503 and the in-adapter failover to `gemini-3.6-flash` rescued 0/5 — same as run 3's 0/5 and window 2's 0/2, against 5/5 in run 2 (P14-04). No trial hung: the longest elapsed was 19.230 s, a failed attempt. 0/5 completions inside 15 s and inside 60 s — because there were no completions at all, not because any completion was slow.

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---:|---|---|
| default budget | 200 | 3.501 s | openrouter / nvidia/nemotron-3.5-lightning:free | 3,485.7 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 18.509 s | openrouter / nvidia/nemotron-3.5-lightning:free | 18,503.6 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary failed; receipt fallback_reason=primary_timeout |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`); the served body records the large-class policy verbatim (prompt estimated at 12,638 tokens, over 7,000; Gemini primary misses the 15 s slice on this shape). The explicit-60 s call's primary failed after 4.1 s (`Request deadline exceeded for provider 'gemini' after 4.1s` — a fast 503 failover, not a 15 s slice cut) and the fallback leg served nemotron in ~18.5 s total, inside the 60 s budget with ~41.5 s headroom. The served bodies on both gateway trials open with a reasoning-style "thinking process" head — the fallback model's own output shape, not a routing defect. Both trials finished `length` (200/200 completion tokens). Unlike window 2 (ladder served in 3.227 s / 18.471 s), the ladder's fallback-leg latency is again ~18.5 s on the explicit-60 s trial — stable across three windows now (17.325 s run 3, 18.471 s window 2, 18.509 s here).

## Deadline analysis

Combined served-completion evidence (INF-023 combined n=18 + P14-04 n=5 + P22-97 run 3 n=0 + P22-123 window 2 n=3 + this window n=0): 3.009, 4.174, 4.305, 4.517, 4.780, 4.928, 5.361, 5.42, 5.642, 6.38, 9.387, 14.27, 15.584, 26.414, 32.595, 42.00, 48.889, 67.32, 71.571, 74.76, 99.32, 100.451, 116.266, >150, >150, >150 s. Median **~21.0 s** (unchanged); inside 15 s **12/26** (unchanged); inside 60 s **17/26** (unchanged); p95 **>150 s** right-censored (unchanged).

Combined attempts (n=38): 23 served, 4 censored timeouts (>150 s, all pre-P22-97), 11 fast-503 errors (6 before this window, 5 here). Serve rate 23/38 = 61% (was 23/33 = 70%). The serve-rate fall is entirely fast-503 volume, not slower completions — no new timing information entered the distribution.

Run-to-run direct medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (P14-04), no completions (P22-97 run 3), 5.361 s (P22-123 window 2, 3 served of 5), **no completions (this window, 0/5 fast 503s)**. Three consecutive windows at opposite extremes (0/5, then 3/5 fast, then 0/5) confirm the day-to-day variance dominates any single window; the combined distribution is the only sane basis for the deadline, and it is unchanged. The 15 s slice did not bind any served completion this window, and the 60 s budget left ~41 s headroom on the slowest ladder serve.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

Carried observation (unchanged from window 2): the fallback ladder's explicit-60 s serve latency has now read ~17.3 s (run 3), ~18.5 s (window 2) and ~18.5 s (this window) on the same prompt — stable, and it is the binding term for the large-prompt class when the primary fails, not the primary slice.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp22434_measure_harness.py` — sha256 `0a867aa2d1a646cc40aa3fe58860a4030a82984f69f1e707791c5032d26c835a`
- `/tmp/infp22434_measure.json` — sha256 `2676dba4fa5a2e34dd9be2f44e601c7fae9346a78961c67fe3b86eb816435764`
- `/tmp/infp22434_measure.log` — sha256 `c2d07fb7d278ebebd45c92753fd1ceb530cce37f4d04e349182197c65b9eb304`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse TP1
