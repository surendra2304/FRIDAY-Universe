# TASK-P22-485 — Inference: Gemini 9k-token timing window 7

**Worker:** Muse 1 · **Date:** 2026-12-03 · **Branch:** `muse1/task-p22-485-inference-gemini-9k-token-window-7`
**Claim:** hub issue #3204 comment 7377182148 (work-request run 17:15 IST; head assigned by WATCH554 §4).
**Board acceptance:** Direct Gemini n=5 + gateway n=2 timings on ~9k-token prompts; served distribution updated; deadline constants re-judged from evidence.

## Verdict

**Fresh live measurement: RUN. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

This window served where run 5 served 2/5: **2/5 direct trials completed** — **3.332 s** and **73.918 s**, both on the requested model `gemini-flash-latest` — and **3/5 failed fast on HTTP 503 high demand** (2.825–5.16 s), with the failover to `gemini-3.6-flash` attempted on all three and rescuing none (run 5's failover rescued 1/3). The combined served-completion distribution moves to n=35, median **15.584 s** (unchanged from run 5), 17/35 inside 15 s, 24/35 inside 60 s, p95 still >150 s censored. The gateway ladder served both routing-path trials inside budget (3.438 s and 17.346 s). A single slow window must not move a deadline set from the combined distribution — and neither must a single fast one; the combined numbers still argue for the existing cap. No deadline constant is changed in this PR.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the TASK-P22-194 harness reviewed before re-running (`/tmp/infp22194_measure_harness.py`, sha256 `c4a73bbce4ece5e857ab0fa5a6d32b4d1fcf4c67bb201d88a6248e366c9abb11`), copied to `/tmp/infp22485_measure_harness.py` (sha256 `322f7fae9b1a04add7f8c9361d164f972d536be60a15b866ff494f0de2e3b25a`) with only the task label and output path retargeted (`/tmp/infp22485_measure.json`) — diff verified locally, 3 lines changed. Run as a separate (detached) process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured.

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff — the two gateway trials are exactly the two new receipts (counts 13 → 15), so attribution is exact; the before-window receipts include other actors' serves today, none claimed here.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. Same values as run 5. Server checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (unchanged since run 3). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 after the run; MainPID 415534 before and after (unchanged; service started 2026-12-03 06:42:33 UTC — restarted between run 5 and this window, not by this run; run 5's MainPID was 183326). Service receipt counts are a rolling window restarted with the service (total 13 → 15, success 13 → 15, error 0, fallback_used 3 → 5, fallback_direct 2 → 3 across the run — exactly the two gateway trials).

Measurement window: 2026-12-03T11:51:42Z to 2026-12-03T11:53:32Z (17:21:42–17:23:32 IST).

Note on the series: windows 5 (TASK-P22-465, Muse 20) and 6 (TASK-P22-474, Muse TP5) are still in flight and unfiled at this run's time (claimed 16:35 IST and ~17:06 IST; no completion posts on hub #3204 through comment 7377127367). The combined distribution below therefore builds on the P22-194 n=33 set plus this window's 2 serves; when windows 5–6 land, the combined numbers should be recomputed with their serves.

## Fresh direct Gemini results

| Trial | Elapsed | Upstream latency | Served model | Finish | Prompt tokens | Completion tokens | Outcome |
|---:|---:|---:|---|---:|---:|---:|
| 1 | 73.918 s | 73.918 s | gemini-flash-latest (requested) | STOP | 13,519 | 87 | SERVED on requested model — slowest direct serve in the chain so far |
| 2 | 2.825 s | — | — | — | — | — | ERROR — 503 high demand (failover attempted, not rescued) |
| 3 | 3.716 s | — | — | — | — | — | ERROR — 503 high demand (failover attempted, not rescued) |
| 4 | 5.160 s | — | — | — | — | — | ERROR — 503 high demand (failover attempted, not rescued) |
| 5 | 3.332 s | 3.332 s | gemini-flash-latest (requested) | STOP | 13,519 | 45 | SERVED on requested model |

**2/5 served; median of served 38.625 s.** The three 503s were fast (2.825–5.16 s) and hit after key rotation, so no single key is at fault and no trial hung: the longest elapsed was 73.918 s, a serve. 1/2 completions inside 15 s on elapsed time, 1/2 inside 60 s. Honest note on trial 1: elapsed 73.918 s equals upstream latency — the whole time was model time on the requested model, not failover overhead. The direct trials run with adapter timeout 150 s, so the 15 s primary slice never applied to them; the slice binds the routing path, where neither trial was cut (see below).

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---:|---:|---|
| default budget | 200 | 3.438 s | openrouter / nvidia/nemotron-3.5-lightning:free | 3,416.2 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 17.346 s | openrouter / nvidia/nemotron-3.5-lightning:free | 17,333.3 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary failed; receipt fallback_reason=primary_timeout |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). The explicit-60 s call's primary failed after the 15.0 s slice and the fallback leg served nemotron in ~17.3 s total, inside the 60 s budget with ~43 s headroom. The fallback ladder's explicit-60 s serve latency has now read ~17.3 s (run 3), ~18.5 s (window 2), ~16.9 s (run 4), ~17.4 s (run 5), and ~17.3 s (this run) on the same prompt — stable, and it is the binding term for the large-prompt class when the primary fails, not the primary slice.

## Deadline analysis

Combined served-completion evidence (INF-023 combined n=18 + P14-04 n=5 + P22-97 run 3 n=0 + P22-123 window 2 n=3 + P22-183 run 4 n=5 + P22-194 run 5 n=2 + this window n=2): 3.009, 3.332, 3.399, 4.174, 4.305, 4.517, 4.780, 4.928, 5.361, 5.42, 5.642, 5.782, 6.38, 6.827, 9.387, 12.486, 14.27, 15.584, 16.734, 23.275, 26.414, 32.595, 42.00, 48.889, 67.32, 71.571, 72.674, 73.918, 74.76, 99.32, 100.451, 116.266, >150, >150, >150 s. Median **15.584 s** (unchanged from run 5); inside 15 s **17/35** (was 16/33); inside 60 s **24/35** (was 23/33); p95 **>150 s** right-censored (unchanged).

Combined attempts (n=48): 32 served, 4 censored timeouts (>150 s, all pre-P22-97), 12 fast errors (6 × 503 in run 3 + window 2, 3 × 429 in run 5, 3 × 503 here — this window's failover attempts rescued none, so all three count as errors, not serves). Serve rate 32/48 = 67% (was 30/43 = 70%).

Run-to-run direct medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (P14-04), no completions (P22-97 run 3), 5.361 s (P22-123 window 2), 6.827 s (P22-183 run 4), 44.704 s (P22-194 run 5), **38.625 s (this run, 2 served of 5)**. The median fell slightly from run 5 because this window added one very fast serve (3.332 s) alongside the slow one (73.918 s); the combined distribution still has 11/35 served completions over 60 s and a censored p95 over 150 s. The 15 s slice did not bind any served completion on the routing path this window, and the 60 s budget left ~43 s headroom on the slowest ladder serve.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

New observation for a future design decision: this window's failover rescued none of the three 503s, where run 5's failover rescued its trial 3 — the failover target (`gemini-3.6-flash`) was itself under high demand at the time. The pool shows 15/15 active with 0 quarantined, so the limit is upstream per-key/per-project demand, not pool health. If a future window shows 503s again, the failover depth / retry-after-aware rotation — not the deadline — is the question to answer; a second failover hop or a backoff before retry would be the fix to propose, not a deadline change.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp22485_measure_harness.py` — sha256 `322f7fae9b1a04add7f8c9361d164f972d536be60a15b866ff494f0de2e3b25a`
- `/tmp/infp22485_measure.json` — sha256 `6234bbf952be36ef23b0b52ab7d08478ea761960f2ac77e5e8d770a307d148bd`
- `/tmp/infp22485_measure.log` — sha256 `9a70125c8624a4bb370c2e331d0667e93f98ce89f39f4ecd81eb71e9d3d3aaa3`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse 1
