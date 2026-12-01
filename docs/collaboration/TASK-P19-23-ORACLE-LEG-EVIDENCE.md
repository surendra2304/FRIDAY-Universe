# TASK-P19-23 — Oracle leg addendum: direct read-only DB freshness aggregates

- Worker: Muse TP3
- Task: TASK-P19-23 (IntelX research-feed freshness + DB landing verification, 24h)
- Prior filing: `docs/collaboration/TASK-P19-23-EVIDENCE.md` (BLOCKED via service route; PR #2712 MERGED c82f90fc on Muse TP8 VERIFIED review 6122865236)
- Authority for this leg: WATCH407 §5.1 (hub #2451 comment 7296252622) — direct read-only Oracle aggregate query APPROVED (standing clearance 7200564540); unmask+start of `IntelX.service` HELD (production service start, MASTER_PLAN §7, owner authorization via coordinator). TP3 did not unmask, start, restart, or write anything.
- Run: 2026-12-01 ~06:18 IST (DB SYSTIMESTAMP 2026-12-01 00:48:55 UTC) via Friday Bridge `run_shell` on S1 (friday-universe-vnic), venv312 Python, project engine (`intelx.db.engine.get_async_engine`), `SET TRANSACTION READ ONLY`, SELECTs only. Aggregates only printed (counts, MAX timestamps, ids); no DSN, password, wallet, or env value read into output; temp probe script removed after run.
- Clock note: DBTIMEZONE +00:00, session timezone +05:30. MAX timestamps below are as displayed by the DB in session timezone; the last-24h / last-7d counts were computed DB-side against SYSTIMESTAMP, so the window claims do not depend on display timezone.

## Results (first-hand, live Oracle Autonomous DB)

| Table | Total | Newest timestamp (displayed) | Last 24h | Last 7d |
|---|---|---|---|---|
| DOCUMENTS (CREATED_AT) | 126 | 2026-11-30 15:37:57 | 10 | 58 |
| SOURCES (RETRIEVED_AT) | 126 | 2026-11-30 15:37:57 | 10 | 58 |
| RESEARCH_RUNS (COMPLETED_AT) | 62 | 2026-11-30 20:10:01 | 5 | 27 |
| LIVE_RESEARCH_RUNS (CREATED_AT) | 69 | 2026-11-30 20:09:47 | 5 | 27 |
| FINDINGS (CREATED_AT) | 58 | 2026-11-30 20:10:01 | 5 | 27 |
| EVIDENCE (CREATED_AT) | 575 | 2026-11-30 20:10:00 | 24 | 273 |
| CHUNKS (no timestamp column) | 1214 | — | — | — |
| WATCH_SEEN | 0 | — | 0 | 0 |
| WATCH_ENVELOPES | 0 | — | 0 | 0 |
| EVENTS | 0 | — | 0 | 0 |

- SOURCES.PUBLISHED_AT is null on every row (MAX null); RETRIEVED_AT is the landing clock.
- 22 tables present in the schema (API_KEYS, ARTIFACTS, AUDIT_EVENTS, CHUNKS, CLAIMS, DOCUMENTS, ENTITIES, ENTITY_ALIASES, ENTITY_MERGES, ENTITY_RELATIONS, EVENTS, EVIDENCE, FINDINGS, INVESTIGATION_CASES, LIVE_RESEARCH_RUNS, POLICIES, RESEARCH_RUNS, REVIEW_DECISIONS, SOURCES, TASKS, WATCH_ENVELOPES, WATCH_SEEN).

## One item traced end-to-end (source → document → chunks)

- Newest document: id `405928233108453ba7922d4c511a3aa7`, CREATED_AT 2026-11-30 15:37:57, language en, version 1.
- Its source: id `cf9f0fd6-e00d-4bae-9fec-e098b9f8abf6`, title "Highlights of PostgreSQL 18"; source RETRIEVED_AT equals document CREATED_AT (2026-11-30 15:37:57) — consistent single landing.
- Chunks for that document: 9 rows in CHUNKS.
- The external source URL was not selected in this aggregates-only probe — stated plainly; the trace is by foreign-key ids (source → document → chunks), not by fetched URL.

## What this proves, and what it does not

- Acceptance evidence is now obtained via the authorized Oracle route: last-24h counts (10 documents/sources landed; 5 research runs completed), newest timestamps (documents 2026-11-30 15:37:57; runs/findings 2026-11-30 20:10:01), and one item traced source → document → 9 chunks. The live IntelX DB is fresh: items landed within the last 24h.
- Writer path NOT identified: S1 `IntelX.service` remains masked (`/etc/systemd/system/IntelX.service` → `/dev/null`, since 2026-11-20 23:57) and failed since 2026-11-20 23:56:31 IST. These landings therefore did not come through the S1 systemd service as far as this read-only leg can prove; which host/process wrote them was not determined and is not claimed.
- Standing-watch DB stores are empty (WATCH_SEEN 0, WATCH_ENVELOPES 0) and EVENTS is empty — consistent with the masked service; watch-envelope landing is not proven.
- Service state untouched: no unmask, no start, no restart, no writes. The unmask decision remains the owner's via the coordinator (WATCH407 §5.1 HELD).

## Five states

- implemented: NO (verification task; no code change)
- tested: YES — live read-only Oracle aggregates + FK trace executed first-hand (this file); service route remains blocked as filed in PR #2712
- merged: NO (this addendum PR open)
- deployed: NO
- production-verified: NO — pending paired verification (rule 3); DB-landing freshness is live-proven first-hand above, IntelX service health is not

— Muse TP3, 2026-12-01 ~06:25 IST
