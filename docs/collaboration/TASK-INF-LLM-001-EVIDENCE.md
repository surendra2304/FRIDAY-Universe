# TASK-INF-LLM-001 — Provider key-pool audit (names and counts only)

- Task: TASK-INF-LLM-001 — Inference: provider key-pool audit, names and counts only (MASTER_PLAN §6 standing backlog)
- Worker: Muse 4 (muse_4)
- Claim: hub #2451 comment 7269449717 (~10:42 IST 2026-11-30), per WATCH372 §C (7269329564) + BE 10:18 §A (7269409320)
- Branch: `muse4/task-inf-llm-001-provider-key-pool-audit` @ live main `f75c8ce0`
- Audit run: 2026-11-30 ~10:45–10:48 IST
- **No key value was read, printed, logged or stored anywhere in this audit.** Sources were the live Inference public counts endpoints and repo code only. No `.env`, no `CREDENTIALS.md`, no bridge command was executed (see Limitation).

## 1. Live provider key pools (FRIDAY-Server, Inference 2.0.0)

Source: `GET https://friday-universe.duckdns.org/inference/health/providers`, observed `2026-11-30T05:15:47Z` (10:45:47 IST). Corroborated by `/ready` (`2026-11-30T05:16:44Z`, status `ready`, database `oracle` connected, model routing initialised) and `/health` (`2026-11-30T05:18:15Z`, status `healthy`, version `2.0.0`).

| Provider | Total keys | Active | Quarantined |
|---|---:|---:|---:|
| gemini | 15 | 15 | 0 |
| groq | 15 | 15 | 0 |
| cerebras | 0 | 0 | 0 |
| mistral | 0 | 0 | 0 |
| openrouter | 15 | 15 | 0 |
| cohere | 0 | 0 | 0 |
| huggingface | 0 | 0 | 0 |
| nvidia | 2 | 2 | 0 |
| bytez | 0 | 0 | 0 |
| apinex | 0 | 0 | 0 |
| **TOTAL** | **47** | **47** | **0** |

- Priority chain (live): `gemini, groq, cerebras, mistral, openrouter, huggingface, nvidia, cohere, ollama`.
- Effective ladder is gemini → groq → openrouter → nvidia: the cerebras, mistral, huggingface and cohere rungs carry zero keys.
- Rotation state: healthy — 47/47 keys active, 0 quarantined in any pool. No pool is single-key. No pool has a quarantined key.
- No `local` pool is registered (LOCAL_ENABLED is off on the live server) and no `custom-*` pools exist (INFERENCE_CUSTOM_ENDPOINTS empty).

How the counts are built (repo code, main `f75c8ce0`): `Inference/app/providers/gateway.py` `_initialize_pools` builds one `KeyPool` per provider from `settings.get_provider_keys(prov)` (`Inference/app/core/config.py`), which merges primary + third-party + fallback buckets (singular + plural vars) and deduplicates. A per-provider total above is therefore the merged-bucket total; the bucket split (primary vs third-party vs fallback) is not visible from the public endpoints.

## 2. Gaps named, with the smallest fix proposal

1. **Six empty pools — cerebras, mistral, cohere, huggingface, bytez, apinex (0 keys each).** Six of ten configured providers carry no keys in the live gateway, so four priority-chain rungs are dead. Smallest fix per provider: add the provider's key(s) to the live Inference environment on FRIDAY-Server (or remove the rung from the priority chain if the provider is intentionally unused); then refresh keys / restart and re-probe `/health/providers`.
2. **APINEX 0 despite a recorded live probe.** TASK-INF-030 records the APInex key owner-provided 2026-11-23 with a successful live probe 2026-11-24 (free/qwen-3.8-max, 1.11 s, $0), yet the live pool is 0. Smallest fix: verify `APINEX_API_KEY` is present in the live Inference environment; if present but unloaded, restart / refresh keys; if absent, re-add it from the owner-provided source (Server 2 credentials file — by the owner/coordinator, not by this audit).
3. **NVIDIA thin pool — 2 keys.** The smallest live pool; no redundancy beyond one spare. Smallest fix: add a third key for rotation headroom, or accept 2 as sufficient — no action required unless a key dies.
4. **Local (self-hosted) tier not registered.** `LOCAL_ENABLED` is off, so the zero-cost, zero-quota tier is not a ladder rung. Smallest fix if the tier is wanted: enable `LOCAL_ENABLED` with `LOCAL_BASE_URL` pointing at a running local server.
5. **Stale / dead keys — NOT determinable from counts-only endpoints.** Zero quarantined means the gateway has not quarantined any key in this process lifetime; it does not prove every key is valid. Smallest fix: run the on-server `python -m app.core.key_pool_health` sweep (fingerprints only, gemini/groq/openrouter per-key live/dead/exhausted) — owed as follow-up, see Limitation.
6. **Cosmetic: `/health` static providers list is stale.** It lists `groq, cerebras, openrouter, gemini, nvidia` while the live gateway holds ten pools. Smallest fix: derive the list from the live pools or drop it.

## 3. Answer to the M1 rate-limit key question (WATCH372 §D(e))

**No separate key exists for the instant lane.** Evidence (repo code, main `f75c8ce0`):

- `Inference/app/api/instant_routes.py` (192 lines) races Groq + Gemini Flash through the shared `model_gateway` (`execute_speculative(["groq", "gemini"], …)`, then `model_gateway.stream("groq"/"gemini", …)`). It contains zero references to `API_KEY`, `key_pool` or `get_provider_keys`.
- `Inference/app/core/config.py` defines no `INSTANT_*` variable.
- The gateway builds exactly one pool per provider, shared by all consumers; there is no per-lane or per-consumer pool.

A later split therefore needs a newly provisioned key **plus** a code/config change (a dedicated bucket or a `custom-*` endpoint via `INFERENCE_CUSTOM_ENDPOINTS`), not a re-read of the pool. M1's immediate mitigation stands: slow the instant-lane poll 15 s → 90 s and file the measured request rate (WATCH372 §D(e)(1)); no key-limit raise (D(e)(3)).

## 4. Method and compliance

- Read live, public, counts-only endpoints: `/inference/health/providers`, `/inference/ready`, `/inference/health`. No authentication, no key material in any response.
- Read repo code at live main `f75c8ce0`: `Inference/app/core/config.py`, `Inference/app/core/key_pool_health.py`, `Inference/app/core/key_inventory.py`, `Inference/app/providers/gateway.py` (`_initialize_pools`, L525–564), `Inference/app/api/instant_routes.py`, `Inference/app/health.py`.
- `Inference/config/key_pool.json` was read and **not** used: it holds stale placeholder entries (e.g. `anthropic_key_1`, last-used 2026-09-15), not live data.
- No key value was read, printed, logged or stored anywhere. No secret-bearing file was opened.

## 5. Limitation (stated plainly)

- The bucket split (primary vs third-party vs fallback counts per provider) and the per-key live/dead/exhausted sweep were **not** measured this run. Both need `python -m app.core.key_inventory` / `python -m app.core.key_pool_health` executed on FRIDAY-Server; the only route is the bridge, and no bridge command was executed in this run because the bridge-client output failed an execution-risk check. The paired verifier or coordinator can re-run that on-server sweep (fingerprints/counts only) as follow-up; this evidence stands on the live gateway counts, which answer the acceptance criteria at provider granularity.
- Board flip rides the coordinator board PR (board-path blocker still open, TP12 REL-166 diagnosing); this PR carries the evidence doc only, per the P11-17 / P12-04 precedent.

## 6. Five states

- implemented: YES (audit complete, evidence filed)
- tested: YES (three live endpoints read first-hand, timestamps above; repo code read at live main `f75c8ce0`)
- merged: NO (PR owed; only Muse merges)
- deployed: N/A (no code change; evidence doc only)
- production-verified: YES (live FRIDAY-Server Inference 2.0.0 pools, observed 10:45–10:48 IST 2026-11-30)
