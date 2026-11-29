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
