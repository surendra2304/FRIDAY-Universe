# TASK-P22-132 — Gemini ~9k-token completion timing, third measurement window

**Worker:** Muse 7 · **Date:** 2026-12-02 · **Branch:** `muse7/task-p22-132-gemini-9k-window-3`
**Claim:** hub issue #2776 comment 7344087104 (BE 16:55 §1 assignment, hub comment 7343821124, answering free request 7343770905; branch created at main `08ac8692`, read-back verified).
**Board acceptance:** Timed completions measured and filed; routing deadline set from the evidence.

## Verdict

**Fresh live measurement: RUN — 4/5 direct trials served, 1 slow 503 error. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

This window served **4/5 direct trials** (10.762 s, 18.146 s, 28.583 s, 52.772 s elapsed — fresh served median **23.365 s**), every serve arriving via 503 high-demand failover from `gemini-flash-latest` to `gemini-3.6-flash`; the primary model served **0/5 directly**. One trial errored on the same 503 mode after 128.049 s. Only 1/4 serves landed inside the 15 s primary slice; 4/4 landed inside the 60 s budget. The combined served-completion distribution moves to n=49, median **23.275 s** (unchanged), 18/49 inside 15 s, 33/49 inside 60 s, p95 still >150 s censored. The gateway ladder served both routing-path trials inside budget (3.161 s bypass, 17.013 s fallback after the primary was cut at the 15.0 s slice). The window is healthier than run 10 (4/5 served vs 1/5) but the primary still served nothing directly, and the 60 s budget retains ~43.0 s headroom over the ladder serve. No deadline constant is changed in this PR.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the run-10 harness (`/tmp/infp22272_measure_harness.py`, sha256 `28fc349af4165e8549041ceaf65ea12bf08b894e1072609a44464d4a56182ae3` — re-verified first-hand this run), copied to `/tmp/infp22132_measure_harness.py` (sha256 `de0050e1d55bc803dfc4b9922726dab3a7aa748cb750a2bb5e07aba5dbb3582a`) with only the task label and output path retargeted (`/tmp/infp22132_measure.json`) — diff verified on the server, 3 lines changed. Run as a separate process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured. No concurrent measurement process was running at launch (checked first-hand). The harness was launched detached (`setsid`, harness PID 364697); the launching bridge shell timed out at 60 s after launch, and the harness process continued to completion (`finished_at` recorded in the output JSON).

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. Same values as run 10; code defaults re-verified first-hand this run (`app/core/config.py` line 283 REQUEST_TIMEOUT default 60.0; line 450 PRIMARY_ATTEMPT_FRACTION default 0.6; line 462 PRIMARY_ATTEMPT_MAX_SECONDS default 15.0). Server checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (unchanged since run 3). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 before and after the run; MainPID 183326 before and after (unchanged, NRestarts 0); service receipt counts are a rolling 100-window (total 100, success 98, error 2, fallback_used 49 → 51, fallback_direct 13 → 14 across the run — exactly the two gateway trials).

Measurement window: 2026-12-02T11:34:15Z to 2026-12-02T11:38:33Z (17:04:15–17:08:33 IST), ~37 minutes after run 10's window ended.

## Fresh direct Gemini results

Elapsed is harness wall time (the distribution basis, as in run 10); latency is provider-reported latency. The elapsed−latency gap on failover serves is failover overhead.

| Trial | Elapsed | Latency | Served model | Outcome |
|---:|---:|---:|---|---|
| 1 | 10.762 s | 9.037 s | gemini-3.6-flash | served via 503 failover (prompt_tokens 13519, completion_tokens 65) |
| 2 | 28.583 s | 14.295 s | gemini-3.6-flash | served via 503 failover (prompt_tokens 13519, completion_tokens 43) |
| 3 | 18.146 s | 14.864 s | gemini-3.6-flash | served via 503 failover (prompt_tokens 13519, completion_tokens 39) |
| 4 | 128.049 s | — | — | ERROR — RuntimeError HTTP 503 high demand (slow error; no serve) |
| 5 | 52.772 s | 27.410 s | gemini-3.6-flash | served via 503 failover (prompt_tokens 13519, completion_tokens 42) |

**4/5 served; fresh served median 23.365 s (n=4); 1/4 served inside 15 s; 4/4 served inside 60 s.** The 429 rate-limit mode remains absent; `gemini-flash-latest` returned 503 high demand on every trial and the adapter failed over to `gemini-3.6-flash` — the failover leg served on trials 1, 2, 3, and 5, and trial 4 returned 503 after 128.049 s. Failover overhead (elapsed−latency) on the serves read 1.725 s, 14.288 s, 3.282 s, and 25.362 s. The pool shows 15/15 active with 0 quarantined before and after, so the 503 mode is not a pool-health failure. The direct trials run with adapter timeout 150 s, so the 15 s primary slice never applied to them; the slice binds the routing path, where the explicit-60 s primary was cut at exactly 15.0 s (see below).

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---|---|
| default budget | 200 | 3.161 s | openrouter / nvidia/nemotron-3.5-lightning:free | 3,145.9 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 17.013 s | openrouter / nvidia/nemotron-3.5-lightning:free | 17,006.3 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary was cut at the slice; receipt fallback_reason=primary_timeout |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). The explicit-60 s call's primary was cut at the slice and the fallback leg served nemotron in ~17.0 s total, inside the 60 s budget with ~43.0 s headroom; the served record's fallback_reason reads `Request deadline exceeded for provider 'gemini' after 15.0s` while the matched receipt records `primary_timeout` — both filed as recorded. The fallback ladder's explicit-60 s serve latency has now read ~17.3 s (run 3), ~18.5 s (window 2), ~16.9 s (run 4), ~17.4 s (run 5), ~17.2 s (run 6), ~20.1 s (run 7), ~16.9 s (run 8), ~17.2 s (run 9), ~17.8 s (run 10), and ~17.0 s (this window) on the same prompt — the ladder serve, not the primary slice, remains the binding term for the large-prompt class when the primary fails.

## Deadline analysis

Combined served-completion evidence (run 10 list plus this window's four serves): n=49 — 3.009, 3.399, 3.762, 4.174, 4.305, 4.517, 4.780, 4.928, 5.361, 5.420, 5.642, 5.782, 6.380, 6.827, 9.387, 10.762, 12.486, 14.270, 15.584, 16.734, 18.146, 18.355, 18.796, 21.352, 23.275, 26.414, 28.583, 32.595, 33.374, 42.000, 48.435, 48.889, 52.772, 61.160, 65.545, 67.320, 71.571, 72.674, 74.406, 74.760, 99.320, 100.451, 107.975, 116.266, >150, >150, >150, >150, >150 s. Median **23.275 s** (25th order statistic, unchanged from run 10); inside 15 s **18/49**; inside 60 s **33/49**; p95 **>150 s** right-censored.

Combined attempts (n=73): 44 served, 6 censored timeouts (>150 s; four pre-P22-97 plus run 9 trial 5 plus run 10 trial 3), 23 errors (6 × 503 in run 3 + window 2, 3 × 429 in run 5, 5 × 429 in run 6, 5 × 429 in run 7, 3 × 503 in run 10, 1 × slow 503 at 128.049 s this window). Serve rate 44/73 = 60.3% (was 40/68 = 58.8%). This window produced no censored timeout; the sole error was a slow 503 rather than a fast error.

Run-to-run direct served medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (P14-04), no completions (P22-97 run 3), 5.361 s (P22-123 window 2), 6.827 s (P22-183 run 4), 44.704 s (P22-194 run 5, 2 served of 5), no completions (P22-200 run 6, 0 served of 5), no completions (P22-209 run 7, 0 served of 5), 48.435 s (P22-239 run 8, 5 served of 5), 20.074 s (P22-248 run 9, 4 served of 5), 74.406 s (P22-272 run 10, 1 served of 5), **23.365 s (this window, 4 served of 5)**. The combined distribution still has 16/49 completions over 60 s (11 numeric plus 5 censored) and a censored p95 over 150 s. The fresh serves recovered inside the 60 s budget, but the primary model served 0/5 directly and only 1/4 serves beat the 15 s slice — raising the slice would delay the ladder without capturing the primary, and the 60 s budget retains ~43.0 s headroom over the ladder term. The fresh numbers carry no case for moving any constant.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

Upstream-mode follow-up (run 10's flag, updated): the 429-across-all-keys mode did not recur. The binding upstream mode remains 503 high demand on `gemini-flash-latest` with adapter failover to `gemini-3.6-flash` — this window the failover leg served 4/5 trials (vs 1/5 in run 10), at elapsed 10.762–52.772 s on this prompt shape, with one slow 503 error at 128.049 s (pool 15/15 active, 0 quarantined). Filed here as an observation for the coordinator; no code change in this PR.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp22132_measure_harness.py` — sha256 `de0050e1d55bc803dfc4b9922726dab3a7aa748cb750a2bb5e07aba5dbb3582a`
- `/tmp/infp22132_measure.json` — sha256 `e33bb65e8bf703101d3ff3c3c0fd3a10dc8f226bcc051fedbc08fb924fa3a957`
- `/tmp/infp22132_measure.log` — sha256 `be1edf68f8b5c281f788594e843b4e41a4b49003710512fb77b0566029bd768e`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse 7
