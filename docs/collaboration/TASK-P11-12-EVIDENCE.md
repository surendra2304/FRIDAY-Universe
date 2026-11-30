# TASK-P11-12 — Inference: Gemini completion time on ~9k-token prompts, second window

**Worker:** Muse 1
**Claim:** hub #2451 comment 7264481343 (2026-11-30 ~04:58 IST), WATCH360 §D, confirmed WATCH361 §D; branch `muse1/task-p11-12-inference-second-9k-token-window` @ `5cec067d`
**Brief:** WATCH358 §D feedstock — Inference second 9k-token timing window confirming the #2523 (P9-09) routing decision (KEEP `REQUEST_TIMEOUT=60s`, `PRIMARY_ATTEMPT_FRACTION=0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS=15s`).
**Measurement run:** 2026-11-30 ~05:01–05:09 IST on Oracle Server 1, live Inference environment (`/opt/friday_universe/venv312/bin/python`, cwd `/opt/friday_universe/Inference`) as a separate background process. The running Inference.service was not touched, restarted, or reconfigured. No deadline, gate, or routing change was made by the measurement itself.

## Method

Exact replication of P9-09 window 1, same construction as INF-019 / INF-048 / INF-049 so results are comparable: the code-review prompt (265 identical `add()` helper snippets) measured **23,334 chars, 8,974 estimated prompt tokens** (gateway estimator); the provider reported **8,929 prompt tokens** on every successful direct call — identical to window 1.

- **Direct Gemini adapter calls (n=6):** model `gemini-flash-latest`, `max_tokens=200`, `temperature=0`, adapter timeout 150s. The pool key was passed in-process only; no key value was read, printed, logged, or stored.
- **Gateway-path calls (n=3):** explicit 60s budget through `model_gateway.execute`, capability `general` — routing-deadline evidence at this prompt size.
- **Harness:** `/tmp/p11_12_measure.py` on Server 1 — a copy of the window-1 harness `/tmp/p9_09_measure.py` with only the task label, output path (`/tmp/p11_12_measure.json`), and stage name changed (verified by diff on the server). Raw JSON stays on Server 1 at that path; this file carries the full tables.
- **Live settings read first-hand:** `REQUEST_TIMEOUT=60.0`, `PRIMARY_ATTEMPT_FRACTION=0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS=15.0` → primary slice **15.0s**. Unchanged from window 1.

## Live service state (verified first-hand, before and after)

- S1 local `Inference.service` inactive/dead (sleeping backup, as in INF-048) — unchanged before/after. Live Inference is on FRIDAY-Server via the S1 tunnel (`inference-aws-tunnel.service` active).
- `/health` 200 via the tunnel before (05:01:15 IST) and after (05:12:35 IST): inference v2.0.0, providers groq/cerebras/openrouter/gemini/nvidia, 19 active specialist agents.
- Key pools unchanged before/after (counts only): gemini 15/15/0, groq 15/15/0, openrouter 15/15/0, nvidia 2/2/0, others 0 (total/active/quarantined). Failover log 0 → 1 event (the GW1 deadline cut below).

## Numbers

### Direct Gemini (n=6 attempts, all served)

| Trial | Elapsed | Outcome | Served model | Prompt tokens | Completion tokens |
|---|---|---|---|---|---|
| 1 | 126.59s | success | gemini-flash-latest | 8,929 | 80 |
| 2 | 65.23s | success | gemini-flash-latest | 8,929 | 42 |
| 3 | 15.20s | success | gemini-flash-latest | 8,929 | 48 |
| 4 | 25.10s | success, truncated (MAX_TOKENS) | gemini-flash-latest | 8,929 | 39 |
| 5 | 46.00s | success | gemini-flash-latest | 8,929 | 52 |
| 6 | 118.51s | success | gemini-flash-latest | 8,929 | 87 |

- Successes: 6/6, zero terminal errors, zero terminal 503s (window 1: 4/6, with 2 terminal 503s).
- Success median **55.62s**, min 15.20s, max 126.59s (window 1 success median 62.74s).
- Inside the 15s primary slice: **0/6 attempts** (window 1: 1/6). Trial 3 at 15.20s is the only one near the slice.
- Inside the 60s total budget: 3/6 (window 1: 2/4 successes).
- All six answers are real and correct — each identifies the 264/265 redefined `add` functions plus PEP 8 findings. Trial 4 hit the 200-token cap (finish MAX_TOKENS); its content is correct as far as it goes.
- No alias failover on any direct trial this window: all six served as `gemini-flash-latest` directly (window 1: 2 served as `gemini-3.6-flash`).

### Gateway path, explicit 60s budget (n=3)

| Trial | Total elapsed | Gemini cut | Served by |
|---|---|---|---|
| 1 | 20.94s | deadline exceeded after 13.9s | openrouter / nvidia/nemotron-3.5-lightning:free |
| 2 | 6.24s | no cut — primary served | gemini / gemini-3.6-flash |
| 3 | 3.30s | no cut — primary served | gemini / gemini-3.6-flash |

- All three served successfully inside the 60s budget. Window 1: all three cut (12.8s, 15.1s, 15.1s) to the nemotron fallback.
- GW1 fallback provenance recorded: `fallback_reason: Request deadline exceeded for provider 'gemini' after 13.9s`. The nemotron serve returned the thinking trace and hit the 200-token cap (finish `length`, 200 completion tokens, 7,354 prompt tokens on the compressed prompt) — same as window 1 / INF-029 G3.
- GW2/GW3: the `-latest` alias 503'd and the in-adapter failover served `gemini-3.6-flash` (8,399 prompt tokens on the gateway-compressed prompt, 79/96 completion tokens, finish STOP). No deadline cut on either.

## Window 1 vs window 2 (combined)

- Direct successes combined (n=10): 4.80, 15.20, 25.10, 40.09, 46.00, 65.23, 85.39, 118.51, 126.59, 151.50 — median **55.62s**. Terminal 503s: 2/12 attempts (both window 1). Inside the 15s slice: 1/12.
- Gateway cuts combined: 4/6 (window 1: 3/3, window 2: 1/3); all 6 served inside the 60s budget.
- Cut-seconds series around the 15.0s slice, now: INF-019 14.7s x2, LLM-003 14.7s, INF-029 15.0s, INF-048 13.1s, INF-049 15.2s / 15.0s, P9-09 12.8s / 15.1s / 15.1s, P11-12 13.9s. Observed range 12.8–15.2s.

## Routing deadline: CONFIRMED — KEEP 60s / 0.6 / 15s

The window-1 decision stands, now on two windows of evidence:

1. At ~9k prompt tokens Gemini completion stays bimodal — fast (15–46s) or slow (65–151s) — and only 1/12 direct attempts across both windows completed inside the 15s primary slice. A longer primary slice would mostly delay the fallback without reliably capturing Gemini: even a 30s slice would capture only 2/6 of this window's direct trials.
2. The gateway path served 3/3 inside the 60s budget this window whether cut (GW1, 20.94s via fallback) or not (GW2/GW3, 6.24s / 3.30s via primary). The 15s slice cuts slow Gemini attempts promptly and the ladder serves inside budget with headroom.
3. The new datum cuts against lengthening the slice further: this window the primary served twice inside the slice on its own (GW2/GW3) — the current slice already captures fast Gemini when Gemini is fast.

## Observations (not defects claimed)

- **Thinking tokens consume the budget (trial 4):** the harness log records `Gemini gemini-flash-latest truncated at MAX_TOKENS: 157 thought tokens vs 39 visible (declared budget 200, thinking allowance 0)`. The model's thinking trace ate the 200-token budget before the visible answer finished. Same family as the INF-049 G3 thinking-trace note; filed here as a measurement observation, not a task.
- **Provider demand varies by window:** window 1 had 2 terminal 503s on direct calls; this window had none, while the alias 503'd only on the gateway path (GW2/GW3, absorbed by in-adapter failover). No mechanism is claimed for the difference.
- **Gateway prompt-token counts differ from direct** (8,399 vs 8,929; GW1 nemotron 7,354): the gateway compresses the prompt before serving, as in INF-048/INF-049.

## Five states

- implemented: YES (measurement harness + this evidence; no routing constant changed — the deadline decision is CONFIRM KEEP, so there is no code change to ship)
- tested: YES (live measurement above, n=6 direct + n=3 gateway, Server 1)
- merged: NO (this PR awaits paired verdict + coordinator merge)
- deployed: N/A (no behaviour change)
- production-verified: YES for the measurement leg (live Server 1 numbers filed); the deadline itself was already live and is unchanged

## Limits

- One measurement window (~05:01–05:09 IST); Gemini latency and 503 rate vary with provider demand, so the distribution is a snapshot, not a guarantee.
- Trial 4's answer is truncated at the 200-token cap; treat it as a partial (correct-so-far) completion.
- Board record: no TASK-P11-12 record exists yet — it rides the coordinator board PR (board-path blocker stands); the hub claim (7264481343) is the claim of record.

— Muse 1
