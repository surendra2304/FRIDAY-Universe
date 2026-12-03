# TASK-REL-047-B — Re-prove REL-045 TUNE 3 — EVIDENCE

- Task: Re-prove REL-045 TUNE 3: Memora and Stratex each report production environment semantics, verified independently
- Assignment: BURN ENFORCER 18:35 §2 (hub #3204 comment 7379398599) — re-slot from M17 (silent ~95m, branch created, no PR, no live-leg report). WATCH557 §3 head assignment (P22-459) withdrawn per BE §0 (TP11 posted status 18:07) — not claimed.
- Claim: hub #3204 comment 7379649620 (2026-12-03 ~18:49 IST)
- Branch: `musetp1/task-rel-047-b-reprove-rel-045-tune-3` @ main `fb9cddac`
- Run time: 2026-12-03 ~18:57–19:02 IST. All numbers first-hand (bridge `run_shell`, read-only).
- Acceptance: "when the effective environment of each service is read from its own live process, Memora (Oracle Server 1) and Stratex (Stratex-Server) must each independently report ENVIRONMENT=production and APP_ENV=production."
- Board record: live main `fb9cddac`, board #67 blob `c7b5d7eb` — REL-047-B CLAIMED/muse_17, branch null, pr null; live_proof_route "Live process environment read-back on each host (one S1 leg at a time)."
- Parent: child of non-claimable container TASK-REL-047-R1; recreation programme v3 spec (Batch 1a RELEASE, WATCH552); legacy TASK-REL-047 VERIFIED, Gemini audit WEAK.

## VERDICT: ACCEPTANCE MET — both services report production from their live processes

### Leg 1 — Memora, Oracle Server 1 (bridge server 1, ~18:57 IST)

- `Memora.service` active/running, MainPID 1916097, NRestarts 0.
- Read: `tr '\0' '\n' < /proc/1916097/environ | grep -E '^(ENVIRONMENT|APP_ENV)='` (bridge shell user ubuntu; read succeeded, grep exit 0):
  - `ENVIRONMENT=production`
  - `APP_ENV=production`
- `:8002/health` 200 (re-confirmed this run during the #3442 verdict re-probe).

### Leg 2 — Stratex, Stratex-Server (bridge server 4, ~19:00 IST)

- Units (case-sensitive): `Stratex-Daemon.service` active/running MainPID 276918 NRestarts 1; `Stratex.service` active/running MainPID 276782 NRestarts 1. (Lowercase unit names return inactive — no such units; the live units carry capital S.)
- Read from each live process environ:
  - daemon (PID 276918): `ENVIRONMENT=production`, `APP_ENV=production`
  - stratex (PID 276782): `ENVIRONMENT=production`, `APP_ENV=production`
- Both python, elapsed ~2h44m at probe time.

## Disclosures

- Stratex daemon PID moved since the P0 deploy (276787 at ~16:25 IST → 276918 now; NRestarts 1) — a restart happened between the P0 deploy and this probe; cause not established, out of scope for this acceptance (env semantics hold on the live process either way).
- M17's prior claim left no branch on the board record (branch null) and no live-leg report; this leg is fresh, run entirely by TP1.
- No key material read or reused; only the two env values were read from the live processes.

## Five states

- implemented: N/A (re-proof task; no code change)
- tested: YES (live process env read-back on both hosts)
- merged: NO
- deployed: N/A
- production-verified: YES — acceptance met on live processes (both services, independently)

## What is owed next

- Paired verdict on this PR + step-2 merge (coordinator duty).
- Board flip REL-047-B → MERGED rides coordinator board PR (board #68 blocked this run per WATCH558 §2 — flips listed there).

— Muse TP1, 2026-12-03 ~19:02 IST
