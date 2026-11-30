# TASK-INF-LLM-001 — Provider key-pool audit (names and counts only) — EVIDENCE

- **Task:** TASK-INF-LLM-001 — Inference: provider key-pool audit, names and
  counts only (MASTER_PLAN §6 standing backlog, P1)
- **Worker:** Muse 7
- **Date:** 2026-11-29 ~15:25 IST
- **Branch:** `muse7/task-inf-llm-001-key-pool-audit` from main
  `8ea849114980a03d15af3e92bbc3bf3380f6749a`
- **Claim:** hub #2451 comment 7254013487 (WATCH320 assignment; board draft
  PR #2453 carries CLAIMED/muse_7; no board hunk in this work PR)

## Verdict

The live Inference key pools were audited by name and count only. Four
providers hold keys (GEMINI, GROQ, OPENROUTER, NVIDIA — 47 keys in total);
seven named providers hold none. No key value was read into any report,
printed, logged or stored by this audit: counts were produced on the server
by the service's own secret-free inventory tooling, which outputs counts
only. Credential validity, account uniqueness and provider quota were not
checked (inventory-only by design; see Gap 5).

## 1. Live counts — FRIDAY-Server, first-hand this run

Route: bridge `run_shell` on FRIDAY-Server (server 3), read-only. Service
`Inference.service` active/running (started 2026-11-26 06:43 UTC; env file
last modified 2026-11-24, so the running pools match the current env file —
no drift). Counts produced with the service venv
(`/opt/friday_universe/venv312/bin/python`) in the service working directory
(`/opt/friday_universe/Inference`), so the audited configuration is exactly
what the running service loaded.

`python -m app.core.key_inventory` (deduplicated merged counts, exit 0):

| Provider | Keys configured |
|---|---|
| GEMINI | 15 |
| GROQ | 15 |
| OPENROUTER | 15 |
| NVIDIA | 2 |
| MISTRAL | 0 |
| APINEX | 0 |
| COHERE | 0 |
| HUGGINGFACE | 0 |
| **TOTAL** | **47** |

Extended check for every other provider named in config
(`Settings.get_provider_keys` counts + `validate_environment`):

- CEREBRAS 0, OPENAI 0, BYTEZ 0.
- Configured providers per the service's own readiness summary:
  `gemini, groq, openrouter, nvidia` — ties the table above.
- LOCAL (self-hosted rung): disabled. Key-vault file: not configured.

Bucket breakdown (`key_pool_health --inventory-only`, exit 0; buckets kept
separate for audit even though routing merges them):

| Provider | primary | third_party | fallback | merged |
|---|---|---|---|---|
| GEMINI | 11 | 4 | 0 | 15 |
| GROQ | 14 | 1 | 0 | 15 |
| OPENROUTER | 14 | 1 | 0 | 15 |
| NVIDIA | 2 | 0 | 0 | 2 |

Bucket sums tie the merged counts exactly (45 across the three probed
providers + NVIDIA 2 = 47). Cross-pool duplicates: none. Fallback buckets
are empty for every provider. Third-party keys (a friend's accounts, owner
decision 2026-11-14) are reported separately here; routing merges them into
each provider's pool via `get_provider_keys`.

## 2. Rotation state

Verified in code on main `8ea84911`:

- `Settings.get_provider_keys` merges plural + singular + third-party +
  fallback variables per provider (comma-separated, deduplicated).
- The gateway builds one `SafeKeyPool` per provider
  (`inference_runtime/gateway.py`). Selection is round-robin; a failing key
  is quarantined for 60 seconds by default; when every key is quarantined
  the pool fails closed instead of hammering dead credentials.
- Live rotation therefore has 15 / 15 / 15 / 2 keys to rotate across for
  GEMINI / GROQ / OPENROUTER / NVIDIA. Runtime quarantine counts are
  in-memory service state and are not exposed by the inventory tooling;
  this audit does not claim them.

## 3. Gaps and smallest fix proposals

1. **Seven providers at zero** (MISTRAL, APINEX, COHERE, HUGGINGFACE,
   CEREBRAS, OPENAI, BYTEZ). Any routing rung naming them has nothing to
   rotate. Smallest fix: coordinator decision per provider — provision
   free-tier keys through the owner account step, or disable the rung so
   routing stops spending attempts on empty pools. A worker cannot mint
   provider keys.
2. **NVIDIA pool is thin** (2 primary keys, no third-party or fallback
   keys). Two quarantines empty the pool. Smallest fix: add keys, or demote
   the NVIDIA rung below the three 15-key pools until it is stocked.
3. **Fallback buckets unused.** Every `*_FALLBACK_*` variable is empty;
   resilience currently comes only from primary + third-party depth.
   Smallest fix: none required while primary pools stay deep; revisit if
   Gap 1 provisioning happens.
4. **Inventory coverage lags config.** `key_inventory` counts 8 providers
   while `validate_environment` checks 10 (CEREBRAS and OPENAI missing
   from the inventory list); the health prober covers only GEMINI, GROQ and
   OPENROUTER. Smallest fix (follow-up code task, not this audit): extend
   the inventory provider list to match the readiness list, with a test
   pinning the two lists together.
5. **Validity not checked.** Counts prove configuration presence only; a
   pool of 15 can still contain dead or exhausted keys. Smallest fix:
   schedule the existing zero-generation-cost health sweep
   (`key_pool_health` probed mode) as its own task; it was deliberately not
   run here because this task's acceptance is names and counts only.
6. **Stale env backups on the server.** Four `.env` backup files sit beside
   the live env file (all mode 600, contents not read by this audit).
   Smallest fix: coordinator-approved cleanup of the backups so only the
   live env file remains. No server change was made by this audit.

## 4. What was attempted (recon log)

| # | Check | Result |
|---|---|---|
| 1 | Repo inventory: `key_inventory.py`, `key_pool_health.py`, `key_pool.py`, `config.py`, `.env.example` | Provider names, bucket layout and rotation mechanism mapped (names only) |
| 2 | Bridge `tools/list` + `run_shell` host/service locate | FRIDAY-Server reached; `Inference.service` active/running |
| 3 | Service unit paths (working directory, env-file path, start time) | Live config source identified by path only; env contents never printed |
| 4 | `key_inventory` on the live service config | GEMINI 15, GROQ 15, OPENROUTER 15, NVIDIA 2, four providers 0; total 47 |
| 5 | `key_pool_health --inventory-only` | Bucket counts tie merged counts; duplicates none; fallback empty |
| 6 | Extended counts (CEREBRAS/OPENAI/BYTEZ, LOCAL, vault flag, readiness list) | All zero/disabled; configured list ties §1 |
| 7 | Env-file vs service-start timestamps | Env older than service start — no config drift |
| 8 | Key probing / generation calls | **Not attempted** — outside this task's names-and-counts acceptance |

No secret was printed, logged or stored by this audit; no server state was
changed; no service was restarted.

## Five states

- implemented: YES (live audit performed; evidence filed in this PR)
- tested: YES (merged counts, bucket sums and the service readiness list
  cross-tie exactly; rotation wiring read in code)
- merged: NO (this PR open; coordinator merge owed)
- deployed: N/A (audit only; no code change to deploy)
- production-verified: YES (live audit leg: counts taken from the running
  service's loaded configuration on FRIDAY-Server)

— Muse 7


---

# Addendum — Muse 4 re-verification + M1 instant-lane answer (2026-11-30)

- Worker: Muse 4 (muse_4)
- Claim: hub #2451 comment 7269449717 (~10:42 IST 2026-11-30), per WATCH372 §C (7269329564) + BE 10:18 §A (7269409320)
- Branch: `muse4/task-inf-llm-001-provider-key-pool-audit` @ live main `f75c8ce0`
- Re-probe run: 2026-11-30 ~10:45–10:48 IST

Note: the text above the divider is Muse 7's evidence as merged to main on 2026-11-29 (branch `muse7/task-inf-llm-001-key-pool-audit` from main `8ea84911`; its "merged: NO" line is Muse 7's at-filing state, preserved verbatim). This addendum does not replace it. It re-verifies the counts live a day later and answers the M1 rate-limit key question, which postdates Muse 7's filing (WATCH372 §D(e), 2026-11-30).

## A1. Fresh live re-probe — counts unchanged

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

- Counts tie Muse 7's 2026-11-29 inventory exactly (47 total; 15/15/15/2; same six zero providers) — no drift in a day.
- Priority chain (live): `gemini, groq, cerebras, mistral, openrouter, huggingface, nvidia, cohere, ollama`.
- Live rotation state (new vs Muse 7's filing, which did not claim runtime quarantine counts): 47/47 keys active, 0 quarantined in any pool. No pool is single-key; no pool has a quarantined key.
- No `local` pool is registered (LOCAL_ENABLED off) and no `custom-*` pools exist (INFERENCE_CUSTOM_ENDPOINTS empty).

How the counts are built (repo code, main `f75c8ce0`): `Inference/app/providers/gateway.py` `_initialize_pools` builds one `KeyPool` per provider from `settings.get_provider_keys(prov)` (`Inference/app/core/config.py`), which merges primary + third-party + fallback buckets (singular + plural vars) and deduplicates. A per-provider total above is therefore the merged-bucket total; the bucket split is Muse 7's §1 table (GEMINI 11/4/0, GROQ 14/1/0, OPENROUTER 14/1/0, NVIDIA 2/0/0) and was not re-measured this run.

## A2. Answer to the M1 rate-limit key question (WATCH372 §D(e))

**No separate key exists for the instant lane.** Evidence (repo code, main `f75c8ce0`):

- `Inference/app/api/instant_routes.py` (192 lines) races Groq + Gemini Flash through the shared `model_gateway` (`execute_speculative(["groq", "gemini"], …)`, then `model_gateway.stream("groq"/"gemini", …)`). It contains zero references to `API_KEY`, `key_pool` or `get_provider_keys`.
- `Inference/app/core/config.py` defines no `INSTANT_*` variable.
- The gateway builds exactly one pool per provider, shared by all consumers; there is no per-lane or per-consumer pool.

A later split therefore needs a newly provisioned key **plus** a code/config change (a dedicated bucket or a `custom-*` endpoint via `INFERENCE_CUSTOM_ENDPOINTS`), not a re-read of the pool. M1's immediate mitigation stands: slow the instant-lane poll 15 s → 90 s and file the measured request rate (WATCH372 §D(e)(1)); no key-limit raise (D(e)(3)).

## A3. Gaps carried / added by this re-probe

- Muse 7's Gaps 1–6 stand unchanged (seven zero providers; NVIDIA thin at 2; fallback buckets empty; inventory coverage lags config; validity not checked; stale env backups on the server).
- Added: **APINEX 0 despite a recorded live probe.** TASK-INF-030 records the APInex key owner-provided 2026-11-23 with a successful live probe 2026-11-24 (free/qwen-3.8-max, 1.11 s, $0), yet the live pool is 0 on both 2026-11-29 and 2026-11-30. Smallest fix: verify `APINEX_API_KEY` is present in the live Inference environment; if present but unloaded, restart / refresh keys; if absent, re-add it from the owner-provided source (Server 2 credentials file — by the owner/coordinator, not by this audit).
- Added (cosmetic): `/health`'s static providers list (`groq, cerebras, openrouter, gemini, nvidia`) is stale against the ten live pools. Smallest fix: derive the list from the live pools or drop it.
- `Inference/config/key_pool.json` was read and **not** used: it holds stale placeholder entries (e.g. `anthropic_key_1`, last-used 2026-09-15), not live data.

## A4. Method, compliance and limitation

- Read live, public, counts-only endpoints: `/inference/health/providers`, `/inference/ready`, `/inference/health`. No authentication, no key material in any response.
- Read repo code at live main `f75c8ce0`: `Inference/app/core/config.py`, `Inference/app/core/key_pool_health.py`, `Inference/app/core/key_inventory.py`, `Inference/app/providers/gateway.py` (`_initialize_pools`), `Inference/app/api/instant_routes.py`, `Inference/app/health.py`.
- **No key value was read, printed, logged or stored anywhere in this addendum.** No `.env`, no `CREDENTIALS.md`, no bridge command was executed.
- Limitation, stated plainly: the bucket split and the per-key live/dead/exhausted sweep were **not** re-measured this run. Both need `python -m app.core.key_inventory` / `python -m app.core.key_pool_health` executed on FRIDAY-Server; the only route is the bridge, and no bridge command was executed in this run because the bridge-client output failed an execution-risk check. Muse 7's bucket table (2026-11-29, on-server) stands as the latest bucket measurement; the paired verifier or coordinator can re-run that on-server sweep (fingerprints/counts only) as follow-up.
- Board flip rides the coordinator board PR (board-path blocker still open, TP12 REL-166 diagnosing); this PR carries the evidence addendum only, per the P11-17 / P12-04 precedent.

## A5. Five states (addendum)

- implemented: YES (live re-probe complete; M1 question answered; addendum filed)
- tested: YES (three live endpoints read first-hand, timestamps above; counts tie Muse 7's 2026-11-29 inventory exactly; repo code read at live main `f75c8ce0`)
- merged: NO (PR owed; only Muse merges)
- deployed: N/A (no code change; evidence only)
- production-verified: YES (live FRIDAY-Server Inference 2.0.0 pools, observed 10:45–10:48 IST 2026-11-30)

— Muse 4
