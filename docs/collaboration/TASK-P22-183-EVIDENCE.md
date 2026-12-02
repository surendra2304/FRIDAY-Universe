# TASK-P22-183 — Gemini 9k-token completion timing, run 4

**Worker:** Muse 1 · **Date:** 2026-12-02 · **Branch:** `muse1/task-p22-183-inference-gemini-9k-timing-run-4`
**Claim:** hub issue #2776 comment 7331461846 (WATCH471 §4; adopted BE follow-up correction 2 §2; WATCH472 confirms head, queue-next P22-194, queue-third P22-190).
**Board acceptance:** Timed completions measured and filed; routing deadline set from the evidence.

## Verdict

**Fresh live measurement: RUN. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

This window served where run 3 (P22-97) served nothing: **5/5 direct trials completed** in 3.399 / 5.782 / 6.827 / 12.486 / 23.275 s — but **0/5 on the requested model**: `gemini-flash-latest` hit 503 high demand on every trial and the in-adapter failover to `gemini-3.6-flash` rescued all five (run 3 rescued 0/5; window 2 rescued 0/2). The combined served-completion distribution moves to n=31, median **14.27 s** (was 21.0 s), 16/31 inside 15 s, 22/31 inside 60 s, p95 still >150 s censored. The median fell because this window added five fast serves, not because the long tail moved: 9/31 served completions still exceed 60 s. The gateway ladder served both routing-path trials inside budget (3.041 s and 16.89 s). A single fast window must not move a deadline set from the combined distribution; the combined numbers still argue for the existing cap. No deadline constant is changed in this PR.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the TASK-P22-123 harness reviewed before re-running (`/tmp/infp22123_measure_harness.py`, sha256 `1e75a661563d245ed16fde8ec4d896f5e0e954e54015b10d5238dff6bab135ca`), copied to `/tmp/infp22183_measure_harness.py` (sha256 `93d2055a3208ad5f234ef57774dda6caa51acdae9bdb688d4626d36c09ef13e4`) with only the task label and output path retargeted (`/tmp/infp22183_measure.json`) — diff verified on the server, 3 lines changed. Run as a separate process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured.

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. All three unset in the Server 3 `.env` — code defaults apply (confirmed in P22-123: `app/core/config.py` REQUEST_TIMEOUT default 60.0 line 283; PRIMARY_ATTEMPT_FRACTION default 0.6 line 450; PRIMARY_ATTEMPT_MAX_SECONDS default 15.0 line 462). Server checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (unchanged since run 3). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 after the run; MainPID 183326 before and after (unchanged; service started 2026-11-29 21:49:37 UTC); service receipt counts are a rolling 100-window (total 100, success 97, error 3, fallback_used 33 → 35, fallback_direct 2 → 3 across the run — exactly the two gateway trials).

Measurement window: 2026-12-02T02:31:44Z to 2026-12-02T02:32:56Z (08:01:44–08:02:56 IST).

## Fresh direct Gemini results

| Trial | Elapsed | Upstream latency | Served model | Finish | Prompt tokens | Completion tokens | Outcome |
|---:|---:|---:|---|---:|---:|---:|
| 1 | 5.782 s | 1.895 s | gemini-3.6-flash (failover) | STOP | 13,519 | 78 | SERVED via failover (503 on requested model) |
| 2 | 12.486 s | 9.683 s | gemini-3.6-flash (failover) | STOP | 13,519 | 43 | SERVED via failover (503 on requested model) |
| 3 | 6.827 s | 2.127 s | gemini-3.6-flash (failover) | STOP | 13,519 | 48 | SERVED via failover (503 on requested model) |
| 4 | 3.399 s | 1.819 s | gemini-3.6-flash (failover) | STOP | 13,519 | 37 | SERVED via failover (503 on requested model) |
| 5 | 23.275 s | 3.305 s | gemini-3.6-flash (failover) | STOP | 13,519 | 49 | SERVED via failover (503 on requested model) |

**5/5 served; median of served 6.827 s.** All five failures of the requested model were fast 503s (high demand); the in-adapter failover rescued 5/5 — the first window in this chain where failover rescued anything (run 3: 0/5; window 2: 0/2). No trial hung: the longest elapsed was 23.275 s, a serve. 4/5 completions inside 15 s and all 5 inside 60 s on elapsed time. Honest note on trial 5: elapsed 23.275 s vs upstream latency 3.305 s — the ~20 s gap is the 503 + failover overhead, not model time. The direct trials run with adapter timeout 150 s, so the 15 s primary slice never applied to them; the slice binds the routing path, where neither trial was cut (see below).

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---:|
| default budget | 200 | 3.041 s | openrouter / nvidia/nemotron-3.5-lightning:free | 3,034.6 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 16.89 s | openrouter / nvidia/nemotron-3.5-lightning:free | 16,884.4 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary failed; receipt fallback_reason=primary_timeout |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). The explicit-60 s call's primary failed and the fallback leg served nemotron in ~16.9 s total, inside the 60 s budget with ~43 s headroom. The fallback ladder's explicit-60 s serve latency has now read ~17.3 s (run 3), ~18.5 s (window 2), and ~16.9 s (this run) on the same prompt — stable, and it is the binding term for the large-prompt class when the primary fails, not the primary slice.

## Deadline analysis

Combined served-completion evidence (INF-023 combined n=18 + P14-04 n=5 + P22-97 run 3 n=0 + P22-123 window 2 n=3 + this run n=5): 3.009, 3.399, 4.174, 4.305, 4.517, 4.780, 4.928, 5.361, 5.42, 5.642, 5.782, 6.38, 6.827, 9.387, 12.486, 14.27, 15.584, 23.275, 26.414, 32.595, 42.00, 48.889, 67.32, 71.571, 74.76, 99.32, 100.451, 116.266, >150, >150, >150 s. Median **14.27 s** (was 21.0 s); inside 15 s **16/31** (was 12/26); inside 60 s **22/31** (was 17/26); p95 **>150 s** right-censored (unchanged).

Combined attempts (n=38): 28 served, 4 censored timeouts (>150 s, all pre-P22-97), 6 fast-503 errors (4 in run 3, 2 in window 2, 0 here — this window's 5 requested-model 503s were all rescued by failover, so they count as served, not errors). Serve rate 28/38 = 74% (was 23/33 = 70%).

Run-to-run direct medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (P14-04), no completions (P22-97 run 3), 5.361 s (P22-123 window 2), **6.827 s (this run, 5 served of 5)**. Three consecutive windows at the fast end do not move the deadline: the combined distribution still has 9/31 served completions over 60 s and a censored p95 over 150 s, and the requested model served 0/5 direct again — the failover, not the primary, carried this window. The 15 s slice did not bind any served completion on the routing path this window, and the 60 s budget left ~43 s headroom on the slowest ladder serve.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

New observation for a future design decision: the in-adapter failover rescued 5/5 this window after rescuing 0/7 across run 3 and window 2 — whether that is demand-dependent (503 high demand vs harder failures) is unestablished; if a future window shows failover rescuing 0 again, the rescue rate, not the deadline, is the question to answer.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp22183_measure_harness.py` — sha256 `93d2055a3208ad5f234ef57774dda6caa51acdae9bdb688d4626d36c09ef13e4`
- `/tmp/infp22183_measure.json` — sha256 `6cc2b8dadbc06316a50a00bc618a783d4488e29b962b51229bb909f8fe36f794`
- `/tmp/infp22183_measure.log` — sha256 `fab6d49255800b17251be3eec1df19bd03c333434f3c06d047b46515be2398b8`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse 1
