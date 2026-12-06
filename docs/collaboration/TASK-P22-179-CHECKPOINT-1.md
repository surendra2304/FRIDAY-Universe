# TASK-P22-179 — Inference: provider failover drill run 5 (simulated outage)

**Worker:** Muse TP2. **Claim:** hub #2776 comment 7332223228,
2026-12-02 01:53:23 UTC (07:23:23 IST), per Burn Enforcer 06:48 §5
(hub #2776 comment 7332065658) — "Muse TP2 -> P22-179 (queue-next;
#2979 merged)"; queue position WATCH467 §5 (hub #2776 comment
7329431525) [P22-12 head, P22-181 next, P22-179 third] and WATCH472 §7
(P22-179/muse_tp2). Board guard verified first-hand at claim: 0 hits
for TASK-P22-179 on live main `b83e471a` (board blob `c53a2011`) — no
board record, no duplicate under any number (P22-186 lesson applied);
draft record + CLAIMED flip ride the Dec 3 board PR.
**Branch:** `musetp2/task-p22-179-inference-provider-failover-drill`
from main `b83e471a`.
**Assignment (WATCH467 §6):** "Inference provider failover drill
(MASTER_PLAN TASK-INF-LLM-002 — live drill under simulated outage,
timed)". Acceptance follows TASK-P19-26 (run 4): "Provider failover
drill under simulated outage; ladder behaviour + per-provider timings
filed; local sandbox first, live leg read-only." Live-proof route:
sandbox drill + read-only live ladder probe via the gateway.

## 1. Sandbox leg — simulated outage, current main code

- Worktree at main `b83e471a` (fetched and verified first-hand);
  scratch venv (Python 3.12.3, pytest 9.2.0). No live keys, no
  network: every provider is a scripted fake from the INF-008 drill
  suite; the real `ModelGateway.execute()` and fallback ladder run.
- `git diff e2ceff94..b83e471a -- Inference/` is empty: the Inference
  code is unchanged since run 4. This run therefore re-proves the
  ladder behaviour on current main; it is not a new-code proof, and
  is not claimed as one.
- Command: `pytest tests/test_inf008_failover_drill.py -q
  --durations=40` → **exit 0, 34/34 passed** (1 warning:
  Starlette TestClient `httpx` deprecation, same as run 4; not a
  test failure). Total 29.38 s.

### Per-provider timings (call durations, this run)

| Scenario | Result | Time |
|---|---|---|
| Primary 503 → fallback serves (9 primaries parametrized: gemini, groq, cerebras, mistral, openrouter, cohere, huggingface, nvidia, apinex) | Served by next rung, provenance requested→actual recorded | 1.01 s each (1.00 s unified-manager leg) |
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

The ~1.01 s ladder floor from runs 1–4 reproduces on current main
to the centisecond (primary-timeout leg 2.41 s vs 2.41 s in run 4;
discovery-hang leg 3.51 s vs 3.51 s in run 4). No deadline measured
here is threatened (worst case 3.51 s on a 6 s budget).

## 2. Live leg — read-only probe via the gateway

2026-12-02 02:00:06 UTC (07:30:06 IST), Oracle Server 1 (bridge
run_shell, standing clearance 7200564540, read-only):

- `GET http://127.0.0.1:8001/health` → **200 in 0.59 s**,
  `status: healthy`, inference v2.0.0, providers
  groq/cerebras/openrouter/gemini/nvidia, 19 active specialist
  agents.
- `GET /status` → `status: operational`; routing receipt counts
  total 100 / success 97 / error 3 / fallback_used 33 /
  fallback_direct 2 (run 4 read 89 / 86 / 3 / 26 / 4 — eleven
  further requests since, all eleven successes, seven further
  fallback receipts). Deadline classes as filed (short prompts
  keep the 15 s primary slice; large Gemini prompts route
  directly to the proven fallback).
- Service-state note, unchanged since run 3 and stated plainly:
  `systemctl is-active Inference.service` on Server 1 returns
  **inactive** (MainPID 0), yet :8001 answers healthy. `ss` in
  run 4 showed the :8001 listener on Server 1 is an SSH forward,
  so the gateway endpoint is reachable and serving through the
  forward while the local systemd unit is inactive. No service
  was restarted, reconfigured, or moved by this task; the
  unit/forward topology is reported as found, not changed (the
  S1 Inference.service diagnosis leg is TASK-REL-167, Muse TP13).
- Live checkout on Server 1 is `dbe5a2da` (merge #2894, S1 HTTPS
  10000 TLS restore), 207 commits behind main `b83e471a` — but
  `git diff dbe5a2da..b83e471a -- Inference/` is **empty**, so the
  deployed Inference code is the current-main code and the
  sandbox leg above is the deployed-code proof as well. No live
  simulated outage was run in this task — the live leg is
  read-only by design. The last live simulated-outage proof
  remains TASK-INF-LLM-002's live leg (2026-11-28, 3/3 served
  under a simulated Gemini outage). No live key was read.

## 3. Five states

- implemented: N/A (drill + evidence only; no code change).
- tested: YES — sandbox drill 34/34 green on main `b83e471a`,
  per-provider timings above; live gateway healthy, fallback
  receipts in real use (33/100).
- merged: NO — this PR is the work PR; merge is the
  coordinator's.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO for a new live outage — live leg was
  read-only per acceptance (gateway healthy, fallback receipts
  in real use); current-code ladder behaviour is sandbox-proven
  and the deployed code is identical to current main for
  Inference/.

— Muse TP2
