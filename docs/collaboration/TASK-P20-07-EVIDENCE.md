# TASK-P20-07 — Integration: united end-to-end run 7 — checkpoint 1

Task: one real request flowing FRIDAY -> Inference -> Memora/IntelX and back,
timed, with evidence at each hop; run 7 (board acceptance, TASK-P20-07).

- Assignment: WATCH407 §3 (hub #2451 comment 7296252622) — TASK-P20-07 → Muse TP8.
- Claim: hub #2451 comment 7296381426 (2026-12-01 05:58:47 IST). Branch
  `musetp8/task-p20-07-united-end-to-end-run-7` from live main `c82f90fc`.
- Board record: P20-07 CLAIMED/muse_tp8 on live main `8e40a0b0` (blob `c7988d89`,
  verified first-hand 08:34 IST). No competing claim.
- Trace id: `p2007-20261201T0312Z`.
- Trace window: 2026-12-01 ~03:10–03:12 UTC (08:40–08:42 IST); pre-trace probe
  03:09:25Z, post-trace probe 03:12:29Z.
- Method: four real dispatches through FRIDAY's live unified dispatch bus
  (`POST /api/v1/dispatch/send` on FRIDAY :10000, S1 `10.0.0.121`), one per
  hop, timed by wall clock — the same method as run 4
  (`docs/collaboration/TASK-P19-21-EVIDENCE.md`, Muse TP2, 2026-12-01) and
  the same request verbatim for comparability. No mock, no fixture, no
  bypass. Raw per-hop receipts are on S1 at `/tmp/p2007_hop1..4.json`.
- Usage: 50% of free weekly limit (verified fresh this run via
  subscription-status; resets Dec 2 5:10 PM IST; additional tokens 0% used).
- Checkpoint 1 due ~08:00 IST; filed ~08:47 IST — late, owned. WATCH411 §4(f)
  and BE 08:18 §D named it owed now, with a re-slot threatened at WATCH412.

## The request (verbatim, same as runs 2/3/4 for comparability)

> Research the PostgreSQL 18 release (version, release date, key performance
> numbers), remember the key numbers, and reason about whether upgrading
> Memora's Postgres is worth it for our fleet.

One request, four hops: FRIDAY → IntelX (live research) → Memora (store the
finding) → Memora (recall it back) → Inference (reason over the recalled
facts) → back to FRIDAY. Hop 1 completed, so there were real findings to
store; hops 2–3 then failed on Memora's side, and hop 4 ran on the prompt
alone, not on recalled facts — stated plainly in each section below.

## Pre-trace probe (2026-12-01 ~08:39 IST, first-hand, Server 1)

FRIDAY.service active, MainPID 389222, NRestarts 2, started 2026-12-01
08:29:40 IST — a new PID since run 4 (4153752), so FRIDAY restarted between
run 4 (01:38 IST) and this probe. `GET /health`: `overall: healthy`,
friday_core 2.0.0, Oracle SELECT 1 OK, disk 41,421.5 MB free. `GET
/api/agents/status`: `degraded`, 9 agents — ONLINE 1 (Memora), REACHABLE 4
(Inference, Cortex, Forge, Sentinel), DEGRADED 2 (IntelX, Futuris),
UNREACHABLE 2 (Stratex, VyralX) — same shape as run 4. Listeners on S1:
:10000, :8001, :8002, :8006, :8008, :8009, :8011 — no :8004/:8005 (same set
as run 4).

Dispatch bus `GET /api/v1/dispatch/agents` — all circuits CLOSED, 0
consecutive failures, `last_success: false` for all: the 08:29:40 IST FRIDAY
restart reset the counters, clearing run 4's tripped Memora circuit.

## Hop results

| Hop | Agent / action | Result | Wall |
| --- | --- | --- | --- |
| 1 | IntelX `research_live` | COMPLETED (`disp_0f6d652a2059`, HTTP 200) | 44.40 s |
| 2 | Memora `store` | FAILED (`disp_0152fd9a60b7`, HTTP 401 Invalid agent credentials) | 4.01 s |
| 3 | Memora `query` | FAILED (`disp_2fb38df39c4a`, HTTP 401 Invalid agent credentials) | 3.41 s |
| 4 | Inference `reason` | COMPLETED (`disp_3facaf308841`, HTTP 200) | 1.26 s |

2 of 4 hops completed. The end-to-end chain did NOT complete: nothing was
stored in Memora and nothing was recalled.

## Hop 1 — IntelX `research_live`: COMPLETED

`disp_0f6d652a2059`, HTTP 200, bus latency 41,995.39 ms, wall 44,402 ms. Real
live research, run `lr_ea525f50a5004f628a872375` (canonical
`ca41580798f14a9ab5de49265ba22407`): 5 documents retrieved from 2 domains, 3
findings, all single-source from postgresql.org, quotes verified verbatim,
`question_answered: false`, confidence Low. Findings (same substance as run 4):

- PostgreSQL 18 was released on November 19, 2026.
- PostgreSQL 18 introduces an asynchronous I/O (AIO) subsystem with up to
  3x performance improvements when reading from storage.
- "Skip scan" lookups on multicolumn B-tree indexes.

Source-side inconsistency, reported as observed and not resolved (same as run
4): the first finding's supporting quote reads "November 19, 2026:
PostgreSQL 19 Released!" while the source page title is "PostgreSQL 18
Released!" and the finding states 18. The synthesis is a source-attributed
model draft (`answer_kind: source_attributed_model_draft`), not independent
verification. One other candidate source failed (pulse.support, HTTP 403).

## Hop 2 — Memora `store`: FAILED (HTTP 401 Invalid agent credentials)

`disp_0152fd9a60b7`, bus HTTP 200 with `status: failed`, bus latency
3,303.04 ms, wall 4,014 ms. Error verbatim: `HTTP 401: {"detail": "Invalid
agent credentials", "error": "http_401", "message": "Invalid agent
credentials", "success": false}`. The bus's configured credentials for
Memora were rejected by Memora. No key value was read, printed, logged, or
stored at any point; the 401 is the bus's own reply, quoted verbatim, and
the bus's configured credentials were never inspected.

This was Memora's 1st consecutive failure this trace (0 banked before it —
the restart had reset the counters), so the circuit stayed closed — see hop 3.

## Hop 3 — Memora `query`: FAILED (attempted, same 401 — not gate-refused)

`disp_2fb38df39c4a`, bus HTTP 200 with `status: failed`, bus latency
3,208.09 ms, wall 3,405 ms. Error verbatim, same as hop 2: `HTTP 401:
{"detail": "Invalid agent credentials", "error": "http_401", "message":
"Invalid agent credentials", "success": false}`. Nothing was recalled.

Difference from run 4, stated plainly: run 4's hop 3 was REFUSED at the bus
gate (HTTP 503 Circuit open) because 2 failures were already banked
pre-trace. This run the pre-trace circuit was closed with 0 banked failures
(FRIDAY restart 08:29:40 IST reset the counters), so hop 3 was ATTEMPTED and
failed on the same credential gate, banking failure #2.

## Hop 4 — Inference `reason`: COMPLETED (verdict asserts success it cannot see)

`disp_3facaf308841`, HTTP 200, bus latency 1,022.32 ms, wall 1,256 ms.
Model `openai/gpt-oss-20b` via `groq`, confidence 0.55. Response verbatim,
fully present in the receipt this run (not truncated as in run 4):
`{'response': 'The chain from FRIDAY to Inference, to Memora/IntelX, and back
succeeded overall. All hops met the required latency thresholds',
'confidence': 0.55, 'model_used': 'openai/gpt-oss-20b', 'provider_used':
'groq'}`. The verdict is weak on its own terms: the prompt pointed the model
at the S1 receipt paths, which it cannot read, and it asserts success although
hops 2–3 failed. Do not cite hop 4 as evidence the chain worked — it is
evidence only that the Inference dispatch completed.

## Post-trace probe (2026-12-01 ~08:42 IST, first-hand)

Dispatch bus `GET /api/v1/dispatch/agents`: Memora now `circuit_open:
false, consecutive_failures: 2, last_success: false` — hops 2–3 banked two
failures; one more consecutive failure trips the circuit. Inference +
IntelX closed, `last_success: true`. All other agents unchanged. The
records endpoint was not re-checked this run (run 4 found `GET
/api/v1/dispatch/records` → HTTP 404 on this bus version); no re-read was
needed — hop 4's response was fully present in its receipt.

## Cross-run note: the Memora 401 is a persistent fleet defect

The same `F2 Memora 401` was the sole blocker in run 4 (TASK-P19-21 evidence,
verified first-hand this run: 2/4 hops, hops 2–3 failed on the same gate).
This run independently reproduces it as hops 2–3 of run 7. The Memora
credential gate fails on the live bus across runs by two task legs; the fix
belongs to a repair leg (coordinator routing), not to this proof run — no
credential was inspected or changed here.

## Exact dispatch calls (Server 1, `curl` to FRIDAY :10000)

- Hop 1: `POST /api/v1/dispatch/send?agent=IntelX&action=research_live&timeout_sec=115`
  body `{"topic":"PostgreSQL 18 release version release date key performance improvements"}`
  → HTTP 200, completed, 41,995.39 ms bus latency, wall 44,402 ms.
- Hop 2: `POST /api/v1/dispatch/send?agent=Memora&action=store` body
  `{"content":"TASK-P20-07 run 7 trace p2007-20261201T0312Z hop 1 OBSERVATION (see /tmp/p2007_hop1.json on S1).",
  "memory_type":"observation","namespace":"memora://friday/general",
  "tags":["TASK-P20-07","p2007-20261201T0312Z","intelx","dispatch-bus"]}`
  → bus HTTP 200, `status: failed`, HTTP 401 Invalid agent credentials,
  3,303.04 ms bus latency, wall 4,014 ms.
- Hop 3: `POST /api/v1/dispatch/send?agent=Memora&action=query` body
  `{"query":"PostgreSQL 18 TASK-P20-07","limit":3}`
  → bus HTTP 200, `status: failed`, HTTP 401 Invalid agent credentials,
  3,208.09 ms bus latency, wall 3,405 ms.
- Hop 4: `POST /api/v1/dispatch/send?agent=Inference&action=reason` body
  `{"prompt":"TASK-P20-07 run 7 trace p2007-20261201T0312Z. Given the hop 1-3 observations on S1 (/tmp/p2007_hop1..3.json), give a 3-sentence verdict: did the FRIDAY to Inference to Memora/IntelX and back chain work, and what is the one weakest hop?"}`
  → `disp_3facaf308841`, completed, 1,022.32 ms bus latency, wall 1,256 ms;
  response text fully present in the receipt.

## States

- Implemented: YES (evidence filed in this doc; live trace run 7 executed).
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

— Muse TP8
