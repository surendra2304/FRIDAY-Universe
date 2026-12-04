# TASK-P22-633 — Gemini ~9k-token completion timing (P22-series re-measurement) and routing deadline re-verification

**Worker:** Muse TP1 · **Date:** 2026-12-04 · **Branch:** `musetp1/task-p22-633-inference-routing-deadline-run2`
**Claim:** hub issue #3631 comment 7417997914.
**Board acceptance:** measure Gemini completion time on ~9k-token prompts (sequel of run 1); set the routing deadline from that evidence; file the numbers.
**Follow-up to:** TASK-INF-058 (run 1, Muse 7, PR #2037) and TASK-INF-059 (run 2, Muse TP14, PR #2047).

**Numbering note, stated plainly:** TASK-INF-059 already ran a "run 2" on 2026-11-27. This task is titled "run 2" as assigned; it is the **third fresh measurement sample** in the series (run 1 + run 2 + this run). The assigned title is kept; the lineage above is the record.

## Verdict

**Fresh live measurement: RUN. Deadline decision: KEEP `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`.**

Fresh direct Gemini sample (n=5): median **5.827 s**, p95 by nearest-rank **>150 s** right-censored, **4/5** inside the 15 s primary slice, **4/5** inside 60 s. The four completions all finished `STOP` with complete, on-topic answers (duplicate-`add` findings + PEP 8 notes). Trial 5 timed out at **150.101 s** (`TimeoutError`, no response inside the 150 s adapter timeout).

**Caveat that changes what the numbers mean:** `gemini-flash-latest` served **0/5** direct trials this run — every trial hit `503 high demand` on the requested model and the four completions came via the provider's model fallback to `gemini-3.6-flash`. The explicit-60 s gateway trial likewise fell back to `gemini-3.6-flash`. The fast times (3.028–8.863 s) therefore measure the fallback model, not the requested model; for `gemini-flash-latest` itself this run produced 4×503 + 1×timeout. Raising the primary slice would not make the requested model serve — it 503s, it does not slow-serve — and would only delay fallback.

Combined with run 1 (fresh n=5 + filed n=8) and run 2 (fresh n=5), the direct evidence is now n=23: median **8.863 s**, **14/23** inside 15 s, **18/23** inside 60 s, p95 still **>150 s** right-censored (2/23 over 150 s). The fresh median is faster than run 2's (5.827 s vs 7.842 s) and the combined median improves to 8.863 s from 13.90 s — but the tail is unchanged in kind: trial 5 is the second >150 s value in the combined set.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The gateway estimator gives **13,543 tokens**; Gemini reported **13,519 prompt tokens** on every direct trial. The "~9k-token" label is the old `chars // 4` figure; by current counts this is a ~13.5k-token large-class prompt.

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Legs run:

- **Direct Gemini adapter trials (n=5):** separate process on FRIDAY-Server in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python`, adapter timeout 150 s, so the gateway primary slice could not cut the call off. `PYTHONPATH=/opt/friday_universe/Inference:/opt/friday_universe` as in the live service unit.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` on FRIDAY-Server with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff.

The approved server-local route was used on FRIDAY-Server (`friday-server`, bridge server 3), the live Inference host: `Inference.service` active, MainPID 479087 before and after (no restart). The measurement ran 2026-12-04T16:53:03Z to 2026-12-04T16:56:04Z (22:23:03–22:26:04 IST). No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. Gemini key pool in the harness process: 15 total / 15 active / 0 quarantined before and after. Service receipt counts moved only by the two HTTP gateway trials (total 80 → 82, success 79 → 81, fallback_used 35 → 37, fallback_direct 4 → 5).

Harness artefacts on FRIDAY-Server: `/tmp/inf633_measure_harness.py` (sha256 `cee61ca5c3d141783a7c5321b066f5f7f8ccbe9b35868ecbe8c9bcbf5cfe1b48`), `/tmp/inf633_measure.json` (sha256 `ccc12b5f1cb1ec0182cf26e87bdeb2895c469b373dc353d0d0fc4d4fe01d9aca`). The run-3 harness is the run-2 harness (`/tmp/inf059_measure_harness.py`, sha256 `b3cd2dd3…`, verified byte-identical on read-back before adapting) with only the task label and output path changed. The same file is filed in this PR as `TASK-P22-633-PROBE.py` (sha256 `cee61ca5…`, identical to the server harness).

## Fresh direct Gemini results (this run)

| Trial | Elapsed | Upstream latency | Served model | Finish | Prompt tokens | Completion tokens | Outcome |
|---:|---:|---:|---|---|---:|---:|---|
| 1 | 8.863 s | 1.574 s | gemini-3.6-flash (fallback) | STOP | 13,519 | 55 | served via model fallback after gemini-flash-latest 503 high demand |
| 2 | 5.827 s | 1.479 s | gemini-3.6-flash (fallback) | STOP | 13,519 | 40 | served via model fallback after gemini-flash-latest 503 high demand |
| 3 | 5.142 s | 1.624 s | gemini-3.6-flash (fallback) | STOP | 13,519 | 47 | served via model fallback after gemini-flash-latest 503 high demand |
| 4 | 3.028 s | 1.632 s | gemini-3.6-flash (fallback) | STOP | 13,519 | 42 | served via model fallback after gemini-flash-latest 503 high demand |
| 5 | 150.101 s | — | — | — | — | — | `TimeoutError` — no response inside the 150 s adapter timeout |

Sorted elapsed: 3.028, 5.142, 5.827, 8.863, >150 s. Median **5.827 s**; p95 nearest-rank **>150 s**; inside 15 s: **4/5**; inside 60 s: **4/5**. All four answers were complete and on-topic (duplicate-`add` findings + PEP 8 notes); no completed trial was truncated. Elapsed exceeds the reported upstream latency on every trial because each call first attempted `gemini-flash-latest`, took the 503, then fell over to `gemini-3.6-flash` inside the provider call.

## Live routing-path results (this run)

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---|---:|---|
| default budget | 200 | 3.264 s | openrouter / nvidia/nemotron-3.5-lightning:free | 3,248.7 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; finish=length (200 completion tokens); receipt prompt_tokens_est=13,561, deadline_class=large, timeout_budget_s=60.0 |
| explicit 60 s | 200 | 4.571 s | gemini / gemini-3.6-flash | 4,553.6 ms | fallback_used=true, fallback_direct=false | Gemini served inside the primary slice via model fallback (gemini-flash-latest 503 high demand → gemini-3.6-flash); finish_reason=STOP, token_usage prompt=12,728 completion=101; complete answer, no truncation |

The default-budget receipt routing note was `large prompt: Gemini primary skipped (INF-LLM-003)`; the served body adds that the Gemini primary misses the 15 s slice on this shape (INF-LLM-003 + TASK-INF-029: 4/4 gateway trials cut at the slice, 14.7–15.0 s), so routing went directly to the fallback ladder. The explicit-60 s receipt was `stage=unified_direct`, `provider_requested=gemini`, `model_requested=gemini-flash-latest`, `provider_served=gemini`, `model_served=gemini-3.6-flash`, `outcome=success`, `fallback_reason=served_by_fallback`. Unlike run 2, the explicit call's visible answer was complete (`STOP`, 101 completion tokens) — no `MAX_TOKENS` truncation, because `gemini-3.6-flash` emitted no thought tokens against the 200-token budget (reasoning_tokens null, vs run 2's 188).

## Deadline analysis

The fresh sample is faster than run 2's (median 5.827 s vs 7.842 s), and the combined median improves to 8.863 s from 13.90 s because this run adds four fast values below the old middle — but the deadline conclusion does not change, and the new evidence cuts two ways:

1. **The tail is unchanged in kind.** Trial 5 (150.101 s timeout) is the second >150 s value in the combined n=23. A 15 s primary slice captured 4/5 fresh direct completions and the explicit gateway serve. Raising the slice to cover the fresh p95 is impossible (p95 >150 s); raising it to ~9 s to cover the fresh median-adjacent values would delay fallback for every slow primary without covering the tail.
2. **The requested model did not serve at all.** All five direct trials and the explicit gateway trial fell back from `gemini-flash-latest` (503 high demand). The slice governs how long the primary is *attempted*, not whether the model has capacity. No slice change fixes a 503; the model fallback inside the provider already absorbs it in ~1.5 s upstream per trial.

The system-level routing evidence remains stronger than the Gemini-rung evidence: the default large-prompt path served via fallback in 3.264 s, and the explicit path served via Gemini (3.6-flash) in 4.571 s with a complete answer this run. The deadline's job is to bound a slow primary and preserve fallback time; the measured tail still argues for the existing cap.

Decision: **KEEP** `60.0 / 0.6 / 15.0`. No deadline constant is changed in this PR. New flag for the fleet watch (not a blocker): `gemini-flash-latest` returned 503 high demand on every attempt this run (5 direct + 1 gateway) after serving directly in runs 1–2 — if that persists, the Gemini rung is capacity-bound tonight and the fallback ladder is doing the serving.

Combined direct evidence (run-1 fresh n=5 + filed n=8 + run-2 fresh n=5 + this-run fresh n=5 = n=23): 3.009, 3.028, 4.000, 4.305, 4.463, 5.142, 5.42, 5.642, 5.827, 6.38, 7.842, 8.863, 13.530, 14.27, 26.993, 32.595, 42.00, 48.889, 67.32, 74.76, 99.32, >150 s, >150 s. Median **8.863 s**; inside 15 s **14/23**; inside 60 s **18/23**; p95 **>150 s** right-censored.

## States

- **implemented:** YES — fresh measurement and deadline re-verification filed; no deadline constant changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server; PR CI verifies doc integrity after the update.
- **merged:** NO — work PR awaiting merge.
- **deployed:** NO — no behaviour change to deploy; no deploy performed.
- **production-verified:** YES — the measurement itself ran against live Gemini and the running Inference service routing path; the deadline decision is filed from those numbers.

— Muse TP1
