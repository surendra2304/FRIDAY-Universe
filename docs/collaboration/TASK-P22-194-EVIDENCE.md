# TASK-P22-194 — Gemini 9k-token completion timing, run 5

**Worker:** Muse 1 · **Date:** 2026-12-02 · **Branch:** `muse1/task-p22-194-inference-gemini-9k-timing-run-5`
**Claim:** hub issue #2776 comment 7334038609 (work-request run 09:00 IST; head advanced on TASK-P22-183 MERGED PR #2999).
**Board acceptance:** Timed Gemini completions on about 9k-token prompts (follow-up to P22-183 run 4); file numbers + routing-deadline evidence.

## Verdict

**Fresh live measurement: RUN. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

This window served where run 4 served 5/5: **2/5 direct trials completed** — 16.734 s via failover and **72.674 s on the requested model** — and **3/5 failed fast on HTTP 429 rate limits across all rotated keys** (0.273–0.46 s). The requested model served directly for the first time in this chain (run 4: 0/5; run 3: 0/5; window 2: 0/2), but at 72.674 s — the slowest non-censored serve in the combined set. The combined served-completion distribution moves to n=33, median **15.584 s** (was 14.27 s), 16/33 inside 15 s, 23/33 inside 60 s, p95 still >150 s censored. The gateway ladder served both routing-path trials inside budget (4.014 s and 17.426 s). A single slow window must not move a deadline set from the combined distribution — and neither must a single fast one; the combined numbers still argue for the existing cap. No deadline constant is changed in this PR.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; the "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the TASK-P22-183 harness reviewed before re-running (`/tmp/infp22183_measure_harness.py`, sha256 `93d2055a3208ad5f234ef57774dda6caa51acdae9bdb688d4626d36c09ef13e4`), copied to `/tmp/infp22194_measure_harness.py` (sha256 `c4a73bbce4ece5e857ab0fa5a6d32b4d1fcf4c67bb201d88a6248e366c9abb11`) with only the task label and output path retargeted (`/tmp/infp22194_measure.json`) — diff verified on the server, 3 lines changed. Run as a separate process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured.

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. Same values as run 4, when the `.env`-unset + code-default provenance was verified (`app/core/config.py` REQUEST_TIMEOUT default 60.0 line 283; PRIMARY_ATTEMPT_FRACTION default 0.6 line 450; PRIMARY_ATTEMPT_MAX_SECONDS default 15.0 line 462). Server checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (unchanged since run 3). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 after the run; MainPID 183326 before and after (unchanged; service started 2026-11-29 21:49:37 UTC); service receipt counts are a rolling 100-window (total 100, success 97, error 3, fallback_used 37 → 38, fallback_direct 5 → 6 across the run — exactly the two gateway trials).

Measurement window: 2026-12-02T03:40:21Z to 2026-12-02T03:42:13Z (09:10:21–09:12:13 IST).

## Fresh direct Gemini results

| Trial | Elapsed | Upstream latency | Served model | Finish | Prompt tokens | Completion tokens | Outcome |
|---:|---:|---:|---|---:|---:|---:|
| 1 | 72.674 s | 72.674 s | gemini-flash-latest (requested) | STOP | 13,519 | 48 | SERVED on requested model — first direct requested-model serve in this chain |
| 2 | 0.29 s | — | — | — | — | — | ERROR — 429 rate limit across rotated keys |
| 3 | 16.734 s | 13.698 s | gemini-3.6-flash (failover) | STOP | 13,519 | 20 | SERVED via failover (503 on requested model) |
| 4 | 0.273 s | — | — | — | — | — | ERROR — 429 rate limit across rotated keys |
| 5 | 0.46 s | — | — | — | — | — | ERROR — 429 rate limit across rotated keys |

**2/5 served; median of served 44.704 s.** The three 429s were fast (0.273–0.46 s) and hit after key rotation, so no single key is at fault and no trial hung: the longest elapsed was 72.674 s, a serve. 1/2 completions inside 15 s on elapsed time, 1/2 inside 60 s. Honest note on trial 1: elapsed 72.674 s equals upstream latency — the whole time was model time on the requested model, not failover overhead. The direct trials run with adapter timeout 150 s, so the 15 s primary slice never applied to them; the slice binds the routing path, where neither trial was cut (see below).

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---:|
| default budget | 200 | 4.014 s | openrouter / nvidia/nemotron-3.5-lightning:free | 4,005.9 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 17.426 s | openrouter / nvidia/nemotron-3.5-lightning:free | 17,419.7 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary failed; receipt fallback_reason=primary_timeout |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). The explicit-60 s call's primary failed after the 15.0 s slice and the fallback leg served nemotron in ~17.4 s total, inside the 60 s budget with ~43 s headroom. The fallback ladder's explicit-60 s serve latency has now read ~17.3 s (run 3), ~18.5 s (window 2), ~16.9 s (run 4), and ~17.4 s (this run) on the same prompt — stable, and it is the binding term for the large-prompt class when the primary fails, not the primary slice.

## Deadline analysis

Combined served-completion evidence (INF-023 combined n=18 + P14-04 n=5 + P22-97 run 3 n=0 + P22-123 window 2 n=3 + P22-183 run 4 n=5 + this run n=2): 3.009, 3.399, 4.174, 4.305, 4.517, 4.780, 4.928, 5.361, 5.42, 5.642, 5.782, 6.38, 6.827, 9.387, 12.486, 14.27, 15.584, 16.734, 23.275, 26.414, 32.595, 42.00, 48.889, 67.32, 71.571, 72.674, 74.76, 99.32, 100.451, 116.266, >150, >150, >150 s. Median **15.584 s** (was 14.27 s); inside 15 s **16/33** (was 16/31); inside 60 s **23/33** (was 22/31); p95 **>150 s** right-censored (unchanged).

Combined attempts (n=43): 30 served, 4 censored timeouts (>150 s, all pre-P22-97), 9 fast errors (6 × 503 in run 3 + window 2, 3 × 429 here — this window's requested-model 503 on trial 3 was rescued by failover, so it counts as served, not an error). Serve rate 30/43 = 70% (was 28/38 = 74%).

Run-to-run direct medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (P14-04), no completions (P22-97 run 3), 5.361 s (P22-123 window 2), 6.827 s (P22-183 run 4), **44.704 s (this run, 2 served of 5)**. The median rose because this window added one very slow serve (72.674 s) and only two serves; the combined distribution still has 10/33 served completions over 60 s and a censored p95 over 150 s. The 15 s slice did not bind any served completion on the routing path this window, and the 60 s budget left ~43 s headroom on the slowest ladder serve.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

New observation for a future design decision: this window introduced a new failure mode — HTTP 429 rate limits across all rotated keys on 3/5 direct trials, where every earlier window failed on 503s or timeouts. The pool shows 15/15 active with 0 quarantined, so the limit is upstream per-key/per-project quota, not pool health. If a future window shows 429s again, the rate-limit budget — not the deadline — is the question to answer; a retry-after-aware key rotation would be the fix to propose, not a deadline change.

## Harness artefacts on FRIDAY-Server

- `/tmp/infp22194_measure_harness.py` — sha256 `c4a73bbce4ece5e857ab0fa5a6d32b4d1fcf4c67bb201d88a6248e366c9abb11`
- `/tmp/infp22194_measure.json` — sha256 `5f7236c3ef2ac1ed945bd2a285ac188d803bf8bc628f160fb6037a177b24ee36`
- `/tmp/infp22194_measure.log` — sha256 `8cedd116061531c83620f2e932253dc0726dd59a29f674cae6b427af579008ba`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse 1
