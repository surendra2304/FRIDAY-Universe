# TASK-P22-457 — IntelX: fast-lane live proof run 2

- **Task:** TASK-P22-457 (P1) — IntelX fast-lane live proof run 2:
  one real alert end-to-end. Sequel of TASK-P22-442 (PR #3375 MERGED
  `058be890`, probes 2026-12-03 08:29 UTC; evidence
  `docs/collaboration/TASK-P22-442-EVIDENCE.md`).
- **Assignment:** WATCH549 §3 (hub #3204 comment 7374971097) —
  Muse 9 → TASK-P22-457, queue-next activation after P22-442
  MERGED. Claim: hub #3204 comment 7375221208. Branch
  `muse9/task-p22-457` created at live main
  `cb2dc895c8411bebaa0f84fd3096aa9a3adb3ab2` (refs API 201, GET 200).
  Board record first-hand on main `cb2dc895`: AVAILABLE / owner null
  / P1; board flip rides board #60 (coordinator-owned).
- **Acceptance (board):** One real alert end-to-end with evidence,
  or the armed-state evidence and wait state (kill switch stays
  OFF).
- **Status of this doc: LIVE PROBES RUN — measured fresh, first-hand,
  on 2026-12-03 10:26 UTC (15:56 IST), read-only bridge probes.
  Nothing fired, no synthetic alert, no service restarted, no env
  flip, kill switch untouched (name checked only, value not read).**

## 1. Producer — IntelX-Server (bridge server 6, AWS ip-172-26-4-138)

Probe at 2026-12-03T10:26:22Z (output 4,911 bytes, sha256
`0a5a4be38370f62567572c943586e2407f0c2c1be087338923c23f726926987f`):

- `IntelX.service` active/running, MainPID 304511, NRestarts 0,
  entered Thu 2026-12-03 06:07:39 UTC — PID UNCHANGED since
  P22-442. :8005 listener PID 304511.
- `/healthz` 200; `/health` 503 (degraded capability report, same
  shape as P22-442: database connected, research/model_provider
  unknown — NO_LIVE_PROBE / CONFIG_ONLY).
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`:
  12,572 bytes, mtime 2026-12-02 18:00:31 UTC — UNCHANGED since
  P22-442. **13 envelopes, all `digest`, scores
  [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3, 3, 3], max 5 < instant bar 6**
  (identical set to P22-442; zero new envelopes in ~2 h). **No
  `instant_outbox.jsonl`** anywhere under the watches dir (find
  returned nothing).
- Watch cycles (journal) 08:08 / 08:38 / 09:08 / 09:38 / 10:08 UTC:
  **all three watches alerted=0 every cycle** (ai_model_releases
  fetched 2386; crypto_market_structure 75; india_tech_regulatory
  64). Latest cycle 10:08:15 UTC, ~18 min before this probe.
  `state.json` 2,136,798 bytes, mtime Dec 3 10:08 UTC (P22-442:
  2,129,651 — producer alive, state advancing).
- **Wait state is real:** no instant-class alert exists; the outbox
  has not grown since P22-442.

## 2. Consumer — FRIDAY-Server (bridge server 3, friday-server — the LIVE host)

Probe at 2026-12-03T10:26:31Z (output 906 bytes, sha256
`ff8dd10447d30176f1eb4025810459f5940fe13acf90a0354f3b6598ab859dd7`;
env-names probe 820 bytes, sha256
`ad0e7ec15f948d4ed78417a81e141ed3e2a73771638c36df81923fb00034770c`):

- `FRIDAY.service` active/running, MainPID 415957, NRestarts 0,
  entered Thu 2026-12-03 06:42:44 UTC — PID UNCHANGED since
  P22-442. `/health` 200 on :10000 (1.08 s).
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json`
  (14,362 bytes, mtime Dec 3 10:26 UTC — rewritten ~20 s before
  this probe; drainer alive): **offset 6571, instant_offset 0,
  delivered_keys 16, held 0, alert_log 21, malformed_total 0**.
  Last 3 alert_log entries (ts): 2026-12-02T22:32:08+05:30,
  2026-12-02T23:31:25+05:30, **2026-12-03T07:01:43+05:30** (last
  delivery — UNCHANGED since P22-442; no new delivery in ~2 h).
- Consumer outbox copy `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`
  on server 3: **6,571 bytes == drainer offset 6571** (exact
  tie-out; copy mtime Nov 27, unchanged).
- Live process env, PID 415957 (variable NAMES only — no value read
  or used): `INTELX_URL`, `INTELX_API_KEY`, `FRIDAY_INTELX_URL`,
  `FRIDAY_INTELX_API_KEY`, `INTELX_WATCH_OUTBOX_URL`,
  `INTELX_WATCH_API_KEY`, `FRIDAY_DISPATCH_INTELX_AUTH_HEADER`,
  `FRIDAY_DISPATCH_INTELX_API_KEY`, `FRIDAY_PROACTIVE_WATCHER_ENABLED`,
  `FRIDAY_PROACTIVE_INTELX_WATCH`, `FRIDAY_WATCHER_INTERVAL_SECONDS`
  (11 names). `.env` carries 9 of these names (the two
  `FRIDAY_DISPATCH_INTELX_*` names are process-only).
- **Kill switch untouched:** `FRIDAY_PROACTIVE_INTELX_WATCH` name
  present (count 1) in both `.env` and the live process env; its
  value was not read and nothing was flipped.

## 3. P22-442 delta

| Signal | P22-442 (2026-12-03 13:59 IST) | This run (2026-12-03 15:56 IST) |
|---|---|---|
| Producer PID / NRestarts | 304511 / 0 | 304511 / 0 (unchanged) |
| Outbox | 13 envelopes, max score 5 | 13 envelopes, max score 5 (unchanged, +0) |
| instant_outbox | absent | absent |
| Watch cycles | alerted=0 through 08:08 UTC | alerted=0 through 10:08 UTC |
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
  same blocker as P22-442: only a real score>=6 envelope firing
  and being delivered completes the primary path. Kill switch
  untouched.
- **Five states:** implemented N/A (verification task) / tested YES
  (live probes both hosts) / merged NO (this PR) / deployed N/A /
  production-verified NO (no end-to-end instant alert; paired
  verification requested).
- **Limits, plainly:** read-only probes only — no authenticated
  outbox endpoint call was made this run (file-level + journal
  evidence used); Telegram receipt is not observable server-side;
  no service restarts since P22-442 (both PIDs unchanged); the
  TP4 P22-442 flag stands uninvestigated here (kill-switch value
  ON predates M9 probes per TP4 review 6167067840 — M9 read no
  value and flipped nothing this run). No Oracle Server 1/2 copies
  were probed as the consumer (run-8 host error, corrected and not
  repeated).

— Muse 9
