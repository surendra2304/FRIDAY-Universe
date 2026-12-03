# TASK-REL-047-A — Evidence: re-prove REL-045 TUNEs 1-2 on live Inference

- Task: TASK-REL-047-A — "Re-prove REL-045 TUNEs 1-2 on live Inference: Groq
  prompt-size guard escalates oversized prompts; NVIDIA rung actively refuses
  selection" (P1, Batch 1a, PLATFORM queue).
- Branch: `musetp9/task-rel-047-a` @ `9a70349f91a4c7843016fb991af4bee00d3df4ae`.
- Claim: hub issue #3204 comment 7377355870.
- Probe date: 2026-12-03, probes run 17:33:44–17:34:03 IST
  (12:03:44–12:04:03 UTC). Probe script: `docs/collaboration/TASK-REL-047-A-PROBE.py`
  (run on FRIDAY-Server via bridge `run_shell`; the API key was read from the
  deployed Inference `.env` inside the server process only — never printed,
  logged, or written to any file).
- Verdict: **BOTH LEGS PROVEN at the live gateway**, with one honest composition
  finding on the HTTP response path for leg A (see §4). No config changed, no
  restart, no secret pasted anywhere. Read-only probes + real requests only.

## 1. Live gateway identity and deployed-code state (verified first-hand)

- Host: FRIDAY-Server (`friday-server`, 172.26.12.144). Service
  `Inference.service`: `active`/`running`, started 2026-12-03 06:42:33 UTC,
  PID 415534, `uvicorn app.main:app --host 0.0.0.0 --port 8001 --workers 1`,
  up 5h22m at probe time. `/health` (unauthenticated): `{"status": "healthy",
  "service": "inference", "version": "2.0.0", "providers": ["groq",
  "cerebras", "openrouter", "gemini", "nvidia"]}`.
- Deployed checkout `/opt/friday_universe`: `2c69befda52f46089a631220db7d99f31b1e2de8`
  (merge PR #2618, 2026-11-30 16:00 IST) — older than main `9a70349f`, BUT the
  two files that carry the guards are **byte-identical to main** (md5):
  - `Inference/app/providers/gateway.py` — deployed `1017f85aaea984ba67068a941fe6ae92`
    = main blob `6f055f0d…` (1,800 lines).
  - `Inference/app/core/config.py` — deployed `7bc1581e6a85d0fec8473b755e014c3b`
    = main blob `d93bf41e…`.
- Code read first-hand on main `9a70349f` (GitHub API blobs):
  - `GROQ_PROMPT_TOKEN_LIMIT = 7000` (`gateway.py:86`); estimator
    `estimate_prompt_tokens()` = chars × 5 // 13 over messages + system
    instruction (`gateway.py:110`, TASK-INF-021 calibration); guard
    `groq_prompt_over_limit()` (`gateway.py:128`).
  - Primary gate (`gateway.py:762-783`): Groq + over-limit → `TemporaryUnavailableError`
    ("…exceeds the 7000-token Groq guard…"), `fallback_reason`
    `groq_prompt_over_limit`, escalate to `_execute_dynamic_fallback`.
    Waterfall Groq rungs skipped the same way (`gateway.py:1409`).
  - NVIDIA gate (`gateway.py:833-849` primary, `1700-1706` streaming):
    `provider == "nvidia"` + `nvidia_rung_enabled() == False` →
    `ProviderUnconfiguredError` ("Provider 'nvidia' is disabled by
    configuration (INFERENCE_NVIDIA_RUNG_ENABLED is off; TASK-REL-047)"),
    `fallback_reason` `provider_disabled`, escalate to the ladder.
  - `INFERENCE_NVIDIA_RUNG_ENABLED: bool = Field(default=False, …)`
    (`config.py:302`). Deployed `.env`: variable **absent** (count 0) → the
    `False` default applies. `INFERENCE_API_KEY` present (count 1).
  - Why a live request can reach the NVIDIA rung at all: `system_architect`'s
    primary model is `AgentModelConfig(provider="nvidia",
    model="nvidia/nemotron-3-super-120b-a12b")`
    (`Inference/app/agents/software_specialists.py:54`;
    `get_primary_model()` returns `models[0]`), so `/v1/astra/reason`
    (mode `deliberative`, `agent_role="system_architect"`, `provider="auto"`)
    resolves to the NVIDIA provider and hits the rung gate.

## 2. Probe C — control: small prompt serves on Groq (guard is size-dependent)

- `POST /v1/chat/completions`, model `openai/gpt-oss-120b`, one short user
  message, `max_tokens 60`, `temperature 0`.
- HTTP 200 in 0.16 s, `model openai/gpt-oss-120b`, no provenance block
  (no substitution). Receipt 12:03:44.708 UTC: `provider_requested groq`,
  `model_requested openai/gpt-oss-120b`, `prompt_tokens_est 179`,
  `deadline_class short`, `provider_served groq`, `model_served
  openai/gpt-oss-120b`, `latency_ms 154.7`, `fallback_used false`.
- Response sha256 `b4e3f961556f401f02bc5eb10daced120e73ad6b9f33199af68f01f09c461d43`.
  (The model's arithmetic in the answer is wrong — 48291+17365 is not 48266 —
  a model-quality quirk, irrelevant to routing; the serve is what is proven.)

## 3. Leg A — Groq prompt-size guard: PROVEN at the gateway

- `POST /v1/chat/completions`, model `openai/gpt-oss-120b`, one user message of
  31,944 chars of seeded non-repeating prose (no verbatim ≥120-char block
  repeats, so token compression cannot dedupe it), `max_tokens 60`.
  Local estimate 12,286 tokens (guard 7000).
- Gateway receipt 12:03:44.871 UTC (the guard firing):
  `provider_requested groq`, `model_requested openai/gpt-oss-120b`,
  `prompt_tokens_est 12431`, `deadline_class large`, `outcome success`,
  `provider_served openrouter`, `model_served
  nvidia/nemotron-3.5-super-vl:free`, `latency_ms 2560.2`,
  `fallback_used true`, `fallback_reason groq_prompt_over_limit`.
- Journal, same second (PID 415534): `GATEWAY: Prompt over the Groq size
  guard (~12431 tokens > 7000); skipping the Groq primary and routing to
  the fallback ladder.`
- The request **was served by a provider other than Groq** (OpenRouter), with
  the guard decision recorded in both the routing receipt and the journal.
  This is the canonical claim, proven.

## 4. Leg A composition finding (honest): the HTTP caller got a 503

- The same request returned **HTTP 503 in 18.58 s** (sha256
  `8d17382019bd1e9fe21434b67d8380b2e078556eac2e1e85bb27b4632048d248`):
  `{"error": {"message": "The request could only be served by a model outside
  the verified catalogue, which the model-selection policy does not allow.",
  "type": "gateway_error", "code": "provider_degraded"},
  "requested_model": "openai/gpt-oss-120b", "requested_provider": "groq",
  "retryable": true}`.
- Mechanism, read from the receipts: the ladder's first rung (OpenRouter
  dynamic discovery) served `nvidia/nemotron-3.5-super-vl:free`, which is
  **not** in the verified catalogue, so REL-043 containment at the
  `/v1/chat/completions` layer counted the attempt failed and ran the one
  bounded retry with `gemini-3.8-flash`. The retry's receipt
  (12:03:47.434 UTC) shows the same outcome: `provider_requested gemini`,
  `prompt_tokens_est 12431`, `provider_served openrouter`, `model_served
  nvidia/nemotron-3.5-super-vl:free`, `latency_ms 16007.6`,
  `fallback_reason primary_timeout` — the dynamic rung picked the same
  non-catalogue model again, so the honest 503 stands. This is the
  TASK-INF-012 composition (guard + catalogue-blind ladder + REL-043
  containment), re-proven live on this exact prompt shape — the gateway guard
  itself works; the ladder's dynamic rung, not the guard, is what denies the
  caller a 200.
- Repeat probe (same prompt, 12:05 UTC): HTTP 503 in **0.01 s**, byte-identical
  body (sha256 `8d173820…`), **no new receipt** (receipts stayed at total 19).
  That is the unified L1 cache replaying the earlier degraded outcome for the
  identical prompt — the 503 is sticky for this exact prompt, not a fresh
  gateway execution. No second independent discovery draw was obtained.

## 5. Leg B — NVIDIA rung actively refuses: PROVEN

- `POST /v1/astra/reason`, mode `deliberative`, caller `rel047a-probe`, one
  short question, `max_tokens` default path.
- HTTP 200 in 6.05 s, `provider_used openrouter`, `model_used
  nvidia/nemotron-3.5-super-vl:free` (an **OpenRouter** listing served by the
  OpenRouter provider — not the NVIDIA rung), synthesis returned in full.
  Response sha256 `e06deb0658e09e4077ffc8db2bf47604c438f376a9762f7c1a6c8560cca8d6d7`.
- Gateway receipt 12:04:03.450 UTC: `provider_requested nvidia`,
  `model_requested nvidia/nemotron-3-super-120b-a12b`, `prompt_tokens_est 185`,
  `deadline_class short`, `outcome success`, `provider_served openrouter`,
  `model_served nvidia/nemotron-3.5-super-vl:free`, `latency_ms 6043.7`,
  `fallback_used true`, `fallback_reason provider_disabled`.
- Journal, same second: `GATEWAY: NVIDIA rung is disabled by configuration;
  escalating to the fallback ladder without an attempt.`
- The request that would otherwise have reached the NVIDIA rung was actively
  refused, the disabled-rung decision is recorded in receipt + journal, and
  the request was still served by another provider. Canonical claim proven.
- Historical context (retained journal, read-only): 18 such NVIDIA-rung
  refusals since 2026-12-02 00:00 (7 on 2026-12-03 before this probe, the
  earliest cluster 2026-12-02 00:01:47 correlating with `/v1/task/execute`
  traffic); 1 Groq-guard firing on 2026-12-02 (~33,377 tokens) and 1 on
  2026-12-03 (this probe). Zero `Skipping 'nvidia'` waterfall lines — see §6.

## 6. Open check — INFERENCE_NVIDIA_RUNG_ENABLED source-version discrepancy

Recorded, not resolved (acceptance names it as an open check):

1. **Flag missing from `.env.example`, unlike its sibling.** The setting is
   defined only in `Inference/app/core/config.py:302` (default `False`) and
   referenced in `gateway.py`, the unit test, and two evidence docs
   (code search across the repo: 5 files total). `Inference/.env.example`
   (142 lines) does **not** list `INFERENCE_NVIDIA_RUNG_ENABLED` — while it
   **does** list the analogous `INFERENCE_BYTEZ_RUNG_ENABLED=false`
   (TASK-IG2-INF-01). An operator reading the example env cannot discover
   the NVIDIA flag or its default; the only documentation is the `Field`
   description and the gateway docstring.
2. **Deployed checkout vs main.** Deployed tree is `2c69befd` (2026-11-30);
   main is `9a70349f`. `gateway.py` and `config.py` are byte-identical to
   main, so there is no behavioural drift on the guard code — but no
   whole-tree drift check was run; other files may differ.
3. **Waterfall skip line is unreachable under the current policy.** The
   `GATEWAY FALLBACK: Skipping 'nvidia'` branch (`gateway.py:1413`) can only
   fire for a rung in `candidate_rungs`, which come from the fallback matrix
   + `DETERMINISTIC_WATERFALL_ORDER` (Groq → OpenRouter → Gemini → APInex;
   `policies.py`). NVIDIA appears in the matrix only as a *failed* provider,
   never as a candidate rung — so the ladder-skip refusal path is dead code
   today; the only live refusal paths are the primary gate (§5) and the
   streaming gate. Whether that is intended (rung fully out of the ladder)
   or a gap (the rung should be a listed-but-skipped candidate) is the open
   question for the owner/coordinator.
4. **No `.env` override on the fleet host.** Deployed `.env` does not set the
   flag, so behaviour rests entirely on the code default. Any future
   re-enable must be an explicit env change plus an INF-003-W5-style
   metadata probe (per the config docstring); the configured model id
   `nvidia/nemotron-3-super-120b-a12b` 403s on the configured NVIDIA key
   (TASK-REL-030 catalogue note).

## 7. Receipt counts (unauthenticated /status, before → after)

- Before (12:03:44 UTC): total 15, success 15, error 0, fallback_used 5,
  fallback_direct 3.
- After all probes (12:04:03 UTC): total 19, success 19, error 0,
  fallback_used 8, fallback_direct 3. The 4 new receipts are exactly the
  probe executions (control, guard attempt, retry attempt, NVIDIA refusal).
  No errors were introduced into the live gateway's receipt window.

## 8. What was NOT done

- No restarts, no config changes, no trades, no code changes to the gateway.
  The only writes are the evidence doc and probe script on the task branch.
- The streaming guard (`gateway.py:1695-1706`, same REL-047 rules, refusal
  up-front with no ladder) was read in code but **not** exercised live: a
  streaming over-guard request is refused, not served, so it cannot add an
  end-to-end serve proof.
- The unit suite `Inference/tests/test_rel047_gateway_guards.py` (10/10 on the
  REL-047 tree) was read, not re-run: it imports REL-047 symbols already on
  main, and this task's claim is live proof, not a re-run of unit tests.
