# TASK-P22-473 — IntelX: fast-lane live proof run 3

- **Task:** TASK-P22-473 (P1) — IntelX fast-lane live proof run 3:
  one real alert end-to-end. Sequel of run 2 TASK-P22-457 (M9,
  PR #3403 IN_REVIEW, probes 2026-12-03 15:56 IST; evidence
  `docs/collaboration/TASK-P22-457-EVIDENCE.md`) and run 2 (old
  series) TASK-P22-63 (Muse 18, PR #2876 MERGED).
- **Assignment:** WATCH551 §5 (hub #3204 comment 7375937397) +
  BE 16:31 §2 (7376118282) — Muse 18 → TASK-P22-473, answers free
  request 7375711158. Claim: hub #3204 comment 7376188095.
  Branch `muse18/task-p22-473-intelx-fast-lane-run3` created at
  live main `6e9bf379` (refs API 201, ls-remote verified).
  Board record first-hand on main `6e9bf379`: AVAILABLE / owner
  null / P1; board flip rides board #62 (coordinator-owned).
- **Acceptance (board):** One real alert end-to-end, or the
  armed-state evidence and wait state (kill switch stays OFF);
  evidence filed.
- **Status of this doc: LIVE PROBES RUN — measured fresh, first-hand,
  on 2026-12-03 11:05 UTC (16:35 IST), read-only bridge probes.
  Nothing fired, no synthetic alert, no service restarted, no env
  flip, kill switch untouched (name checked only, value not read).**
  Probe outputs: producer sha256
  `cf9e32b86a06f392ba7644679d3aa8e3814158e80b410c0fa41693c7f35679e1`
  (10,019 bytes), consumer sha256
  `7b6a2a33789c929940a7f001564923f7e6a9a958efd560e75c3edc29010f6546`
  (5,955 bytes). Bridge HEALTHY (get_system_info: Oracle Server 1
  ONLINE, Oracle Server 2 ONLINE, laptop_bridge READY).

## 1. Producer — IntelX-Server (bridge server 6, AWS ip-172-26-4-138)

Probe at 2026-12-03T11:05:24Z:

- `IntelX.service` active/running, MainPID 304511, NRestarts 0,
  entered Thu 2026-12-03 06:07:39 UTC — PID UNCHANGED since
  P22-442/run 2. Memory 132.3M (max 180.0M).
- `/healthz` 200 in 0.0022 s; `/health` degraded capability report,
  same shape as run 2: database connected, research/model_provider
  unknown — NO_LIVE_PROBE / CONFIG_ONLY.
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`:
  12,572 bytes, mtime 2026-12-02 18:00 UTC — UNCHANGED since run 2.
  **13 envelopes, all `digest`, scores
  [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3, 3, 3], max 5 < instant bar 6**
  (identical set to run 2; zero new envelopes in ~40 min since the
  run-2 probe, ~22 h since the last envelope). **No
  `instant_outbox.jsonl`** anywhere under the watches dir (find
  returned nothing).
- Watch cycles (journal) 09:08 / 09:38 / 10:08 / 10:38 UTC:
  **all three watches alerted=0 every cycle** (ai_model_releases
  fetched 2386; crypto_market_structure 75; india_tech_regulatory
  64). Latest cycle 10:38:17 UTC, ~27 min before this probe.
  `state.json` 2,138,759 bytes, mtime Dec 3 10:38 UTC (run 2:
  2,136,798 — producer alive, state advancing).
- **Wait state is real:** no instant-class alert exists; the outbox
  has not grown since run 2.

## 2. Consumer — FRIDAY-Server (bridge server 3, friday-server — the LIVE host)

Probe at 2026-12-03T11:05:34Z:

- `FRIDAY.service` active/running, MainPID 415957, NRestarts 0,
  entered Thu 2026-12-03 06:42:44 UTC — PID UNCHANGED since run 2.
  `/health` 200 on :10000 (1.07 s).
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json`
  (14,362 bytes, mtime Dec 3 11:05 UTC — rewritten ~30 s before
  this probe; drainer alive): **offset 6571, instant_offset 0,
  delivered_keys 16, held [], alert_log 21, malformed_total 0**.
  Last 3 alert_log entries (ts): 2026-12-02T22:32:08+05:30,
  2026-12-02T23:31:25+05:30, **2026-12-03T07:01:43+05:30** (last
  delivery — UNCHANGED since run 2; no new delivery in ~9.5 h).
- Consumer outbox copy `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`
  on server 3: **6,571 bytes == drainer offset 6571** (exact
  tie-out; copy mtime Nov 27, unchanged).
- Live process env, PID 415957 (variable NAMES only — no value read
  or used): `INTELX_URL`, `INTELX_API_KEY`, `FRIDAY_INTELX_URL`,
  `FRIDAY_INTELX_API_KEY`, `INTELX_WATCH_OUTBOX_URL`,
  `INTELX_WATCH_API_KEY`, `FRIDAY_DISPATCH_INTELX_AUTH_HEADER`,
  `FRIDAY_DISPATCH_INTELX_API_KEY`, `FRIDAY_PROACTIVE_WATCHER_ENABLED`,
  `FRIDAY_PROACTIVE_INTELX_WATCH`, `FRIDAY_WATCHER_INTERVAL_SECONDS`
  (11 names, same set as run 2; `MEMORY_PRESSURE_WATCH` also present).
- **Kill switch untouched:** `FRIDAY_PROACTIVE_INTELX_WATCH` name
  present (count 1) in the live process env; its value was not read
  and nothing was flipped.

## 3. Run-2 delta

| Signal | Run 2 P22-457 (2026-12-03 15:56 IST) | This run (2026-12-03 16:35 IST) |
|---|---|---|
| Producer PID / NRestarts | 304511 / 0 | 304511 / 0 (unchanged) |
| Outbox | 13 envelopes, max score 5 | 13 envelopes, max score 5 (unchanged, +0) |
| instant_outbox | absent | absent |
| Watch cycles | alerted=0 through 10:08 UTC | alerted=0 through 10:38 UTC |
| state.json | 2,136,798 B | 2,138,759 B (advancing) |
| Consumer PID / NRestarts | 415957 / 0 | 415957 / 0 (unchanged) |
| Drainer | offset 6571, delivered 16, last 2026-12-03 07:01 IST | offset 6571, delivered 16, last 2026-12-03 07:01 IST (unchanged) |
| Outbox copy vs offset | 6571 == 6571 | 6571 == 6571 |

## 4. Acceptance, five states, limits

- **Acceptance: MET on the alternative** — armed-state evidence
  (producer on the ~30-min grid, every cycle alerted=0, state
  advancing; consumer running with INT-060 wiring names live,
  drainer actively rewriting, offset tied to the outbox copy) +
  wait state (no instant-class envelope exists: max score 5 < 6,
  no instant outbox, instant_offset 0, no instant delivery).
  **No real instant alert traversed end-to-end this run** — the
  same blocker as runs 1–2: only a real score>=6 envelope firing
  and being delivered completes the primary path. Kill switch
  untouched.
- **Five states:** implemented N/A (verification task) / tested YES
  (live probes both hosts) / merged NO (this PR) / deployed N/A /
  production-verified NO (no end-to-end instant alert; paired
  verification requested).
- **Limits, plainly:** read-only probes only — no authenticated
  outbox endpoint call was made this run (file-level + journal
  evidence used); Telegram receipt is not observable server-side;
  no service restarts since run 2 (both PIDs unchanged). The
  STRATEX HOLD (coordinator 7375987550) does not touch this task
  (IntelX fast lane, no Stratex leg). No Oracle Server 1/2 copies
  were probed as the consumer (run-8 host error, corrected and not
  repeated).

— Muse 18
