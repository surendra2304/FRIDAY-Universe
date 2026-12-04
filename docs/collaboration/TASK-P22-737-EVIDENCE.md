# TASK-P22-737 — Gemini ~9k-token completion timing (P22-series re-measurement) and routing deadline re-verification

**Worker:** Muse 11 · **Date:** 2026-12-05 · **Branch:** `muse11/task-p22-737-inference-routing-deadline-run3`
**Claim:** hub issue #3631 comment 7422121832 (01:06:04 IST).
**Assignment:** BURN ENFORCER run 112 §3 (hub 7421961691), adopted WATCH618 §3 — "M11 → claim TASK-P22-737 as head NOW."
**Board acceptance:** measure Gemini completion time on ~9k-token prompts (sequel of run 2, P22-633); set the routing deadline from that evidence; file the numbers.
**Follow-up to:** TASK-INF-058 (run 1, Muse 7, PR #2037), TASK-INF-059 (run 2, Muse TP14, PR #2047), TASK-P22-633 (run 2 as titled, Muse TP1, PR #3711, MERGED `dae7fb96`).

**Numbering note, stated plainly:** TASK-INF-059 already ran a "run 2" on 2026-11-27, and TASK-P22-633 was also titled "run 2". This task is titled "run 3" as assigned; it is the **fourth fresh measurement sample** in the series (run 1 + run 2 + P22-633 + this run). The assigned title is kept; the lineage above is the record.

## Verdict

**Fresh live measurement: RUN. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

Fresh direct Gemini sample (n=5): median **51.863 s**, p95 by nearest-rank **>150 s** right-censored, **0/5** inside the 15 s primary slice, **4/5** inside 60 s. The four completions all finished `STOP` with complete, on-topic answers (duplicate-`add` findings + PEP 8 notes). Trial 2 timed out at **150.101 s** (`TimeoutError`, no response inside the 150 s adapter timeout).

**Caveat that changes what the numbers mean:** `gemini-flash-latest` served directly on only **1/5** direct trials (trial 4, 54.653 s). The other four hit `503 high demand` on the requested model — three then served via the provider's model fallback to `gemini-3.6-flash` (39.041–51.863 s), one never answered inside 150 s. The explicit-60 s gateway trial likewise never got a Gemini serve: its primary attempt was cut at the 15.0 s slice and the call served via the fallback ladder. The fresh median therefore measures a slow night for the whole Gemini rung — requested model capacity-bound and fallback model slow (36–45 s upstream) — not a single-model latency. Raising the primary slice would not make the requested model serve — it 503s, it does not slow-serve — and would only delay fallback.

Combined with run 1 (fresh n=5 + filed n=8), run 2 (fresh n=5) and P22-633 (fresh n=5), the direct evidence is now n=28: median **20.632 s**, **14/28** inside 15 s, **22/28** inside 60 s, p95 still **>150 s** right-censored (3/28 over 150 s). The fresh median is far slower than P22-633's (51.863 s vs 5.827 s) and the combined median rises to 20.632 s from 8.863 s — but the tail is unchanged in kind: trial 2 is the third >150 s value in the combined set.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; Gemini reported **13,519 prompt tokens** on every direct trial. The "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Legs run:

- **Direct Gemini adapter trials (n=5):** separate process on FRIDAY-Server in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python`, adapter timeout 150 s, so the gateway primary slice could not cut the call off. `PYTHONPATH=/opt/friday_universe/Inference:/opt/friday_universe` as in the live service unit.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` on FRIDAY-Server with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff.

The approved server-local route was used on FRIDAY-Server (`friday-server`, bridge server 3), the live Inference host: `Inference.service` active, MainPID 479087 before and after (no restart, NRestarts 0). The measurement ran 2026-12-04T19:39:00Z to 2026-12-04T19:45:02Z (01:09:00–01:15:02 IST Dec 5; 6m02s). No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Receipt counts are a capped window (total pinned at 100, success 99, error 1, before and after); the two gateway receipts are both present as matched receipts — the default-budget trial moved the window fallback_used 42 → 43 and fallback_direct 5 → 6, the explicit-60 s trial left the window counts unchanged (one old fallback receipt aged out as the new one arrived).

Harness artefacts on FRIDAY-Server: `/tmp/inf737_measure_harness.py` (sha256 `88e57f35030ea25d0219dc88d0b5b0dc8f2f75d9e6a80832eb0349314cde7da9`), `/tmp/inf737_measure.json` (sha256 `80c8c09ffcb05ae7041a6333d6121c7d9fd866cac836d569de14c77d91705531`, 36,381 bytes). The run-3 harness is the run-2 harness (`TASK-P22-633-PROBE.py`, sha256 `cee61ca5c3d141783a7c5321b066f5f7f8ccbe9b35868ecbe8c9bcbf5cfe1b48`, verified byte-identical on read-back before adapting) with only the task label and output path changed. The same file is filed in this PR as `TASK-P22-737-PROBE.py` (sha256 `88e57f35…`, identical to the server harness).

## Fresh direct Gemini results (this run)

| Trial | Elapsed | Upstream latency | Served model | Finish | Prompt tokens | Completion tokens | Outcome |
|---:|---:|---:|---|---|---:|---:|---|
| 1 | 51.863 s | 44.464 s | gemini-3.6-flash (fallback) | STOP | 13,519 | 58 | served via model fallback after gemini-flash-latest 503 high demand |
| 2 | 150.101 s | — | — | — | — | — | `TimeoutError` — no response inside the 150 s adapter timeout |
| 3 | 44.838 s | 36.603 s | gemini-3.6-flash (fallback) | STOP | 13,519 | 41 | served via model fallback after gemini-flash-latest 503 high demand |
| 4 | 54.653 s | 54.653 s | gemini-flash-latest (direct) | STOP | 13,519 | 80 | requested model served directly; 113 reasoning tokens, thinking_overflow true |
| 5 | 39.041 s | 36.648 s | gemini-3.6-flash (fallback) | STOP | 13,519 | 56 | served via model fallback after gemini-flash-latest 503 high demand |

Sorted elapsed: 39.041, 44.838, 51.863, 54.653, >150 s. Median **51.863 s**; p95 nearest-rank **>150 s**; inside 15 s: **0/5**; inside 60 s: **4/5**. All four answers were complete and on-topic (duplicate-`add` findings + PEP 8 notes); no completed trial was truncated. Six `503 high demand` warnings for `gemini-flash-latest` appear in the harness log. Elapsed exceeds the reported upstream latency on the fallback trials because each call first attempted `gemini-flash-latest`, took the 503, then fell over to `gemini-3.6-flash` inside the provider call; on trial 4 (direct serve) elapsed equals upstream latency exactly.

## Live routing-path results (this run)

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---|---:|---|
| default budget | 200 | 3.332 s | openrouter / nvidia/nemotron-3.5-lightning:free | 3,323.4 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; finish=length (200 completion tokens); receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 18.101 s | openrouter / nvidia/nemotron-3.5-lightning:free | 18,092.4 ms | fallback_used=true, fallback_direct=false | Gemini primary attempted, cut at the 15.0 s slice (`primary_timeout`), fallback served; finish=length (200 completion tokens); receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)`; the served body adds that the Gemini primary misses the 15 s slice on this shape (INF-LLM-003 + TASK-INF-029: 4/4 gateway trials cut at the slice, 14.7–15.0 s), so routing went directly to the fallback ladder. The explicit-60 s receipt was `stage=unified_direct`, `provider_requested=gemini`, `model_requested=gemini-flash-latest`, `provider_served=openrouter`, `model_served=nvidia/nemotron-3.5-lightning:free`, `outcome=success`, `fallback_reason=primary_timeout`. Unlike P22-633, the explicit call did not reach a Gemini serve at all this run — the primary attempt consumed the full 15.0 s slice and then the fallback ladder served in ~3.1 s.

## Deadline analysis

The fresh sample is far slower than P22-633's (median 51.863 s vs 5.827 s; 0/5 inside the slice vs 4/5), and the combined median rises to 20.632 s from 8.863 s — but the deadline conclusion does not change, and the new evidence cuts three ways:

1. **The tail is unchanged in kind.** Trial 2 (150.101 s timeout) is the third >150 s value in the combined n=28. A 15 s primary slice captured 0/5 fresh direct completions, and raising the slice to cover the fresh p95 is impossible (p95 >150 s); raising it to ~55 s to cover the one direct serve (trial 4, 54.653 s) would delay fallback by ~40 s on every slow primary without covering the tail.
2. **The requested model did not serve on 4/5 attempts, and the fallback was slow too.** All four non-direct trials hit `gemini-flash-latest` 503 high demand, and the fallback model's own upstream latency was 36–45 s on the served trials. No slice value fixes a 503; the model fallback inside the provider already absorbs it, and the gateway fallback ladder absorbed the rest.
3. **The gateway still served every call inside the budget.** The default large-prompt path served via fallback in 3.332 s, and the explicit path served in 18.101 s with the primary cut exactly at 15.0 s — the slice doing its job as a bound on a slow primary, preserving fallback time. Both calls succeeded (HTTP 200) with complete fallback answers.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR. New flag for the fleet watch (not a blocker): `gemini-flash-latest` returned 503 high demand on 4/5 direct attempts plus the explicit gateway primary attempt this run, and the fallback model ran 36–45 s upstream — the Gemini rung was both capacity-bound and slow tonight, the slowest fresh sample in the series. If that persists, the fallback ladder is doing the serving and the primary slice is the only thing keeping explicit-budget calls inside ~18 s.

Combined direct evidence (run-1 fresh n=5 + filed n=8 + run-2 fresh n=5 + P22-633 fresh n=5 + this-run fresh n=5 = n=28): 3.009, 3.028, 4.000, 4.305, 4.463, 5.142, 5.42, 5.642, 5.827, 6.38, 7.842, 8.863, 13.530, 14.27, 26.993, 32.595, 39.041, 42.00, 44.838, 48.889, 51.863, 54.653, 67.32, 74.76, 99.32, >150 s, >150 s, >150 s. Median **20.632 s**; inside 15 s **14/28**; inside 60 s **22/28**; p95 **>150 s** right-censored.

## States

- **implemented:** YES — fresh measurement and deadline re-verification filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server; PR CI verifies doc integrity after the update.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse 11
