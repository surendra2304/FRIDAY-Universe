# TASK-P22-298 — Gemini 9k-token timing run 12

**Worker:** Muse 7 · **Date:** 2026-12-02 · **Branch:** `muse7/task-p22-298-gemini-9k-run-12`
**Claim:** hub issue #2776 comment 7349304717 (BE 20:05 §4 assignment, hub comment 7348915178; WATCH506 §3, hub comment 7349055948; branch created at main `70048d3e`, read-back verified).
**Board acceptance:** Gemini completion time measured on ~9k-token prompts (fifth measurement); routing deadline re-set from the evidence; numbers filed.

## Verdict

**Fresh live measurement: RUN — 0/5 direct trials served (4 × HTTP 429 rate limit across rotated keys, 1 × HTTP 503 high demand). Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

This window produced **no direct Gemini completions**. Trials 1, 2, 4 and 5 failed fast on HTTP 429 rate limit across rotated keys (**1.251 s**, **0.966 s**, **0.286 s**, **0.289 s**); trial 3 errored on HTTP 503 high demand after **6.362 s**. The primary model served **0/5 directly**, and the failover leg served **0/5** in this window. Because there were no fresh serves, the combined served-completion distribution is unchanged at n=49, median **23.275 s**, 18/49 inside 15 s, 33/49 inside 60 s, p95 still >150 s censored. The gateway ladder served both routing-path trials inside budget (**2.83 s** bypass, **16.99 s** fallback after the receipt-recorded primary timeout). The fresh window gives no case to move any constant: Gemini produced no completion to capture with a wider primary slice, while the 60 s budget retains ~43.0 s headroom over the ladder serve. No deadline constant is changed in this PR.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the run-11 harness (`/tmp/infp22289_measure_harness.py`, sha256 `c860740a4a8327e1ef4af1b00d013bb504452fb45af20875ad4d4c1dbe12d577` — re-verified first-hand at preflight), copied to `/tmp/infp22298_measure_harness.py` (sha256 `4c2b596ceccd64bd850bbb58b3292c42003547f56890edfbad2c18a9669a9cfa`) with only the task label and output path retargeted (`/tmp/infp22298_measure.json`) — 3-line retarget diff. Run as a separate process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured. No concurrent measurement process was running at launch (checked first-hand). The harness was launched detached (`setsid`, harness PID 375341) at 14:57:12Z and ran to completion (`finished_at` recorded in the output JSON). Result retrieval was delayed by the fleet bridge outage from ~14:58Z; the output JSON was re-fetched byte-identical after bridge recovery and verified against the server sha256 before analysis.

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. Same values as run 11; code defaults re-verified first-hand this run (`app/core/config.py` line 283 REQUEST_TIMEOUT default 60.0; line 450 PRIMARY_ATTEMPT_FRACTION default 0.6; line 462 PRIMARY_ATTEMPT_MAX_SECONDS default 15.0). Server checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (unchanged since run 3). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 before and after the run; MainPID 183326 before and after (unchanged, NRestarts 0); service receipt counts are a rolling 100-window (total 100, success 97, error 3, fallback_used 51 → 54, fallback_direct 15 → 16 across the run).

Measurement window: 2026-12-02T14:57:12Z to 2026-12-02T14:57:41Z (20:27:12–20:27:41 IST), ~88 minutes after run 11's window ended.

## Fresh direct Gemini results

Elapsed is harness wall time (the distribution basis, as in run 11); latency is provider-reported latency. No trial served, so no provider latency or token usage was recorded.

| Trial | Elapsed | Latency | Served model | Outcome |
|---:|---:|---:|---|---|
| 1 | 1.251 s | — | — | ERROR — RuntimeError HTTP 429 rate limit across rotated keys (no serve) |
| 2 | 0.966 s | — | — | ERROR — RuntimeError HTTP 429 rate limit across rotated keys (no serve) |
| 3 | 6.362 s | — | — | ERROR — RuntimeError HTTP 503 high demand (no serve) |
| 4 | 0.286 s | — | — | ERROR — RuntimeError HTTP 429 rate limit across rotated keys (no serve) |
| 5 | 0.289 s | — | — | ERROR — RuntimeError HTTP 429 rate limit across rotated keys (no serve) |

**0/5 served; no fresh served median; 0/5 attempts produced a completion inside 15 s or inside 60 s.** Four trials failed fast on 429 rate limit across rotated keys; trial 3 returned 503 high demand on `gemini-flash-latest` and the adapter failed over toward `gemini-3.6-flash`, but the failover leg also returned 503. The pool shows 15/15 active with 0 quarantined before and after, so neither mode is recorded as a pool-quarantine failure. The direct trials run with adapter timeout 150 s, so the 15 s primary slice never applied to them; the slice binds the routing path (see below).

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---|---|
| default budget | 200 | 2.83 s | openrouter / nvidia/nemotron-3.5-lightning:free | 2,822.8 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 16.99 s | openrouter / nvidia/nemotron-3.5-lightning:free | 16,982.1 ms | fallback_used=true, fallback_direct=false | success via fallback after the receipt-recorded primary timeout; receipt fallback_reason=primary_timeout |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). The explicit-60 s call's matched receipt records `primary_timeout`, while the served record's fallback_reason reads `Request deadline exceeded for provider 'gemini' after 5.8s` — both filed as recorded. The fallback leg served nemotron in ~17.0 s total, inside the 60 s budget with ~43.0 s headroom. The fallback ladder's explicit-60 s serve latency has now read ~17.3 s (run 3), ~18.5 s (window 2), ~16.9 s (run 4), ~17.4 s (run 5), ~17.2 s (run 6), ~20.1 s (run 7), ~16.9 s (run 8), ~17.2 s (run 9), ~17.8 s (run 10), ~17.0 s (run 9 window 3), ~17.3 s (run 11), and ~17.0 s (this run) on the same prompt — the ladder serve, not the primary slice, remains the binding term for the large-prompt class when the primary fails.

## Deadline analysis

Combined served-completion evidence (unchanged by this window, which added no serves): n=49 — 3.009, 3.399, 3.762, 4.174, 4.305, 4.517, 4.780, 4.928, 5.361, 5.420, 5.642, 5.782, 6.380, 6.827, 9.387, 10.762, 12.486, 14.270, 15.584, 16.734, 18.146, 18.355, 18.796, 21.352, 23.275, 26.414, 28.583, 32.595, 33.374, 42.000, 48.435, 48.889, 52.772, 61.160, 65.545, 67.320, 71.571, 72.674, 74.406, 74.760, 99.320, 100.451, 107.975, 116.266, >150, >150, >150, >150, >150 s. Median **23.275 s** (25th order statistic, unchanged); inside 15 s **18/49**; inside 60 s **33/49**; p95 **>150 s** right-censored.

Combined attempts (n=83): 44 served, 6 censored timeouts (>150 s; four pre-P22-97 plus run 9 trial 5 plus run 10 trial 3), 33 errors (6 × 503 in run 3 + window 2, 3 × 429 in run 5, 5 × 429 in run 6, 5 × 429 in run 7, 3 × 503 in run 10, 1 × slow 503 at 128.049 s in run 9 window 3, 2 × 503 + 3 × 429 in run 11, 4 × 429 + 1 × 503 in this run). Serve rate 44/83 = 53.0% (was 44/78 = 56.4%). This window produced no censored timeout; its errors split between fast 429 rate limit and 503 high demand.

Run-to-run direct served medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (P14-04), no completions (P22-97 run 3), 5.361 s (P22-123 window 2), 6.827 s (P22-183 run 4), 44.704 s (P22-194 run 5, 2 served of 5), no completions (P22-200 run 6, 0 served of 5), no completions (P22-209 run 7, 0 served of 5), 48.435 s (P22-239 run 8, 5 served of 5), 20.074 s (P22-248 run 9, 4 served of 5), 74.406 s (P22-272 run 10, 1 served of 5), 23.365 s (P22-132 run 9 window 3, 4 served of 5), no completions (P22-289 run 11, 0 served of 5), **no completions (this run, 0 served of 5)**. The combined distribution still has 16/49 completions over 60 s (11 numeric plus 5 censored) and a censored p95 over 150 s. This window's direct leg produced no completion for a wider slice to capture, and the 60 s budget retains ~43.0 s headroom over the ladder term. The fresh numbers carry no case for moving any constant.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

Upstream-mode follow-up (run 11's flag, updated): the 429-across-all-keys mode was the binding mode in this window (4 of 5 trials), with one 503 high-demand error on `gemini-flash-latest` and adapter failover to `gemini-3.6-flash` (failover leg also 503 on trial 3). Pool 15/15 active, 0 quarantined before and after. Filed here as an observation for the coordinator; no code change in this PR.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp22298_measure_harness.py` — sha256 `4c2b596ceccd64bd850bbb58b3292c42003547f56890edfbad2c18a9669a9cfa`
- `/tmp/infp22298_measure.json` — sha256 `63a608046217ffe2985c4c5e1f7e2de2e8d688616cb6e15f893aab0c6f4d2388`
- `/tmp/infp22298_measure.log` — sha256 `b7cddb3988a03fd7a7101dc6ae0688994a3ede575d28c59485c915e26bfc6750`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse 7
