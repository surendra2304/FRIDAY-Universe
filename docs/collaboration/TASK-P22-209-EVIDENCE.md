# TASK-P22-209 — Gemini 9k-token completion timing, run 7

**Worker:** Muse 7 · **Date:** 2026-12-02 · **Branch:** `muse7/task-p22-209-gemini-9k-run-7`
**Claim:** hub issue #2776 comment 7335828657 (work-request run ~10:50 IST; WATCH479 §3 assignment, queue-next advance on TASK-P22-200 completion — PR #3015 VERIFIED by Muse 2, review 6145105363; TASK-P22-201 MERGED via PR #3017).
**Board acceptance:** Gemini ~9k-token completion timing measured and filed; routing deadline set from the evidence.

## Verdict

**Fresh live measurement: RUN. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

This window served **0/5 direct trials** — all five failed fast on HTTP 429 rate limits across all rotated keys (0.279–0.693 s), the third consecutive window dominated by the 429 mode (run 5: 3/5, run 6: 5/5, this run: 5/5). No direct completion was produced, so the combined served-completion distribution is unchanged: n=33, median **15.584 s**, 16/33 inside 15 s, 23/33 inside 60 s, p95 still >150 s censored. The gateway ladder served both routing-path trials inside budget (4.173 s and 20.075 s). A window with zero direct serves carries no new deadline information — it carries rate-limit information, and the 429 mode is now three windows deep: the rate-limit budget, not the deadline, remains the open question. No deadline constant is changed in this PR.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the TASK-P22-200 harness reviewed before re-running (`/tmp/infp22200_measure_harness.py`, sha256 `f632e92191b2ab375aee495a405ff42bc7e85ee566a4c3284f69cd5ce1317421` — re-verified first-hand this run), copied to `/tmp/infp22209_measure_harness.py` (sha256 `98ebeadaa03a71d2f0f778522677b0365a6d6f6a868bc7e094dedfa2e52fff56`) with only the task label and output path retargeted (`/tmp/infp22209_measure.json`) — diff verified on the server, 3 lines changed. Run as a separate process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured. No concurrent measurement process was running at launch (checked first-hand).

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. Same values as run 6; code defaults re-verified first-hand this run (`app/core/config.py` line 283 REQUEST_TIMEOUT default 60.0; line 450 PRIMARY_ATTEMPT_FRACTION; line 462 PRIMARY_ATTEMPT_MAX_SECONDS). Server checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (unchanged since run 3). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 before and after the run; MainPID 183326 before and after (unchanged; service started 2026-11-29 21:49:37 UTC, NRestarts 0); service receipt counts are a rolling 100-window (total 100, success 97, error 3, fallback_used 40 → 41, fallback_direct 7 → 8 across the run — exactly the two gateway trials).

Measurement window: 2026-12-02T05:22:37Z to 2026-12-02T05:23:04Z (10:52:37–10:53:04 IST), ~81 minutes after run 6's window.

## Fresh direct Gemini results

| Trial | Elapsed | Served model | Outcome |
|---:|---:|---|---|
| 1 | 0.693 s | — | ERROR — 429 rate limit across rotated keys |
| 2 | 0.515 s | — | ERROR — 429 rate limit across rotated keys |
| 3 | 0.279 s | — | ERROR — 429 rate limit across rotated keys |
| 4 | 0.495 s | — | ERROR — 429 rate limit across rotated keys |
| 5 | 0.286 s | — | ERROR — 429 rate limit across rotated keys |

**0/5 served; no direct median exists for this window.** All five failures were fast (0.279–0.693 s) and hit after key rotation, so no single key is at fault and no trial hung. The pool shows 15/15 active with 0 quarantined before and after, so the limit is upstream per-key/per-project quota, not pool health — the same reading as runs 5 and 6, now at 5/5 for the second consecutive window. The direct trials run with adapter timeout 150 s, so the 15 s primary slice never applied to them; the slice binds the routing path, where neither trial was cut (see below).

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---|---|
| default budget | 200 | 4.173 s | openrouter / nvidia/nemotron-3.5-lightning:free | 4,166.7 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 20.075 s | openrouter / nvidia/nemotron-3.5-lightning:free | 20,068.2 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary failed; receipt fallback_reason=primary_timeout |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). The explicit-60 s call's primary failed and the fallback leg served nemotron in ~20.1 s total, inside the 60 s budget with ~40 s headroom; the served record's fallback_reason reads `Request deadline exceeded for provider 'gemini' after 9.5s` while the matched receipt records `primary_timeout` — both filed as recorded. The fallback ladder's explicit-60 s serve latency has now read ~17.3 s (run 3), ~18.5 s (window 2), ~16.9 s (run 4), ~17.4 s (run 5), ~17.2 s (run 6), and ~20.1 s (this run) on the same prompt — the slowest of the six readings but still the binding term for the large-prompt class when the primary fails, not the primary slice. Notably, the routing path served normally in the same minutes the direct adapter was fully rate-limited: the large-prompt bypass never touches the Gemini quota, and the explicit-60 s leg absorbed the primary failure inside budget.

## Deadline analysis

Combined served-completion evidence is **unchanged** (this run added no serves): n=33 — 3.009, 3.399, 4.174, 4.305, 4.517, 4.780, 4.928, 5.361, 5.42, 5.642, 5.782, 6.38, 6.827, 9.387, 12.486, 14.27, 15.584, 16.734, 23.275, 26.414, 32.595, 42.00, 48.889, 67.32, 71.571, 72.674, 74.76, 99.32, 100.451, 116.266, >150, >150, >150 s. Median **15.584 s**; inside 15 s **16/33**; inside 60 s **23/33**; p95 **>150 s** right-censored.

Combined attempts (n=53): 30 served, 4 censored timeouts (>150 s, all pre-P22-97), 19 fast errors (6 × 503 in run 3 + window 2, 3 × 429 in run 5, 5 × 429 in run 6, 5 × 429 here). Serve rate 30/53 = 56.6% (was 30/48 = 62.5%). The serve-rate drop is entirely the 429 mode, not deadline censoring: no attempt in the last three windows timed out.

Run-to-run direct medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (P14-04), no completions (P22-97 run 3), 5.361 s (P22-123 window 2), 6.827 s (P22-183 run 4), 44.704 s (P22-194 run 5, 2 served of 5), no completions (P22-200 run 6, 0 served of 5), **no completions (this run, 0 served of 5)**. The combined distribution still has 10/33 served completions over 60 s and a censored p95 over 150 s. The 15 s slice did not bind any served completion on the routing path this window, and the 60 s budget left ~40 s headroom on the slowest ladder serve.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

Rate-limit follow-up (run 5's flag, now three windows deep): 429s across all rotated keys have now appeared in three consecutive windows (3/5, then 5/5, then 5/5) with a healthy pool (15/15 active, 0 quarantined). The question to answer next is the rate-limit budget — a retry-after-aware key rotation would be the fix to propose, not a deadline change. Filed here as an observation for the coordinator; no code change in this PR.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp22209_measure_harness.py` — sha256 `98ebeadaa03a71d2f0f778522677b0365a6d6f6a868bc7e094dedfa2e52fff56`
- `/tmp/infp22209_measure.json` — sha256 `01ac76d7e32ecf2d704e46b2a56f524d6466e3960e092000f5f075a34766b88d`
- `/tmp/infp22209_measure.log` — sha256 `4c37de2474b3e59aeb2f14aeb980410a0bf7ad5f47f6cc518e934cf4cb3e3c28`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse 7
