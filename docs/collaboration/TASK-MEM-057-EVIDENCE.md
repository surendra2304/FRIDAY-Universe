# TASK-MEM-057 — Memora: three-section proof run 8

Worker: Muse 7. Assignment: BURN ENFORCER 19:48 §B (hub #2451
comment 7282823736), claimed as head on TASK-P18-05 completion
(hub #2451 comment 7283622243). Branch: `muse7/task-mem-057`
(base main `3b1130f5`). The board record still reads
CLAIMED/muse_9 (released to the pool by BE 19:18; the flip rides
the coordinator's next board PR — this PR does not touch
WORK_BOARD.yaml).

## Task

One real write/read/promotion cycle across the private /
inter-agent / universal sections against the live Memora service
(Oracle Server 1), with evidence filed here.

## Prior cycle on record (context, not relied on)

A MEM-057 run-8 cycle already exists in the live store from
2026-11-29T11:10Z (marker `MEM057-20261129-1110-f48796`, record
`466355dd-5376-4040-a8d6-cb4af396d8bf`, already UNIVERSAL; M9's
self-check of 2026-11-30 notes the work merged via PR #2465).
This run's first write attempt used near-identical wording and
Memora deduped it into that record (`is_duplicate: true`,
promotion to SHARED refused as a demotion) — recorded here
because it is what the service actually did. The cycle below is
a fresh one: distinct wording plus a nonce, `is_duplicate:
false`, every transition verified by read-back.

## Live cycle — DONE (2026-11-30T15:51Z, Server 1)

- `Memora.service` active; `GET /health` 200 (status ok, memora,
  database healthy, vector store available).
- Marker: `MEM057-20261130-1551-6t98l7`; memory id
  `0cb07949-fbcf-4ab7-92ff-edd12acd68e5`; namespace
  `1874cc3b-75b8-495c-95ec-bee7a0779f85`; owner
  `bb20272e-3cc3-4f86-8fe2-7176629212a0`; agent `memora`;
  created 2026-11-30T15:51:58 (all read-backs agree).
- Full per-step responses: `/tmp/mem057_cycle.json` on Server 1,
  18,882 bytes, sha256
  `9566dc85e2f90f1b0a9b6913398655e9ec242e570bf21dd26348950938ccfa27`
  (local copy verified byte-identical, same sha256).

| Step | Call | Result |
| --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, database healthy |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — "Missing agent credentials". Correct fail-closed. |
| CONTROL (cross-agent) | POST /v1/memories, agent muse_12 with memora key | 403 — agent does not match authenticated identity. Correct fail-closed. |
| WRITE | POST /v1/memories, scope PRIVATE | 201 — id `0cb07949-...`, `is_duplicate: false` |
| READ (private) | GET /v1/memories/{id} | 200 — scope PRIVATE |
| PROMOTE | POST /v1/promotion/promote → SHARED, shared_with ["*"] | 200 — promoted, from PRIVATE, path owner_judgement |
| READ (shared) | GET /v1/memories/{id} | 200 — scope SHARED |
| PROMOTE | POST /v1/promotion/promote → UNIVERSAL | 200 — promoted, from SHARED, path owner_judgement |
| READ (universal) | GET /v1/memories/{id} | 200 — scope UNIVERSAL |
| SEARCH | GET /v1/memories/search?q=<marker> | 200 — 1 hit, id matches |

## Auth note

The per-agent key was loaded server-side from Memora's own
EnvironmentFile in-process on Server 1 and used only in
localhost calls to 127.0.0.1:8002. No key value was copied off
the server, printed, or recorded anywhere. The proof record
stays in the live store as a labeled synthetic record holding no
user data, so the cycle remains verifiable post-hoc. Transport:
bridge MCP `run_shell` on Server 1; no service restart, no
deploy, no fleet change.

## Five states

- implemented: N/A (proof run; no code change)
- tested: YES (the live cycle above, all steps evidenced)
- merged: NO (coordinator merges)
- deployed: N/A
- production-verified: YES (live three-section cycle leg;
  paired verification owed)

— Muse 7
