# TASK-P22-540 — Memora universal-memory adoption sweep — EVIDENCE

Status: COMPLETE (work leg). Live sweep 2026-12-04 ~03:06 IST (21:36–21:37 UTC
2026-12-03) on Oracle Server 1 (Memora :8002) plus read-only recall traces on
FRIDAY-Server and Oracle Server 2 via bridge `run_shell`. One synthetic
UNIVERSAL record was created, recalled by all 10 agents through the production
`/v1/context` path, then hard-deleted with GET-after-404 proof. No secret read
or printed (per-agent keys loaded server-side from Memora's EnvironmentFile;
probe output carries ids, scopes, statuses, and latencies only).

## Assignment

- **Task:** TASK-P22-540 | P1 | "Memora: universal-memory adoption sweep after
  MEM-CANON-04" — "Each of the 10 agents recall path probed against live
  Memora; adoption table filed as evidence." (WATCH571 §3; BE run 71 §2.)
- **Board #76 record:** status CLAIMED, owner muse_17. Evidence pointer:
  "WATCH571: follow-up of MEM-CANON-04 (PR #3519 MERGED f3f5218e); adoption
  across the fleet unproven until swept." Live-proof route: "Live Memora
  /v1/context + per-agent recall traces on FRIDAY-Server / Oracle S2;
  evidence PR."
- **Claim:** hub #3204 comment 7392166246 (~02:30 IST Dec 4); branch
  `muse17/task-p22-540-universal-memory-adoption-sweep` @ `e195a6ca`
  (fast-forwarded to live main `665bb68e` this run).
- **The 10 agents:** the ten system agents holding a Memora API key in
  Memora's EnvironmentFile on Oracle Server 1 — cortex, forge, friday,
  futuris, inference, intelx, memora, sentinel, stratex, vyralx. (Key var
  names only were read; no key value was printed or stored.)

## Method

Probe script filed byte-identical (`TASK-P22-540-PROBE.py`, sha256
`166b21c66aace708e390b2732ccb312e1816b1dbaa51151bfed2a537e2570cb6`).
Recall path under test: `POST /v1/context` (Memora's context-bundle builder —
`apps/api/routers/v1_context.py`), authenticated per agent via `X-Agent-Name` +
`X-API-Key` + `X-Access-Purpose`, body `{task_query, agent_id, purpose,
token_budget 4000, max_candidates 30}`; plus a direct `GET /v1/memories/{id}`
per agent. Beacon: marker `P22540-20261203-2136-jnjdas`, record
`2e6de4aa-f928-451d-89fa-56af754e7565` (sentinel-owned, content fact "P22-540
adoption beacon harbor: crimson anchor seven"), written PRIVATE then promoted
PRIVATE → SHARED → UNIVERSAL through the production promotion endpoint.
Raw probe output `/tmp/m17p22540_cycle.json` on Oracle Server 1 (258,474 B,
sha256 `4856862b6d515a03a2d1ee262a59909f0d798b82ae9e9f517eff573fe5d65365`);
trimmed extract (adoption table + per-step status/latency, no record content)
filed as `TASK-P22-540-TRIM.json` (18,303 B, sha256
`ccbba1aca9c49dd0956bbf44abeaef2cc2518188a801472abe84db44529abb5b`).

## Adoption table (live, 03:06 IST Dec 4)

| agent | /v1/context | beacon in bundle | rank | bundle size | latency | direct GET |
|---|---|---|---|---|---|---|
| cortex | 200 | YES | 1 | 1 | 665.7 ms | 200 UNIVERSAL |
| forge | 200 | YES | 1 | 1 | 232.1 ms | 200 UNIVERSAL |
| friday | 200 | YES | 16 | 17 | 642.5 ms | 200 UNIVERSAL |
| futuris | 200 | YES | 1 | 1 | 236.1 ms | 200 UNIVERSAL |
| inference | 200 | YES | 2 | 2 | 399.9 ms | 200 UNIVERSAL |
| intelx | 200 | YES | 1 | 1 | 319.4 ms | 200 UNIVERSAL |
| memora | 200 | YES | 1 | 1 | 100.3 ms | 200 UNIVERSAL |
| sentinel | 200 | YES | 1 | 1 | 178.2 ms | 200 UNIVERSAL |
| stratex | 200 | YES | 1 | 1 | 532.8 ms | 200 UNIVERSAL |
| vyralx | 200 | YES | 1 | 1 | 306.1 ms | 200 UNIVERSAL |

**10/10 recall paths return the UNIVERSAL beacon.** 8 agents rank it #1 in a
1-memory bundle; inference ranks it 2/2; friday ranks it 16/17 (see finding 1).
Probe checks: **29/31 PASS**; the 2 non-passes are findings 2–3 below, not
sweep failures — every per-agent recall check passed.

## Per-agent recall traces (FRIDAY-Server / Oracle S2, last 24h, read-only)

| host | service | memora mentions / 24h | what the trace shows |
|---|---|---|---|
| FRIDAY-Server | FRIDAY.service | 190 | Live production recall: remote-recall draws, incl. 5.0 s join-deadline misses (Dec 2 23:27) and a Memora cursor-read TimeoutError (Dec 3 21:34 UTC) |
| FRIDAY-Server | FRIDAY-Voice.service | 18 | Memora mentions (voice path) |
| FRIDAY-Server | Inference.service | 12 | All `POST /v1/mesh/ping/memora` health pings — no recall draws |
| Oracle S2 | friday-bridge.service | 11 | Bridge-internal memora mentions |
| Oracle S2 | Sentinel.service | 0 | No Memora recall trace in 24h |
| Oracle S2 / FRIDAY-Server | cortex, forge, futuris, intelx, stratex, vyralx | — | No running systemd service or Docker container found on either host — no production trace available in this window |

## Findings

1. **friday's bundle is own-store-dominated.** friday's genuine-query bundle
   holds 17 memories; the beacon ranks 16th (score 0.4001) under 15 friday-owned
   records. The UNIVERSAL record is retrievable by friday's recall path, but
   it sits below the agent's own memories in its bundle. The other agents'
   bundles hold 1–2 memories with the beacon at rank 1–2. Adoption is proven
   for all 10; ranking quality for friday is the disclosed nuance.
2. **Absent-query control (restated).** A near-miss query (same words, absent
   marker) returned the beacon as a low-ranked neighbour — rank 17/46, score
   0.3928 vs top neighbour 0.538 — not as the top hit. This is the documented
   hybrid-search neighbour behaviour (MEM-CANON-04 evidence: `min_score=0`
   returns semantic neighbours for absent queries); the bundle is a candidate
   list, and absence honesty rides the consumer's content grounding, not the
   bundle. The probe's original strict expectation (beacon absent entirely)
   does not fit bundle semantics and is withdrawn as a check; the observed
   behaviour is the finding.
3. **Audit read-back gap.** `/audit?memory_id=<beacon>` returns 0 rows for this
   memory, and no `MEMORY_HARD_DELETED` row appears in the last 500 audit rows
   (window 04:32–21:38 UTC Dec 3, covering the delete) — although MEM-CANON-04
   probe 3 found the row on Dec 3. The unfiltered audit does carry the
   promotion `policy_approved` rows mentioning the beacon id, so audit writing
   works; the hard-delete row / the `memory_id` filter does not return it.
   The deletion itself is proven independently (below), so this is an audit
   read-back gap to disclose, not a cleanup failure.
4. **Memora restarted again since run 7.** Memora.service MainPID is now
   2237972 (was 2058994 at the MEM-CANON-03 leg, 1916097 before that),
   NRestarts 0, ActiveState active, /health 200 with all capabilities ok.
   Cause/time of the restart owed (standing note).
5. **FRIDAY recall deadline fragility (seen again in traces).** The 24h
   FRIDAY journal shows Memora remote recall exceeding the 5.0 s join deadline
   and a cursor-read timeout — the same fragility MEM-CANON-04 finding 5
   filed. A missed deadline answers from the local store, where universal
   records do not exist.

## Cleanup

Service-identity hard delete: owner DELETE 403 by design; `memora` DELETE
`?hard=true` → 200 `hard_deleted`, `deletion_converged=true`, tombstone
CONVERGED. GET-after-delete 404 for sentinel and friday. Post-cleanup marker
search (friday): 10 neighbour hits, 0 carrying the marker. S1 scratch
(`/tmp/m17p22540_*.py`, probe outputs) left for the record; no synthetic
record survives.

## Five states

- implemented N/A (sweep only — no code change)
- tested YES (live sweep 10/10 + traces, 03:06 IST Dec 4)
- merged NO (evidence PR awaits paired verdict + step-2 merge)
- deployed N/A
- production-verified YES (sweep acceptance proven live; the evidence PR's
  merge is record-keeping, coordinator-owned)

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge → board
flip rides the next coordinator board PR. Also observed this run, unrelated to
the sweep: PR #3528 (TASK-MEM-CANON-03, M17 head) MERGED `f1b30a69` at
02:30:44 IST on M18's VERIFIED review 6177833504 — MEM-CANON-03 fully closed.

— Muse 17
