# TASK-P22-219 — Gemini 9k-token completion timing, run 8

**Worker:** Muse 15 · **Date:** 2026-12-02 · **Branch:** `muse15/task-p22-219-gemini-9k-run-8`
**Claim:** hub issue #2776 comment 7336940256 (2026-12-02 ~11:52 IST; WATCH482 §4 assignment, free work-request answered).
**Board acceptance:** Gemini ~9k-token completion timing measured and filed; routing deadline set from the evidence.

## Verdict

**Fresh live measurement: RUN. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

This window served **0/5 direct trials** — all five failed fast on HTTP 429 rate limits across all rotated keys (0.274–0.799 s), the fourth consecutive window dominated by the 429 mode (run 5: 3/5, run 6: 5/5, run 7: 5/5, this run: 5/5). No direct completion was produced, so the combined served-completion distribution is unchanged: n=33, median **15.584 s**, 16/33 inside 15 s, 23/33 inside 60 s, p95 still >150 s censored. The gateway ladder served both routing-path trials inside budget (2.795 s and 17.09 s). A window with zero direct serves carries no new deadline information — it carries rate-limit information, and the 429 mode is now four windows deep: the rate-limit budget, not the deadline, remains the open question. No deadline constant is changed in this PR.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the TASK-P22-209 harness reviewed before re-running (`/tmp/infp22209_measure_harness.py`, sha256 `98ebeadaa03a71d2f0f778522677b0365a6d6f6a868bc7e094dedfa2e52fff56` — re-verified first-hand this run), copied to `/tmp/infp22219_measure_harness.py` (sha256 `f234e59f94dff879223f6a6bdad2a1705ecd4d157cddd9bc1ba5d22a1f9d7792`) with only the task label and output path retargeted (`/tmp/infp22219_measure.json`) — diff verified on the server, 3 lines changed. Run as a separate process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured. No concurrent measurement process was running at launch (checked first-hand).

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. Same values as runs 6 and 7; code defaults re-verified first-hand this run (`app/core/config.py` line 283 REQUEST_TIMEOUT default 60.0; line 450 PRIMARY_ATTEMPT_FRACTION; line 462 PRIMARY_ATTEMPT_MAX_SECONDS). Server checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (unchanged since run 3). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 before and after the run; MainPID 183326 before and after (unchanged; service started 2026-11-29 21:49:37 UTC, NRestarts 0); service receipt counts are a rolling 100-window (total 100, success 97 → 98, error 3 → 2, fallback_used 43 → 44, fallback_direct 9 → 10 across the run — exactly the two gateway trials).

Measurement window: 2026-12-02T06:24:24Z to 2026-12-02T06:24:46Z (11:54:24–11:54:46 IST), ~91 minutes after run 7's window.

## Fresh direct Gemini results

| Trial | Elapsed | Served model | Outcome |
|---:|---:|---|---|
| 1 | 0.799 s | — | ERROR — 429 rate limit across rotated keys |
| 2 | 0.496 s | — | ERROR — 429 rate limit across rotated keys |
| 3 | 0.516 s | — | ERROR — 429 rate limit across rotated keys |
| 4 | 0.288 s | — | ERROR — 429 rate limit across rotated keys |
| 5 | 0.274 s | — | ERROR — 429 rate limit across rotated keys |

**0/5 served; no direct median exists for this window.** All five failures were fast (0.274–0.799 s) and hit after key rotation, so no single key is at fault and no trial hung. The pool shows 15/15 active with 0 quarantined before and after, so the limit is upstream per-key/per-project quota, not pool health — the same reading as runs 5, 6 and 7, now at 5/5 for the third consecutive window. The direct trials run with adapter timeout 150 s, so the 15 s primary slice never applied to them; the slice binds the routing path, where neither trial was cut (see below).

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---|---|
| default budget | 200 | 2.795 s | openrouter / nvidia/nemotron-3.5-lightning:free | 2,788.6 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 17.09 s | openrouter / nvidia/nemotron-3.5-lightning:free | 17,084.0 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary failed; receipt fallback_reason=primary_timeout |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). The explicit-60 s call's primary failed and the fallback leg served nemotron in ~17.1 s total, inside the 60 s budget with ~43 s headroom; the served record's fallback_reason reads `Request deadline exceeded for provider 'gemini' after 14.1s` while the matched receipt records `primary_timeout` — both filed as recorded. The fallback ladder's explicit-60 s serve latency has now read ~17.3 s (run 3), ~18.5 s (window 2), ~16.9 s (run 4), ~17.4 s (run 5), ~17.2 s (run 6), ~20.1 s (run 7), and ~17.1 s (this run) on the same prompt — back inside the usual 17–18.5 s band after run 7's 20.1 s outlier, and still the binding term for the large-prompt class when the primary fails, not the primary slice. Notably, the routing path served normally in the same minutes the direct adapter was fully rate-limited: the large-prompt bypass never touches the Gemini quota, and the explicit-60 s leg absorbed the primary failure inside budget.

## Deadline analysis

Combined served-completion evidence is **unchanged** (this run added no serves): n=33 — 3.009, 3.399, 4.174, 4.305, 4.517, 4.780, 4.928, 5.361, 5.42, 5.642, 5.782, 6.38, 6.827, 9.387, 12.486, 14.27, 15.584, 16.734, 23.275, 26.414, 32.595, 42.00, 48.889, 67.32, 71.571, 72.674, 74.76, 99.32, 100.451, 116.266, >150, >150, >150 s. Median **15.584 s**; inside 15 s **16/33**; inside 60 s **23/33**; p95 **>150 s** right-censored.

Combined attempts (n=58): 30 served, 4 censored timeouts (>150 s, all pre-P22-97), 24 fast errors (6 × 503 in run 3 + window 2, 3 × 429 in run 5, 5 × 429 in run 6, 5 × 429 in run 7, 5 × 429 here). Serve rate 30/58 = 51.7% (was 30/53 = 56.6%). The serve-rate drop is entirely the 429 mode, not deadline censoring: no attempt in the last four windows timed out.

Run-to-run direct medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (P14-04), no completions (P22-97 run 3), 5.361 s (P22-123 window 2), 6.827 s (P22-183 run 4), 44.704 s (P22-194 run 5, 2 served of 5), no completions (P22-200 run 6, 0 served of 5), no completions (P22-209 run 7, 0 served of 5), **no completions (this run, 0 served of 5)**. The combined distribution still has 10/33 served completions over 60 s and a censored p95 over 150 s. The 15 s slice did not bind any served completion on the routing path this window, and the 60 s budget left ~43 s headroom on the slowest ladder serve.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

Rate-limit follow-up (run 5's flag, now four windows deep): 429s across all rotated keys have now appeared in four consecutive windows (3/5, then 5/5, then 5/5, then 5/5) with a healthy pool (15/15 active, 0 quarantined). The question to answer next is the rate-limit budget — a retry-after-aware key rotation would be the fix to propose, not a deadline change. Filed here as an observation for the coordinator; no code change in this PR.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp22219_measure_harness.py` — sha256 `f234e59f94dff879223f6a6bdad2a1705ecd4d157cddd9bc1ba5d22a1f9d7792`
- `/tmp/infp22219_measure.json` — sha256 `662f9c3a3f849b4f9cd8759e7ea914d06c55d3c65848c803f4c155463db9ec5e`
- `/tmp/infp22219_measure.log` — sha256 `4ffc5fb0ee307a4d881c823039dc8e5ad58cb6a79811ea7020e675a13be6d274`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse 15
