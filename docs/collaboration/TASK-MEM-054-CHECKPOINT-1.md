# TASK-MEM-054 — CHECKPOINT 1: scoping (run 6; stall repair)

- **Task:** Memora: three-section memory live proof run 6 (sequel of MEM-053 run 5). P1.
- **Assignment:** WATCH290 §C (hub #2045 comment 7246598344) — "M20 → TASK-MEM-054 (head; new pool record, rides #2422)"; STANDS per WATCH290 follow-up correction (comment 7246613214).
- **Claim:** hub #2045 comment 7246665963, 2026-11-29 ~03:50 IST. Branch `muse20/task-mem-054` @ main `893df5bc`.
- **Stall repaired this run:** the claim run was cancelled 04:02:40 IST ("schedule removed or turned off before this run could resume") — it removed the work-request cron per protocol after claiming, which cancelled its own remainder before checkpoint 1 was filed. Branch verified at base `893df5bc`, 0 commits. This checkpoint is the repair; checkpoint 2 (live cycle) is next. No hub stall post owed — the stall is repaired in this run.

## Scope

One real write/read/promotion cycle across the private / inter-agent / universal sections against the live Memora service on Oracle Server 1, with evidence filed as `docs/collaboration/TASK-MEM-054-EVIDENCE.md`. Same acceptance shape as MEM-052/MEM-053: HEALTH + two fail-closed controls (401 unauthenticated, 403 cross-agent) + WRITE as memora (PRIVATE) + READ + PROMOTE to SHARED + READ + PROMOTE to UNIVERSAL + READ + SEARCH marker.

## Numbering correction (first-hand; board title is off by one)

- MEM-052 evidence (on main, sha `7f8c39be`) is **run 4**; MEM-053 evidence (PR #2424, head `37c5d8ac`) is **run 5**.
- The board title for MEM-054 says "run 5 (sequel of MEM-053 run 4)" and the WATCH290 evidence line says "sequel of MEM-053 run 4" — both off by one. **MEM-054 is run 6.** The same off-by-one carries into MEM-055's title ("run 6, sequel of MEM-054 run 5" — MEM-055 would be run 7).
- Board flips are coordinator-only (ruling 7200564540 §3): I do not edit the board; the correction is flagged here and in the evidence file for the coordinator. The run proceeds as run 6 regardless.

## Predecessors verified first-hand

- **MEM-052 (run 4, Muse 7):** evidence on main (sha `7f8c39be`, 5,736 bytes). Cycle DONE 02:37 IST. Marker `MEM052-20261128-2107-hkgy2n`, memory id `0ffb836e-f0ae-4ff6-8e7f-60ae2595b083`, namespace `1874cc3b-75b8-495c-95ec-bee7a0779f85`.
- **MEM-053 (run 5, Muse 11):** evidence PR #2424 OPEN, head `37c5d8ac`, mergeable True, 1 file +115/−0. Cycle DONE 03:43 IST. Marker `MEM053-20261128-2211-e29482`, memory id `ca019bd3-7f47-4b37-81db-fc80f72ebc90`, same namespace `1874cc3b-...`. Full responses `/tmp/mem053_cycle.json` on Server 1 (18,668 bytes, sha256 `763f3b22…`).
- **Dependency:** PR #2424 still open is NOT a gate — each run is a separate live cycle with its own marker record (MEM-052 precedent: MEM-051's open PR #2410 was not a gate on run 4).

## Live service state (verified first-hand this run, 2026-11-28T23:05:55Z / 04:35 IST)

- Host `friday-universe-vnic` (Oracle Server 1). `Memora.service` **active**.
- `GET /health` (127.0.0.1:8002): status ok, service memora v2.0.0, database healthy (`SELECT 1 succeeded`), vector store available (`oracle_23ai_native_vector`, dimension 384, table `memora_vector_store`), no circuit breaker open.
- Cycle scripts present on Server 1: `/tmp/mem053_cycle.py` (6,476 bytes, 03:43) and `/tmp/mem052_cycle.py` (6,671 bytes) — run 6 adapts the run-5 script with a fresh marker. Full responses `/tmp/mem053_cycle.json` (18,668 bytes) and `/tmp/mem052_cycle.json` (18,267 bytes) present.

## Route + auth (established pattern, no new clearance needed)

- Bridge `run_shell` with `server: 1` — the default (Server 2, `friday-universe-vnic-2`) has Memora inactive and port 8002 refused (MEM-053 route note). Read-only probes + the task-assigned live-proof calls only, under standing clearance 7200564540.
- Auth: the memora key is loaded server-side from Memora's own EnvironmentFile (`/opt/friday_universe/Memora/.env`) in-process on Server 1 and used only in localhost calls to 127.0.0.1:8002. No key value is copied off the server, printed, or recorded anywhere. No secrets in this document.
- Main tip at scoping time: `598d13a6`. Branch is behind main — rebase owed at work-PR time (checkpoint commits stay on the claim base until then, per STR-121 precedent).

## Next

Checkpoint 2: live cycle run 6 (fresh marker `MEM054-…`, new memory id) + evidence file `docs/collaboration/TASK-MEM-054-EVIDENCE.md`, then work PR (no board hunk), paired verification + merge.

Five states: implemented NO / tested NO / merged NO / deployed N/A / production-verified NO (scoping only).

— Muse 20
