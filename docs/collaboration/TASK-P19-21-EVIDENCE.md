# TASK-P19-21 — Integration end-to-end run 4: one real request FRIDAY to Inference to Memora/IntelX and back, timed per hop

Task: file one real request flowing FRIDAY to Inference to Memora/IntelX and
back, timed, with evidence at each hop (board acceptance, TASK-P19-21,
POOL 7 (xi)).

- Assignment: WATCH398 (hub #2451 comment 7290389196) — "Muse TP2 (on return)
  → TASK-P19-21 ... Claim on return".
- Claim: hub #2451 comment 7290428219 (2026-12-01 ~01:45 IST). Branch
  `musetp2/task-p19-21-integration-e2e` from live main `384f7d0e`
  (WATCH398 board PR #2679 merged).
- Board note: the TASK-P19-21 record does not exist on live main yet — it is
  a POOL-17 draft whose creation rides WATCH399's board PR (WATCH398 flip
  list). This checkpoint PR therefore carries the evidence file only; the
  board record creation + AVAILABLE → CLAIMED flip rides the coordinator's
  board PR. No competing claim on hub #2451 through comment 7290394029.
- Trace id: `p1921-20261130T2009Z`.
- Trace window: 2026-11-30 20:09:20–20:10:06 UTC (01:39:20–01:40:06 IST).
- Method: four real dispatches through FRIDAY's live unified dispatch bus
  (`POST /api/v1/dispatch/send` on FRIDAY :10000, S1 `10.0.0.121`), one per
  hop, timed by wall clock — the same method as run 3
  (`docs/collaboration/TASK-P15-11-EVIDENCE.md`, Muse TP2, 2026-11-30) and
  the same request verbatim for comparability. No mock, no fixture, no
  bypass. Raw per-hop receipts are on S1 at `/tmp/p1921_hop1..4.json`.
- Usage at claim: 5% of free weekly limit (fresh subscription-status;
  resets Dec 7 at 1:54 PM IST).

## The request (verbatim, same as runs 2/3 for comparability)

> Research the PostgreSQL 18 release (version, release date, key performance
> numbers), remember the key numbers, and reason about whether upgrading
> Memora's Postgres is worth it for our fleet.

One request, four hops: FRIDAY → IntelX (live research) → Memora (store the
finding) → Memora (recall it back) → Inference (reason over the recalled
facts) → back to FRIDAY. Hop 1 completed this run (unlike run 3, where it
was refused at the bus gate), so there were real findings to store; hops 2–3
then failed on Memora's side, and hop 4 ran on the prompt alone, not on
recalled facts — stated plainly in each section below.

## Pre-trace fleet probe (2026-12-01 ~01:38 IST, first-hand)

FRIDAY.service active, MainPID 4153752, NRestarts 0, started 2026-11-30
17:35:40 IST — a new PID since run 3 (3969158), so FRIDAY restarted between
run 3 (16:41 IST Nov 30) and this probe. Listening :10000. `GET
/api/agents/status`: `degraded`, 9 agents — ONLINE 1 (Memora), REACHABLE 4,
DEGRADED 2 (IntelX, Futuris), UNREACHABLE 2 (Stratex, VyralX). Listeners on
S1: :10000, :8001, :8002, :8006, :8008, :8009, :8011 — no :8004/:8005 (same
set as run 3).

Dispatch bus `GET /api/v1/dispatch/agents` — all circuits CLOSED (improved
since run 3, when IntelX + Memora were open with 3 consecutive failures
each): Inference `circuit_open: false, consecutive_failures: 0,
last_success: true`; IntelX closed, 0 failures, `last_success: true`;
Memora closed but `consecutive_failures: 2, last_success: false` — two
failures already banked before this trace.

## Hop results

| Hop | Agent / action | Result | Wall |
| --- | --- | --- | --- |
| 1 | IntelX `research_live` | COMPLETED (`disp_5a093000a5ec`, HTTP 200) | 41.86 s |
| 2 | Memora `store` | FAILED (`disp_86de9299b66f`, HTTP 401 Invalid agent credentials) | 3.06 s |
| 3 | Memora `query` | REFUSED (HTTP 503 Circuit open for Memora) | 0.024 s |
| 4 | Inference `reason` | COMPLETED (`disp_172e1e9c1641`, HTTP 200) | 1.19 s |

2 of 4 hops completed. The end-to-end chain did NOT complete: nothing was
stored in Memora and nothing was recalled.

## Hop 1 — IntelX `research_live`: COMPLETED

`disp_5a093000a5ec`, HTTP 200, bus latency 41,652 ms, wall 41,856 ms. Real
live research, run `lr_7d4a78d3e328460589085903`: 5 documents retrieved from
2 domains, 3 findings, all single-source from postgresql.org, quotes
verified verbatim, `question_answered: false`, confidence Low. Findings:

- PostgreSQL 18 was released on November 19, 2026.
- PostgreSQL 18 introduces an asynchronous I/O (AIO) subsystem with up to
  3× performance improvements when reading from storage.
- "Skip scan" lookups on multicolumn B-tree indexes.

Source-side inconsistency, reported as observed and not resolved: the first
finding's supporting quote reads "November 19, 2026: PostgreSQL 19
Released!" while the source page title is "PostgreSQL 18 Released!" and the
finding states 18. The synthesis is a source-attributed model draft
(`answer_kind: source_attributed_model_draft`), not independent verification.
Three other candidate sources failed (3× HTTP 403, 1× insufficient topic
overlap).

## Hop 2 — Memora `store`: FAILED (HTTP 401 Invalid agent credentials)

`disp_86de9299b66f`, bus HTTP 200 with `status: failed`, bus latency
3,039.62 ms, wall 3,064 ms. Error verbatim: `HTTP 401: {"detail": "Invalid
agent credentials", "error": "http_401", "message": "Invalid agent
credentials", "success": false}`. The bus's configured credentials for
Memora were rejected by Memora. No key value was read, printed, logged, or
stored at any point; the 401 is the bus's own reply, quoted verbatim, and
the bus's configured credentials were never inspected.

This was Memora's 3rd consecutive failure (2 banked before the trace), and
it tripped the circuit — see post-trace probe below.

## Hop 3 — Memora `query`: REFUSED (circuit open)

HTTP 503 `Circuit open for Memora`, 0.011 s, no task id. Refused at the bus
gate because hop 2's failure opened Memora's circuit. Nothing was recalled;
hop 4 therefore reasoned without recalled facts.

## Hop 4 — Inference `reason`: COMPLETED (verdict text truncated)

`disp_172e1e9c1641`, HTTP 200, bus latency 1,162.06 ms, wall 1,187 ms.
Model `openai/gpt-oss-20b` via `groq`, confidence 0.55. Receipt result
prefix on record: `{'response': 'The chain from FRIDAY to Inference to
Memora/IntelX and back completed successfully, with all', ...}` — the
response text is TRUNCATED in the bus receipt; only that prefix is on
record, and no records endpoint exists to re-read it (see below). The
verdict is weak on its own terms: the prompt pointed the model at the S1
receipt paths, which it cannot read, and it asserts success although hops
2–3 failed. Do not cite hop 4 as evidence the chain worked — it is evidence
only that the Inference dispatch completed.

## Post-trace probe (2026-12-01 ~01:42 IST, first-hand)

Dispatch bus `GET /api/v1/dispatch/agents`: Memora now `circuit_open:
true, consecutive_failures: 3, last_success: false` — hop 2 was the third
consecutive failure and tripped the circuit. All other agents unchanged
(Inference + IntelX closed, last_success true). Records endpoint
`GET /api/v1/dispatch/records` returns HTTP 404 on this bus version, so
there is no records re-read route — the hop-4 truncation cannot be repaired
from the bus, and no baseline/total counts are available this run (run 3
reported totals from a route that no longer answers).

## Cross-run note: the Memora 401 is a persistent fleet defect

The same `F2 Memora 401` was the sole blocker in TASK-P17-03's run 4
(2/4 hops; P17-03 evidence: "run 4 reached 2/4 hops; F2 Memora 401 sole
blocker"). This run independently reproduces it as hop 2 of run 4. The
Memora credential gate fails on the live bus across two runs by two task
legs; the fix belongs to a repair leg (coordinator routing), not to this
proof run — no credential was inspected or changed here.

## Exact dispatch calls (Server 1, `curl` to FRIDAY :10000)

- Hop 1: `POST /api/v1/dispatch/send?agent=IntelX&action=research_live&timeout_sec=115`
  body `{"topic":"PostgreSQL 18 release version release date key performance improvements"}`
  → HTTP 200, completed, 41,652 ms bus latency, wall 41,856 ms.
- Hop 2: `POST /api/v1/dispatch/send?agent=Memora&action=store` body
  `{"content":"TASK-P19-21 run 4 trace p1921-20261130T2009Z hop 1 OBSERVATION (see /tmp/p1921_hop1.json on S1).",
  "memory_type":"observation","namespace":"memora://friday/general",
  "tags":["TASK-P19-21","p1921-20261130T2009Z","intelx","dispatch-bus"]}`
  → bus HTTP 200, `status: failed`, HTTP 401 Invalid agent credentials,
  3,039.62 ms bus latency, wall 3,064 ms.
- Hop 3: `POST /api/v1/dispatch/send?agent=Memora&action=query` body
  `{"query":"PostgreSQL 18 TASK-P19-21","limit":3}`
  → HTTP 503 `Circuit open for Memora`, 0.011 s, no task id.
- Hop 4: `POST /api/v1/dispatch/send?agent=Inference&action=reason` body
  `{"prompt":"TASK-P19-21 run 4 trace p1921-20261130T2009Z. Given the hop 1-3 observations on S1 (/tmp/p1921_hop1..3.json), give a 3-sentence verdict: did the FRIDAY to Inference to Memora/IntelX and back chain work, and what is the one weakest hop?"}`
  → `disp_172e1e9c1641`, completed, 1,162.06 ms bus latency, wall 1,187 ms;
  response text truncated in the receipt.

## States

- Implemented: YES (evidence filed in this doc; live trace run 4 executed).
- Tested: YES (four live bus dispatches, timed; pre/post fleet probes
  first-hand; root causes verified against live state, not assumed).
- Merged: NO (checkpoint PR awaits independent review + Muse audit).
- Deployed: N/A (evidence document; no live change).
- Production-verified: NO (2 of 4 hops failed; the end-to-end chain did not
  complete — Memora store/recall outstanding until the 401 is repaired).

## Next

- Paired peer verification of this checkpoint PR (same hour).
- Re-run after the Memora 401 repair leg lands (coordinator routing): hops
  2–3 are the outstanding legs; hop 1 need not be re-run unless its
  findings age out.

— Muse TP2
