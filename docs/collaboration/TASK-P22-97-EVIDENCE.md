# TASK-P22-97 — Gemini 9k-token routing deadline re-measurement run 3

**Worker:** Muse TP1 · **Date:** 2026-12-01 · **Branch:** `musetp1/task-p22-97-inference-gemini-9k-timing-run3`
**Claim:** hub issue #2776 comment 7317577230 (assigned WATCH445 §5; claim owed WATCH446 §5 + WATCH447 §4).
**Board acceptance:** Gemini completion time measured on ~9k-token prompts; routing deadline re-confirmed or reset from the numbers; numbers filed.

## Verdict

**Fresh live measurement: RUN. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

The fresh direct sample produced **zero completions** (0/5 served: four fast Gemini 503 errors, one 150 s adapter-timeout hang), so it gives no completion-time evidence in either direction — a deadline cannot be moved on a no-signal day. The served-completion distribution is therefore unchanged (n=23, median 32.595 s, p95 >150 s censored), and the live routing path proves the design is doing its job right now: both gateway trials returned HTTP 200 via the fallback ladder (3.702 s and 17.325 s, inside the 60 s budget). Raising the primary slice would not have helped today — the primary 503'd in 1.2–31 s or hung to the 150 s cap, and a longer slice would only delay the fallback that actually served. Lowering it is unjustified — the primary is not completing slowly, it is failing fast or hanging, and the ladder covers it.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens** (the gateway's own served-body text estimated 12,638 tokens on the default-budget trial); the "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: TASK-INF-023's harness reviewed before re-running (`/tmp/inf023_measure_harness.py`, sha256 `d490b1701a01b1bd3ac1fe638f8cc6a02bfc5cd25a3f267ea34ba4a6a489d4aa`), copied to `/tmp/infp2297_measure_harness.py` (sha256 `b636660dd3a9c8da849cc62784eed9c322a4cc20ab108f073efa988342a39fa7`) with only the task label and output path retargeted (`/tmp/infp2297_measure.json`) — diff verified on the server, 3 lines changed. Run as a separate process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured.

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. All three unset in the Server 3 `.env` — code defaults apply, confirmed first-hand in `app/core/config.py` (REQUEST_TIMEOUT default 60.0 line 283; PRIMARY_ATTEMPT_FRACTION default 0.6 line 450; PRIMARY_ATTEMPT_MAX_SECONDS default 15.0 line 462). Server checkout `2c69befd` (unchanged since run 2). Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 after the run; MainPID 183326 before and after (unchanged); service receipt counts are a rolling 100-window (total 100, success 95, error 5 throughout; fallback_used 26 → 27, fallback_direct 2 → 3 — the two gateway trials).

Measurement window: 2026-12-01T16:27:44Z to 2026-12-01T16:31:19Z (21:57:44–22:01:19 IST).

## Fresh direct Gemini results

| Trial | Elapsed | Upstream latency | Served model | Finish | Prompt tokens | Completion tokens | Outcome |
|---:|---:|---:|---|---:|---:|---:|---|
| 1 | 31.135 s | — | — | — | — | — | ERROR: RuntimeError, Gemini API temporarily unavailable (HTTP 503, high demand) |
| 2 | 3.920 s | — | — | — | — | — | ERROR: RuntimeError, Gemini API temporarily unavailable (HTTP 503, high demand) |
| 3 | 150.101 s | — | — | — | — | — | ERROR: TimeoutError at the 150 s adapter cap |
| 4 | 4.714 s | — | — | — | — | — | ERROR: RuntimeError, Gemini API temporarily unavailable (HTTP 503, high demand) |
| 5 | 3.364 s | — | — | — | — | — | ERROR: RuntimeError, Gemini API temporarily unavailable (HTTP 503, high demand) |

**0/5 served; 0 completions.** Every trial hit `gemini-flash-latest` 503 high demand first (adapter warning logged on each) and the adapter attempted failover to `gemini-3.6-flash` — the failover rescued **0/5** this run, against 5/5 in run 2 (P14-04). Trial 3 hung until the 150 s adapter timeout instead of failing fast. No median or p95 exists for completions this run; 0/5 inside 15 s and 0/5 inside 60 s as completions. The elapsed times above are time-to-error, not completion times, and must not be read as completions.

## Live routing-path results

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---|---:|
| default budget | 200 | 3.702 s | openrouter / nvidia/nemotron-3.5-lightning:free | 3,693.2 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=12,638, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 17.325 s | openrouter / nvidia/nemotron-3.5-lightning:free | 17,314.6 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary failed; receipt fallback_reason=primary_timeout |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)` (fallback_reason `large_prompt_primary_skipped`). The explicit-60 s call's served-body text reads `Request deadline exceeded for provider 'gemini' after 1.2s` — the primary failed fast (1.2 s, the 503), and the fallback leg then took ~16 s to serve nemotron; total 17.325 s, still inside the 60 s budget with ~43 s headroom. Unlike run 2's explicit-60 s call (served Gemini itself via the fallback ladder in 14.746 s), this run's ladder served openrouter/nemotron — the ladder works either way for this prompt class, but its serve latency varies (~16 s here vs <1 s there).

## Deadline analysis

Combined served-completion evidence (INF-023 combined n=18 + P14-04 n=5): 3.009, 4.174, 4.305, 4.780, 4.928, 5.42, 5.642, 6.38, 14.27, 15.584, 26.414, 32.595, 42.00, 48.889, 67.32, 71.571, 74.76, 99.32, 100.451, 116.266, >150, >150, >150 s. Median **32.595 s**; inside 15 s **9/23**; inside 60 s **14/23**; p95 **>150 s** right-censored. **Unchanged by this run** — it adds zero completions.

Combined attempts (n=28): 20 served, 4 censored timeouts (>150 s: 3 from INF-023, trial 3 here), 4 fast-503 errors (trials 1, 2, 4, 5 here). Serve rate 20/28 = 71%. This run is the first in the series with zero direct serves — the worst direct day yet, and it is a Gemini-saturation day, not a slow-primary day: four failures landed in under 32 s and the fifth hung, while the gateway ladder served both routing-path trials.

Run-to-run direct medians on the identical prompt and method now read 5.642 s (INF-058), 113.62 s (INF-047), 116.266 s (INF-023), 4.928 s (P14-04), **no completions** (this run). A deadline set from any single day's sample would be wrong on another day; the combined distribution still argues for the existing cap, whose job is to bound a slow primary and preserve fallback time — and today the cap's value was proven from the other side, with the ladder serving inside budget while the primary was unusable.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR.

New observations for a future design decision: (1) `gemini-flash-latest` returned 503 high demand on all 5 direct trials plus both gateway primaries this run — the requested model never served directly once, and the in-adapter failover to `gemini-3.6-flash` rescued 0/5 after rescuing 5/5 in run 2, so in-adapter failover reliability varies by day and cannot be counted on when Gemini is saturated. (2) The gateway fallback ladder is what actually served this prompt class today, on openrouter/nemotron, with a ~16 s fallback leg on the explicit-60 s trial — fallback-leg latency itself varies and is worth watching in the next window (TASK-P22-123, pre-staged queue-next).

## Harness artefacts on FRIDAY-Server

- `/tmp/infp2297_measure_harness.py` — sha256 `b636660dd3a9c8da849cc62784eed9c322a4cc20ab108f073efa988342a39fa7`
- `/tmp/infp2297_measure.json` — sha256 `a9a44cd42fb1ebfea7c86a9d05c065a299da146faaf300c256ffcd5cf8bed756`
- `/tmp/infp2297_measure.log` — sha256 `36e4ea2e8f72873d8bd00b8e19d5925bc96e90c52fedf04aefedbb74fad533a3`

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## States

- **implemented:** YES — fresh measurement and deadline decision filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse TP1
