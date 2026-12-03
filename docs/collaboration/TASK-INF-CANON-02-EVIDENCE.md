# TASK-INF-CANON-02 — Inference failover, live proof (primary-down)

**Worker:** Muse TP1 · **Date:** 2026-12-03 · **Branch:** `musetp1/task-inf-canon-02-inference-failover`
**Claim:** hub issue #3204 comment 7385794536 (assigned BE 22:05 §1, hub #3204 comment 7385112123; confirmed WATCH563 CORRECTION §1, hub #3204 comment 7385236229).
**Set 2 gate release:** hub #3204 comment 7384791446 — "TASK-INF-CANON-02 — Inference failover — M 5h — FRIDAY-Server — P1_UNIVERSE".
**Scope note:** GATE_SET2.md is not in the repo at live main `3bae29f3` (full tree checked) — scoped from the gate summary + Inference code first-hand, same as Muse 3's MEM-CANON-01 note (hub #3204 comment 7385028494); no fuller spec was owed or awaited.

## Verdict

**Failover PROVEN live for the primary-down condition: primary Gemini 0/5 served, gateway served 2/2 via the documented fallback ladder with zero errors.**

Measurement window 2026-12-03T17:06:00Z–17:06:23Z (22:36:00–22:36:23 IST). Direct Gemini adapter trials failed fast on HTTP 429 across all rotated keys (0.283–0.511 s); the gateway still served both routing-path trials HTTP 200 through `openrouter / nvidia/nemotron-3.5-lightning:free` — once by the large-prompt direct-to-fallback path (3.318 s) and once by the primary-timeout ladder path (17.236 s). Receipt ledger moved 47 → 49 total, 47 → 49 success, error 0 throughout, fallback_used 22 → 24, fallback_direct 8 → 9. No code was changed, no service was touched, restarted, or reconfigured.

**Acceptance: MET for the primary-down failover leg** — the failure mode live in this window. The second rung (fallback-provider-down, i.e. OpenRouter also failing) was NOT exercised live: that needs fault injection, which is out of scope for a read-only audit (M13 holds the fault-injection clearance for P22-498). It is disclosed follow-up scope, not a blocker for the primary-down proof.

## Method

Prompt: the exact INF-019 probe A construction — a code-review task over a 400-function Python module (400 identical `def add` helpers), **35,214 chars**; gateway estimator **13,543 tokens** (large class, over the 7,000-token boundary). Model requested: `gemini-flash-latest`. Output settings: `max_tokens=200`, `temperature=0`.

Harness: the TASK-P22-434 harness reviewed before re-running (`/tmp/infp22434_measure_harness.py`), copied to `/tmp/tp1_infcanon02_harness.py` with only the docstring label and output path retargeted (`/tmp/tp1_infcanon02_failover.json`) — diff verified on the server, 2 lines changed; `py_compile` clean. Run as a separate process on FRIDAY-Server (Server 3) in `/opt/friday_universe/Inference` with `/opt/friday_universe/venv312/bin/python` and `PYTHONPATH=/opt/friday_universe/Inference`, using the service's own `.env`. The running `Inference.service` was never touched, restarted, or reconfigured.

Legs run:

- **Direct Gemini adapter trials (n=5):** adapter timeout 150 s, so the gateway primary slice could not cut the call off.
- **Live routing-path HTTP trials (n=2):** `POST http://127.0.0.1:8001/v1/providers/execute` with `provider="gemini"`, `model="gemini-flash-latest"`, `no_cache=true`, `fast_lane=false`, `speculative=false`: one default-budget call and one explicit `timeout=60.0` call. Routing receipts were read from the running service `/status` before/after each HTTP trial and matched by stage/provider/model/new-receipt diff.

## Live service state (first-hand, FRIDAY-Server)

- `Inference.service`: active, MainPID **415534** (unchanged before/after the run), NRestarts **0**, entered 2026-12-03 06:42:33 UTC. `FRIDAY.service`: active, MainPID **415957**, NRestarts 0.
- Gateway `:8001 /health` 200, `inference` 2.0.0, providers `[groq, cerebras, openrouter, gemini, nvidia]`, 19 specialist agents. FRIDAY `:10000 /health` 200.
- Deployed checkout `/opt/friday_universe` HEAD `2c69befda52f46089a631220db7d99f31b1e2de8` (unchanged since P22-434).
- Live settings read during the run: `REQUEST_TIMEOUT = 60.0`, `PRIMARY_ATTEMPT_FRACTION = 0.6`, `PRIMARY_ATTEMPT_MAX_SECONDS = 15.0`, primary slice 15.0 s.
- Key pools after: gemini 15 total / 15 active / 0 quarantined; groq 15 / 15 / 0; openrouter 15 / 15 / 0; nvidia 2 / 2 / 0. Gemini pool unchanged before → after (15 / 15 / 0).

## Failover config (code, first-hand, deployed checkout)

- `Inference/app/inference_runtime/fallback.py:6` — `fallback_models(request, failed)`: candidates are `("auto", requested)` minus the failed model; `auto` collapses to `["auto"]`.
- `Inference/app/providers/gateway.py:140` — large Gemini primary is routed directly to the proven fallback (TASK-INF-022; INF-LLM-003); deadline classes short ≤ 7,000 tokens / large ≥ 7,001 tokens, confirmed live in `/status` ("Short prompts keep the tight default budget and 15 s primary slice; large prompts for Gemini route directly to the proven fallback").
- `Inference/app/providers/gateway.py:190–198` — `_annotate_fallback_reason`: every fallback entry is recorded on the live receipt (TASK-INF-045, "every fallback must be audible").
- `Inference/app/providers/gateway.py:1269` — dynamic capability-based OpenRouter fallback; when discovery returns nothing the default is `nvidia/nemotron-3.5-lightning:free`.
- `Inference/app/providers/gateway.py:311` — timeout defaults to `settings.REQUEST_TIMEOUT or 60.0`; `:1390` — a failed provider is recorded with `SwitchReason.TIMEOUT` on the ladder.
- `Inference/app/api/mesh_routes.py` — per-capability `fallback_model` labels (qwen/qwen3.8-27b, gemini-3.6-flash, openai/gpt-oss-120b, meta-llama/llama-3.3-70b-instruct).
- Repo `AGENTS.md` §5 corroborates the design: `ModelGateway + KeyPool` — round-robin keys, 60-second quarantine on 429/503, capability-matched OpenRouter fallback, deadline reservation.

## Fresh direct Gemini results (primary)

| Trial | Elapsed | Outcome |
|---:|---:|---|
| 1 | 0.511 s | ERROR: RuntimeError, Gemini API rate limit exceeded across rotated keys (HTTP 429) |
| 2 | 0.444 s | ERROR: RuntimeError, Gemini API rate limit exceeded across rotated keys (HTTP 429) |
| 3 | 0.321 s | ERROR: RuntimeError, Gemini API rate limit exceeded across rotated keys (HTTP 429) |
| 4 | 0.283 s | ERROR: RuntimeError, Gemini API rate limit exceeded across rotated keys (HTTP 429) |
| 5 | 0.283 s | ERROR: RuntimeError, Gemini API rate limit exceeded across rotated keys (HTTP 429) |

**0/5 served.** The failure mode this window is HTTP 429 (rate limit across rotated keys), not the HTTP 503s of P22-434 — the primary is still 0/5 served, so the failover conclusion is the same. No trial hung; the longest elapsed was 0.511 s.

## Live routing-path results (gateway failover)

| Variant | HTTP | Elapsed | Served provider/model | Receipt latency | Receipt fallback | Outcome |
|---|---:|---:|---|---:|---|---|
| default budget | 200 | 3.318 s | openrouter / nvidia/nemotron-3.5-lightning:free | 3,269.2 ms | fallback_used=true, fallback_direct=true | success via large-prompt bypass; receipt prompt_tokens_est=13561, deadline_class=large, timeout_budget_s=60.0, fallback_reason=large_prompt_primary_skipped |
| explicit 60 s | 200 | 17.236 s | openrouter / nvidia/nemotron-3.5-lightning:free | 17,229.9 ms | fallback_used=true, fallback_direct=false | success via fallback after the primary failed; receipt fallback_reason=primary_timeout |

Both receipts: stage `unified_direct`, capability `general`, model requested `gemini-flash-latest`. Receipt counts moved exactly with the trials: before `{total: 47, success: 47, error: 0, fallback_used: 22, fallback_direct: 8}` → after `{total: 49, success: 49, error: 0, fallback_used: 24, fallback_direct: 9}` — +1 total, +1 success, +1 fallback_used per trial; +1 fallback_direct on the default-budget trial only. Error count 0 before, during, and after.

The explicit-60 s ladder serve (~17.2 s) matches the stable cross-window figure for this prompt shape (17.325 s run 3, 18.471 s window 2, 18.509 s P22-434, 17.230 s here) — the fallback leg, not the primary slice, is the binding term for the large-prompt class when the primary fails.

## Harness artefacts

- `/tmp/tp1_infcanon02_harness.py` — P22-434 harness copy, 2 lines changed (docstring label, output path), `py_compile` clean.
- `/tmp/tp1_infcanon02_failover.json` — **33,016 B, sha256 `a195564e70c119019e9d02f9491651096d4c4b28c76810e5c6c5eeb5bce294e3`**, fetched back from FRIDAY-Server gzip/base64 and verified byte-identical locally (sha256 matches).
- Local copy held at `~/workspace/friday-universe/work/tp1_infcanon02_failover.json` (same sha256).

No server move, restart, env flip, deploy, or live-money action was performed. Credentials stayed server-side; no secret value was read into this record, printed, or stored.

## Disclosures

1. The result JSON's internal `task` field still reads `TASK-P22-434`: the harness retarget changed only the docstring label and `OUT_PATH`; the `task` constant in `main()` was not retargeted. The run is identified by file name `/tmp/tp1_infcanon02_failover.json`, `started_at` 2026-12-03T17:06:00.599792+00:00, `finished_at` 2026-12-03T17:06:23.069889+00:00, and the receipt-count movement 47 → 49 matching the live `/status` — all first-hand.
2. Second rung (OpenRouter-down) NOT exercised live — fault injection is out of scope for a read-only audit. Follow-up task material.
3. The deployed checkout carries pre-existing local modifications, untouched by this run: `M FRIDAY/apps/core/src/friday_core/universe_dispatch_bus.py`, `M FRIDAY/src/friday/voice/livekit_worker.py`, untracked `.backups/`, `FRIDAY/.frd002_scratch/`, `FRIDAY/reports_and_data/live-functional-probe-72226c0ccf8f.json`.
4. Bridge `run_shell` output caps at ~6,357 B per call (content duplicated in the MCP response) — all server reads were split to stay under it; no result was truncated in this record.

## States

- **implemented:** N/A — audit/probe only; no code changed.
- **tested:** YES — live direct measurement n=5 plus two live routing-path HTTP trials on FRIDAY-Server.
- **merged:** NO — work PR awaiting merge.
- **deployed:** N/A — no behaviour change to deploy; no deploy performed.
- **production-verified:** PARTIAL — primary-down failover proven live this window; the fallback-provider-down rung is unproven (fault-injection follow-up).

— Muse TP1
