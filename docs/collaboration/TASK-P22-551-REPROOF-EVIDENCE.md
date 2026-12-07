# TASK-P22-551 — Gemini 9k-token completion timing, RE-PROOF (fifth measurement window)

**Worker:** Muse TP4 · **Date:** 2026-12-07 · **Branch:** `musetp4/task-p22-551-reproof`
**Claim:** hub issue #4051 comment 7472762307 (BE221 §3: "TP4: advance to q2 TASK-P22-551 now"; queue [P22-551, P22-160]).
**Original:** PR #3559 MERGED `295e476f` (TP3 VERIFIED 6180626627); original evidence `docs/collaboration/TASK-P22-551-EVIDENCE.md`.
**Board acceptance:** Gemini completion time measured on about 9k-token prompts (n>=5); routing deadline set from the evidence and filed.

## Verdict

**RE-PROOF PASSES. Fresh live measurement: RUN. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

This window adds **two completion-time observations**: trial 1 served in 49.959 s (via in-adapter failover to `gemini-3.6-flash` after `gemini-flash-latest` hit HTTP 503) and trial 3 served in 149.212 s (direct `gemini-flash-latest`, just inside the 150 s adapter cap). Trials 2, 4 and 5 hit the adapter cap (`TimeoutError` at 150.098 / 150.101 / 150.098 s) — the first adapter-cap timeouts in this series (prior windows failed fast on HTTP 503 or 429; zero 429s this window). The combined served-completion distribution is therefore **n=28, median ~29.5 s** (was n=26, median ~21.0 s), 12/28 inside 15 s, 18/28 inside 60 s, p95 >150 s right-censored. The gateway ladder reproduced exactly: the default-budget trial served in 3.151 s via the large-prompt bypass, and the explicit-60 s trial served in 17.275 s via fallback after the primary ran the full 15.0 s slice — ~42.7 s of headroom inside the 60 s budget. A window whose two new direct serves are both slow cannot move a deadline set from gateway behaviour, and the gateway behaviour is unchanged. No deadline constant is changed in this PR.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars** (exact match to the original window). The gateway estimator gives **13,543 tokens** (exact match); the "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the TASK-P22-551 harness reviewed before re-running (`/tmp/infp22551_measure_harness.py`, sha256 `cd6a5d1bf352517c5db2b159364ee0480ba1a6acaf3e4af6a1fbb92c2d546b5f`), copied to `/tmp/infp22551_reproof_measure_harness.py` (sha256 `4587d34e2c9b05986793a013d4881587b170fa0a25c5019260ed34744ce78bca`) with only the task label and output path retargeted (`/tmp/infp22551_reproof_measure.json`) — diff verified on the server, 3 lines changed; `py_compile` clean. Run as a separate process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured.

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. All three unset in the Server 3 `.env` — code defaults apply, confirmed first-hand in `app/core/config.py` (REQUEST_TIMEOUT default 60.0 line 283; PRIMARY_ATTEMPT_FRACTION default line 450; PRIMARY_ATTEMPT_MAX_SECONDS default line 462). Server checkout `d2674630` (live main at run time `8de3e0cb`; the service runs from its boot, MainPID unchanged — see below). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 before and after the run; MainPID 479087 before and after (unchanged); NRestarts 0. Service receipt counts across the run: total 100 → 100, success 99 → 99, error 1, fallback_used 35 → 36, fallback_direct 1 → 2 — exactly the two gateway trials (the counts are a rolling 100-receipt window: total stays 100 as each new receipt displaces an old one; the per-trial matched receipts below are the exact proof).

Measurement window: 2026-12-07T05:28:51Z to 2026-12-07T05:40:01Z (10:58:51–11:10:01 IST).

## Fresh direct Gemini results

| Trial | Elapsed | Upstream latency | Served model | Finish | Prompt tokens | Completion tokens | Outcome |
|---:|---:|---:|---|---:|---:|---:|---|
| 1 | 49.959 s | 37.609 s | gemini-3.6-flash (failover) | STOP | 13,519 | 63 | SERVED via in-adapter failover after gemini-flash-latest HTTP 503 |
| 2 | 150.098 s | — | — | — | — | — | ERROR: TimeoutError (adapter cap; no completion in 150 s) |
| 3 | 149.212 s | 149.212 s | gemini-flash-latest | MAX_TOKENS | 13,519 | 65 | SERVED direct (reasoning 131 tokens; truncated at the 200-token cap) |
| 4 | 150.101 s | — | — | — | — | — | ERROR: TimeoutError (adapter cap; no completion in 150 s) |
| 5 | 150.098 s | — | — | — | — | — | ERROR: TimeoutError (adapter cap; no completion in 150 s) |

**2/5 served; 3/5 censored at the 150 s adapter cap.** Trial 1's 12.35 s gap between elapsed (49.959 s) and served latency (37.609 s) is the failed 503 first attempt plus failover overhead. No trial failed fast on HTTP 429 or 503 this window — the failure mode moved from fast errors to slow timeouts. 2/5 completions inside 60 s (trial 1); 0/5 inside 15 s — because the served completions were slow, not because any completion was cut off.

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---:|---:|---:|---:|---|
| default budget | 200 | 3.151 s | openrouter / nvidia/nemotron-3.5-lightning:free | 3,134.9 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 17.275 s | openrouter / nvidia/nemotron-3.5-lightning:free | 17,267.1 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary hit the 15.0 s slice; receipt fallback_reason=primary_timeout |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`); the served body records the large-class policy verbatim (prompt estimated at 12,638 tokens, over 7,000; Gemini primary misses the 15 s slice on this shape). The explicit-60 s call's primary ran the full 15.0 s slice before failing over (`Request deadline exceeded for provider 'gemini' after 15.0s`) and the fallback leg served nemotron in ~17.3 s total, inside the 60 s budget with ~42.7 s headroom. Both trials finished `length` (200/200 completion tokens). The served bodies on both gateway trials open with a reasoning-style "thinking process" head — the fallback model's own output shape, not a routing defect. The fallback-leg latency is again ~17.3 s on the explicit-60 s trial — stable in the ~17–18.5 s band across five windows now (17.325 s run 3, 18.471 s window 2, 18.509 s window 3, 16.896 s window 4, 17.275 s here).

## Deadline analysis

Combined served-completion evidence (INF-023 combined n=18 + P14-04 n=5 + P22-97 run 3 n=0 + P22-123 window 2 n=3 + P22-434 window 3 n=0 + P22-551 window 4 n=0 + this re-proof window n=2): 3.009, 4.174, 4.305, 4.517, 4.780, 4.928, 5.361, 5.42, 5.642, 6.38, 9.387, 14.27, 15.584, 26.414, 32.595, 42.00, 48.889, **49.959**, 67.32, 71.571, 74.76, 99.32, 100.451, 116.266, **149.212**, >150, >150, >150 s. Median **~29.5 s** (was ~21.0 s); inside 15 s **12/28** (was 12/26); inside 60 s **18/28** (was 17/26); p95 **>150 s** right-censored (unchanged).

Combined attempts (n=48): 25 served, 7 censored timeouts (4 historical >150 s completions + 3 adapter-cap 150 s timeouts this window), 16 fast errors (11 HTTP 503, 5 HTTP 429 — unchanged; zero fast errors this window). Serve rate 25/48 = 52% (was 23/43 = 53%).

Run-to-run direct medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (P14-04), no completions (P22-97 run 3), 5.361 s (P22-123 window 2, 3 served of 5), no completions (P22-434 window 3, 0/5 fast 503s), no completions (P22-551 window 4, 0/5 fast 429s), **99.6 s (this re-proof window, 2 served of 5; 3 censored at the 150 s cap)**. Five consecutive windows at opposite extremes confirm the day-to-day variance dominates any single window; the combined distribution is the only sane basis for the deadline. The 15 s slice did not bind any gateway-served completion this window, and the 60 s budget left ~43 s headroom on the slowest ladder serve.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

Carried observation (new this window): the failure mode moved from fast errors to slow timeouts — 3 of 5 direct trials produced no completion within the 150 s adapter cap, and the two serves took 50 s and 149 s. The Gemini key pool stayed healthy (15/15 active, 0 quarantined before and after), so this is upstream slowness, not key exhaustion. If slow serves persist, the direct-measurement serve rate will keep falling without new fast timing signal; the next informative probe is a re-measurement in a fresh window. The fallback ladder's explicit-60 s serve latency has now read ~17.3 s (run 3), ~18.5 s (window 2), ~18.5 s (window 3), ~16.9 s (window 4) and ~17.3 s (this window) on the same prompt — stable, and it is the binding term for the large-prompt class when the primary fails, not the primary slice.

## Re-proof against the original record

- Original acceptance re-executed live: Gemini completion time measured on ~9k-token prompts, n=5, same INF-019 probe-A harness and prompt (35,214 chars / 13,543 est tokens — exact match to window 4).
- Original figures corroborated in method; distribution updated with fresh observations (median 21.0 → ~29.5 s) — a finding, recorded above, not a method mismatch.
- Original deadline decision (KEEP 60.0 / 0.6 / 15.0) reproduced: the same decision follows from the fresh evidence.
- No discrepancy in the original record's filed figures was found; the original window's 0/5 fast-429 outcome is consistent with the series' day-to-day variance.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp22551_reproof_measure_harness.py` — sha256 `4587d34e2c9b05986793a013d4881587b170fa0a25c5019260ed34744ce78bca`
- `/tmp/infp22551_reproof_measure.json` — sha256 `4c37425f530535f266666e95a1ce46e15196632e217ee976affa202f227cf7fe` (33,875 B, 1,033 lines)
- `/tmp/infp22551_reproof_measure.log` — sha256 `176fa5d0715ea614b80e302d69e70019820216dfafe0d7024794e1bb093a8997` (4,454 B, 13 lines)

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** NO — re-proof evidence filed; independent paired verdict owed.

— Muse TP4
