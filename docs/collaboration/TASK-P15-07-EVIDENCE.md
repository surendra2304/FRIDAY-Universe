# TASK-P15-07 — Gemini 9k-token routing deadline re-measurement run 3

**Worker:** Muse 4 · **Date:** 2026-11-30 · **Branch:** `muse4/task-p15-07-gemini-9k-routing-run-3`
**Claim:** hub issue #2451 comment 7275747594 (16:02:48 IST, read-back verified).
**Board acceptance:** Gemini completion time measured on ~9k-token prompts; routing deadline re-confirmed or reset from the numbers; numbers filed.
**Series:** run 2 (TASK-P14-04) MERGED via PR #2600; this run reproduces its method.

## Verdict

**Fresh live measurement: RUN. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

Headline: **no Gemini completion time was measured this run — Gemini served 0/5 direct trials.** Every direct trial failed: four with `RuntimeError: Gemini API temporarily unavailable (HTTP 503)` after the in-adapter failover warning fired, one with a 150 s `TimeoutError` (censored). The requested model `gemini-flash-latest` never served directly (0/5 direct, 0/2 gateway — 0/7 this run, as in run 2), and unlike run 2 — where the in-adapter failover to `gemini-3.6-flash` served 5/5 — the failover served **0/5** this run. The gateway ladder still carried both routing-path trials: 3.346 s default-budget serve and 16.903 s explicit-60 s serve, both via OpenRouter fallback. The combined direct evidence (n=28) still has a right-censored p95 above 150 s, so nothing in this run justifies raising the primary slice: a larger slice would only delay the fallback that actually served, and the explicit-60 s trial shows the current design working as intended — 15 s burned on an unavailable primary, fallback served, total 16.9 s inside the 60 s budget.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the gateway receipt gives **13,561 prompt tokens est**. The "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: TASK-INF-023's harness reviewed before re-running (`/tmp/inf023_measure_harness.py`, sha256 `d490b1701a01b1bd3ac1fe638f8cc6a02bfc5cd25a3f267ea34ba4a6a489d4aa`), via the run-2 copy (`/tmp/infp1404_measure_harness.py`, sha256 `805018259e8fbfbb0ec89705e1a3e4024adea22a49a29f31c3ed78aee53a9c04`), copied to `/tmp/infp1507_measure_harness.py` (sha256 `5368ccbd371fafd5b794f2f3b7abc1d08e6afc970e8ae4ff4495b4be23a156ac`) with only the task label and output path retargeted (`/tmp/infp1507_measure.json`) — diff verified on the server, 3 lines changed. Run as a separate process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured.

Method note (launch only, no method change): the harness was launched with `nohup ... &` because the bridge HTTP call caps at 120 s while a 5-trial run can take ~6 min; the launch wrapper's bridge call itself hit the 120 s cap and was killed, but the `nohup`'d harness survived and ran to completion (`DONE`). Progress was polled from `/tmp/infp1507_measure.json`, which the harness rewrites after every trial.

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. All three unset in the Server 3 `.env` — code defaults apply, confirmed first-hand in `app/core/config.py` on checkout `2c69befd` (REQUEST_TIMEOUT default 60.0 line 283; PRIMARY_ATTEMPT_FRACTION default 0.6 line 450, multi-line `Field`; PRIMARY_ATTEMPT_MAX_SECONDS default 15.0 line 462). Server checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (local-only HEAD; run 2 recorded `000a599c` — the checkout has moved since run 2). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 after the run; MainPID 183326 before and after (unchanged); service receipt counts moved only by the two HTTP gateway trials (total 56 → 58, success 55 → 57, error 1; fallback_used 17 → 19, fallback_direct 1 → 2).

Measurement window: 2026-11-30T10:35:33Z to 2026-11-30T10:41:13Z (16:05:33–16:11:13 IST).

## Fresh direct Gemini results

| Trial | Elapsed | Served model | Finish | Prompt tokens | Completion tokens | Outcome |
|---:|---:|---|---:|---:|---:|---|
| 1 | 14.809 s | — | — | — | — | FAIL: RuntimeError Gemini API temporarily unavailable (HTTP 503, high demand) |
| 2 | 11.719 s | — | — | — | — | FAIL: RuntimeError Gemini API temporarily unavailable (HTTP 503, high demand) |
| 3 | 81.111 s | — | — | — | — | FAIL: RuntimeError Gemini API temporarily unavailable (HTTP 503, high demand) |
| 4 | 150.101 s | — | — | — | — | FAIL: TimeoutError at the 150 s adapter timeout (censored) |
| 5 | 62.266 s | — | — | — | — | FAIL: RuntimeError Gemini API temporarily unavailable (HTTP 503, high demand) |

**0/5 served, 0 completions, 0 timeouts-as-completion (trial 4 is a censored timeout, not a completion).** Elapsed times here are failure latencies, not completion times: the run-3 median elapsed is 62.266 s, but it is a median of failures. Sorted elapsed: 11.719, 14.809, 62.266, 81.111, 150.101 (censored) s.

Note on what the elapsed times measure: every trial logged the warning `Gemini model gemini-flash-latest experienced 503 high demand; failing over to gemini-3.6-flash` and then raised — the failover was attempted but served nothing this run. The surfaced error on trials 1, 2, 3, 5 is the primary's 503 payload (`code 503, status UNAVAILABLE, "This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later."`). Whether the fallback model also returned 503 is not visible in the harness output — the adapter surfaces the primary error — so this record claims only that failover served 0/5, not why. The requested model served directly **0 times in 5 trials** (0/7 including the two gateway trials).

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---|---|
| default budget | 200 | 3.346 s | openrouter / nvidia/nemotron-3.5-lightning:free | 3,339.8 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0; finish_reason=length, 761 content chars, real answer (thinking process over the 400-function module) |
| explicit 60 s | 200 | 16.903 s | openrouter / nvidia/nemotron-3.5-lightning:free | 16,897.0 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary slice; receipt fallback_reason=primary_timeout; finish_reason=length, 714 content chars, real answer |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). The explicit-60 s call's 16.903 s elapsed is consistent with the 15 s primary slice expiring and the fallback ladder then serving in ~1.9 s. Unlike run 2's explicit-60 s call (served Gemini itself via the fallback ladder in 14.746 s), this run's explicit-60 s call served OpenRouter — the ladder works either way for this prompt class, and on a day Gemini serves nothing at all it is the only thing serving.

## Deadline analysis

Combined direct evidence (run-2 combined n=23 + this run n=5 = n=28): 3.009, 4.174, 4.305, 4.780, 4.928, 5.42, 5.642, 6.38, 11.719, 14.27, 14.809, 15.584, 26.414, 32.595, 42.00, 48.889, 62.266, 67.32, 71.571, 74.76, 81.111, 99.32, 100.451, 116.266, >150, >150, >150, >150 s. Median **37.30 s**; inside 15 s **11/28**; inside 60 s **16/28**; p95 **>150 s** right-censored. (Caveat: the five run-3 values are failure latencies, not completions — they enter the combined list as elapsed times on the same prompt and method, as run 2 entered its censored >150 s values; the combined median is therefore a median of elapsed times, not of completion times.)

Run-to-run picture on the identical prompt and method: served-trial medians 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (run 2) — and now a no-serve run (run 3: 0/5 served, elapsed median 62.266 s). A deadline set from any single day's sample would be wrong on another day; the combined distribution still argues for the existing cap, whose job is to bound a slow or unavailable primary and preserve fallback time — and this run is the clearest demonstration of that job yet, with the primary unavailable for the whole run and both gateway calls still served inside budget.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

Standing observation, now with a third run of evidence: `gemini-flash-latest` returned 503 high demand on all 5 direct trials plus both gateway trials this run — the requested model never served directly once (run 2: same, 0/7). New this run: the in-adapter failover also served nothing (0/5 vs run 2's 5/5). If the coordinator wants Gemini itself, rather than the fallback ladder, to serve this prompt class reliably, that is a separate design decision for a dedicated long-budget reroute path, not a primary-slice increase — and on a day like today even a long-budget Gemini reroute would have failed, while the ladder served in 3.3 s and 16.9 s.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp1507_measure_harness.py` — sha256 `5368ccbd371fafd5b794f2f3b7abc1d08e6afc970e8ae4ff4495b4be23a156ac`
- `/tmp/infp1507_measure.json` — sha256 `ddd7f2e5c6515660f8eea8c2945594ce41e402705c7e5235cf858c51f46c25aa` (32,914 bytes)
- `/tmp/infp1507_measure.log` — sha256 `ecb5c16bc2fdc6c151d2057bdc8afb831ddff234f45ea574b4951ff6e7e208d7` (4,507 bytes)

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 (0 served, all failures recorded) plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse 4
