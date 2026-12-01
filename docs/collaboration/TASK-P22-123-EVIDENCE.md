# TASK-P22-123 — Gemini 9k-token completion timing, second measurement window

**Worker:** Muse TP1 · **Date:** 2026-12-02 · **Branch:** `musetp1/task-p22-123-gemini-9k-timing-window-2`
**Claim:** hub issue #2776 comment 7324066629 (assigned WATCH456 §3; echoed BE 01:18 §3 + WATCH457 §4).
**Board acceptance:** Timed completions measured and filed; routing deadline set from the evidence.

## Verdict

**Fresh live measurement: RUN. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

This window served where run 3 (P22-97) served nothing: **3/5 direct trials completed** on `gemini-flash-latest` in 4.517 / 5.361 / 9.387 s — all three inside the 15 s primary slice. The combined served-completion distribution moves to n=26, median **~21.0 s** (was 32.595 s), 12/26 inside 15 s, 17/26 inside 60 s, p95 still >150 s censored. The median fell because this window added three fast serves, not because the long tail moved: 9/26 served completions still exceed 60 s, and the two failures this window were fast 503s, not slow completions. The 15 s slice's job is to bound a slow primary and preserve fallback time — today it did not cut off any served completion, and the gateway ladder served both routing-path trials inside budget (3.227 s and 18.471 s). A single fast window must not move a deadline set from the combined distribution; the combined numbers still argue for the existing cap. No deadline constant is changed in this PR.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the TASK-P22-97 harness reviewed before re-running (`/tmp/infp2297_measure_harness.py`, sha256 `b636660dd3a9c8da849cc62784eed9c322a4cc20ab108f073efa988342a39fa7`), copied to `/tmp/infp22123_measure_harness.py` (sha256 `1e75a661563d245ed16fde8ec4d896f5e0e954e54015b10d5238dff6bab135ca`) with only the task label and output path retargeted (`/tmp/infp22123_measure.json`) — diff verified on the server, 3 lines changed. Run as a separate process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured.

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. All three unset in the Server 3 `.env` — code defaults apply, confirmed first-hand in `app/core/config.py` (REQUEST_TIMEOUT default 60.0 line 283; PRIMARY_ATTEMPT_FRACTION default 0.6 line 450; PRIMARY_ATTEMPT_MAX_SECONDS default 15.0 line 462). Server checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (unchanged since run 3). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 after the run; MainPID 183326 before and after (unchanged); service receipt counts are a rolling 100-window (total 100, success 96 → 97, error 4 → 3, fallback_used 26 → 28, fallback_direct 2 → 2 across the run — the two gateway trials).

Measurement window: 2026-12-01T21:01:06Z to 2026-12-01T21:01:57Z (02:31:06–02:31:57 IST).

## Fresh direct Gemini results

| Trial | Elapsed | Upstream latency | Served model | Finish | Prompt tokens | Completion tokens | Outcome |
|---:|---:|---:|---|---:|---:|---:|---|
| 1 | 6.630 s | — | — | — | — | — | ERROR: RuntimeError, Gemini API temporarily unavailable (HTTP 503, high demand) |
| 2 | 3.137 s | — | — | — | — | — | ERROR: RuntimeError, Gemini API temporarily unavailable (HTTP 503, high demand) |
| 3 | 4.518 s | 4.517 s | gemini-flash-latest | STOP | 13,519 | 48 | SERVED |
| 4 | 5.361 s | 5.361 s | gemini-flash-latest | STOP | 13,519 | 56 | SERVED |
| 5 | 9.387 s | 9.387 s | gemini-flash-latest | STOP | 13,519 | 59 | SERVED |

**3/5 served; median of served 5.361 s.** The two failures were fast 503s (in-adapter failover to `gemini-3.6-flash` attempted on both, rescued 0/2 — same as run 3's 0/5, against 5/5 in run 2). No trial hung: the longest elapsed was 9.387 s, a serve. 3/5 completions inside 15 s and inside 60 s.

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---:|
| default budget | 200 | 3.227 s | openrouter / nvidia/nemotron-3.5-lightning:free | 3,220.2 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 18.471 s | openrouter / nvidia/nemotron-3.5-lightning:free | 18,464.1 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary failed; receipt fallback_reason=primary_timeout |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). The explicit-60 s call's primary failed and the fallback leg served nemotron in ~18.5 s total, inside the 60 s budget with ~41.5 s headroom. The served bodies on both gateway trials open with a reasoning-style "thinking process" head — the fallback model's own output shape, not a routing defect. Unlike run 3 (ladder served in 3.702 s / 17.325 s), the ladder's fallback-leg latency is again ~18 s on the explicit-60 s trial — consistent, not a one-off.

## Deadline analysis

Combined served-completion evidence (INF-023 combined n=18 + P14-04 n=5 + P22-97 run 3 n=0 + this run n=3): 3.009, 4.174, 4.305, 4.517, 4.780, 4.928, 5.361, 5.42, 5.642, 6.38, 9.387, 14.27, 15.584, 26.414, 32.595, 42.00, 48.889, 67.32, 71.571, 74.76, 99.32, 100.451, 116.266, >150, >150, >150 s. Median **~21.0 s** (was 32.595 s); inside 15 s **12/26** (was 9/23); inside 60 s **17/26** (was 14/23); p95 **>150 s** right-censored (unchanged).

Combined attempts (n=33): 23 served, 4 censored timeouts (>150 s, all pre-P22-97), 6 fast-503 errors (4 in run 3, 2 here). Serve rate 23/33 = 70% (was 20/28 = 71%).

Run-to-run direct medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (P14-04), no completions (P22-97 run 3), **5.361 s (this run, 3 served of 5)**. Two consecutive windows at opposite extremes (0/5 then 3/5 fast) confirm the day-to-day variance dominates any single window; the combined distribution is the only sane basis for the deadline, and it still supports the existing cap. The 15 s slice did not bind any served completion this window, and the 60 s budget left ~41 s headroom on the slowest ladder serve.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

New observation for a future design decision: the fallback ladder's explicit-60 s serve latency has now read ~17.3 s (run 3) and ~18.5 s (this run) on the same prompt — stable, and it is the binding term for the large-prompt class when the primary fails, not the primary slice. If the noon-target verification wave ever needs a tighter large-prompt budget, that leg is where the time goes.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp22123_measure_harness.py` — sha256 `1e75a661563d245ed16fde8ec4d896f5e0e954e54015b10d5238dff6bab135ca`
- `/tmp/infp22123_measure.json` — sha256 `bc15d0537e2cb477defdc45ac10ba067aa281000c4d1a49fd2be77aa90938927`
- `/tmp/infp22123_measure.log` — sha256 `969736689ed3a611a61f9f5c82b6ad43935f67d6f8a6ecd5dc56c55f90a7edad`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse TP1
