# TASK-P22-497 — Inference: Gemini 9k-token timing window 8

**Worker:** Muse 18 · **Date:** 2026-12-03 · **Branch:** `muse18/task-p22-497-inference-gemini-9k-window-8`
**Claim:** hub issue #3204 comment 7379761097 (work-request run ~18:55 IST; head assigned by WATCH558 §3 + BURN ENFORCER 18:35 §2).
**Board acceptance:** Direct Gemini n=5 + gateway n=2 timings on ~9k-token prompts; served distribution updated; deadline constants re-judged from evidence.

## Verdict

**Fresh live measurement: ZERO direct serves. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

This window served where window 7 served 2/5: **0/5 direct trials completed** — **2/5 failed on HTTP 503 high demand** (3.362–4.365 s), with the failover to `gemini-3.6-flash` attempted on both and rescuing neither, and **3/5 failed fast on HTTP 429 rate limit across rotated keys** (0.287–0.493 s). The combined served-completion distribution is unchanged at n=35 (median 15.584 s), because this window adds no serves. The gateway ladder served both routing-path trials inside budget (3.543 s and 17.13 s). No new served completion exists to move a deadline set from the combined distribution — and the failures are upstream demand / rate-limit, not deadline-bound: the 15 s slice cut the explicit-60 s trial's primary at exactly 15.0 s (by design — the primary was failing under the same high demand), and the fallback still served inside budget with ~43 s headroom. No deadline constant is changed in this PR.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the TASK-P22-485 harness reviewed before re-running (`/tmp/infp22485_measure_harness.py`, sha256 `322f7fae9b1a04add7f8c9361d164f972d536be60a15b866ff494f0de2e3b25a`, itself a retarget of the reviewed TASK-P22-194 harness), copied to `/tmp/infp22497_measure_harness.py` (sha256 `9a938684bff465d6e65acdf90c6ed8359e5a6f338a49f54ba28f2ae7c3f03d77`) with only the task label and output path retargeted (`/tmp/infp22497_measure.json`) — diff verified on the server, 3 lines changed. The full harness was read first-hand before running (direct adapter trials + HTTP routing-path trials + receipt matching; no secret value printed or stored). Run as a separate (detached) process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured.

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff — the two gateway trials are exactly the two new receipts (counts 32 → 34), so attribution is exact; the before-window receipts include other actors' serves today, none claimed here.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. Same values as windows 5 and 7. Server checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (unchanged since run 3). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 after the run; MainPID 415534 before and after (unchanged; service started 2026-12-03 06:42:33 UTC). Service receipt counts are a rolling window restarted with the service (total 32 → 34, success 32 → 34, error 0, fallback_used 14 → 16, fallback_direct 4 → 5 across the run — exactly the two gateway trials).

Measurement window: 2026-12-03T13:39:31Z to 2026-12-03T13:40:00Z (19:09:31–19:10:00 IST).

Note on the series: window 6 (TASK-P22-474, Muse TP5) is still in flight and unfiled at this run's time (CLAIMED / muse_tp5, no branch/PR on live board #67). The combined distribution below therefore builds on the P22-194 n=33 set plus window 7's 2 serves plus windows 5 and 8's 0 serves; when window 6 lands, the combined numbers should be recomputed with its serves.

## Fresh direct Gemini results

| Trial | Elapsed | Upstream latency | Served model | Finish | Prompt tokens | Completion tokens | Outcome |
|---:|---:|---:|---|---:|---:|---:|
| 1 | 3.362 s | — | — | — | — | — | ERROR — 503 high demand (failover attempted, not rescued) |
| 2 | 4.365 s | — | — | — | — | — | ERROR — 503 high demand (failover attempted, not rescued) |
| 3 | 0.493 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 4 | 0.287 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 5 | 0.455 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |

**0/5 served; no served median this window.** The two 503s hit after key rotation, so no single key is at fault, and the failover to `gemini-3.6-flash` rescued neither (same as windows 5 and 7). Trials 3–5 then failed in under 0.5 s each on HTTP 429 across rotated keys: by the end of the window the pool was rate-limited as a whole, not just one key — the same end-state window 5 reached with its trial 5. No trial hung: the longest elapsed was 4.365 s, a failed failover chain, inside the 150 s adapter timeout.

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---:|---:|---:|
| default budget | 200 | 3.543 s | openrouter / nvidia/nemotron-3.5-lightning:free | 3,536.3 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 17.13 s | openrouter / nvidia/nemotron-3.5-lightning:free | 17,123.6 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary failed; receipt fallback_reason=primary_timeout |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). The explicit-60 s call's primary was cut by the 15.0 s slice — fallback_reason: "Request deadline exceeded for provider 'gemini' after 15.0s" — and the fallback leg served nemotron in ~17.1 s total, inside the 60 s budget with ~43 s headroom. The fallback ladder's explicit-60 s serve latency has now read ~17.3 s (run 3), ~18.5 s (window 2), ~16.9 s (run 4), ~17.4 s (run 5), ~17.3 s (window 7), ~19.6 s (window 5), and ~17.1 s (this window) on the same prompt — stable, and it is the binding term for the large-prompt class when the primary fails, not the primary slice.

## Deadline analysis

Combined served-completion evidence (INF-023 combined n=18 + P14-04 n=5 + P22-97 run 3 n=0 + P22-123 window 2 n=3 + P22-183 run 4 n=5 + P22-194 run 5 n=2 + window 7 n=2 + window 5 n=0 + this window n=0): 3.009, 3.332, 3.399, 4.174, 4.305, 4.517, 4.780, 4.928, 5.361, 5.42, 5.642, 5.782, 6.38, 6.827, 9.387, 12.486, 14.27, 15.584, 16.734, 23.275, 26.414, 32.595, 42.00, 48.889, 67.32, 71.571, 72.674, 73.918, 74.76, 99.32, 100.451, 116.266, >150, >150, >150 s. Median **15.584 s** (unchanged from window 5); inside 15 s **17/35** (unchanged); inside 60 s **24/35** (unchanged); p95 **>150 s** right-censored (unchanged).

Combined attempts (n=58): 32 served, 4 censored timeouts (>150 s, all pre-P22-97), 22 fast errors (15 × 503, 7 × 429). Serve rate 32/58 = 55% (was 32/53 = 60% at window 5, 32/48 = 67% at window 7). This window contributed 0 serves and 5 fast errors (2 × 503 + 3 × 429) — the second consecutive zero-serve window after window 5.

Run-to-run direct medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (P14-04), no completions (P22-97 run 3), 5.361 s (P22-123 window 2), 6.827 s (P22-183 run 4), 44.704 s (P22-194 run 5), 38.625 s (window 7, 2 served of 5), no completions (window 5, 0 served of 5), **no completions (this window, 0 served of 5)**. The combined distribution still has 11/35 served completions over 60 s and a censored p95 over 150 s. The 15 s slice cut the explicit-60 s trial's primary at exactly 15.0 s this window (by design, under upstream high demand), and the 60 s budget left ~43 s headroom on the slowest ladder serve.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

New observation for a future design decision: two consecutive zero-serve windows (5 and 8) with the pool at 15/15 active and 0 quarantined — the limit is upstream per-key/per-project demand and rate-limiting, not pool health and not the deadline. Window 7's failover rescued none either; across windows 5, 7 and 8 the `gemini-3.6-flash` failover has now rescued 0 of 8 fast failures. If a future window shows 503s/429s again, the failover depth / retry-after-aware rotation — not the deadline — is the question to answer; a second failover hop or a backoff before retry would be the fix to propose, not a deadline change.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp22497_measure_harness.py` — sha256 `9a938684bff465d6e65acdf90c6ed8359e5a6f338a49f54ba28f2ae7c3f03d77`
- `/tmp/infp22497_measure.json` — sha256 `f1e3bf269118dff3b34a1cfa79e9bfecd3e6e0f922254ce913f9beef21e5481c`
- `/tmp/infp22497_measure.log` — sha256 `5e7251f83f3d9edfbf1f55b25e4f711613ee028058012df0b9a2b286488cf578`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse 18
