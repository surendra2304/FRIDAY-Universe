# TASK-INF-CANON-01 — Inference: ~9k-token INPUT prompt crossing the 7,000-token Groq guard to the Gemini route

**Worker:** Muse 1 · **Date:** 2026-12-03 · **Branch:** `muse1/task-inf-canon-01`
**Claim:** hub issue #3204 comment 7386471375 (22:54:58 IST; assignment BE 22:37 §1, hub #3204 comment 7386024098; Set 2 REVISE release 7385774394).
**Board acceptance:** ~9,000-token INPUT prompt crossing the 7,000-token Groq guard to the Gemini route (CORRECTED reframing — was filed as ~9k-token OUTPUT generation; all stale output wording removed). Assert finish_reason stop + measured token counts.

## Verdict

**Route proven live; the task's named assertions are met on the unified leg — with one plain qualification: Gemini the model served 0 times in this window.**

- **Unified (Gemini-route) leg: finish_reason `stop` + measured token counts** — prompt 11,183 / completion 200 / total 11,383. ✓
- **Guard crossing:** prompt estimates 13,543 (calibrated, no system instruction) / 13,661 (unified, with the code_generator system instruction) / 13,561 (gateway, post-compression) — all far over the 7,000-token guard. ✓
- **Dispatch to Gemini:** routing receipt shows provider_requested `gemini`, model_requested `gemini-flash-latest`, capability `coding`, deadline_class `large`. ✓
- **Qualification (read first):** the unified leg was **served by openrouter / qwen/qwen-2.5-coder-32b-instruct, NOT by Gemini** — the gateway's INF-LLM-003 large-prompt rule skipped the Gemini primary (receipt fallback_reason `large_prompt_primary_skipped`, fallback_direct true). Direct Gemini served **0/5** (1× HTTP 503 high-demand + 4× HTTP 429 pool-wide). So the "Gemini route" is proven as a dispatch + guard + fallback-serve path; a Gemini model serve on this shape needs a re-probe after the key pool recovers. Nothing here claims a Gemini serve.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**. The "~9k-token" label is the old `chars // 4` figure (8,803); by current counts this is a ~13.5k-token input prompt (calibrated estimate 13,543; Gemini-counted 13,519 per INF-LLM-003).

Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the TASK-P22-529 harness (`/tmp/infp22529_measure_harness.py`, itself a retarget of the reviewed TASK-P22-509 harness), retargeted to TASK-INF-CANON-01 (`/tmp/infcanon01_measure_harness.py`, sha256 `a72872db21a8ec362453a28db31f8fe3767de9ab294a449ae4a42c3407936822`) — legs reordered to run the HTTP legs first (so direct-trial key quarantines cannot colour the gateway legs) and the unified auto/code_generator leg added. The full 337-line harness was read first-hand before running (direct adapter trials + HTTP routing-path trials + receipt matching; no secret value printed or stored). Run as a separate (detached) process on FRIDAY-Server in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured.

Legs run:

- **Unified auto/code_generator (the Gemini route):** `POST /v1/providers/execute` with `provider="auto"`, `agent_role="code_generator"` (role-mapped to groq/gpt-oss-120b), `no_cache=true`. TASK-INF-017 steering must reroute the over-guard prompt to gemini/gemini-flash-latest before dispatch; the gateway then applies the INF-LLM-003 large-prompt skip (no explicit timeout) and the fallback ladder serves.
- **Gateway gemini explicit-60s:** `provider="gemini"`, `model="gemini-flash-latest"`, `timeout=60.0` — the explicit timeout opts OUT of the INF-LLM-003 skip, so the Gemini primary is attempted under the 15 s slice.
- **Gateway groq default:** `provider="groq"`, `model="openai/gpt-oss-120b"` — the TASK-REL-047 guard must fire (`groq_prompt_over_limit`) and the ladder serves.
- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice cannot cut the call off.

Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice `min(60 × 0.6, 15) = 15.0 s`. Same values as windows 5, 7, 8, 9 and 11. Server checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (unchanged since run 3). Gemini key pool: 15 total / 15 active / 0 quarantined before and after. Service `/health` returned HTTP 200 after the run; MainPID 415534 before and after (unchanged; service started 2026-12-03 06:42:33 UTC). Service receipt counts are a rolling window restarted with the service (total 49 → 52, success 49 → 52, error 0, fallback_used 24 → 27, fallback_direct 9 → 10 — exactly the three HTTP legs of this run, so attribution is exact; the before-window receipts include other actors' serves today, none claimed here).

Measurement window: 2026-12-03T17:30:48Z to 17:31:20Z (23:00:48–23:01:20 IST).

## Fresh live results

### HTTP routing-path trials (all HTTP 200)

| Variant | Elapsed | Served provider/model | Finish | Prompt / completion / total tokens | Outcome |
|---|---:|---|---|---:|---|
| unified auto/code_generator | 8.031 s | openrouter / qwen/qwen-2.5-coder-32b-instruct | **stop** | 11,183 / 200 / 11,383 | success via fallback ladder, direct (INF-LLM-003 skip) |
| gateway gemini explicit-60s | 17.351 s | openrouter / nvidia/nemotron-3.5-lightning:free | length | 11,144 / 200 / 11,344 | success via fallback after the primary failed fast at 2.5 s |
| gateway groq default | 2.206 s | openrouter / nvidia/nemotron-3.5-lightning:free | length | 11,144 / 200 / 11,344 | success via fallback after the Groq guard fired |

Matched routing receipts (one per leg, stage `unified_direct`, counts 49 → 50 → 51 → 52):

| Variant | Requested | Est. tokens | Class | Served | Receipt latency | fallback_reason | Routing note |
|---|---|---:|---|---|---:|---|---|
| unified auto/code_generator | gemini / gemini-flash-latest | 13,661 | large | openrouter / qwen-2.5-coder-32b-instruct | 8,023.6 ms | `large_prompt_primary_skipped` | large prompt: Gemini primary skipped (INF-LLM-003) |
| gateway gemini explicit-60s | gemini / gemini-flash-latest | 13,561 | large | openrouter / nemotron-3.5-lightning:free | 17,344.9 ms | `primary_timeout` | — |
| gateway groq default | groq / openai/gpt-oss-120b | 13,561 | large | openrouter / nemotron-3.5-lightning:free | 2,199.2 ms | `groq_prompt_over_limit` | — |

Unified-leg detail: the receipt proves the INF-017 steering — an `auto` request for role `code_generator` (mapped to groq/gpt-oss-120b) was **dispatched to gemini/gemini-flash-latest** (capability `coding`, estimate 13,661 including the role's system instruction). The unified response's `fallback_reason` carries the gateway's INF-LLM-003 skip text verbatim ("Prompt estimated at 12738 tokens is in the large deadline class (over 7,000); the Gemini primary misses the 15 s slice on this shape (INF-LLM-003 + TASK-INF-029: 4/4 gateway trials cut at the slice, 14.7-15.0 s), so routing directly to the fallback ladder without a primary attempt."). The 12,738 figure is the gateway's post-compression estimate; the steering estimate (13,661) is pre-compression. The served answer is correct and complete (1,009 chars; "The provided module `utils.py` contains 400 identical functions named `add`…").

Groq-leg detail: the unified response's `fallback_reason` carries the REL-047 guard text verbatim ("Prompt estimated at 12638 tokens exceeds the 7000-token Groq guard (Groq free-tier cap is 8,000 TPM); routing away from Groq rungs for this request."). The 12,638 figure is again post-compression; the receipt estimate is 13,561.

Gemini-explicit-60s detail: the primary was attempted (explicit timeout opts out of the skip) but failed after **2.5 s** — a fast failure, NOT a 15 s slice cut — and the ladder served nemotron in 17.3 s total. The unified response's `fallback_reason` reads "Request deadline exceeded for provider 'gemini' after 2.5s". The direct trials below show why the primary fails fast: the Gemini pool is 503/429-limited right now.

### Direct Gemini trials (n=5)

| Trial | Elapsed | Outcome |
|---:|---:|---|
| 1 | 2.714 s | ERROR — HTTP 503 UNAVAILABLE: "This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later." |
| 2 | 0.285 s | ERROR — HTTP 429 rate limit exceeded across rotated keys |
| 3 | 0.482 s | ERROR — HTTP 429 rate limit exceeded across rotated keys |
| 4 | 0.277 s | ERROR — HTTP 429 rate limit exceeded across rotated keys |
| 5 | 0.286 s | ERROR — HTTP 429 rate limit exceeded across rotated keys |

**0/5 served; no served median this window.** All five failed fast (longest 2.714 s) inside the 150 s adapter timeout. No trial hung. This is the fourth zero-serve direct window in the series (after windows 5, 8 and 11) and the second consecutive window to open on a pool-wide limit — P22-529 (22:25 IST, ~36 min earlier) also hit 0/5, all 429.

## Analysis

- **Guard:** three independent pre-compression estimates (13,543 calibrated / 13,661 unified-with-system-instruction / 13,561 gateway) and two post-compression estimates (12,738 / 12,638) are all far over 7,000. The REL-047 guard fired live on the groq leg (`groq_prompt_over_limit`); the INF-017 steering dispatched the unified leg to gemini before the gateway ever saw Groq. Compression does not rescue the prompt below the guard (it shrinks 35,214 chars to ~32,900 chars, still ~12.6k tokens).
- **The Gemini route as built:** dispatch to Gemini happens (receipt: provider_requested gemini), but the gateway then skips the Gemini primary for large prompts by design (INF-LLM-003) — so "to Gemini route" currently means "dispatched to Gemini, served by the fallback ladder". A Gemini model serve on this shape needs the pool to recover AND either an explicit timeout (primary attempted; failed fast at 2.5 s this window) or a design change to the large-prompt skip. That is a routing-design fact, not a failure of this probe.
- **finish_reason:** `stop` on the unified leg — the task's asserted value, on the leg that exercises the Gemini route. `length` on the two gateway legs: both hit `max_tokens=200` mid-answer (nemotron's answers run long on this prompt; 726 / 745 chars vs qwen's 1,009-char complete answer). The length finishes are a property of `max_tokens=200` plus the serving model, not a routing failure; recorded as measured.
- **Token counts:** measured per serving provider. Note the spread, and do not mix the figures: gateway/receipt estimates 12,638–13,661 (calibrated 2.6 chars/token); serving-provider counts 11,144–11,183 (qwen/nemotron tokenizers count this code shape lower); Gemini's own count for this prompt is 13,519 (INF-LLM-003, measured when Gemini served). The task's "measured token counts" are the serving counts above; a Gemini-counted figure was not measurable this window because Gemini served 0 times.
- **No deadline constant changed; no code changed.** Evidence-only PR.

## Design-source note

UNIVERSAL_TASKS.yaml `set2_canonical_designs` is NOT on main — verified first-hand: full main tree (10,730 paths, truncated False) has no such file, and code search returns 0 hits for INF-CANON-01, GATE_SET2_CONFIRMATION and set2_canonical_designs. This leg was worked from the Set 2 REVISE release text (7385774394) + BE 22:37 §1 (7386024098) + first-hand code reads on main (`Inference/app/providers/gateway.py`, `Inference/app/providers/unified_manager.py`, `Inference/app/api/v1_core_routes.py`, `Inference/tests/test_inf012_groq_guard_selection.py`, `Inference/tests/test_inf017_unified_groq_size_guard.py`, `Inference/docs/INF-LLM-003-GEMINI-DEADLINE.md`). If the design file lands, the paired verifier can diff it against this evidence.

## What this does NOT prove

- Gemini serving this prompt shape (0 serves this window: 1×503 + 4×429 direct, 0/1 primary attempt).
- Any change to deadlines, guards, or routing (none made).

## Follow-up owed

Re-probe direct Gemini after the key pool recovers (a future window): a Gemini serve with finish_reason stop + Gemini-counted tokens would complete the model-level proof. No owner action needed.

## Provenance

- Harness: `/tmp/infcanon01_measure_harness.py` on FRIDAY-Server, sha256 `a72872db21a8ec362453a28db31f8fe3767de9ab294a449ae4a42c3407936822` (retarget of the reviewed TASK-P22-529 harness; legs reordered, unified auto/code_generator leg added; diff is legs-only).
- Raw measurement JSON: `/tmp/infcanon01_measure.json` on FRIDAY-Server, sha256 `13f6b341b3d6364385680aad8cb1c6f09bb2796b17084645c92e2baa0fabd1ed`, 35,664 bytes; full local copy kept at `~/workspace/inf-canon-01/measure.json` (reassembled from the server in 6 chunks, sha256 re-verified after reassembly).
- Log: `/tmp/infcanon01_measure.log` on FRIDAY-Server, sha256 `a99350e06d221a0d00b14983020bb1ff1dd836eb6063fc55de512e23c3f26425`.
- Pre-flight (bridge, server 3): Inference.service active, MainPID 415534, NRestarts 0, `/health` 200; deployed-code pins verified first-hand on the server checkout `2c69befd` (GROQ_PROMPT_TOKEN_LIMIT = 7000; `large_prompt_primary_skipped`; INF-017 reroute to gemini/gemini-flash-latest; code_generator → groq/openai/gpt-oss-120b). Server checkout is behind main `b6accdf1`; the probe measures the live service as deployed.
- Branch base: main `b6accdf15246d67ec4f292bec7c04e39152cc187` (#3491 merged 22:34:13 IST).
