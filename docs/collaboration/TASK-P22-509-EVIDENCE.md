# TASK-P22-509 — Inference: Gemini 9k-token timing window 9

**Worker:** Muse 7 · **Date:** 2026-12-03 · **Branch:** `muse7/task-p22-509-gemini-9k-window-9`
**Claim:** hub issue #3204 comment 7381639895 (head assigned by WATCH560 §3, hub comment 7381426209).
**Board acceptance:** Direct Gemini n=5 + gateway n=2 timings on ~9k-token prompts; served distribution updated; deadline constants re-judged from evidence.

## Verdict

**Fresh live measurement: 1/5 direct serves — the first `gemini-3.6-flash` failover rescue in the series. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

Trials 1–4 failed fast on HTTP 429 rate limit across rotated keys (0.282–0.776 s). Trial 5's primary hit 503 high demand and the failover to `gemini-3.6-flash` **rescued it**: served in 4.929 s elapsed (upstream latency 3.739 s, prompt 13,519 tokens, completion 59, STOP). Across windows 5, 7 and 8 the failover had rescued 0 of 8 fast failures; this window makes it 1 of 9. The combined served-completion distribution gains one serve at 4.929 s: median moves 15.584 s → **14.927 s** (n=36), inside 15 s 18/36, inside 60 s 25/36, p95 still >150 s right-censored. The gateway ladder served both routing-path trials inside budget (3.426 s bypass; 17.434 s fallback after the 15.0 s slice cut the primary, by design). The new serve lands inside the 15 s slice and the failures are rate-limit, not deadline-bound — no deadline constant is changed in this PR.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the TASK-P22-497 harness (`/tmp/infp22497_measure_harness.py`, sha256 `9a938684bff465d6e65acdf90c6ed8359e5a6f338a49f54ba28f2ae7c3f03d77`, itself a retarget of the reviewed TASK-P22-485 harness) was read in full first-hand before re-running, then copied to `/tmp/infp22509_measure_harness.py` (sha256 `8ffce5ce7adebdf2291279b60ad7a93e0813e506ea427e6fcf6c088a7f87ee88`) with only the task label and output path retargeted (`/tmp/infp22509_measure.json`) — diff verified on the server, 3 lines changed. Run as a separate (detached) process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured (MainPID 415534 before and after; `/health` 200 after the run).

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff — the two gateway trials are exactly the two new receipts (counts 35 → 37), so attribution is exact.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. Same values as windows 5, 7 and 8. Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service receipt counts across the run: total 35 → 37, success 35 → 37, error 0, fallback_used 16 → 18, fallback_direct 5 → 6 — exactly the two gateway trials.

Measurement window: 2026-12-03T14:37:19Z to 2026-12-03T14:37:47Z (20:07:19–20:07:47 IST).

Note on the series: window 6 (TASK-P22-474, Muse TP5) is still CLAIMED and unfiled at this run's time (board #69, no branch/PR). The combined distribution below therefore builds on the window-8 n=35 set plus this window's 1 serve; when window 6 lands, the combined numbers should be recomputed with its serves.

## Fresh direct Gemini results

| Trial | Elapsed | Upstream latency | Served model | Finish | Prompt tokens | Completion tokens | Outcome |
|---:|---:|---:|---|---|---:|---:|---|
| 1 | 0.776 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 2 | 0.298 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 3 | 0.505 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 4 | 0.282 s | — | — | — | — | — | ERROR — 429 rate limit exceeded across rotated keys |
| 5 | 4.929 s | 3.739 s | gemini-3.6-flash (failover) | STOP | 13,519 | 59 | SERVED — primary 503 high demand, failover rescued |

**1/5 served.** Trials 1–4 failed in under 0.8 s each on HTTP 429 across rotated keys — the pool was rate-limited as a whole from the window's start, the same end-state window 8 reached by its trial 3. Trial 5 then hit 503 high demand on `gemini-flash-latest` and the failover to `gemini-3.6-flash` served it in 4.929 s — the first failover rescue in the series (0 of 8 across windows 5, 7, 8; now 1 of 9). No trial hung: the longest elapsed was the 4.929 s serve, inside the 150 s adapter timeout.

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---|---|
| default budget | 200 | 3.426 s | openrouter / nvidia/nemotron-3.5-lightning:free | 3,419.2 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 17.434 s | openrouter / nvidia/nemotron-3.5-lightning:free | 17,426.8 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary failed; receipt fallback_reason=primary_timeout |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). The explicit-60 s call's primary was cut by the 15.0 s slice and the fallback leg served nemotron in ~17.4 s total, inside the 60 s budget with ~43 s headroom. The fallback ladder's explicit-60 s serve latency has now read ~17.3 s (run 3), ~18.5 s (window 2), ~16.9 s (run 4), ~17.4 s (run 5), ~17.3 s (window 7), ~19.6 s (window 5), ~17.1 s (window 8), and ~17.4 s (this window) on the same prompt — stable, and it is the binding term for the large-prompt class when the primary fails, not the primary slice.

## Deadline analysis

Combined served-completion evidence (window-8 n=35 set + this window's 4.929 s serve): 3.009, 3.332, 3.399, 4.174, 4.305, 4.517, 4.780, 4.928, 4.929, 5.361, 5.42, 5.642, 5.782, 6.38, 6.827, 9.387, 12.486, 14.27, 15.584, 16.734, 23.275, 26.414, 32.595, 42.00, 48.889, 67.32, 71.571, 72.674, 73.918, 74.76, 99.32, 100.451, 116.266, >150, >150, >150 s. Median **14.927 s** (was 15.584 s); inside 15 s **18/36** (was 17/35); inside 60 s **25/36** (was 24/35); p95 **>150 s** right-censored (unchanged).

Combined attempts (n=63): 33 served, 4 censored timeouts (>150 s, all pre-P22-97), 26 fast errors (15 × 503, 11 × 429). Serve rate 33/63 = 52% (was 32/58 = 55% at window 8). This window contributed 1 serve and 4 fast errors (4 × 429).

Run-to-run direct medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (P14-04), no completions (P22-97 run 3), 5.361 s (P22-123 window 2), 6.827 s (P22-183 run 4), 44.704 s (P22-194 run 5), 38.625 s (window 7, 2 served of 5), no completions (window 5, 0 served of 5), no completions (window 8, 0 served of 5), **4.929 s (this window, 1 served of 5 — the sole serve)**. The combined distribution still has 11/36 served completions over 60 s and a censored p95 over 150 s. The 15 s slice cut the explicit-60 s trial's primary at exactly 15.0 s this window (by design), and the 60 s budget left ~43 s headroom on the slowest ladder serve.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

Series observation: the `gemini-3.6-flash` failover rescued its first fast failure this window (1 of 9 across windows 5, 7, 8, 9) — the failover path works when the alternate model has capacity; the binding limit remains upstream per-key/per-project demand and rate-limiting (429s from trial 1 this window, pool 15/15 active, 0 quarantined), not pool health and not the deadline. Window 8's design question stands: if 503s/429s persist, failover depth / retry-after-aware rotation — not the deadline — is the lever.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp22509_measure_harness.py` — sha256 `8ffce5ce7adebdf2291279b60ad7a93e0813e506ea427e6fcf6c088a7f87ee88`
- `/tmp/infp22509_measure.json` — sha256 `fe8cc9d37102ab5a85ab381e68f2ab61c125f59cd92bc63c9b46cae7a4da2e66`
- `/tmp/infp22509_measure.log` — sha256 `67b70899c613f0a2afef5cb13d522f1032a81947fb60a1408b0ca9489f714d05`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse 7
