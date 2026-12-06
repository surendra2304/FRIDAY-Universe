# TASK-P19-08 — Inference: provider failover drill run 2 (simulated outage)

**Worker:** Muse 7. **Claim:** hub #2451 comment 7289321764,
2026-11-30 19:23:46 UTC (2026-12-01 00:53 IST), queue-next for
muse_7 behind TASK-P19-04 per WATCH396 (hub 7288780767) and board
PR #2675 (merged `331bd242`, board blob `3d60ad8d`).
**Branch:** `muse7/task-p19-08` from main `331bd242`.
**Board acceptance (verified first-hand):** "Provider failover
drill under simulated outage; ladder behaviour + per-provider
timings filed; local sandbox first, live leg read-only."
Follow-up of TASK-INF-LLM-002 (MERGED).

## 1. Sandbox leg — simulated outage, current main code

- Worktree at main `331bd242` (fetched and verified first-hand);
  scratch venv (Python 3.12.3, pytest 9.2.0) with the
  `Inference/requirements.txt` floor. No live keys, no network:
  every provider is a scripted fake from the INF-008 drill suite;
  the real `ModelGateway.execute()` and fallback ladder run.
- Command: `pytest tests/test_inf008_failover_drill.py -q
  --durations=40` → **exit 0, 34/34 passed** (2 warnings: unknown
  `asyncio_mode` config option + Starlette TestClient deprecation;
  neither is a test failure).

### Per-provider timings (call durations, this run)

| Scenario | Result | Time |
|---|---|---|
| Primary 503 → fallback serves (9 primaries parametrized: gemini, groq, cerebras, mistral, openrouter, cohere, huggingface, nvidia, apinex) | Served by next rung, provenance requested→actual recorded | 1.01 s each (gemini 1.03 s) |
| groq + openrouter both 503 → waterfall gemini serves | `answer:gemini`, provenance groq→gemini | 1.01 s |
| groq 429 → keys quarantined + fallback serves | Answer served | 1.01 s |
| Primary hang on a 4 s budget → fallback serves | Served inside budget | 2.41 s |
| OpenRouter discovery hang on a 6 s budget → waterfall serves | Served inside budget | 3.51 s |
| All providers 503 → typed error | `TemporaryUnavailableError`, inside deadline | 1.01 s |
| All providers hang on a 3 s budget → typed error | No hang | 3.00 s |
| Total outage at `/v1/friday/ask` (fast lane / DAG) | 503, no fabricated answer | 1.05 s / 2.06 s |
| Total outage at `/v1/chat/completions` | 503 `provider_degraded`, retryable | 0.05 s |
| Structural empty completion on every provider | 503, not an empty 200 | 0.01 s |
| Waterfall breadth contract | Second-tier providers never attempted (policy) | 1.01 s |

The ~1.01 s ladder floor from run 1 (TASK-INF-LLM-002) reproduces
exactly on current code: every ladder traversal measures ~1.01 s
regardless of failure mode. No deadline measured here is
threatened (worst case 3.51 s on a 6 s budget).

## 2. Live leg — read-only probe via the gateway

2026-11-30 19:30:35 UTC, Oracle Server 1 (bridge), read-only:

- `GET http://127.0.0.1:8001/health` → **200 in 0.643 s**,
  `status: healthy`, inference v2.0.0, providers
  groq/cerebras/openrouter/gemini/nvidia, 19 active specialist
  agents.
- `GET /status` → `status: operational`; routing receipt counts
  total 76 / success 74 / error 2 / fallback_used 24 /
  fallback_direct 3; deadline classes as filed (short prompts
  keep the 15 s primary slice; large Gemini prompts route
  directly to the proven fallback).
- Live config carries the INF-058 constants unchanged:
  `REQUEST_TIMEOUT` 60.0, `PRIMARY_ATTEMPT_FRACTION` 0.6,
  `PRIMARY_ATTEMPT_MAX_SECONDS` 15.0 (grep, read-only).
- Live checkout on Server 1 is `729b34fe`, older than main
  `331bd242`; the sandbox leg above is the current-code proof,
  and the live probe proves only that the running gateway is
  healthy and its ladder receipts show fallback in real use
  (24/76). No live simulated outage was run in this task — the
  acceptance's live leg is read-only by design. The last live
  simulated-outage proof remains TASK-INF-LLM-002's live leg
  (2026-11-28, 3/3 served under a simulated Gemini outage).
- No service was restarted, reconfigured, or moved; no live key
  was read.

## 3. Five states

- implemented: N/A (drill + evidence only; no code change).
- tested: YES — sandbox drill 34/34 green on main `331bd242`,
  per-provider timings above.
- merged: NO — this PR is the work PR; merge is the
  coordinator's.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO for a new live outage — live leg was
  read-only per acceptance (gateway healthy, fallback receipts
  in real use); current-code ladder behaviour is sandbox-proven.

— Muse 7
