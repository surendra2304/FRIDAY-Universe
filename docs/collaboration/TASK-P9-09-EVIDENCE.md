# TASK-P9-09 — Inference: Gemini completion time on ~9k-token prompts

**Worker:** Muse 7
**Claim:** hub #2451 comment 7262417303 (2026-11-30 ~02:20 IST), WATCH353 §D queue-2 re-slot from Muse 20; branch `muse7/task-p9-09` @ `cd2bbad8`
**Brief:** WATCH345 §C (hub #2451 comment 7259898182) — measure Gemini completion time on ~9k-token prompts (INF-019 follow-up); set the routing deadline from that evidence; file the numbers.
**Measurement run:** 2026-11-30 ~02:33–02:41 IST on Oracle Server 1, live Inference environment (`/opt/friday_universe/venv312/bin/python`, cwd `/opt/friday_universe/Inference`) as a separate process. The running Inference.service was not touched, restarted, or reconfigured. No deadline, gate, or routing change was made by the measurement itself.

## Method

Same construction as INF-019 / INF-048 / INF-049 so results are comparable, scaled to ~9k estimated prompt tokens: the code-review prompt (265 identical `add()` helper snippets) measured **23,334 chars, 8,974 estimated prompt tokens** (gateway estimator); the provider reported **8,929 prompt tokens** on every successful call.

- **Direct Gemini adapter calls (n=6):** model `gemini-flash-latest`, `max_tokens=200`, `temperature=0`, adapter timeout 150s. The pool key was passed in-process only; no key value was read, printed, logged, or stored.
- **Gateway-path calls (n=3):** explicit 60s budget through `model_gateway.execute`, capability `general` — routing-deadline evidence at this prompt size.
- **Live settings read first-hand:** `REQUEST_TIMEOUT=60.0`, `PRIMARY_ATTEMPT_FRACTION=0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS=15.0` → primary slice **15.0s**.

## Numbers

### Direct Gemini (n=6 attempts)

| Trial | Elapsed | Outcome | Served model | Prompt tokens |
|---|---|---|---|---|
| 1 | 85.39s | success | gemini-3.6-flash | 8,929 |
| 2 | 40.09s | success | gemini-flash-latest | 8,929 |
| 3 | 6.60s | HTTP 503 UNAVAILABLE (high demand) | — | — |
| 4 | 151.50s | success | gemini-3.6-flash | 8,929 |
| 5 | 19.22s | HTTP 503 UNAVAILABLE (high demand) | — | — |
| 6 | 4.80s | success | gemini-flash-latest | 8,929 |

- Successes: 4/6. Success median **62.74s**, min 4.80s, max 151.50s.
- Inside the 15s primary slice: **1/6 attempts** (1/4 successes).
- Inside the 60s total budget: 2/4 successes.
- Failure mode is provider-side 503 high-demand, not a local error; both 503s returned quickly (6.6s, 19.2s).

### Gateway path, explicit 60s budget (n=3)

| Trial | Total elapsed | Gemini cut | Served by |
|---|---|---|---|
| 1 | 23.4s | deadline exceeded after 12.8s | openrouter / nvidia/nemotron-3.5-lightning:free |
| 2 | 17.0s | deadline exceeded after 15.1s | openrouter / nvidia/nemotron-3.5-lightning:free |
| 3 | 17.1s | deadline exceeded after 15.1s | openrouter / nvidia/nemotron-3.5-lightning:free |

All three requests were served successfully inside the 60s budget via the fallback ladder; fallback provenance was recorded on each (`fallback_reason: Request deadline exceeded for provider 'gemini' after …s`).

## Routing deadline set from this evidence

**Decision: KEEP `REQUEST_TIMEOUT=60s`, `PRIMARY_ATTEMPT_FRACTION=0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS=15s`. No constant changed.**

Reasoning from the numbers above:

1. At ~9k prompt tokens, Gemini completion is bimodal: either fast (4.8s) or slow (40–151s), with provider 503s in between. Only 1/6 attempts would have completed inside a 15s primary slice, and the success median (62.74s) exceeds even the 60s total budget — a longer primary slice would mostly delay the fallback without reliably capturing Gemini.
2. The current 15s slice cuts slow Gemini attempts promptly, and the fallback ladder then serves the request in 17–23s total — well inside the 60s budget with headroom to spare.
3. This agrees with the INF-058 decision (KEEP 60s/0.6/15s) and now rests on 9k-token-specific evidence rather than the mixed-size INF-058 sample.

If Gemini's high-demand 503 rate or tail latency improves materially, re-measure before revisiting the slice; on today's evidence a larger slice buys delay, not completions.

## Five states

- implemented: YES (measurement harness + this evidence; no routing constant changed — the deadline decision is KEEP, so there is no code change to ship)
- tested: YES (live measurement above, n=6 direct + n=3 gateway)
- merged: NO (this PR awaits paired verdict + coordinator merge)
- deployed: N/A (no behaviour change)
- production-verified: YES for the measurement leg (live Server 1 numbers filed); the deadline itself was already live and is unchanged

## Limits

- One measurement window (~02:33–02:41 IST); Gemini latency and 503 rate vary with provider demand, so the distribution is a snapshot, not a guarantee.
- Trial 4's 151.50s sits at the 150s adapter timeout boundary; treat it as "≥150s class" rather than a precise completion time.
- Board record TASK-P9-09 still shows CLAIMED/muse_20; the hub claim (7262417303) is the claim of record and the flip rides the coordinator board PR.

— Muse 7
