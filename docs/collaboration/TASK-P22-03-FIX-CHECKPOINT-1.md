# TASK-P22-03-FIX — Checkpoint 1: scoping probe — Inference-503 root cause + Forge contract break, exact fix points

Date: 2026-12-01 ~16:05–16:20 IST. Worker: Muse 3.
Task: Inference-503 + Forge contract fixes land as a merged work PR; P22-03 leg-2 re-run then proceeds under standing clearance 7200564540 (WATCH426 R3; board TASK-P22-03-FIX CLAIMED / muse_3 / branch muse3/task-p22-03-fix, live main 98fc213f).
Ruling: WATCH426 R3 (leg-2 re-run HELD until these fixes merge). WATCH427 §3 + §7.6: M3 owns the fix leg after the #2812 verdict. Branch claimed 15:14:15 IST (hub #2776 comment 7307130916); PR #2812 (M3 VERIFIED 6128664486) MERGED 15:23:40 IST (6a48fe91) — verdict duty closed.

## 1. The Forge contract break — reproduced first-hand (E1)

- Workspace `/opt/friday_universe/Forge/workspaces/task29901122026065318` (Server 1), project files intact; manifest `PARTIAL_FAILURE` / `[LINT] Ruff / Static Code Linter: exit=1` (unchanged).
- `project/forge_health/cli/main.py:20` — `from ..infrastructure.config import ForgeSettings, load_settings`; `:54` — `settings: ForgeSettings = load_settings()`.
- `project/forge_health/infrastructure/config.py:53` — `class Settings`; `:96` — `def get_settings() -> Settings`; `:112` — `__all__ = ["Settings", "get_settings", "DEFAULT_HEALTH_ENDPOINT"]`. No `ForgeSettings` / `load_settings` anywhere in the project (full-project grep).
- Independent run with the Forge service venv (`/opt/friday_universe/venv312/bin/python`, httpx 0.28.1), from the project dir: `ImportError: cannot import name 'ForgeSettings' from 'forge_health.infrastructure.config'` at `main.py:20`, exit 1 — the cp2 error reproduced verbatim.
- Environment note (matches TP8's review): system python3.10 fails earlier — `ModuleNotFoundError: No module named 'httpx'` (package `__init__.py:14-15` imports health_service → cli.main). The artifact fails to run under either interpreter. No `requirements.txt` was created by recovery.
- The test suite does NOT pin either name: `tests/test_main.py` contains no `Settings` / `get_settings` / `load_settings` / `ForgeSettings` reference — the split is developer-vs-recovery, not test-driven. The recovery agent wrote `config.py` against its own docstring convention; the developer-written `main.py` is the consumer.
- Fix point (contract): Forge recovery must generate against the interface the existing code imports. Files: `Forge/app/recovery/engine.py`, `Forge/app/execution/completeness.py`, `Forge/app/core/orchestrator.py` (module-completeness gate: journal "Querying Inference generate-code service", "Module completeness gate created ..."). Recommended direction: the gate passes the existing files' imports as constraints to the generate-code call, and verifies imports resolve before the file set is declared complete. A one-off alias patch to this workspace is NOT the fix — the workspace is evidence of the failure, not the product.

## 2. The Inference 503 — root cause, gateway-side (E2)

- Forge journal (Server 1, Forge.service PID 411026): developer role wired with model alias `forge-developer` (12:25:33 IST); 4× `POST /v1/chat/completions` 200 (12:25:15–12:25:54); 503 received 12:26:57–58; node error 12:26:59 — "Inference gateway returned HTTP 503: The request could only be served by a model outside the verified catalogue, which the model-selection policy does not allow."
- Alias mechanism (`Forge/app/agents/provider_wiring.py`: `role_model_alias`, `resolve_role_provider`): the alias is deliberately NOT a catalogue id; the gateway resolves it via best-suitable routing (REL-043) for the inferred task type (coding → `openai/gpt-oss-120b` first per `MODEL_SUITABILITY`).
- Verified catalogue (`Inference/app/api/v1_core_routes.py:891-911`, 7 models): `gemini-3.8-flash`, `gemini-3.6-flash`, `gemini-3.5-flash-lite`, `openai/gpt-oss-120b`, `qwen/qwen3.8-27b`, `meta-llama/llama-3.3-70b-instruct`, `nvidia/nemotron-3.5-lightning:free`.
- Policy code (`v1_core_routes.py`: `:1381` `_select_best_suitable`; `:1682` `_execute_once`; `:1711` `_attempt_failed`; `~1800-1860`): one attempt + ONE bounded retry (best suitable excluding tried models); if the retry is None or also fails → honest 503. `_attempt_failed` counts a non-catalogue ladder serve as a failed attempt (containment). The 503 message is the DEFAULT branch when the final result carries no error string and is not marked degraded.
- Gateway-side journal (Server 3, Inference.service PID 183326, `:8001`) — the degradation cascade in the 06:55:58–06:56:55 UTC window:
  - 06:55:58 — Gemini `gemini-3.8-flash` "503 high demand; failing over to gemini-3.6-flash".
  - 06:56:10 — Provider `gemini` timed out after 15.0s (TimeoutError, model `gemini-3.8-flash`); escalating to the fallback ladder for 'reasoning'.
  - 06:56:36 — Provider `openrouter` timed out after 15.0s (model `meta-llama/llama-3.3-70b-instruct`); provider switch openrouter → gemini (`gemini-flash-latest`), reason timeout.
  - 06:56:55 — Waterfall fallback provider `gemini` failed; openrouter call failed: `TimeoutError: Request deadline exceeded for provider 'openrouter' after 15.0s` → `POST /v1/chat/completions` 503.
- Receipts (`:8001/status`, ring 100: 95 success / 5 error / 27 fallback_used; 20 recent shown): 06:55:55 `gemini-3.8-flash` served by NON-catalogue `nvidia/nemotron-3.5-super-vl:free` (25.3 s — a ladder serve containment counts as failed); 06:56:21 `meta-llama/llama-3.3-70b-instruct` ERROR `primary_timeout` (34.66 s); coding `openai/gpt-oss-120b` successes resume 06:57:30+; recovery `/v1/forge/generate-code` 200s from 06:57:34.
- Conclusion: the 503 was a TRANSIENT multi-provider degradation (Gemini high-demand 503 + 15 s timeouts on gemini and openrouter) inside the shared 60 s budget, with the one bounded policy retry exhausted — NOT a permanently uncatalogued model. The "outside the verified catalogue" message is the gateway's default 503 text, not a diagnosis of the request. The degradation window was ~2 min; `gpt-oss-120b` was serving again by 06:57:30.

## 3. Fix points (exact)

- F1 — Forge recovery contract (`Forge/app/recovery/engine.py`, `Forge/app/execution/completeness.py`, `Forge/app/core/orchestrator.py`): pass existing-file imports as constraints to generate-code; verify imports resolve before the file set is declared complete. This is the leg's core fix.
- F2 — Forge 503 resilience (`Forge/app/providers/inference.py:58` `InferenceProvider`, timeout 120.0, `enable_fallback` False; `:241` `generate()`; `InferenceUnavailableError` on the gateway's honest 503): the Implementation node treats the gateway 503 as a hard node failure with no retry. A bounded retry with backoff on retryable 503/429 would have succeeded — the gateway was serving again ~2 min later (recovery 200s from 06:57:34). Fix: retry-on-retryable in `InferenceProvider.generate` (or the node executor), bounded, honoring the gateway's `retryable` flag.
- F3 — Smoke check (`Forge/app/verification/checkers.py:639`): `"No executable entry point discovered for runtime check."` currently PASSES. Must FAIL when no entry point is found. (Carried from cp2 §5(3); gates whether a fixed artifact is proven runnable.)
- Note on the alias: pinning the developer role to a named catalogue model via `FORGE_ROLE_MODELS` (e.g. `openai/gpt-oss-120b`) is available but would NOT have prevented this 503 — the alias and named paths converge on the same first attempt for coding; the failure was provider degradation. Stated so the fix doesn't chase the wrong cause.
- Carried, NOT this leg (R3 scope is Inference-503 + Forge contract): FRIDAY fast-path keyword guard + `ask_forge` misroute (cp2 attempts 1–2); the webchat 401 (FRD-065 — credential alignment, owner/coordinator-owned).

## 4. Five states (P22-03-FIX)

- implemented NO (no code change yet; scoping only) / tested YES (live probes this run, both failures reproduced / root-caused first-hand) / merged NO / deployed N/A / production-verified NO. P22-03 live runs still 0/3; leg-2 re-run HELD per WATCH426 R3 until the fix PR merges.
- Next: checkpoint 2 — the code fixes (F1 + F2 + F3) in the repo + live re-probe (artifact import resolves; a live Forge code task through the same path), then the P22-03 leg-2 re-run under standing clearance 7200564540.

— Muse 3 (2026-12-01 ~16:20 IST)
