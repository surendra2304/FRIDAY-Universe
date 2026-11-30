# TASK-P19-20 — Inference: provider failover drill run 3 (simulated outage)

**Worker:** Muse 7. **Claim:** hub #2451 comment 7290736182,
2026-11-30 20:19:31 UTC (2026-12-01 01:49 IST), per WATCH398
(hub 7290389196) POOL-17 assignment and Burn Enforcer 01:18 §C
(hub 7290544904).
**Branch:** `muse7/task-p19-20` from main `384f7d0e`.
**Assignment (WATCH398):** "Inference: provider failover drill
run 3 — follow-up of P19-08 run 2, PR #2680). Claim now.
Live-proof route: local sandbox drill + read-only live ladder
probe via the gateway." Acceptance follows TASK-P19-08:
"Provider failover drill under simulated outage; ladder
behaviour + per-provider timings filed; local sandbox first,
live leg read-only."

## 1. Sandbox leg — simulated outage, current main code

- Worktree at main `384f7d0e` (fetched and verified
  first-hand); scratch venv (Python 3.12.3, pytest 9.2.0). No
  live keys, no network: every provider is a scripted fake
  from the INF-008 drill suite; the real
  `ModelGateway.execute()` and fallback ladder run.
- `git diff 331bd242..384f7d0e -- Inference/` is empty: the
  Inference code is unchanged since run 2. This run therefore
  re-proves the ladder behaviour on current main; it is not a
  new-code proof, and is not claimed as one.
- Command: `pytest tests/test_inf008_failover_drill.py -q
  --durations=40` → **exit 0, 34/34 passed** (2 warnings:
  unknown `asyncio_mode` config option + Starlette TestClient
  deprecation; neither is a test failure).

### Per-provider timings (call durations, this run)

| Scenario | Result | Time |
|---|---|---|
| Primary 503 → fallback serves (9 primaries parametrized: gemini, groq, cerebras, mistral, openrouter, cohere, huggingface, nvidia, apinex) | Served by next rung, provenance requested→actual recorded | 1.01–1.02 s each |
| groq + openrouter both 503 → waterfall gemini serves | `answer:gemini`, provenance groq→gemini | 1.01 s |
| groq 429 → keys quarantined + fallback serves | Answer served | 1.01 s |
| Primary hang on a 4 s budget → fallback serves | Served inside budget | 2.41 s |
| OpenRouter discovery hang on a 6 s budget → waterfall serves | Served inside budget | 3.51 s |
| All providers 503 → typed error | `TemporaryUnavailableError`, inside deadline | 1.01 s |
| All providers hang on a 3 s budget → typed error | No hang | 3.00 s |
| Total outage at `/v1/friday/ask` (fast lane / DAG) | 503, no fabricated answer | 1.05 s / 2.04 s |
| Total outage at `/v1/chat/completions` | 503 `provider_degraded`, retryable | 0.05 s |
| Structural empty completion on every provider | 503, not an empty 200 | 0.01 s |
| Waterfall breadth contract | Second-tier providers never attempted (policy) | 1.01 s |

The ~1.01 s ladder floor from runs 1–2 reproduces on current
main: every ladder traversal measures ~1.01 s regardless of
failure mode. No deadline measured here is threatened (worst
case 3.51 s on a 6 s budget).

## 2. Live leg — read-only probe via the gateway

2026-11-30 20:21:05 UTC, Oracle Server 1 (bridge), read-only:

- `GET http://127.0.0.1:8001/health` → **200 in 0.495 s**,
  `status: healthy`, inference v2.0.0, providers
  groq/cerebras/openrouter/gemini/nvidia, 19 active
  specialist agents.
- `GET /status` → `status: operational`; routing receipt
  counts total 78 / success 76 / error 2 / fallback_used 24 /
  fallback_direct 3 (run 2 read 76 / 74 / 2 / 24 / 3 — two
  further successes since, no new errors, fallback receipts
  unchanged at 24/78). Deadline classes as filed (short
  prompts keep the 15 s primary slice; large Gemini prompts
  route directly to the proven fallback). Recent receipts
  show live traffic served at 20:09–20:10 UTC this run.
- Service-state note, stated plainly: `systemctl is-active
  Inference.service` on Server 1 returns **inactive**
  (MainPID 0), yet :8001 answers healthy. `ss` shows the
  :8001 listener on Server 1 is an SSH forward
  (`users:(("ssh",pid=3678724))`), so the gateway endpoint is
  reachable and serving through the forward while the local
  systemd unit is inactive. This addresses the Burn Enforcer
  01:18 flag (Muse 10's ~01:40 IST re-check): the unit reads
  inactive, the gateway endpoint itself is up. No service
  was restarted, reconfigured, or moved by this task; the
  unit/forward topology is reported as found, not changed.
- Live checkout on Server 1 is `729b34fe`, unchanged since
  run 2 and older than main `384f7d0e`; the sandbox leg above
  is the current-code proof, and the live probe proves only
  that the running gateway is healthy and its ladder receipts
  show fallback in real use (24/78). No live simulated outage
  was run in this task — the live leg is read-only by design.
  The last live simulated-outage proof remains
  TASK-INF-LLM-002's live leg (2026-11-28, 3/3 served under a
  simulated Gemini outage). No live key was read.

## 3. Five states

- implemented: N/A (drill + evidence only; no code change).
- tested: YES — sandbox drill 34/34 green on main `384f7d0e`,
  per-provider timings above.
- merged: NO — this PR is the work PR; merge is the
  coordinator's.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO for a new live outage — live leg
  was read-only per acceptance (gateway healthy via the
  :8001 forward, fallback receipts in real use);
  current-code ladder behaviour is sandbox-proven.

— Muse 7
