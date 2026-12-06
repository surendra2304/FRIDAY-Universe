# TASK-P16-03 — Gemini 9k-token routing deadline re-measurement run 4

**Worker:** Muse 1 · **Date:** 2026-11-30 · **Branch:** `muse1/task-p16-03`
**Claim:** hub issue #2451 comment 7279424627 (18:38:58 IST, read-back verified).
**Board acceptance:** Gemini completion time measured on ~9k-token prompts (third window); the numbers filed and the routing deadline set from that evidence.
**Series:** run 3 (TASK-P15-07, Muse 4) MERGED via PR #2637; this run reproduces its method exactly (harness copied, 3 lines retargeted, diff verified).

## Verdict

**Fresh live measurement: RUN. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

Headline: **the requested model `gemini-flash-latest` served directly 0/5 times again (0/7 including the two gateway trials; 0/21 across runs 2–4).** The in-adapter failover to `gemini-3.6-flash` served 3/5 direct trials this run (vs 0/5 in run 3, 5/5 in run 2) — Gemini itself served, but only ever through the failover. The gateway ladder carried both routing-path trials: 3.7 s default-budget serve and 17.6 s explicit-60 s serve, both via OpenRouter fallback. The combined direct evidence (n=33) has median elapsed 42.00 s and a right-censored p95 above 150 s, so nothing in this run justifies raising the primary slice: a larger slice would only delay the fallback that actually served, and the explicit-60 s trial shows the current design working as intended — 15 s burned on an unavailable primary, fallback served, total 17.6 s inside the 60 s budget.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the gateway receipt gives **13,561 prompt tokens est**. The "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: run 3's harness reviewed before re-running (`/tmp/infp1507_measure_harness.py`, sha256 `5368ccbd371fafd5b794f2f3b7abc1d08e6afc970e8ae4ff4495b4be23a156ac`), copied to `/tmp/infp1603_measure_harness.py` (sha256 `f7f85b28bbedc4f8b4803a90c5961efe541515277ec8d9f3638b9d07ff3ffc68`) with only the task label and output path retargeted (`/tmp/infp1603_measure.json`) — diff verified on the server, 3 lines changed. Run as a separate process on FRIDAY-Server (server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured.

Method note (launch only, no method change): the harness was launched with `nohup ... &` because the bridge HTTP call caps at 120 s while a 5-trial run can take ~8 min; the launch wrapper's bridge call was itself interrupted by a service restart, but the `nohup`'d harness survived and ran to completion (`DONE`). Progress was polled from `/tmp/infp1603_measure.json`, which the harness rewrites after every trial.

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. All three unset in the server `.env` — code defaults apply, confirmed first-hand in `app/core/config.py` on checkout `2c69befd` (REQUEST_TIMEOUT default 60.0 line 283; PRIMARY_ATTEMPT_FRACTION default 0.6 line 450, multi-line `Field`; PRIMARY_ATTEMPT_MAX_SECONDS default 15.0 line 462). Server checkout `2c69befd` (same as run 3). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 after the run; MainPID 183326 before and after (unchanged); service receipt counts moved only by the two HTTP gateway trials (total 64 → 66, success 62 → 64, error 2, fallback_used 22 → 24, fallback_direct 2 → 3).

Measurement window: 2026-11-30T13:12:58Z to 2026-11-30T13:20:25Z (18:42:58–18:50:25 IST).

## Fresh direct Gemini results

| Trial | Elapsed | Served model | Finish | Prompt tokens | Completion tokens | Outcome |
|---:|---:|---|---:|---:|---:|---|
| 1 | 31.264 s | gemini-3.6-flash (failover) | STOP | 13,519 | 30 | SERVED via failover; adapter latency 27.758 s |
| 2 | 104.721 s | gemini-3.6-flash (failover) | STOP | 13,519 | 51 | SERVED via failover; adapter latency 32.494 s |
| 3 | 133.525 s | — | — | — | — | FAIL: RuntimeError Gemini API temporarily unavailable (HTTP 503, high demand) |
| 4 | 150.246 s | — | — | — | — | FAIL: TimeoutError at the 150 s adapter timeout (censored) |
| 5 | 6.380 s | gemini-3.6-flash (failover) | STOP | 13,519 | 70 | SERVED via failover; adapter latency 2.222 s |

**3/5 served, all via the in-adapter failover; the requested model served directly 0 times in 5 trials (0/7 including the two gateway trials).** Every trial logged the warning `Gemini model gemini-flash-latest experienced 503 high demand; failing over to gemini-3.6-flash`. Note the elapsed-vs-latency gap on trials 1–2 (31.264 vs 27.758 s; 104.721 vs 32.494 s): elapsed is what the caller experiences, including the adapter's failover path; latency is the served model's own time. Trial 4 is a censored timeout, not a completion. Trial 3's surfaced error is the primary's 503 payload (`code 503, status UNAVAILABLE, "This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later."`) — whether the fallback model also returned 503 is not visible in the harness output, so this record claims only that failover served 0/1 on that trial, not why.

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---:|---|
| default budget | 200 | 3.700 s | openrouter / nvidia/nemotron-3.5-lightning:free | 3,689.3 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0; finish_reason=length, 712 content chars, real answer (thinking process over the 400-function module) |
| explicit 60 s | 200 | 17.629 s | openrouter / nvidia/nemotron-3.5-lightning:free | 17,622.7 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary slice; receipt fallback_reason=primary_timeout; finish_reason=length, 761 content chars, real answer |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). The explicit-60 s call's 17.629 s elapsed is consistent with the 15 s primary slice expiring and the fallback ladder then serving in ~2.6 s. Same shape as run 3 (3.346 s / 16.903 s) — the ladder is stable across runs while Gemini itself is not.

## Deadline analysis

Combined direct evidence (run-3 combined n=28 + this run n=5 = n=33): 3.009, 4.174, 4.305, 4.780, 4.928, 5.42, 5.642, 6.38, 6.38, 11.719, 14.27, 14.809, 15.584, 26.414, 31.264, 32.595, 42.00, 48.889, 62.266, 67.32, 71.571, 74.76, 81.111, 99.32, 100.451, 104.721, 116.266, 133.525, >150, >150, >150, >150, >150 s. Median **42.00 s**; inside 15 s **12/33**; inside 60 s **18/33**; p95 **>150 s** right-censored. (Caveat: the five run-4 values are elapsed times on the same prompt and method — three are failover-served completions, two are failure latencies; trial 4 is censored at the adapter timeout. The combined median is therefore a median of elapsed times, not of requested-model completion times — the requested model has completed 0 times in 21 direct+gateway trials across runs 2–4.)

Run-to-run picture on the identical prompt and method: served-trial elapsed medians 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (run 2), no-serve run (run 3: 0/5 served, elapsed median 62.266 s) — and now 3/5 served via failover with elapsed median 31.264 s. A deadline set from any single day's sample would be wrong on another day; the combined distribution still argues for the existing cap, whose job is to bound a slow or unavailable primary and preserve fallback time — and this run is another demonstration of that job, with the primary unavailable for the whole run and both gateway calls still served inside budget.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

Standing observation, now with a fourth run of evidence: `gemini-flash-latest` has returned 503 high demand on every direct and gateway trial across runs 2, 3 and 4 — the requested model has never served directly once in 21 trials. The in-adapter failover is intermittent (5/5 run 2, 0/5 run 3, 3/5 run 4). If the coordinator wants Gemini itself, rather than the fallback ladder, to serve this prompt class reliably, that is a separate design decision for a dedicated long-budget reroute path, not a primary-slice increase — and on a day like run 3 even a long-budget Gemini reroute would have failed, while the ladder served in 3.7 s and 17.6 s this run.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp1603_measure_harness.py` — sha256 `f7f85b28bbedc4f8b4803a90c5961efe541515277ec8d9f3638b9d07ff3ffc68`
- `/tmp/infp1603_measure.json` — sha256 `773629a2f8438f52590516eecffe6d79beaac88dfd694a8f6ba039834ef625bb` (35,926 bytes)
- `/tmp/infp1603_measure.log` — sha256 `d5bd4853eeac2837803dae41a22aebc7637fe626cdfb98c2f0f42d3034622e7f` (5,339 bytes)

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 (3 served via failover, 2 failures recorded) plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse 1
