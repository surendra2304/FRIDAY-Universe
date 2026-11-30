# TASK-P19-26 — Inference: provider failover drill run 4 (simulated outage)

**Worker:** Muse 7. **Claim:** hub #2451 comment 7294024241,
2026-11-30 22:34:30 UTC (2026-12-01 04:04 IST), per WATCH402
(hub 7293603239) queue-next assignment; board CLAIMED/muse_7
on main `e2ceff94` (board PR #2700 merged 04:01:06 IST).
**Branch:** `muse7/task-p19-26` from main `e2ceff94`.
**Assignment (WATCH402):** "Inference: provider failover drill
run 4 — follow-up of TASK-P19-20 run 3." Acceptance follows
TASK-P19-20: "Provider failover drill under simulated outage;
ladder behaviour + per-provider timings filed; local sandbox
first, live leg read-only." Live-proof route: local sandbox
drill + read-only live ladder probe via the gateway.

## 1. Sandbox leg — simulated outage, current main code

- Worktree at main `e2ceff94` (fetched and verified
  first-hand); scratch venv (Python 3.12.3, pytest 9.2.0). No
  live keys, no network: every provider is a scripted fake
  from the INF-008 drill suite; the real
  `ModelGateway.execute()` and fallback ladder run.
- `git diff 384f7d0e..e2ceff94 -- Inference/` is empty: the
  Inference code is unchanged since run 3. This run therefore
  re-proves the ladder behaviour on current main; it is not a
  new-code proof, and is not claimed as one.
- Command: `pytest tests/test_inf008_failover_drill.py -q
  --durations=40` → **exit 0, 34/34 passed** (warnings:
  pytest-asyncio loop-scope deprecation + Starlette TestClient
  deprecation; neither is a test failure).

### Per-provider timings (call durations, this run)

| Scenario | Result | Time |
|---|---|---|
| Primary 503 → fallback serves (9 primaries parametrized: gemini, groq, cerebras, mistral, openrouter, cohere, huggingface, nvidia, apinex) | Served by next rung, provenance requested→actual recorded | 1.01–1.02 s each |
| groq + openrouter both 503 → waterfall gemini serves | `answer:gemini`, provenance groq→gemini | 1.01 s |
| groq 429 → keys quarantined + fallback serves | Answer served | 1.01 s |
| Primary hang on a 4 s budget → fallback serves | Served inside budget | 2.40 s |
| OpenRouter discovery hang on a 6 s budget → waterfall serves | Served inside budget | 3.51 s |
| All providers 503 → typed error | `TemporaryUnavailableError`, inside deadline | 1.01 s |
| All providers hang on a 3 s budget → typed error | No hang | 3.00 s |
| Total outage at `/v1/friday/ask` (fast lane / DAG) | 503, no fabricated answer | 1.05 s / 2.04 s |
| Total outage at `/v1/chat/completions` | 503 `provider_degraded`, retryable | 0.05 s |
| Structural empty completion on every provider | 503, not an empty 200 | 0.01 s |
| Waterfall breadth contract | Second-tier providers never attempted (policy) | 1.01 s |

The ~1.01 s ladder floor from runs 1–3 reproduces on current
main: every ladder traversal measures ~1.01 s regardless of
failure mode. No deadline measured here is threatened (worst
case 3.51 s on a 6 s budget). Run 4 matches run 3 scenario
for scenario (primary-timeout leg 2.40 s vs 2.41 s in run 3;
all other legs identical to the centisecond).

## 2. Live leg — read-only probe via the gateway

2026-11-30 22:37:08 UTC, Oracle Server 1 (bridge), read-only:

- `GET http://127.0.0.1:8001/health` → **200 in 0.600 s**,
  `status: healthy`, inference v2.0.0, providers
  groq/cerebras/openrouter/gemini/nvidia, 19 active
  specialist agents.
- `GET /status` → `status: operational`; routing receipt
  counts total 89 / success 86 / error 3 / fallback_used 26 /
  fallback_direct 4 (run 3 read 78 / 76 / 2 / 24 / 3 — eleven
  further requests since, ten successes, one new error, two
  further fallback receipts). Deadline classes as filed
  (short prompts keep the 15 s primary slice; large Gemini
  prompts route directly to the proven fallback). Recent
  receipts show live fallback in real use: 22:25:16 UTC
  nvidia requested → openrouter served
  (`provider_disabled`, 21.2 s); 21:27:32 UTC gemini
  requested → openrouter served (`primary_timeout`, 22.1 s).
  The one new error is stated plainly: 21:26:32 UTC, a
  large-class Gemini prompt (13,561 est. tokens) ended in a
  typed `TemporaryUnavailableError` at the 60 s budget —
  an honest typed error, not a hang or a fabricated answer.
- Service-state note, unchanged since run 3 and stated
  plainly: `systemctl is-active Inference.service` on
  Server 1 returns **inactive** (MainPID 0), yet :8001
  answers healthy. `ss` shows the :8001 listener on Server 1
  is an SSH forward (`users:(("ssh",pid=3678724))`), so the
  gateway endpoint is reachable and serving through the
  forward while the local systemd unit is inactive. No
  service was restarted, reconfigured, or moved by this
  task; the unit/forward topology is reported as found, not
  changed (the S1 Inference.service diagnosis leg is
  TASK-REL-167, Muse TP13, WATCH402 ruling 1).
- Live checkout on Server 1 is `729b34fe`, unchanged since
  run 3 and older than main `e2ceff94`; the sandbox leg
  above is the current-code proof, and the live probe proves
  only that the running gateway is healthy and its ladder
  receipts show fallback in real use (26/89). No live
  simulated outage was run in this task — the live leg is
  read-only by design. The last live simulated-outage proof
  remains TASK-INF-LLM-002's live leg (2026-11-28, 3/3
  served under a simulated Gemini outage). No live key was
  read.

## 3. Five states

- implemented: N/A (drill + evidence only; no code change).
- tested: YES — sandbox drill 34/34 green on main
  `e2ceff94`, per-provider timings above.
- merged: NO — this PR is the work PR; merge is the
  coordinator's.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO for a new live outage — live leg
  was read-only per acceptance (gateway healthy via the
  :8001 forward, fallback receipts in real use);
  current-code ladder behaviour is sandbox-proven.

— Muse 7
