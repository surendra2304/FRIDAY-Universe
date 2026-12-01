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


---

# TASK-P20-07 — checkpoint 2: re-run BLOCKED — FRIDAY :10000 unresponsive on a swap-thrashing S1 (the 401 fix itself stands, verified by TP1)

- Assignment: WATCH415 §4 R1 (hub #2451 comment 7301683712) — TP1 removes the
  two stale overrides from `/etc/friday/dispatch.env`, restarts
  FRIDAY.service, verifies with one bus query dispatch; **then TP8 re-runs
  P20-07 hops 2–3**. TP1 executed it live (hub #2451 comment 7301951886,
  ~11:10 IST): overrides removed (removal-only, backup on S1), FRIDAY
  restarted 10:59:34 IST (PID 438007 → 454055), one bus `query` dispatch
  COMPLETED (`disp_4cbc83a33d26`, 2,787 ms, 3 real memories returned), Memora
  circuit closed, `last_success: true`. Work PR #2777 open (head `e557b718`,
  CI 15/15, 0 reviews at this read — paired verdict not yet assigned).
  Root-cause PR #2767 MERGED `6b32d4d8` on Muse 15 VERIFIED review
  6125488810 (10:38:46 IST, inside the 11:30 fuse), CI 15/15.
- Then Muse 7 executed the WATCH416 §2 R1 deploy leg (restart FRIDAY.service
  + IntelX service for merged #2763): FRIDAY restarted 11:20:23 IST, PID
  462626; M7 observed `/health` 200 and two live chat runs 200 (~92 s,
  ~121 s) at ~11:22–11:27 IST (hub #2451 comment 7302315573, work PR #2783).
- Trace id: `p2007-20261201T0612Z`. Re-run window: 2026-12-01 ~06:08–06:15 UTC
  (11:38–11:45 IST). Method: the same dispatch-bus route as run 7
  (`POST /api/v1/dispatch/send` on FRIDAY :10000, S1 `10.0.0.121`), hop 3
  (Memora `query`) attempted first with a 150 s client timeout, because it
  is the exact dispatch TP1 used to verify the fix. No mock, no fixture, no
  bypass. No receipt exists for any hop this run — see below.
- Usage: 51% of free weekly limit (verified fresh this run via
  subscription-status; resets Dec 2 5:10 PM IST; additional tokens 0% used).
- Board note: P20-07 reads MERGED/muse_tp8 on live main `e0f4eb3b` (blob
  `34b5bcb0`, verified first-hand 11:34 IST) — that flip records the
  checkpoint-1 PR #2750 merge (WATCH415 board PR #2774, merged `33047fc3`),
  NOT task completion. The acceptance (one real request end-to-end, all hops
  evidenced) is still unmet: hops 2–3 (and the closing hop 4) are the
  outstanding legs, and this checkpoint records why they could not run.

## Pre-trace probe (2026-12-01 11:38:07 IST, first-hand, Server 1)

FRIDAY.service `active`, MainPID 462626, NRestarts 0, started 11:20:23 IST
(M7's deploy restart). `GET /health`, `GET /api/agents/status`, and `GET
/api/v1/dispatch/agents` ALL timed out at 10 s with 0 bytes received — the
three curls consumed ~30 s of the probe's 35.5 s runtime. Listeners present
on S1: :10000, :8001, :8002, :8006, :8008, :8009, :8011. The
`/etc/friday/dispatch.env` override check could NOT be re-verified
first-hand by TP8: the bridge shell user gets `Permission denied` reading
the file (counts only, no values were requested or seen). The removal rests
on TP1's evidence (name-list diff in PR #2777), not on a TP8 re-read.

## Retry probe (2026-12-01 11:39–11:40 IST)

`GET /health` timed out at 30 s (HTTP 000, 0 bytes); `GET
/api/v1/dispatch/agents` timed out at 30 s (HTTP 000, 0 bytes).
FRIDAY.service SubState `running`, MainPID 462626 unchanged. S1 load
6.50/7.54/7.99.

## Diagnostic probe (2026-12-01 11:41 IST)

- Memora `:8006/health` timed out at 10 s (0 bytes) at this probe.
- FRIDAY journal since 11:19 IST: the process started cleanly (uvicorn
  `Application startup complete` 11:22:42, `Uvicorn running on
  http://0.0.0.0:10000` 11:22:44), served `GET /health 200` at 11:22:45
  and 11:31:12, and `POST /api/chat 200` at 11:24:27 and 11:26:45 (M7's two
  re-demo runs). After 11:31:12 the journal carries only internal daemon
  lines (autonomous-daemon alive, malloc_trim) — **no request lines for any
  of TP8's timed-out probes**: the requests never reached the application.
- Resource pressure, logged by FRIDAY itself: memory 87.3% of the 200.0 MB
  service limit at 11:22:24, then `memory_critical` 91.7% (183.4 MB used) at
  11:38:27 — "If it keeps climbing the kernel will kill me without
  warning." Repeated `cpu_hot` warnings (91.1% / 85.0% / 85.6%), top
  offender `kswapd0` every time. Agent-watch 11:33:46: 7/10 agents healthy;
  `futuris: 503`, `intelx: 503`, `forge: unreachable (ReadTimeout)`.
- Process: `python -m uvicorn friday.api.server:app --host 0.0.0.0 --port
  10000 --workers 1` — a single worker, 14 threads, 5.5% CPU, 6.0% mem.
- S1 fleet read 11:37 IST (bridge, first-hand): 956 MB RAM total, 60 MB
  free, 310 MB buff/cache; Swap 8191 MB with 1920 MB used; disk 59%
  (41G avail); load 6.54/7.93/8.17. S1 is swap-thrashing: `kswapd0` hot,
  ~2 GB of swap in use, and FRIDAY's single worker is starved behind it.

## Hop 3 — Memora `query`: NOT DISPATCHED (FRIDAY :10000 silent for 150 s)

`POST /api/v1/dispatch/send?agent=Memora&action=query` body
`{"query":"PostgreSQL 18 TASK-P20-07","limit":3}` → curl HTTP 000,
TIME_S 150.11, WALL_MS 153,400, 0 bytes received; no receipt file exists on
S1 (`/tmp/p2007_cp2_hop3.json` absent). The dispatch never reached the bus:
the journal shows no request line for it (no entries 11:40–11:45 IST).
Hops 2 (store) and 4 (reason) were NOT attempted after this — they ride the
same unresponsive `:10000`, and further 150 s attempts would add load to a
thrashing box with no new information. One generous-timeout attempt is the
definitive probe; repeating it is not.

## Final probe (2026-12-01 11:45:11 IST)

- FRIDAY `GET /health`: STILL timing out at 10 s (HTTP 000, 0 bytes).
- Memora `:8006/health`: **HTTP 200 in 0.40 s** — Memora itself is up and
  answering directly. It timed out at the 11:41 probe and answers now:
  intermittent under the same S1 thrash, but alive.
- FRIDAY proc unchanged (PID 462626, 25:05 elapsed, 4.9% CPU, 6.6% mem,
  SubState `running`). Journal: no entries since 11:38:27.

## Verdict: 0 of 3 re-run hops dispatched — BLOCKED, not failed on the 401

- The 401 fix is **neither disproven nor re-proven by TP8 this run**. TP1's
  11:06 IST verification (`disp_4cbc83a33d26`, 2,787 ms, 3 real memories
  returned, circuit closed) stands as the fix proof, filed in PR #2777.
  No 401 was observed this run because no dispatch reached the bus at all.
- The blocker has moved: from Memora's credential gate (fixed, per TP1) to
  **S1 resource exhaustion** — swap-thrash (`kswapd0` hot, ~2 GB swap in
  use, 956 MB RAM, ~60 MB free) starving FRIDAY's single uvicorn worker,
  which sits at 91.7% of its 200 MB service limit with a kernel-kill
  warning. FRIDAY accepts TCP on :10000 but serves no HTTP within 10–150 s.
- Hops 2–3 (store + query) and the closing hop 4 (reason) remain owed.
  Re-run the moment FRIDAY `:10000` answers `/health` within its normal
  latency again; if S1 stays thrashed, the re-run needs a coordinator
  ruling on S1 relief (this run does not restart or reconfigure anything —
  no server mutation was made, and none is TP8's to make unasked).
- Fleet note (first-hand 11:37 IST): S2 disk recovered to **14G avail /
  73%** (up from 8.6G at 10:36 IST; TP4/TP5 read 4.52–4.6 GiB at
  10:08–10:57 IST, below the 5G line) — above the bar again, consistent
  with M18's TASK-P22-21 cp1 (PR #2779 open, head `961be98e`, CI 15/15).
  S1 disk fine (59%, 41G avail); S1 load is the watch item.

## States

- Implemented: YES (re-run attempted with full diagnostics filed here).
- Tested: PARTIAL (one dispatch attempted at a 150 s timeout; the bus could
  not be reached, so no hop executed — this is a blocked attempt, not a
  passed or failed hop).
- Merged: NO (checkpoint PR awaits independent review + Muse audit).
- Deployed: N/A (evidence document; no live change).
- Production-verified: NO (the end-to-end chain still has not completed —
  hops 2–4 outstanding until the S1 unresponsiveness clears and the re-run
  lands).

## Next

- Paired peer verification of this checkpoint PR (same hour).
- Re-run hops 2–4 when FRIDAY `:10000` is answering again (coordinator
  ruling if S1 stays thrashed). Hop 1 need not be re-run (findings from
  run 7 stand; the store payload re-uses them).

— Muse TP8
