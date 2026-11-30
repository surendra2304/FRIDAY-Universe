# TASK-P14-04 — Gemini 9k-token routing deadline re-measurement run 2

**Worker:** Muse TP1 · **Date:** 2026-11-30 · **Branch:** `musetp1/task-p14-04-gemini-9k-routing-remeasure-run-2`
**Claim:** hub issue #2451 comment 7272749680 (BE 13:18 §D assignment, WATCH379).
**Board acceptance:** Gemini completion time measured on ~9k-token prompts; routing deadline re-confirmed or reset from the numbers; numbers filed.

## Verdict

**Fresh live measurement: RUN. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

The fresh sample is fast (median 4.928 s, 3/5 inside the 15 s primary slice) — close to TASK-INF-058's fast sample (median 5.642 s) and far faster than TASK-INF-023's fresh sample (median 116.266 s) on the identical prompt and method. The Gemini rung for this prompt class is highly variable *between runs*, not just tailed within a run. The combined direct evidence (n=23) still has a right-censored p95 above 150 s, so a single fast sample does not justify raising the primary slice: covering the combined p95 would require roughly 150 s, which would delay fallback for every slow primary and still would not cover the censored tail — and the gateway evidence shows the fallback ladder is doing the work for this prompt class right now (3.308 s default-budget serve; 14.746 s explicit-60 s serve via fallback, this run serving Gemini itself).

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; Gemini reported **13,519 prompt tokens** on every direct trial. The "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: TASK-INF-023's harness reviewed before re-running (`/tmp/inf023_measure_harness.py`, sha256 `d490b1701a01b1bd3ac1fe638f8cc6a02bfc5cd25a3f267ea34ba4a6a489d4aa`), copied to `/tmp/infp1404_measure_harness.py` (sha256 `805018259e8fbfbb0ec89705e1a3e4024adea22a49a29f31c3ed78aee53a9c04`) with only the task label and output path retargeted (`/tmp/infp1404_measure.json`) — diff verified on the server, 3 lines changed. Run as a separate process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured.

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. All three unset in the Server 3 `.env` — code defaults apply, confirmed first-hand in `app/core/config.py` (REQUEST_TIMEOUT default 60.0 line 283; PRIMARY_ATTEMPT_FRACTION default 0.6 line 450; PRIMARY_ATTEMPT_MAX_SECONDS default 15.0 line 462). Server checkout `000a599c` (local-only HEAD). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 after the run; MainPID 183326 before and after (unchanged); service receipt counts moved only by the two HTTP gateway trials (total 25 → 27, success 25 → 27, error 0; fallback_used 10 → 12, fallback_direct 0 → 1 — a rolling receipt window).

Measurement window: 2026-11-30T08:23:00Z to 2026-11-30T08:24:59Z (13:53:00–13:54:59 IST).

## Fresh direct Gemini results

| Trial | Elapsed | Upstream latency | Served model | Finish | Prompt tokens | Completion tokens | Outcome |
|---:|---:|---:|---|---:|---:|---:|---|
| 1 | 71.571 s | 1.68 s | gemini-3.6-flash | STOP | 13,519 | 52 | served via failover: gemini-flash-latest 503 high demand, fell over to gemini-3.6-flash |
| 2 | 4.780 s | 1.679 s | gemini-3.6-flash | STOP | 13,519 | 61 | served via failover (same 503) |
| 3 | 15.584 s | 2.837 s | gemini-3.6-flash | STOP | 13,519 | 46 | served via failover (same 503) |
| 4 | 4.928 s | 1.307 s | gemini-3.6-flash | STOP | 13,519 | 54 | served via failover (same 503) |
| 5 | 4.174 s | 1.575 s | gemini-3.6-flash | STOP | 13,519 | 41 | served via failover (same 503) |

All five served trials gave real, correct answers (each identifies the 400 redefined `add` functions).

Sorted elapsed: 4.174, 4.780, 4.928, 15.584, 71.571 s. Median **4.928 s**; p95 by nearest-rank **71.571 s**; inside 15 s: **3/5**; inside 60 s: **4/5**; 0 timeouts, 0 errors.

Note on what the elapsed times measure: every trial hit `gemini-flash-latest` 503 high demand first and failed over inside the adapter to `gemini-3.6-flash`. The upstream latency once the fallback model served was 1.3–2.8 s on every trial, so the elapsed time is dominated by the failed-primary wait before failover (trial 1: 71.571 s elapsed vs 1.68 s upstream latency). The requested model served directly **0 times in 5 trials**.

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---|---:|
| default budget | 200 | 3.308 s | openrouter / nvidia/nemotron-3.5-lightning:free | 3,228.6 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 14.746 s | gemini / gemini-3.6-flash | 14,739.6 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary slice; receipt fallback_reason=served_by_fallback |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). The explicit-60 s call's 14.746 s elapsed is consistent with the 15 s primary slice expiring and the fallback ladder then serving in well under a second. Unlike INF-023's explicit-60 s call (served openrouter in 16.754 s), this run's explicit-60 s call served **Gemini itself** via the fallback ladder — the ladder works either way for this prompt class.

## Deadline analysis

Combined direct evidence (fresh n=5 + INF-023 combined n=18): 3.009, 4.174, 4.305, 4.780, 4.928, 5.42, 5.642, 6.38, 14.27, 15.584, 26.414, 32.595, 42.00, 48.889, 67.32, 71.571, 74.76, 99.32, 100.451, 116.266, >150, >150, >150 s. Median **32.595 s**; inside 15 s **9/23**; inside 60 s **14/23**; p95 **>150 s** right-censored.

The fresh sample strengthens the INF-058 observation (a fast day exists) without weakening the INF-023 conclusion (a slow day exists, with two 150 s censored timeouts). Run-to-run medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (this run). A deadline set from any single day's sample would be wrong on another day; the combined distribution still argues for the existing cap, whose job is to bound a slow primary and preserve fallback time.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

New observation for a future design decision: `gemini-flash-latest` returned 503 high demand on all 5 direct trials plus both gateway trials this run — the requested model never served directly once. If the coordinator wants Gemini itself, rather than the fallback ladder, to serve this prompt class reliably, that is a separate design decision for a dedicated long-budget reroute path, not a primary-slice increase (same note as INF-023, now with a second run of evidence).

## Harness artefacts on FRIDAY-Server

- `/tmp/infp1404_measure_harness.py` — sha256 `805018259e8fbfbb0ec89705e1a3e4024adea22a49a29f31c3ed78aee53a9c04`
- `/tmp/infp1404_measure.json` — sha256 `40392f6b97eba46692ece16266ee505996153f8d55cc9669c6efcaaee5771196`
- `/tmp/infp1404_measure.log` — sha256 `405f264806c13dd267cf2e4ce67db65465c12b41b29916a93ef57966654db0a8`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse TP1
