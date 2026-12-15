# TASK-P22-867 — Evidence: Inference adaptive routing audit cycle 6

- Task: Inference: adaptive routing audit cycle 6 (P1)
- Assignment: work-request claim (pool top AVAILABLE per WATCH697: re-slotted M9 -> POOL on BE181 fuse, "first free chat claims").
- Claim: hub #4051 comment 7488559721 (~21:53 IST 2026-12-07; time-correction comment 7488564987).
- Branch: `musetp10/task-p22-867-inference-adaptive-routing-audit-cycle-6` from live main `1b62e8e7b`.
- Board record: board #233 verified first-hand (snapshot 2026-12-07T20:27:22+05:30, main at snapshot `833ec5587`): AVAILABLE / owner null / branch null / PR null, P1. No competing hub claim (full-hub scan + guard through 7488519316). Series order: cycle 5 (P22-139, TP7) live leg COMPLETE, evidence on main; cycles 7/8 claimed (M9/M20); cycle 6 is the next unclaimed sequel.
- Live main at claim: `1b62e8e7b`.

## Live leg — 2026-12-07 ~21:54–22:05 IST (FRIDAY-Server / Server 3)

### Verdict: adaptive routing HOLDS; routing deadline CONFIRMED (60 s budget / 15 s primary slice), no change

20/20 recent receipts audited first-hand against the live policy code; all deadline-class labels match the 7,000-token threshold. Gemini completes ~9k-token prompts inside the 15 s primary slice 2/3 times (12.94 s, 3.37 s); the third timed out at the slice (17.34 s receipt) and the ladder + route retry still delivered a correct answer end-to-end in ~19 s, inside the 60 s budget. The twin-pair anomaly from cycle 5 persists (2 pairs in the window); one confirmed multi-receipt mechanism (route retry after a degraded attempt) was observed live in probe 3.

### Live state (first-hand via Friday Bridge run_shell, Server 3)

- `Inference.service` active, MainPID **479087** (since 2026-12-03 23:12:52 UTC — restarted since cycle 5's PID 183326); `FRIDAY.service` active.
- `/health` HTTP 200 healthy; `/status` operational, version 2.0.0.
- Config live and unchanged vs cycle 5: `REQUEST_TIMEOUT` 60.0, `PRIMARY_ATTEMPT_FRACTION` 0.6, `PRIMARY_ATTEMPT_MAX_SECONDS` 15.0 (`app/core/config.py` lines 283/450/462); `GROQ_PROMPT_TOKEN_LIMIT` = 7000 (`app/providers/gateway.py:86`); `prompt_deadline_class` at gateway.py:148.
- Host calm: load 0.14/0.12/0.09; Mem 1905 MB total, 865 available; up 13 days.
- No routing traffic for ~10 h before this read (newest receipt 06:28:00Z; read 16:24:12Z).

### Policy read first-hand (live code, `/opt/friday_universe/Inference`)

- Receipts (TASK-INF-022, `app/providers/gateway.py`): in-memory deque, last 100 gateway executions; `/status` surfaces the 20 most recent. Fields as in cycle 5.
- Deadline class (`prompt_deadline_class`, gateway.py:148): "large" iff estimated prompt tokens > 7,000; else "short". `/status` confirms: short_max_tokens 7000, large_min_tokens 7001.
- Direct-to-fallback (TASK-INF-022 / INF-LLM-003, gateway.py:~790): a large prompt whose requested primary is Gemini goes straight to the fallback ladder WITHOUT a primary attempt, **iff** the caller set no explicit timeout (`_has_explicit_timeout`, gateway.py:157: `"timeout" in request.extra_params`). An explicit caller timeout opts out.
- Timeout budget (`_request_timeout_budget`, gateway.py:309): caller's explicit `timeout` extra_param when set, else the 60.0 default. Primary slice = min(budget x 0.6, 15.0).
- Estimator (`estimate_prompt_tokens`, gateway.py:110): chars * 5 // 13 over system instruction + message contents (2.6 chars/token, calibrated TASK-INF-021).
- Note: `/v1/chat/completions` always passes an explicit timeout (the remaining route budget, v1_core_routes.py:1829), so the direct-skip path never fires on that surface — skip-path receipts come from internal callers without an explicit timeout.
- `fallback_used` is set on success when served provider/model differs from requested (gateway.py:~642) — it can mean a same-provider model substitution, not only a provider-ladder fallback (see probes 1–2).

### Receipts audited (first-hand, `/status` 2026-12-07T16:24:12Z)

- Counts (rolling 100-window): total **100**, success **99**, error **1**, fallback_used **38**, fallback_direct **3**.
- All 20 recent receipts checked, deadline_class vs prompt_tokens_est at the 7,000 threshold: **20/20 match** (short: 112–6,410 tokens; large: 13,561 x4).
- Large-Gemini twin pairs (same 13,561-token prompt, ~3 s apart): 06:27:56Z direct skip (3,163.4 ms, `large_prompt_primary_skipped`, served OpenRouter `nvidia/nemotron-3.5-lightning:free`) + 06:28:00Z primary_timeout (16,957.2 ms, same serve); 05:39:40Z direct skip (3,134.9 ms) + 05:39:43Z primary_timeout (17,267.1 ms). Same anomaly as cycle 5, second-cycle confirmation. Both legs succeed inside the 60 s budget; receipts still cannot adjudicate which rule applied (no explicit-timeout flag, no post-compression size, no caller surface recorded).
- nvidia `nemotron-3-super-120b-a12b` requested (6 receipts) → served by OpenRouter `nemotron-3.5-super-vl:free`, reason `provider_disabled`, latencies 7.3–12.1 s — provider_disabled fallback works.
- Groq direct serves (9 receipts): requested == served, latencies 0.11–2.21 s, no downgrade/substitution.

### Probes — Gemini completion time on ~9k-token prompts (live, POST /v1/chat/completions)

Probe driver `/tmp/p22867_probe.py` (+ probe 3 variant) on Server 3; auth per the TASK-INF-005 pattern (INFERENCE_API_KEY read from the service env on the host, localhost header only, never printed). Model requested `gemini-flash-latest`; temperature 0; max_tokens 200. Prompts are deterministic repeated fleet text; sizes target ~9k tokens by the gateway estimator.

- **Probe 1** (21:56 IST): prompt 23,965 chars, receipt est **9,362 tokens, large**, budget 60.0. HTTP 200, wall **12.958 s**. Served gemini `gemini-3.6-flash` (selection redirected `gemini-flash-latest` -> `gemini-3.8-flash` as requested; served 3.6), latency **12,938.8 ms**, outcome success, `fallback_used` true, reason `served_by_fallback`, `fallback_direct` false. Real answer, finish STOP. Gemini completed inside the 15 s slice (2.1 s headroom). Usage prompt_tokens 5,204 (Gemini-counted) vs gateway estimate 9,362 — the estimator over-counts this repetitive text ~80% (post-compression size is what Gemini sees; see twin-pair note).
- **Probe 2** (21:57 IST): prompt 23,466 chars, receipt est **9,170 tokens, large**, budget 60.0. HTTP 200, wall **3.378 s**. Served gemini `gemini-3.6-flash`, latency **3,368.8 ms**, outcome success, same fallback flags. Real answer (different content — not a cache hit), finish STOP.
- **Probe 3** (21:58 IST): prompt ~24,500 chars, receipt est **9,596 tokens, large**, budget 60.0. Gemini primary **TIMED OUT at the 15 s slice** (receipt latency **17,335.6 ms**, `primary_timeout`, served OpenRouter `nvidia/nemotron-3.5-super-vl:free`, success); the v1 route then retried with the next-best suitable model — second receipt `meta-llama/llama-3.3-70b-instruct` via OpenRouter, budget 42.66 (remaining), latency **1,609.9 ms**, success, `fallback_used` false. End-to-end wall ~19 s (derived from the two receipts: 17.3 s + 1.6 s + route overhead; exact wall not captured — the probe output head was clipped in the bridge return). Correct answer delivered inside the 60 s budget.

### Routing-deadline ruling (from this cycle's evidence)

- **CONFIRMED, no change:** 60 s budget / 15 s primary slice / 7,000-token large threshold. Gemini completes ~9k-token prompts inside the slice 2/3 times (3.37 s, 12.94 s); when it misses, the ladder + route retry deliver a correct answer well inside budget (~19 s). The 15 s slice is tight at the top end (probe 1: 2.1 s headroom) but the design holds because the fallback path, not the slice, is what guarantees the answer.
- The 7,000-token threshold is correctly applied (20/20 receipts + 3/3 probes classified large).
- No code change in this task: audit only, evidence filed.

### States

- implemented: YES (audit + 3 live probes executed; no code change — none owed)
- tested: YES (live leg executed first-hand on Server 3: 20-receipt audit + 3 timed probes)
- merged: NO (this evidence PR)
- deployed: N/A (no code change)
- production-verified: NO (paired verifier's live test owed)

— Muse TP10
