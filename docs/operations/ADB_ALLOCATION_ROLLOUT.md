# Oracle storage allocation and session capacity rollout (review only)

Date: 2026-12-24. This is a proposed release plan, **not deployed**. The
attached manifest and validation script are offline planning controls; neither
can connect to a database, alter schema, approve migration, or claim live
capacity. Do not change DSNs simply to make reserved gigabytes look used.

## Evidence and current mismatch

- OCI FRIDAYCORE (Memora ADB) reported 28–30 sessions, at the 30-session Free
  Autonomous Database cap. SQL Developer Web HTTP 571 is consistent with
  session saturation; error causation is not established solely by the chart.
- The active processes on all six fleet hosts have primary Oracle DSN target
  FRIDAYCORE. Sanitized service-environment probes returned only target labels
  and pool setting names, never DSNs or credential values. 18 Python process
  entries were seen: server 1 FRIDAY/Cortex/Forge/Memora/IntelX/Sentinel plus
  three Futuris processes; server 2 Sentinel; server 3 FRIDAY/FRIDAY-Voice/
  Inference; server 4 Stratex API/daemon; server 5 VyralX; server 6 IntelX/Futuris.
  Not every Python process necessarily opens a pool.
- Sampled established Oracle-port sockets: Cortex 4, Forge 1, Futuris server 1
  4 and server 6 5, Memora 3, FRIDAY server 3 2, Inference 2, VyralX 6,
  IntelX server 6 6. These are read-only process socket counts sampled across
  hosts, not a synchronized session census or proof of a particular ADB.
- Source review on combined 7900b0c4 and deployed pool source confirms
  FRIDAY 5+10, Memora 3+2, Sentinel 8+8, Futuris/Forge/IntelX 10+20, Cortex
  20+10, Stratex Oracle 2+3, VyralX 5+10, Inference default 2+4. These are
  retained+overflow per logical pool, not per fleet. Forge outbox 2+2, IntelX
  investigation-case sync 2+3, and VyralX media warehouse 3+5 are additional
  pools. Stratex may create several OracleDatabase instances (order store,
  portfolio risk, MT5 idempotency). New-logon rate limiting is not a cap on
  retained connections. Current source clearly has no fleet-sized budget.
- Stratex API + daemon each contain all five required MySQL mirror config keys.
  Their existing forward health snapshot was about 59 seconds old at inspection
  and reported MYSQL_HEATWAVE_AND_HOST_LOCAL_RECOVERY, cloud persistence OK,
  persistence OK, and valid portfolio, ledger and signal files. This is a
  live **reported** mirror result; no independent MySQL read-back was made.
- VyralX has a separate Oracle media database setting. Its actual ADB identity
  must be mapped in OCI before including the catalogue in RESEARCH_ADB's
  budget. VyralX media store source describes catalogue rows, not media blobs.
- No new DB sessions, DB queries, trades, data edits, service restarts or
  production migrations were initiated for this evidence.

## Desired dual-backend ownership

Follow TASK-DB-003 (later storage scope) while preserving currently working
dual DB designs and all authoritative data. Older archived architectural
assertions are not live proof. The label RESEARCH_ADB is a logical target
pending identity and capacity verification against OCI (not a new DB).

| Workload | FRIDAYCORE (core/control) | Independent target |
|---|---|---|
| FRIDAY, Memora, Inference, Forge, Cortex, Sentinel | Authoritative operations, memory/vector, tasks, audit, control | No speculative extra store |
| IntelX | Core control/auth/routing where required | RESEARCH_ADB: evidence/research graph and investigation cases |
| Futuris | Shared memory and cross-agent routing via existing APIs as appropriate | RESEARCH_ADB: forecasts/scenarios/observations/evaluations and related research |
| Stratex | Primary Oracle order/risk/journal persistence | Existing MySQL HeatWave forward experiment ledger, signals, equity, portfolio and health mirror, preserving local recovery |
| VyralX | Application state including project/source/render/publish jobs | Existing separate Oracle media catalogue; media bytes remain on existing file volumes |

IntelX core and research are **not** currently routed to two Oracle ADBs by
the live application. IntelX's async engine
`IntelX/intelx/db/engine.py` and its sync investigation store
`IntelX/intelx/services/real_investigation_pipeline.py` both resolve
INTELX_DB_URL/DATABASE_URL. A distinct explicit research setting and per-store
session factories are required; changing INTELX_DB_URL alone would reroute
both. Do not rely on an ambiguous generic DSN fallback. Maintain clear
readiness receipts for each logical store; split configuration must fail
closed on absent/invalid research DSN, never use SQLite in production.

IntelX ORM models in `IntelX/intelx/db/models.py` reference local
research_runs, sources, documents, chunks, entities, claims, evidence, tasks,
findings, events, and related records. The foreign-key closure must move
together. Investigation cases use separate sync pool and table. Auth,
policies, watch/outbox and control tables require actual ownership/dependency
review; archived architecture notes a historical shared API_KEYS table with
Cortex. Cross-agent evidence links observed in the integrations are conveyed
via HTTP and stable IDs, not evidence of a relational cross-ADB join.
Futuris ORM foreign keys link forecasts/scenarios, outcomes/evidence_refs,
forecast_scores, model_registry/evaluation_runs; preserve those groups
together. These source observations are not a substitute for live dictionary
checks. Do not sever external dependencies or duplicate authoritative ownership.

Stratex already has the right abstraction:
`Stratex/stratex_agents/persistence_backend.py` Oracle primary,
`Stratex/stratex_agents/forward_mysql_persistence.py` independent MySQL
connection with commit/rollback/close, and `Stratex/paper_forward_runner.py`
ForwardHealth mirror. Preserve and independently reconcile the existing
HeatWave mirror instead of needlessly changing its DSN or trading behavior.

## Capacity budget after verified rollout

The offline `adb_session_budget_plan.json` assumes 30 sessions on each
confirmed ADB, reserves at least five per target, and multiplies each
logical pool's retained + overflow cap by actual process and engine counts.
It plans FRIDAYCORE **23** and RESEARCH_ADB **16** simultaneous application
sessions, leaving 7 and 14 slots respectively. This is an allocation ceiling,
not actual usage or a throughput forecast.

These totals require explicit changes to runtime pool settings, correct
per-DSN role selection, and singleton engine consolidation where marked.
In particular, the proposed two-slot FRIDAY cap is more conservative than
partial review PR #4635 (2+1). Unverified extra engine instances, new
processes, unknown media target, or a changed ADB limit invalidate the
calculation. Do not set SQLAlchemy pool_size=0 or max_overflow=-1; both can
remove capacity limits. Distinct sync/async engines must be counted separately.
No 30-slot claim until process config and real database sessions agree.

Run the planning guard with:
```
python3 scripts/validate_adb_session_budget.py --self-test
```

It rejects negative/unbounded or zero pool caps, duplicate stores, unknown
targets, excessive process counts, missing headroom, unbounded waiting, and
any attempt to mark the planning manifest deployment-enabled. Approval and
live evidence remain separate. No workload reads or writes in the guard.

## Release sequence and hard gates

1. **Recover access without another DB logon at saturation.** Use existing
   authorized sessions and OCI metrics for read-only aggregated session
   ownership. Identify user/logical module, status, and count; never terminate
   active or idle sessions blindly. Confirm actual ADB display names, service
   targets, capacity, storage, account owners and connection permissions. Do
   not expose raw credential values, wallet artifacts, tokens or data samples.
2. **Enforce bounded pools before migrating.** Verify exact deployed source,
   each replica count and all instantiated engines. Keep existing routes and
   data. Review bounded pool changes per process, including idle/no-overflow
   limits and finite checkout timeout with honest 503 backpressure; preserve
   pre-ping, rollback, cancellation and explicit connection close. Run fake
   Oracle adapter/SQLAlchemy tests for concurrent checkouts, timeout, failed
   startup disposal, cancellation/release, repeated singleton acquisition and
   per-DSN separation. Review lower-capacity behavior for each workload;
   avoid duplicate/inactive worker pools, but do not stop a live worker unless
   its work is drained and the redundancy plan is verified. Do not restart
   arbitrary services to make a metric temporarily improve.
3. **Read-only source and destination dictionary** (once access exists):
   confirm owner/table/object lists, foreign keys with referenced owners and
   external dependency closure, grants/synonyms/views/procedures, materialized
   views, DB links, triggers/sequences, LOB/JSON/vector and index types,
   constraints and schema versions; validate destination compatibility and
   privileges using scoped (non-admin application) accounts. Identify existing
   rows on both ADBs and their freshness; old backup counts are not current.
   Keep every FK-connected group and its sequences/indexes/triggers intact.
   No migration if cross-ADB transactional coupling or shared auth has no
   approved decoupling design.
4. **Backup and scratch restore before any cutover.** Record each authoritative
   store's source identity, snapshot/SCN, schema version, per-table counts and
   canonical deterministic content digests, plus artefact checksums, encrypted
   backup retention and recovery point. Use a consistent supported export
   including DDL/type metadata and data; restore into isolated scratch schema
   on the verified destination, with no production writers. Verify unique keys,
   constraints, sequences, LOB/vector integrity, representative read and
   repeatable application checks. Preserve original snapshots, do not log
   content, and compare source/export/restore using stable digests.
5. **Idempotent data convergence and cutover.** Assign a migration ID bound
   to source snapshot and target. Same manifest replay must no-op on a verified
   identical target, or halt on conflict; never truncate/replace unknown data.
   Resolve duplicate keys and changes since snapshot before route shift.
   Quiesce only the specific research writer, drain in-flight jobs/transactions,
   converge its final delta, independently revalidate, update only its explicit
   research DSN (not shared core aliases), and resume one canary writer; no
   simultaneous blind dual writes or untracked cross-DB transactions. Durable
   outbox/idempotency keys are required if asynchronous mirroring is adopted.
   Roll forward only after consistency, latency, errors, owner acceptance and
   session headroom remain healthy. Keep original authoritative data and
   configuration during observation/rollback window.
6. **Rollback and recovery**: exact source/config snapshot and restore test
   must exist. If unavailable/timeout, constraint mismatch, missing read-back,
   unexpected create/write path, cap/headroom regression, or duplicate side
   effects, pause research cutover. Stop new writes on the destination before
   returning to the preserved original route; reconcile any committed target
   delta by verified idempotent replay so rollback itself loses no accepted
   write. Do not restore or delete source tables over live writes. Keep
   per-store migration receipts, DB session metrics, and documented operator
   decision. Production acceptance is an independently read-back verified data
   and workload outcome, not a green test, allocation arithmetic, or service
   liveness alone.


## IntelX graph split follow-on: explicit session/authorization contract

The separate review #4638 safely stages **case-store** routing, not the full
async graph. Its durable `investigation_cases` table is separately addressed
by the actual `ThreatIntelEngine.investigation_engine` constructor. The
research case route remains opt-in and requires pre-existing destination
schema; a passed schema shape probe is not data-copy verification.

The current graph is coupled at these source boundaries:

- `IntelX/intelx/core/auth.py`: `get_current_api_key`,
  `get_friday_api_key`, API-key seeding and role/tenant scope checks use the
  global sessionmaker to resolve ApiKey. Keep auth on core, preserve revocation,
  role and tenant semantics; never treat a copied or missing research-side
  key as authority.
- `IntelX/intelx/db/session.py`: global sessionmaker + one write mutex,
  get_db_session transaction and rollback/close lifecycle, readiness query,
  and release_writer_lock(ResearchRun). Introduce explicitly separate core
  and research session dependencies rather than changing the default
  sessionmaker or relying on arbitrary per-model SQLAlchemy bind routing.
- `IntelX/intelx/api/router.py`: universal task route authenticates through
  get_friday_api_key, reads/writes ResearchRun, Claim, Finding, Source,
  Document, Chunk and Evidence, applies created_by == api_key.name for
  non-admin views/cancel, handles idempotency keys and terminal state.
  Research-side sessions must retain the same principal ownership filters
  after auth. Never expose records just because they exist on the second ADB.
- `IntelX/intelx/api/v1/friday.py`, `futuris.py`, `cortex.py`,
  `stratex.py`: common get_db_session dependency supplies research queries
  to authenticated inter-agent APIs (Futuris explicitly imports ApiKey with
  Claim/Finding/ResearchRun). Separate auth and research repository sessions
  without changing typed routing, principals or result/receipt contracts.
- The models graph comprises ResearchRun, Task, Source, Document, Chunk,
  Entity, EntityAlias, EntityRelation, EntityMerge, Claim, Evidence, Finding,
  Artifact, Event and ReviewDecision dependencies. Reconcile control/audit,
  policies, ApiKey and watch/outbox ownership against live constraints.
  All FK-connected models and writer/recovery/idempotency paths must migrate
  in one consistency group. No cross-ADB ORM joins, implicit writes to two
  independent transactions, or untracked dual writes.
- Read-only Git blob preimages confirm case-store and core engine source on
  Servers 1 and 6 match reviewed main. Their shared session module differs:
  server 1 is old blob 513bf608 (6f2a652); server 6 is 87d456589 (main/combined).
  Reconcile the exact deployed source/version before broader session refactor.

Before enabling the graph route, take a complete call-site dependency
inventory (including background watch/outbox/ingester routes), establish the
authoritative schema and independently verify export/restore. Add tests with
two isolated real database adapters or explicit SQLAlchemy local fixtures:
authorized/unrevoked core principal + research records scoped to correct
owner, revoked/unknown/non-admin/other tenant rejected; complete graph
read/write and rollback remain in one DB; cancellation leaves evidence
preserved, no duplicate dispatch after retry; research outage cannot silently
read or write old core or default to local storage, auth outage cannot
bypass authorization; both readiness receipts reflect actual target state;
engine count and transaction/cancellation release bounded across workers.
Use no live sessions in tests when ADB cap is saturated.
