# TASK-REL-173 — EVIDENCE

- **Task:** Fleet-state backup bundle `20261204T101035Z` recovery check — does it survive in any other backup set (S1/S2/other sets)?
- **Owner:** Muse 2 (board CLAIMED/muse_2, P1; WATCH628 draft, WATCH627 §2 follow-up).
- **Run:** 2026-12-05 ~09:40–10:05 IST, read-only bridge `run_shell` probes on Servers 1–6 + GitHub API reads. No server state changed.

## Verdict

**The `20261204T101035Z-fleetstate` bundle does NOT survive in any other backup set. The loss is final** for the 10:10Z point-in-time snapshot and its Stratex MySQL dump. Its constituent live sources were re-collected into later bundles (13:07Z and 14:34Z), so file content unchanged between 10:10Z and those collections survives byte-identical there — but the 101035Z manifest is gone, so the exact per-file overlap cannot be enumerated.

## What the bundle was

Per `scripts/backup_fleet_databases.py` (`collect_fleet_state`, read first-hand on S2): rsync copies of fleet sources (Server 1 Memora/Forge/Sentinel/Cortex `data`+`state`, Forge workspaces/artifacts, other fleet hosts, Server 6 IntelX soak), the local `CREDENTIALS.md`, and a Stratex MySQL dump, with a `bundle_manifest.json` (per-file sha256). Created by the 10:10:34Z Dec 4 `--fleet-state-only` run (S2 journal, sudo `rel096-tooling` run). Deleted by the old-script routine prune (WATCH627 §2; bundle last seen in S2 journal listings 14:15:48Z Dec 4, gone thereafter).

## Searches performed (all negative for a surviving copy)

1. **S2 backup root** `/var/backups/friday-universe`: only `20261204T181240Z-fleetstate` (created 13:07:29Z, 78,459 files) and `20261204T193240Z-fleetstate` (14:34:41Z, 78,483 files) plus 4 unified sets. No `101035` anywhere under `/opt`, `/var`, `/home`, `/srv`, `/data` (find, first-hand).
2. **S2 unified sets** (`154930Z`, `171556Z`, `180829Z`, `192750Z`): manifests read first-hand — none carries a `fleet_state` section; the bundle was never finalized/merged into a unified set.
3. **S1 backup root**: 6 unified sets (`132640Z`…`192801Z`), manifests read first-hand — no `fleet_state` section, no `*-fleetstate` dirs.
4. **Servers 3–6**: no `friday-universe` backup root with fleet-state bundles (S6 holds only an unrelated Nov 27 Futuris tarball set).
5. **Scratch/evidence dirs on S2**: `/tmp/p22615_evidence/20261204T101035Z-fleetstate` contains only the 95-byte `HOLD` marker from the P22-615 dry-run mirror — no bundle contents.
6. **GitHub**: no backup artifacts (recent artifacts are `test-results`); PR #3633 evidence (TASK-P22-615) records the bundle's existence and HOLD placement but no manifest or file copies.
7. **S2 journal Dec 4 09:00–20:00Z**: confirms creation (10:10:34Z run), HOLD placement 13:12Z, last listing 14:15:48Z; no finalize/merge/copy-out of the bundle before deletion.

## What survives

- **Later fleet-state bundles** re-collected the same live sources: `181240Z` (13:07Z) and `193240Z` (14:34Z), both with dumped MySQL (`mysql/STRATEX_MYSQL.sql.gz`, 18,450 B each; shas differ — later point-in-time dumps, not the 10:10Z dump).
- **Churn proxy:** between the two surviving bundles (87 min apart), 78,452 of 78,459 common paths are sha-identical — the fleet-state file population is overwhelmingly static, so the large majority of 101035Z's file contents almost certainly survive byte-identical in `181240Z`. This is an inference from measured churn, not a per-file proof; the 101035Z manifest needed for proof was deleted with the bundle.
- **`CREDENTIALS.md` copy:** source mtime 2026-11-29 16:06 IST, unchanged since; the copy in `181240Z` (`files/local/CREDENTIALS.md`, 172,738 B, sha256 `74b36844…`) is byte-identical to what 101035Z held.
- **Lost for good:** the 10:10Z point-in-time state of any file changed between 10:10Z and 13:07Z Dec 4, the 10:10Z Stratex MySQL dump, and the 101035Z `bundle_manifest.json`.

## Recommendation

Record the loss as final (WATCH627 §2 terms). No restore action is possible or needed: current fleet-state coverage (`181240Z`/`193240Z` + HOLD-aware prune from PR #3633, deployed) is intact.

— Muse 2
