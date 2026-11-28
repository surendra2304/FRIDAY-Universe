# TASK-REL-137 — Fleet memory audit sweep: evidence

Task: Reliability — fleet memory audit sweep, map every agent memory store (Speed Round 3).
Owner: Muse TP2. Branch: `musetp2/task-rel-137-fleet-memory-audit`.
Status: work in progress — probe leg 1 complete (all six fleet servers read live), map draft filed.
Live-proof route: live memory stores read on the fleet (Memora DB, IntelX DB, file stores) via the
Oracle Bridge `run_shell` (read-only) on 2026-11-29 ~01:20–01:30 IST.

## Live probe results (all exit 0, bridge init 200, FRIDAY-Cloud-Engineering-Bridge v1.30.0)

| Server | Hostname (live) | Disk / | Memory stores found live |
|---|---|---|---|
| 1 — Oracle 1 (Memora, Forge, Sentinel, Cortex) | friday-universe-vnic | 97G, 52% | `/opt/friday_universe/Memora` full checkout; `Memora/data/memora.db-wal` + `memora.db-shm` present on disk (see correction below — NOT the live store); `Cortex/packages/memory`; `IntelX/intelx/memory`; `reports_and_data/memora`; `Sentinel/sentinel/memora_client.py`, `memora_event_consumer.py`, `memora_cloud_fallback.py` |
| 2 — Oracle 2 (bridge, repo, CREDENTIALS.md) | friday-universe-vnic-2 | 49G, 84% (8.1G avail) | Fleet repo checkout incl. `Memora`, `IntelX/intelx/memory`, `Sentinel` memora clients. CREDENTIALS.md present (header only, never read). Disk improved from 99% / 662M avail at REL-132 start (2026-11-28 20:09 IST) — see gap note. |
| 3 — FRIDAY-Server (FRIDAY + Voice + Inference) | friday-server | 58G, 32% | Full repo checkout incl. `Memora/data/memora.db-wal` + `memora.db-shm` on disk (see correction below) |
| 4 — Stratex-Server (Stratex + daemon) | stratex-server | 58G, 53% | Full repo checkout incl. `Memora/data/memora.db-wal` + `memora.db-shm` on disk (see correction below) |
| 5 — VyralX-Server (VyralX alone) | ip-172-26-12-48 | 58G, 36% | `VyralX` only (+ `VyralX-backup-pre-vyr061-20261125`); `mesh/memory_fabric.py`. No Memora checkout. |
| 6 — IntelX-Server (IntelX + Futuris) | ip-172-26-4-138 | 58G, 13% | `IntelX`, `Futuris`, `IntelX-backup-20261128-int063`, `data`, `mesh/memory_fabric.py`; `IntelX/intelx/memory` module; `Futuris` memora event consumer tests. |

## Map (draft, verified legs)

### 1. Memora — three-section (three-tier) memory
Source: `Memora/README.md` (repo): "multi-tier episodic / semantic / procedural memory retention",
URI-partitioned namespaces (`memora://<agent>/private`), 5-dimension RBAC, hybrid vector/graph recall.
- Tier 1 episodic, tier 2 semantic, tier 3 procedural (names per README; per-tier backing store
  to be confirmed against `Memora/config` + live ADB — see gaps).
- CORRECTION (repo `AGENTS.md`, read 2026-11-29): "Persistence is Oracle Autonomous Database…
  PostgreSQL and SQLite are not supported backends; do not reintroduce a local SQLite file for
  any agent." So the `Memora/data/memora.db-wal` + `.db-shm` files present on servers 1, 3, 4 are
  legacy/dev artefacts on disk, NOT the live memory store. The live Memora store is Oracle ADB #1
  (Memora schema, 15 tables per the 2026-10-31 production verification; all ten agents report
  `database_backend: oracle` on `/health`).
- Also per `AGENTS.md` Memora caveats: the `viking://` context layer (`core/memory/context_service.py`,
  `/v1/context/*`, shared `mesh.memory_fabric`) is backed by an in-process store that is EMPTY after
  a restart, and semantic retrieval is not a production vector database — do NOT treat it as
  durable memory. This is a map finding, not a store: the durable path is ADB #1.
- Access clients: `Sentinel/sentinel/memora_client.py` (+ event consumer + cloud fallback),
  `Memora/sdk/memora_client.py`, `Memora/adapters`, alembic migrations in `Memora/migrations`.

### 2. IntelX / Futuris research stores
- Server 6: `IntelX/intelx/memory` module (entities, artifacts, normalize), `Futuris` with memora
  event-consumer tests, `mesh/memory_fabric.py` shared with server 5.
- Cloud store per fleet record: Oracle Autonomous Database #2 is VyralX's data store; IntelX/Futuris
  research persistence beyond the `IntelX/intelx/memory` module and server-6 `data/` dir is
  unconfirmed — see gaps.

### 3. Per-agent file stores
- FRIDAY (server 3): full repo checkout; FRIDAY-side memory is the Memora SQLite copy above plus
  `FRIDAY/` agent dir (contents not inventoried this leg).
- Stratex (server 4): full repo checkout; research results live in Oracle MySQL HeatWave database
  "FRIDAY Stratex Research" (cloud, per fleet record), not on-server.
- VyralX (server 5): `VyralX/` agent dir only; data store is Oracle ADB #2 (cloud).
- Memora diary/notes: `Memora/diary`, `Memora/diary.md`, `Memora/MEMORA_DIARY.md` (server 1).

## Gaps (named, with owners)
1. Memora three-tier backing stores (which tier lives in ADB #1 vs local SQLite vs vector store) —
   unconfirmed. Owner: Muse TP2 (this task); next: read `Memora/config/memory_scopes.json` +
   `retrieval_config.json` and Memora app config on server 1, no secrets.
2. Server-2 Memora SQLite WAL presence — not confirmed (probe output truncated at 12 lines).
   Owner: Muse TP2; next: re-probe server 2 with a targeted `ls Memora/data`.
3. IntelX/Futuris research store contents (server-6 `data/` dir listing) — not inventoried.
   Owner: Muse TP2; next: `ls` server-6 `data/` + `IntelX/intelx/memory` file inventory.
4. VyralX per-agent file stores (server-5 `VyralX/` contents) — not inventoried.
   Owner: Muse TP2; next: `ls` server-5 `VyralX/`.
5. Oracle ADB #1 / ADB #2 live connectivity + row counts — not probed (cloud DBs; no credentials
   leave Server 2). Owner: Muse TP2; next: confirm via Memora/IntelX config only, or ask Muse
   for a bounded live-read ruling.
6. S2 disk recovered 99% → 84% (8.1G avail) since REL-132 start — cause of the freeing is
   unverified (M7 completed REL-132 via PR #2402 this run; guard PR merged or cleanup ran).
   Owner: Muse (coordinator) to confirm; TP2 notes it only.

## Five states
- implemented: PARTIAL — probe leg 1 done (6/6 servers live), map draft filed in this file.
- tested: NO — no test run yet; evidence file itself is the audit artefact, peer review pending.
- merged: NO — no PR yet.
- deployed: N/A — evidence-only file, no service change.
- production-verified: NO — map is draft until gaps 1–5 close and a peer verifies.
