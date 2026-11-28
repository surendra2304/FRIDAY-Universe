# TASK-REL-137 — Fleet memory audit sweep: evidence

Task: Reliability — fleet memory audit sweep, map every agent memory store (Speed Round 3).
Owner: Muse TP2. Branch: `musetp2/task-rel-137-fleet-memory-audit`.
Status: implementation complete — probe legs 1 + 2 + 3 done (all six fleet servers read live,
gaps 1–5 all closed, ADB #2 row-level connectivity live-proven via VyralX `/ready`),
map complete pending peer review.
Live-proof route: live memory stores read on the fleet (Memora DB, IntelX DB, file stores) via the
Oracle Bridge `run_shell` (read-only) on 2026-11-29 ~01:20–01:30 IST (leg 1) and ~02:20–02:25 IST (leg 2).

## Live probe results (all exit 0, bridge init 200, FRIDAY-Cloud-Engineering-Bridge v1.30.0)

| Server | Hostname (live) | Disk / | Memory stores found live |
|---|---|---|---|
| 1 — Oracle 1 (Memora, Forge, Sentinel, Cortex) | friday-universe-vnic | 97G, 52% | `/opt/friday_universe/Memora` full checkout; `Memora/data/memora.db-wal` + `memora.db-shm` present on disk (see correction below — NOT the live store); `Cortex/packages/memory`; `IntelX/intelx/memory`; `reports_and_data/memora`; `Sentinel/sentinel/memora_client.py`, `memora_event_consumer.py`, `memora_cloud_fallback.py` |
| 2 — Oracle 2 (bridge, repo, CREDENTIALS.md) | friday-universe-vnic-2 | 49G, 84% (8.1G avail) | Fleet repo checkout incl. `Memora`, `IntelX/intelx/memory`, `Sentinel` memora clients. CREDENTIALS.md present (header only, never read). Disk improved from 99% / 662M avail at REL-132 start (2026-11-28 20:09 IST) — see gap note. |
| 3 — FRIDAY-Server (FRIDAY + Voice + Inference) | friday-server | 58G, 32% | Full repo checkout incl. `Memora/data/memora.db-wal` + `memora.db-shm` on disk (see correction below) |
| 4 — Stratex-Server (Stratex + daemon) | stratex-server | 58G, 53% | Full repo checkout incl. `Memora/data/memora.db-wal` + `memora.db-shm` on disk (see correction below) |
| 5 — VyralX-Server (VyralX alone) | ip-172-26-12-48 | 58G, 36% | `VyralX` only (+ `VyralX-backup-pre-vyr061-20261125`); `mesh/memory_fabric.py`. No Memora checkout. |
| 6 — IntelX-Server (IntelX + Futuris) | ip-172-26-4-138 | 58G, 13% | `IntelX`, `Futuris`, `IntelX-backup-20261128-int063`, `data`, `mesh/memory_fabric.py`; `IntelX/intelx/memory` module; `Futuris` memora event consumer tests. |

## Probe leg 2 — gap closure (2026-11-29 ~02:20–02:25 IST, all exit 0, bridge init 200)

- Gap 1: `Memora/config/` on server 1 holds exactly two files. `memory_scopes.json` declares
  three scopes, not tiers: agent (private, infinite retention), group (restricted, 30d),
  universal (public, infinite). `retrieval_config.json` declares retrieval methods only:
  dense_vector 0.6, bm25 0.3, graph_walk 0.1; ranking salience 0.4 / recency 0.3 / importance 0.3.
  No backend/tier/engine/dialect/provider string exists in either file (grep, zero hits). The
  three tiers are logical (episodic / semantic / procedural per README); the durable backing for
  all of them is one store — Oracle ADB #1 (see gap 5 live proof). Oracle references in Memora
  source (non-test): `apps/api/main.py`, `apps/api/routers/health.py`, `v1_memories.py`,
  `v1_task.py`, `v1_events.py`, migrations, `scripts/verify_all_agents_storage.py`,
  `scripts/memora_export.py`, `scripts/memora_restore.py`.
- Gap 1 (S1 `Memora/data/` detail): NO `memora.db` file exists. Only husks remain:
  `memora.db-shm` 32768 bytes + `memora.db-wal` 0 bytes, both dated Oct 23 12:58, plus a 0-byte
  `alembic-upgrade.lock` (Nov 17). The SQLite artefacts are stale (5+ weeks) and file-less —
  the legacy store is dead on disk, not merely superseded.
- Gap 2: server 2 has NO `Memora/data/` directory at all — no WAL/SHM artefacts on S2.
  S2 disk unchanged since leg 1: 84% / 8.1G avail (`/dev/sda1` 49G, 41G used).
- Gap 3: server-6 `data/` contains only an empty `storage/` dir (8.0K total). `IntelX/data/`
  contains `artifacts/`, `raw/`, `watches/`. `Futuris/data/` contains only `storage/`.
  `IntelX/intelx/memory/` = `README.md`, `__init__.py`, `artifacts.py`, `entities.py`,
  `normalize.py` (IntelX 14M, Futuris 118M). No `.db` / `.sqlite*` file exists anywhere under
  `Futuris/data` or `IntelX` (maxdepth-2 find, zero hits) — IntelX/Futuris research persistence
  is NOT a local SQLite file; it is the code module + near-empty dirs + cloud stores.
- Gap 4: server-5 `VyralX/` (6.7G) inventoried: `app/`, `data/`, `media/`, `renders/`,
  `scripts/`, `tests/`, `docs/`, `Dockerfile`, `docker-compose.yml`, `pyproject.toml`,
  `requirements.lock`, `info_A.json`, `info_hx.json`, `light_result_r1/r2.txt`.
  `VyralX/data/` = `audience_learning_state.json`, `autonomous_run_manifest.json`, `bgm/`,
  `credentials/` (dir name only — never read), `exports/`, `fonts/`,
  `published_shorts_manifest.json`, `rejected_sources.json`, `remix_provenance.jsonl`,
  `remix_review_queue.jsonl`.
- Gap 5: LIVE — Memora `/health` on server 1 port 8002 (observed 2026-11-28T20:53:08Z):
  `status ok`, `database_backend: oracle`, `database_durable: true`,
  `database_durability: shared_durable`, `event_store: oracle_database` (durable),
  `vector_store: oracle_23ai_native_vector` available, dimension 384, table
  `memora_vector_store`; `memory_store: SELECT 1 succeeded`; `event_store: oracle backend`.
  Sibling services live on S1 the same minute: Inference :8001 healthy (19 specialist agents),
  Forge :8006 ok (`database_connected: true`), Sentinel :8008 ok (audit chain valid),
  Cortex :8009 healthy, gateway :8765 healthy (43 tools). VyralX `/health` on server 5 port
  8010: `status ok`, `service vyralx` v0.2.0 — liveness only, no DB claim, so ADB #2
  row-level connectivity remains UNPROBED (needs a bounded live-read ruling from Muse).
- Incidental (out of scope, for Muse): server 1 has several FAILED one-shot units —
  `friday-deploy-watchdog-report.service`, `friday-forge-reverification-wf006.service`,
  `friday-voice-drill8.service`, `friday-wf015-*` (4 units). Cortex + Forge services are
  active/running. No Memora systemd unit exists; Memora serves on :8002 directly.

## Probe leg 3 — ADB #2 bounded read-only probe (2026-11-29 ~04:23–04:35 IST / 2026-11-28T22:53–23:05Z, all exit 0, bridge init 200)
Authority: WATCH288 §D.4 (hub #2045, ~03:00 IST) — TP2 may run a bounded read-only probe
of ADB #2 through the live service's own connection path (service-side; no credential
handling, no writes). If the service path cannot reach ADB #2, file that as the finding.

- Memora path tested first, and it CANNOT reach ADB #2 (finding filed per the ruling):
  Memora `/health` re-confirmed live 2026-11-28T22:53:00Z (S1:8002, `status ok`,
  `database_backend: oracle`, `SELECT 1 succeeded`, `oracle_23ai_native_vector`
  384-dim, table `memora_vector_store`) — ADB #1 only, no ADB #2 field. Memora config
  grep for `second|adb_2|adb2|database_2|vyralx`: zero hits. Memora's only VyralX
  references are identity bootstrap (`VYRALX_API_KEY` env name, `register_vyralx_identity`
  in `apps/api/main.py:182-189`) and `vyralx.*` event types (`v1_events.py`) — VyralX
  events are stored in ADB #1, not in a second database. Memora has no second DB connection.
- VyralX service path (the actual ADB #2 consumer): VyralX app live on S5 :8010
  (`uvicorn app.main:app`, PID 47853, up since Nov 26 12:24; only :8010 listens).
  `/health` is liveness-only as in leg 2; `/vyralx/performance/report` 404s (that router is
  not mounted in `app.main`); the DB-backed API routes require an API key (never used).
  The unauthenticated DB-checking endpoint is `/ready` (`app/main.py:147-186`: runs
  `select(1)` on the app engine + `media_warehouse_status()`).
- LIVE — VyralX `/ready` on S5:8010, HTTP 200 in 4.5s, 2026-11-28T22:53:17Z+:
  `status: ready`, `database: connected`, `database_backend: oracle`,
  `media_database: {configured: true, backend: oracle, connected: true,
  tables_found: [media_files]}`, `ffmpeg: true`, `worker: not_required`.
  Row-level connectivity to BOTH VyralX Oracle databases is proven through the service's
  own connection path: app DB `SELECT 1` executed by the service engine, media DB connected
  with the `media_files` table found.
- Design (VyralX `app/media_store.py:3-12` docstring): "VyralX uses two Oracle databases on
  purpose: the FRIDAY Universe database holds *application* state (projects, sources, assets,
  render jobs, publish jobs, metrics) under the `VYRALX` user; the VyralX media database holds
  *media* state ... under the `VYRALX_MEDIA` user." Media DB service (from the service's own
  masked receipt — password masked `***` by the service itself, no credential value read,
  printed or stored by TP2): host `adb.ap-hyderabad-1.oraclecloud.com`,
  service `g7e6177242670c3_fridayvyralx_medium.adb.oraclecloud.com` — this is ADB #2.
  `database.py:93-109` `verify_database_connection()` runs `SELECT 1 FROM DUAL` on Oracle.

## Map (draft, verified legs)

### 1. Memora — three-section (three-tier) memory
Source: `Memora/README.md` (repo): "multi-tier episodic / semantic / procedural memory retention",
URI-partitioned namespaces (`memora://<agent>/private`), 5-dimension RBAC, hybrid vector/graph recall.
- Tier 1 episodic, tier 2 semantic, tier 3 procedural (names per README). Leg 2 proves the
  tiers are logical only: no per-tier backing is declared anywhere in `Memora/config`, and
  the live Memora `/health` reports ONE durable store — Oracle ADB #1, `database_backend:
  oracle`, `shared_durable`, with `oracle_23ai_native_vector` (384-dim, table
  `memora_vector_store`) as the vector backend. All three tiers live in ADB #1.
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
  event-consumer tests, `mesh/memory_fabric.py` shared with server 5. Leg 2: server-6 `data/`
  holds only an empty `storage/` dir; `IntelX/data/` = artifacts/raw/watches; `Futuris/data/` =
  storage only; zero `.db`/`.sqlite` files under IntelX/Futuris data dirs. Research persistence
  is the code module + near-empty dirs + cloud stores, not a local DB file.
- Cloud store per fleet record: Oracle Autonomous Database #2 is VyralX's data store; VyralX
  service is live on server 5 (:8010 `/health` ok, v0.2.0). Leg 3 CLOSED the ADB #2 gap:
  VyralX `/ready` (HTTP 200, 2026-11-28T22:53Z) reports `status: ready`,
  `database: connected`, `database_backend: oracle`, media DB `connected: true` with table
  `media_files` found; media DB service `g7e6177242670c3_fridayvyralx_medium` on
  `adb.ap-hyderabad-1.oraclecloud.com`. Caveat: `/ready` names the app-DB backend only as
  `oracle` (no service name), so the app DB's ADB identity is not directly proven — only
  the media DB is positively identified as ADB #2; both engines are live-connected.

### 3. Per-agent file stores
- FRIDAY (server 3): full repo checkout; FRIDAY-side memory is the Memora SQLite copy above plus
  `FRIDAY/` agent dir (contents not inventoried this leg).
- Stratex (server 4): full repo checkout; research results live in Oracle MySQL HeatWave database
  "FRIDAY Stratex Research" (cloud, per fleet record), not on-server.
- VyralX (server 5): `VyralX/` agent dir inventoried leg 2 (6.7G; `app/`, `data/`, `media/`,
  `renders/`, `scripts/`, `tests/`, `docs/`); `VyralX/data/` holds learning-state + manifest
  JSONs, `bgm/`, `exports/`, `fonts/`, remix provenance/review queues. Data store is Oracle
  ADB #2 (cloud); leg 3 proved both VyralX Oracle engines live-connected via `/ready`.
- Memora diary/notes: `Memora/diary`, `Memora/diary.md`, `Memora/MEMORA_DIARY.md` (server 1).

## Gaps (named, with owners)
1. CLOSED leg 2 — Memora tiers are logical only; single durable backing is Oracle ADB #1
   (`database_backend: oracle`, `shared_durable`, `oracle_23ai_native_vector` 384-dim).
   Config files declare scopes + retrieval methods, no per-tier backend. S1 `Memora/data/`
   holds only stale Oct-23 WAL/SHM husks, no `memora.db` file.
2. CLOSED leg 2 — server 2 has no `Memora/data/` directory; no SQLite artefacts on S2.
3. CLOSED leg 2 — server-6 `data/` = empty `storage/`; `IntelX/data/` = artifacts/raw/watches;
   `Futuris/data/` = storage only; no `.db`/`.sqlite` files under IntelX/Futuris data dirs.
4. CLOSED leg 2 — server-5 `VyralX/` inventoried (6.7G; app/data/media/renders/scripts/tests/
   docs; data/ manifests + state JSONs + remix queues).
5. CLOSED leg 3 — ADB #1 closed leg 2 by live Memora `/health` (S1:8002):
   `database_backend: oracle`, `SELECT 1 succeeded`, `oracle_23ai_native_vector`
   available. ADB #2 CLOSED leg 3 under WATCH288 §D.4 approval (bounded read-only probe,
   service-side, no credential handling, no writes): Memora's path provably cannot reach
   ADB #2 (no second DB in Memora config; VyralX refs are identity/events only), so the
   probe ran through the VyralX service's own connection path — VyralX `/ready` (S5:8010,
   HTTP 200, 2026-11-28T22:53Z): `status: ready`, app DB `connected` / `oracle` (SELECT 1
   by the service engine), media DB `connected: true`, backend `oracle`, table
   `media_files` found, service `g7e6177242670c3_fridayvyralx_medium`. No credential value
   was read, printed or stored (service masks it `***` in its own receipt).
6. S2 disk recovered 99% → 84% (8.1G avail) since REL-132 start — cause of the freeing is
   unverified (M7 completed REL-132 via PR #2402; guard PR merged or cleanup ran).
   Owner: Muse (coordinator) to confirm; TP2 notes it only.

## Five states
- implemented: YES — probe legs 1 + 2 + 3 done (6/6 servers live), map complete, gaps 1–5
  all closed; ADB #2 row-level connectivity live-proven via the VyralX service's own path.
- tested: NO — no test run; evidence file itself is the audit artefact, peer review pending.
- merged: NO — no PR yet (PR to open this run, board flip rides it).
- deployed: N/A — evidence-only file, no service change.
- production-verified: NO — map complete but unverified until a peer verifies the PR.
