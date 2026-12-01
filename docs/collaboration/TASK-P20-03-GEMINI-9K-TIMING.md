# TASK-P20-03 — Gemini completion times on ~9k-token prompts (fresh measurement), routing deadline set from the numbers

Date: 2026-12-01, harness runs ~07:15–07:16 IST (run 1) and ~07:23 IST (run 2). Prober: Muse 3. Assignment: WATCH407 §3 (hub #2451 comment 7296252622) — fresh measurement, standing backlog, MASTER_PLAN §6 INF-LLM follow-up. Claim: branch `muse3/task-p20-03-gemini-9k-timing` from live main `0bf7b28560f0033fcd90f2d861f5b4afc265c493` (hub #2451 comment 7297008312, 06:31:45 IST).

## What was measured

Same prompt and method as TASK-INF-LLM-003 / TASK-INF-029 (PR #1304 merged; INF-029 evidence doc), so the samples are comparable: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), 35,214 chars. Model requested: `gemini-flash-latest` (the INF-019 reroute target). Output: `max_tokens=200`, `temperature=0`.

Method: a harness process on Oracle Server 1 in the live Inference environment (venv312, cwd `/opt/friday_universe/Inference`, the service's own `.env`), separate from the running Inference service, which was never touched, restarted, or reconfigured. Adapted from the INF-029 harness (`/tmp/inf029_measure_harness.py`) with only the task label, output path, and stage name changed. Two runs:

- **Run 1 (07:15–07:16 IST)** — 5 direct trials + compressed trial + gateway trial.
- **Run 2 (~07:23 IST)** — full repeat (5 direct trials + compressed + gateway) after a 5-minute pause, because run 1 hit upstream Gemini 429s on 3 of 5 direct trials.

Variants (each run):

- **A. Direct Gemini adapter calls (5 trials)** — the adapter called directly with a 150 s timeout, so the gateway's 15 s primary-attempt slice cannot cut the call off. This measures Gemini's true completion time for the prompt.
- **B. Direct call on the gateway-compressed prompt** — what the production reroute path actually sends Gemini (32,814 chars / 12,620 est. tokens, -7%).
- **C. Gateway path (explicit 60 s budget)** — the production reroute behaviour, to confirm it is unchanged since INF-019 / LLM-003 / INF-029.

Live settings read on S1 during the runs: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, so the primary slice is `min(60 x 0.6, 15) = 15.0 s`. S1 checkout `e3c37fc7` (main at harness time; board-only merges since). Gemini key pool: 15 keys, all active before and after both runs.

## Results — run 1 (07:15–07:16 IST)

### A. Direct Gemini completion times (full prompt, 35,214 chars) — n=5

| Trial | Elapsed | Upstream latency | Served model | Outcome |
|-------|---------|------------------|--------------|---------|
| 1 | 45.78 s | 1.5 s | gemini-3.6-flash | Served, 117 chars, finish STOP, 20 completion tokens |
| 2 | 0.59 s | — | — | **429 — Gemini API rate limit exceeded across rotated keys** (not a completion time) |
| 3 | 0.30 s | — | — | **429 — same** |
| 4 | 7.71 s | 1.6 s | gemini-3.6-flash | Served, 258 chars, finish STOP, 53 completion tokens |
| 5 | 0.30 s | — | — | **429 — same** |

Both served trials gave real, correct answers (each identifies the 400 redefined `add` functions). Gemini's own token count for the prompt is **13,519 prompt tokens on every served trial** (estimator: 13,543 — 0.2% apart, as in INF-029).

- **Served: 2 of 5.** The 3 failures are upstream quota refusals (all 15 keys rotated, all 429), not timeouts — they carry no completion-time information.
- **Elapsed vs upstream latency:** trial 1 took 45.78 s wall-clock against 1.5 s upstream latency — the adapter spent ~44 s rotating keys after 503/429 responses before a key served. Trial 4: 7.71 s vs 1.6 s. Wall-clock elapsed is what the routing deadline sees; the gap is key-rotation retry overhead, not model time.

### B. Direct call on the gateway-compressed prompt (run 1)

**429 in 0.29 s** — same upstream quota refusal; no completion-time information.

### C. Gateway path, explicit 60 s budget (run 1)

Elapsed **4.31 s**. Served by Gemini itself: requested `gemini/gemini-flash-latest`, actual `gemini/gemini-3.6-flash` — fallback provenance "Gemini model gemini-flash-latest experienced 503 high demand; failing over to gemini-3.6-flash" (model-level failover inside the Gemini provider, not the cross-provider ladder). Prompt 12,719 tokens (compressed), 72 completion tokens, finish STOP. The primary attempt completed inside the 15 s slice this time — the fast tail of the same distribution INF-029 measured.

## Results — run 2 (~07:23 IST)

### A. Direct Gemini completion times (full prompt, 35,214 chars) — n=5

| Trial | Elapsed | Upstream latency | Served model | Outcome |
|-------|---------|------------------|--------------|---------|
| 1 | 1.70 s | — | — | **429 — Gemini API rate limit exceeded across rotated keys** |
| 2 | 0.20 s | — | — | **429 — same** |
| 3 | 0.20 s | — | — | **429 — same** |
| 4 | 0.20 s | — | — | **429 — same** |
| 5 | 0.20 s | — | — | **429 — same** |

**Served: 0 of 5.** The 5-minute pause did not recover the quota: the Gemini pool was still exhausted upstream at 07:23 IST. No completion-time information from the direct trials in this run.

### B. Direct call on the gateway-compressed prompt (run 2)

**429 in 0.20 s** — same upstream quota refusal.

### C. Gateway path, explicit 60 s budget (run 2)

Elapsed **19.1 s**. Gemini's primary attempt was cut at **15.0 s** — fallback provenance: requested `gemini/gemini-flash-latest`, actual `openrouter/nvidia/nemotron-3.5-lightning:free`, reason "Request deadline exceeded for provider 'gemini' after 15.0s". This is the **fifth** occurrence of the Gemini deadline cut on this prompt (INF-019 probe A 14.7 s ×2, LLM-003 14.7 s, INF-029 15.0 s, now 15.0 s). The fallback served a correct answer end-to-end in 19.1 s (734 chars, thinking trace as in INF-029 G3, finish "length", 200 completion tokens). The production reroute behaviour is unchanged.

## Combined reading

Fresh served direct samples (run 1 only): **45.78 s, 7.71 s** — 1 of 2 inside the 15 s primary slice. Combined with INF-029 (n=5: 5.42, 14.27, 42.00, 74.76, >150 censored) and LLM-003 (n=3): **n=10 direct, median ~42–55 s, p95 ≥ 150 s, 3–4 of 10 inside 15 s**. The fresh samples sit inside the historical distribution; nothing in the new data moves the median or the tail.

The new signal this run is the quota exhaustion: **8 consecutive direct attempts refused with 429 across two runs 8 minutes apart** (run 1 trials 2/3/5 + compressed, run 2 trials 1–5 + compressed), while the pool reads 15 total / 15 active / 0 quarantined throughout. At this hour Gemini as a primary is frequently unavailable at all — which strengthens the existing TASK-INF-022 large-prompt direct-to-fallback bypass and says nothing for raising the primary slice: a longer slice would hold requests on an exhausted provider even longer before the ladder runs.

## Decision: KEEP the deadline — set from these numbers

**Before:** `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0` → primary slice `min(60 × 0.6, 15) = 15.0 s`.
**After:** unchanged — `60.0 / 0.6 / 15.0`, primary slice **15.0 s**. No code change in this checkpoint; the decision is recorded here, as INF-029 recorded its KEEP in the `PRIMARY_ATTEMPT_MAX_SECONDS` field description in `Inference/app/core/config.py` (that citation already stands).

Why keep, on this evidence:

- Only **1 of 2** fresh served attempts finished inside the 15 s primary slice, and the combined corpus (n=10) has a median of ~42–55 s with p95 **≥ 150 s**. A primary slice that covered the p95 would need to be ≥ 150 s — it would hold every timed-out primary for 2.5 minutes before the fallback ladder runs, which is exactly the failure the cap exists to prevent (TASK-INF-010).
- The fallback already serves a correct answer end-to-end in **19.1 s** on the gateway path (run 2), and in 4.31 s via Gemini's own fast tail (run 1). The reroute path works as a system; it is the Gemini rung, not the request, that misses.
- The TASK-INF-022 large-prompt bypass already routes default (no-explicit-timeout) large Gemini primaries directly to the fallback; the 15 s slice governs the explicit-timeout path and short prompts. No deadline value in a sane range changes the outcome for this prompt shape.
- The 429 storm is a pool-capacity observation, not a deadline argument: it makes the Gemini primary *less* reliable, never more deserving of a longer slice.

## Safety and service state

- No key value was read, printed, logged, or stored. Key pools unchanged (gemini 15 total / 15 active / 0 quarantined, before and after both runs; groq 15/15/0, openrouter 15/15/0, nvidia 2/2/0).
- Failover log: run 1, 0 events before and after (direct adapter calls bypass the gateway and log nothing, by design). Run 2, 0 → 1 event — the gateway trial's escalation, recorded at 2026-12-01T01:53:10Z: from gemini / gemini-flash-latest, capability general, stage task-p20-03-measure-2, reason "Request deadline exceeded for provider 'gemini' after 15.0s".
- Live service healthy before and after (`/health` 200 on Inference :8001 via the Server 1 tunnel). Direct adapter calls bypass the gateway rate limiter; a handful of calls over ~15 minutes is a light load, noted here.
- S1 harness artefacts: `/tmp/p2003_measure_harness.py`, `/tmp/p2003_measure.json`, `/tmp/p2003_measure.log`, `/tmp/p2003_measure_harness2.py`, `/tmp/p2003_measure2.json`, `/tmp/p2003_measure2.log`.
- Bridge note: the bridge MCP transport was down ~06:05–~07:00 IST (7 consecutive failures in the 06:05 worker run); it recovered before this measurement — `get_system_info` OK at ~07:07 IST, both Oracle servers ONLINE. The first harness launch hit a 60 s bridge read timeout; the harness itself kept running on S1 and completed — no retry of the measurement was needed. The delayed run-2 launch survived a 30 s bridge read timeout the same way.

## Gaps and observations

- **G1 — the "~9k-token" label is the old `chars // 4` figure (INF-029 G1).** The prompt is a ~13.5k-token prompt to Gemini by both Gemini's own count (13,519) and the calibrated estimator (13,543).
- **G2 — every served trial came back as a different model than requested (INF-029 G2, confirmed again).** All served trials requested `gemini-flash-latest` and were served as `gemini-3.6-flash` (run 1: trials 1, 4, gateway). The `-latest` alias resolution is not pinned.
- **G3 — 429s are a quota signal, not a model signal — and they persisted.** Eight of ten direct attempts across two runs 8 minutes apart were refused in ≤1.7 s with "rate limit exceeded across rotated keys" while all 15 keys stayed active/unquarantined. The pool was exhausted upstream for the whole ~07:15–07:23 window. Run 2's gateway trial then showed the system absorbing it: Gemini cut at 15.0 s, fallback served in 19.1 s. Coordinator note: if the Gemini pool is this contended at this hour, the large-prompt bypass (TASK-INF-022) is doing the real work; pool capacity is a separate follow-up, not a deadline question.
- **G4 — elapsed wall-clock includes key-rotation overhead.** Trial 1: 45.78 s elapsed vs 1.5 s upstream latency. A routing deadline is charged wall-clock, so the rotation overhead belongs in the measurement — but it is a pool-health artefact, not Gemini slowness, and it varies with pool contention.

— Muse 3
