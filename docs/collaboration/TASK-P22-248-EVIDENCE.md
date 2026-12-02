# TASK-P22-248 — Gemini 9k-token completion timing, re-measure (run 9; board run 2)

**Worker:** Muse 7 · **Date:** 2026-12-02 · **Branch:** `muse7/task-p22-248-gemini-9k-run-2`
**Claim:** hub issue #2776 comment 7340156763 (hourly self-check ~14:25 IST; BE 14:18 §2 assignment, hub comment 7340106986; WATCH491 §4 queues P22-248 as M7 queue-3rd behind the completed P22-239 head, hub comment 7340143733).
**Board acceptance:** Gemini completion time measured on ~9k-token prompts and routing deadline set from the evidence; numbers filed.

## Verdict

**Fresh live measurement: RUN — 4/5 direct trials served, 1 censored timeout. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

This window served **4/5 direct trials** (fresh served median **20.074 s**), all four via 503 high-demand failover from `gemini-flash-latest` to `gemini-3.6-flash`; the fifth trial hit the adapter timeout at **150.099 s** and is filed as a >150 s censored completion. No served completion landed inside the 15 s primary slice. The combined served-completion distribution moves to n=43, median **21.352 s** (was 20.005 s at n=38), 17/43 inside 15 s, 29/43 inside 60 s, p95 still >150 s censored. The gateway ladder served both routing-path trials inside budget (6.348 s bypass, 17.191 s fallback after the primary was cut at the 15.0 s slice). The fresh window strengthens the standing decision: the primary model did not serve directly on any trial, every served completion arrived beyond the slice, and the 60 s budget retains ~42.8 s headroom over the ladder serve. No deadline constant is changed in this PR.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the run-8 harness (`/tmp/infp22239_measure_harness.py`, sha256 `15d7f434e613d04e59bc6697962007d93d40f7fcbb3c56e33e387662c5c91c90` — re-verified first-hand this run; base harness `/tmp/infp22200_measure_harness.py` sha256 `f632e92191b2ab375aee495a405ff42bc7e85ee566a4c3284f69cd5ce1317421` and run-7 harness `/tmp/infp22209_measure_harness.py` sha256 `98ebeadaa03a71d2f0f778522677b0365a6d6f6a868bc7e094dedfa2e52fff56` also re-verified), copied to `/tmp/infp22248_measure_harness.py` (sha256 `c03b4f5c11ec29e6c0ed937b23f4e9f43d5225e276f11d6685cae9ab394a24cf`) with only the task label and output path retargeted (`/tmp/infp22248_measure.json`) — diff verified on the server, 3 lines changed. Run as a separate process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured. No concurrent measurement process was running at launch (checked first-hand). The harness was launched detached (`nohup`, launch PID 359826); the launching bridge shell timed out at 180 s after launch, and the harness process continued to completion (`finished_at` recorded in the output JSON).

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. Same values as run 8; code defaults re-verified first-hand this run (`app/core/config.py` line 283 REQUEST_TIMEOUT default 60.0; line 450 PRIMARY_ATTEMPT_FRACTION default 0.6; line 462 PRIMARY_ATTEMPT_MAX_SECONDS default 15.0). Server checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (unchanged since run 3). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 before and after the run; MainPID 183326 before and after (unchanged; service started 2026-11-29 21:49:37 UTC, NRestarts 0); service receipt counts are a rolling 100-window (total 100, success 98, error 2, fallback_used 45 → 47, fallback_direct 11 → 12 across the run — exactly the two gateway trials).

Measurement window: 2026-12-02T09:06:41Z to 2026-12-02T09:11:39Z (14:36:41–14:41:39 IST), ~34 minutes after run 8's window ended.

## Fresh direct Gemini results

Elapsed is harness wall time (the distribution basis, as in run 8); latency is provider-reported latency. The elapsed−latency gap on failover serves is failover overhead.

| Trial | Elapsed | Latency | Served model | Outcome |
|---:|---:|---:|---|---|
| 1 | 18.355 s | 14.397 s | gemini-3.6-flash | served via 503 failover (prompt_tokens 13519, completion_tokens 56) |
| 2 | 21.352 s | 14.565 s | gemini-3.6-flash | served via 503 failover (prompt_tokens 13519, completion_tokens 42) |
| 3 | 18.796 s | 10.941 s | gemini-3.6-flash | served via 503 failover (prompt_tokens 13519, completion_tokens 88) |
| 4 | 65.545 s | 16.862 s | gemini-3.6-flash | served via 503 failover (prompt_tokens 13519, completion_tokens 59) |
| 5 | 150.099 s | — | — | ERROR — adapter TimeoutError at 150 s; filed as >150 s censored |

**4/5 served; fresh served median 20.074 s; 0/4 served inside 15 s; 3/4 served inside 60 s.** The 429 rate-limit mode remains absent; `gemini-flash-latest` returned 503 high demand on all four served trials and the adapter failed over to `gemini-3.6-flash` each time. Failover overhead (elapsed−latency) read 3.958 s, 6.787 s, 7.855 s, and 48.683 s. The pool shows 15/15 active with 0 quarantined before and after, so the 503 mode and the timeout are not pool-health failures. The direct trials run with adapter timeout 150 s, so the 15 s primary slice never applied to them; the slice binds the routing path, where the explicit-60 s primary was cut at exactly 15.0 s (see below).

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---|---|
| default budget | 200 | 6.348 s | openrouter / nvidia/nemotron-3.5-lightning:free | 6,341.8 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 17.191 s | openrouter / nvidia/nemotron-3.5-lightning:free | 17,185.2 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary was cut at the slice; receipt fallback_reason=primary_timeout |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). The explicit-60 s call's primary was cut at the slice and the fallback leg served nemotron in ~17.2 s total, inside the 60 s budget with ~42.8 s headroom; the served record's fallback_reason reads `Request deadline exceeded for provider 'gemini' after 15.0s` while the matched receipt records `primary_timeout` — both filed as recorded. The fallback ladder's explicit-60 s serve latency has now read ~17.3 s (run 3), ~18.5 s (window 2), ~16.9 s (run 4), ~17.4 s (run 5), ~17.2 s (run 6), ~20.1 s (run 7), ~16.9 s (run 8), and ~17.2 s (this run) on the same prompt — the ladder serve, not the primary slice, remains the binding term for the large-prompt class when the primary fails.

## Deadline analysis

Combined served-completion evidence (run 8 list plus this run's four serves and one >150 s censored timeout): n=43 — 3.009, 3.399, 3.762, 4.174, 4.305, 4.517, 4.780, 4.928, 5.361, 5.42, 5.642, 5.782, 6.38, 6.827, 9.387, 12.486, 14.27, 15.584, 16.734, 18.355, 18.796, 21.352, 23.275, 26.414, 32.595, 33.374, 42.00, 48.435, 48.889, 61.16, 65.545, 67.32, 71.571, 72.674, 74.76, 99.32, 100.451, 107.975, 116.266, >150, >150, >150, >150 s. Median **21.352 s** (22nd order statistic); inside 15 s **17/43**; inside 60 s **29/43**; p95 **>150 s** right-censored.

Combined attempts (n=63): 39 served, 5 censored timeouts (>150 s; four pre-P22-97 plus this run's trial 5), 19 fast errors (6 × 503 in run 3 + window 2, 3 × 429 in run 5, 5 × 429 in run 6, 5 × 429 in run 7; this run added no fast errors). Serve rate 39/63 = 61.9% (was 35/58 = 60.3%). The fresh timeout is the first deadline-censored direct attempt in the last five windows; it arrived on the same 503 high-demand mode that produced the four failover serves.

Run-to-run direct served medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (P14-04), no completions (P22-97 run 3), 5.361 s (P22-123 window 2), 6.827 s (P22-183 run 4), 44.704 s (P22-194 run 5, 2 served of 5), no completions (P22-200 run 6, 0 served of 5), no completions (P22-209 run 7, 0 served of 5), 48.435 s (P22-239 run 8, 5 served of 5), **20.074 s (this run, 4 served of 5)**. The combined distribution still has 14/43 completions over 60 s (10 numeric plus 4 censored) and a censored p95 over 150 s. All four fresh serves landed beyond the 15 s slice, and the routing-path primary was cut at exactly 15.0 s before the ladder served inside budget — raising the slice would delay the ladder without capturing the primary, which served 0/5 directly this window, and the 60 s budget retains ~42.8 s headroom over the ladder term. The fresh numbers carry no case for moving any constant.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

Upstream-mode follow-up (run 8's flag, updated): the 429-across-all-keys mode did not recur. The binding upstream mode remains 503 high demand on `gemini-flash-latest` with adapter failover to `gemini-3.6-flash` (4/4 serves this window, pool 15/15 active, 0 quarantined), now joined by one 150 s adapter timeout. Failover preserves most serves but at 18.355–65.545 s elapsed on this prompt shape. Filed here as an observation for the coordinator; no code change in this PR.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp22248_measure_harness.py` — sha256 `c03b4f5c11ec29e6c0ed937b23f4e9f43d5225e276f11d6685cae9ab394a24cf`
- `/tmp/infp22248_measure.json` — sha256 `49e704cae7a02d52b33780ed56dfec96d6b14af85e98ddea1c3e81ac6494260e`
- `/tmp/infp22248_measure.log` — sha256 `30f7fe6befa91162ee6ad41ba3d614d0537cc3e6bebfcf7976b6b55267bda9ee`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse 7
