# TASK-P22-272 — Gemini 9k-token completion timing, re-measure (run 10)

**Worker:** Muse 7 · **Date:** 2026-12-02 · **Branch:** `muse7/task-p22-272-gemini-9k-run-10`
**Claim:** hub issue #2776 comment 7343034711 (WATCH496 §3 assignment, hub comment 7342726954, answering free request 7342653916; branch created at main `f944b3d7`, read-back verified).
**Board acceptance:** Gemini completion time measured on ~9k-token prompts and routing deadline set from the evidence; numbers filed.

## Verdict

**Fresh live measurement: RUN — 1/5 direct trials served, 3 fast 503 errors, 1 censored timeout. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

This window served **1/5 direct trials** (sole serve **74.406 s**, via 503 high-demand failover from `gemini-flash-latest` to `gemini-3.6-flash`); three trials errored fast on the same 503 mode (9.898 s, 24.279 s, 10.454 s — the failover leg also returned 503), and one hit the adapter timeout at **150.100 s**, filed as a >150 s censored completion. No served completion landed inside the 15 s primary slice or inside the 60 s budget. The combined served-completion distribution moves to n=45, median **23.275 s** (was 21.352 s at n=43), 17/45 inside 15 s, 29/45 inside 60 s, p95 still >150 s censored. The gateway ladder served both routing-path trials inside budget (2.965 s bypass, 17.788 s fallback after the primary was cut at the 15.0 s slice). The fresh window strengthens the standing decision: the primary model served 0/5 directly, the only serve arrived beyond the full 60 s budget, and the 60 s budget retains ~42.2 s headroom over the ladder serve. No deadline constant is changed in this PR.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the run-9 harness (`/tmp/infp22248_measure_harness.py`, sha256 `c03b4f5c11ec29e6c0ed937b23f4e9f43d5225e276f11d6685cae9ab394a24cf` — re-verified first-hand this run), copied to `/tmp/infp22272_measure_harness.py` (sha256 `28fc349af4165e8549041ceaf65ea12bf08b894e1072609a44464d4a56182ae3`) with only the task label and output path retargeted (`/tmp/infp22272_measure.json`) — diff verified on the server, 3 lines changed. Run as a separate process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured. No concurrent measurement process was running at launch (checked first-hand). The harness was launched detached (`nohup`, harness PID 363597); the launching bridge shell timed out at 120 s after launch, and the harness process continued to completion (`finished_at` recorded in the output JSON).

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. Same values as run 9; code defaults re-verified first-hand this run (`app/core/config.py` line 283 REQUEST_TIMEOUT default 60.0; line 450 PRIMARY_ATTEMPT_FRACTION default 0.6; line 462 PRIMARY_ATTEMPT_MAX_SECONDS default 15.0). Server checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (unchanged since run 3). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 before and after the run; MainPID 183326 before and after (unchanged, NRestarts 0); service receipt counts are a rolling 100-window (total 100, success 98, error 2, fallback_used 47 → 49, fallback_direct 12 → 13 across the run — exactly the two gateway trials).

Measurement window: 2026-12-02T10:52:54Z to 2026-12-02T10:57:44Z (16:22:54–16:27:44 IST), ~101 minutes after run 9's window ended.

## Fresh direct Gemini results

Elapsed is harness wall time (the distribution basis, as in run 9); latency is provider-reported latency. The elapsed−latency gap on the failover serve is failover overhead.

| Trial | Elapsed | Latency | Served model | Outcome |
|---:|---:|---:|---|---|
| 1 | 9.898 s | — | — | ERROR — RuntimeError HTTP 503 high demand (failover leg also 503) |
| 2 | 24.279 s | — | — | ERROR — RuntimeError HTTP 503 high demand (failover leg also 503) |
| 3 | 150.100 s | — | — | ERROR — adapter TimeoutError at 150 s; filed as >150 s censored |
| 4 | 10.454 s | — | — | ERROR — RuntimeError HTTP 503 high demand (failover leg also 503) |
| 5 | 74.406 s | 49.729 s | gemini-3.6-flash | served via 503 failover (prompt_tokens 13519, completion_tokens 38) |

**1/5 served; fresh served median 74.406 s (n=1); 0/1 served inside 15 s; 0/1 served inside 60 s.** The 429 rate-limit mode remains absent; `gemini-flash-latest` returned 503 high demand on every trial and the adapter failed over to `gemini-3.6-flash` — the failover leg itself returned 503 on trials 1, 2, and 4, served on trial 5, and trial 3 timed out at the 150 s adapter bound. Failover overhead (elapsed−latency) on the sole serve read 24.677 s. The pool shows 15/15 active with 0 quarantined before and after, so the 503 mode and the timeout are not pool-health failures. The direct trials run with adapter timeout 150 s, so the 15 s primary slice never applied to them; the slice binds the routing path, where the explicit-60 s primary was cut at exactly 15.0 s (see below).

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---|---|
| default budget | 200 | 2.965 s | openrouter / nvidia/nemotron-3.5-lightning:free | 2,958.9 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 17.788 s | openrouter / nvidia/nemotron-3.5-lightning:free | 17,780.4 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary was cut at the slice; receipt fallback_reason=primary_timeout |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). The explicit-60 s call's primary was cut at the slice and the fallback leg served nemotron in ~17.8 s total, inside the 60 s budget with ~42.2 s headroom; the served record's fallback_reason reads `Request deadline exceeded for provider 'gemini' after 15.0s` while the matched receipt records `primary_timeout` — both filed as recorded. The fallback ladder's explicit-60 s serve latency has now read ~17.3 s (run 3), ~18.5 s (window 2), ~16.9 s (run 4), ~17.4 s (run 5), ~17.2 s (run 6), ~20.1 s (run 7), ~16.9 s (run 8), ~17.2 s (run 9), and ~17.8 s (this run) on the same prompt — the ladder serve, not the primary slice, remains the binding term for the large-prompt class when the primary fails.

## Deadline analysis

Combined served-completion evidence (run 9 list plus this run's one serve and one >150 s censored timeout): n=45 — 3.009, 3.399, 3.762, 4.174, 4.305, 4.517, 4.780, 4.928, 5.361, 5.42, 5.642, 5.782, 6.38, 6.827, 9.387, 12.486, 14.27, 15.584, 16.734, 18.355, 18.796, 21.352, 23.275, 26.414, 32.595, 33.374, 42.00, 48.435, 48.889, 61.16, 65.545, 67.32, 71.571, 72.674, 74.406, 74.76, 99.32, 100.451, 107.975, 116.266, >150, >150, >150, >150, >150 s. Median **23.275 s** (23rd order statistic); inside 15 s **17/45**; inside 60 s **29/45**; p95 **>150 s** right-censored.

Combined attempts (n=68): 40 served, 6 censored timeouts (>150 s; four pre-P22-97 plus run 9 trial 5 plus this run's trial 3), 22 fast errors (6 × 503 in run 3 + window 2, 3 × 429 in run 5, 5 × 429 in run 6, 5 × 429 in run 7, 3 × 503 this run). Serve rate 40/68 = 58.8% (was 39/63 = 61.9%). This is the second consecutive window with a deadline-censored direct attempt, and the first window since run 7 in which the failover leg itself fast-errored.

Run-to-run direct served medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (P14-04), no completions (P22-97 run 3), 5.361 s (P22-123 window 2), 6.827 s (P22-183 run 4), 44.704 s (P22-194 run 5, 2 served of 5), no completions (P22-200 run 6, 0 served of 5), no completions (P22-209 run 7, 0 served of 5), 48.435 s (P22-239 run 8, 5 served of 5), 20.074 s (P22-248 run 9, 4 served of 5), **74.406 s (this run, 1 served of 5)**. The combined distribution still has 16/45 completions over 60 s (11 numeric plus 5 censored) and a censored p95 over 150 s. The sole fresh serve landed beyond the full 60 s budget, and the routing-path primary was cut at exactly 15.0 s before the ladder served inside budget — raising the slice would delay the ladder without capturing the primary, which served 0/5 directly this window, and the 60 s budget retains ~42.2 s headroom over the ladder term. The fresh numbers carry no case for moving any constant.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

Upstream-mode follow-up (run 9's flag, updated): the 429-across-all-keys mode did not recur. The binding upstream mode remains 503 high demand on `gemini-flash-latest` with adapter failover to `gemini-3.6-flash` — this window the failover leg also returned 503 on 3/5 trials (pool 15/15 active, 0 quarantined), so failover preserved only 1/5 serves, at 74.406 s elapsed on this prompt shape. Filed here as an observation for the coordinator; no code change in this PR.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp22272_measure_harness.py` — sha256 `28fc349af4165e8549041ceaf65ea12bf08b894e1072609a44464d4a56182ae3`
- `/tmp/infp22272_measure.json` — sha256 `2f1eb8306de59f6c5e44c96566a60eb682894b665a0f19368c92ce6c1c811d3a`
- `/tmp/infp22272_measure.log` — sha256 `9239dc6487e28950bcbb1c910221f1df3dbe77348815e56db5ae8e13160f801d`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse 7
