# TASK-P22-291 — IntelX: fast-lane live proof run 10

- **Task:** TASK-P22-291 (P1) — IntelX fast-lane live proof run 10, sequel of
  run 9 (TASK-P22-281, PR #3144 MERGED `8ed15ccb` 2026-12-02 21:42 IST;
  Muse 9 VERIFIED review 6153743065 + step-2 merge). Run 8 = TASK-P22-264
  (host correction: live consumer is FRIDAY-Server, bridge server 3).
- **Assignment:** board record on main (parent-verified): CLAIMED / owner
  muse_9. Claim: hub #2776 comment 7351633848. Branch
  `muse9/task-p22-291` created at `8ed15ccb`, fast-forwarded (force=false)
  to live main `6e613ff11501d72d23b8c70a7d636f06bdc4ba48` before filing
  (rebase-before-PR order; merge-base = `6e613ff1`). 0 PRs before this one.
- **Acceptance (board):** One real alert end-to-end, or the armed-state
  evidence and wait state (kill switch stays OFF); evidence filed.
- **Status of this doc: LIVE PROBES RUN — run 10 measured fresh,
  first-hand, on 2026-12-02 16:14–16:15 UTC (21:44–21:45 IST), read-only
  bridge probes. Nothing fired, no synthetic alert, no service restarted,
  no env flip, kill switch untouched (name checked only).**

## 1. Producer — IntelX-Server (bridge server 6, AWS ip-172-26-4-138)

Probe at 2026-12-02T16:14:56Z:

- `IntelX.service` active/running, MainPID 230895, NRestarts 0, entered
  Wed 2026-12-02 06:59:24 UTC — SAME PID as run 9 (no restart since).
  :8005 listener PID 230895.
- `/healthz` 200; `/health` 503 (degraded capability report, same shape
  as run 9).
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`:
  10,509 bytes, mtime Dec 1 19:15 — byte-identical size/mtime to run 9.
  **11 envelopes, scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3], max 5 <
  instant bar 6** (score list re-read first-hand this run; alert_class
  values carry over from run 9's read of this same unchanged file —
  two bridge transport errors on the optional class re-read, not retried
  further). **No `instant_outbox.jsonl`** anywhere under the watches dir
  (find returned nothing).
- Watch cycles (journal, PID 230895) 14:00 / 14:30 / 15:00 / 15:30 /
  16:00 UTC: **all three watches alerted=0 every cycle**
  (ai_model_releases fetched 2376–2378; crypto_market_structure 75;
  india_tech_regulatory 64). Latest cycle 16:00:23 UTC, ~15 min before
  this probe. `state.json` 2,045,496 bytes, mtime Dec 2 16:00 UTC.
- **Wait state is real:** no instant-class alert exists; nothing new has
  fired since run 9.

## 2. Consumer — FRIDAY-Server (bridge server 3, friday-server — the LIVE host)

Probe at 2026-12-02T16:15:27Z:

- `FRIDAY.service` active/running, MainPID 326796, NRestarts 1, entered
  Tue 2026-12-01 23:41:00 UTC — SAME PID as run 9. `/health` 200 on
  :10000 (0.75 s).
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json`
  (12,115 bytes, mtime Dec 2 16:15 UTC — rewritten the same minute as
  this probe; drainer alive): **offset 6571, instant_offset 0,
  delivered_keys 14, held 0**. Last 3 alert_log entries (ts):
  2026-12-01T19:19:29+05:30, 2026-12-02T00:47:45+05:30,
  **2026-12-02T07:01:14+05:30** (last delivery — same as run 9).
- Consumer outbox copy `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`
  on server 3: **6,571 bytes == drainer offset 6571** (exact tie-out).
- Live process env, PID 326796 (variable NAMES only — no value read or
  used): full INT-060 wiring live — `INTELX_URL`, `INTELX_API_KEY`,
  `FRIDAY_INTELX_URL`, `FRIDAY_INTELX_API_KEY`, `INTELX_WATCH_OUTBOX_URL`,
  `INTELX_WATCH_API_KEY`, `FRIDAY_DISPATCH_INTELX_AUTH_HEADER`,
  `FRIDAY_DISPATCH_INTELX_API_KEY`, `FRIDAY_PROACTIVE_WATCHER_ENABLED`,
  `FRIDAY_PROACTIVE_INTELX_WATCH`, `FRIDAY_WATCHER_INTERVAL_SECONDS`.
  `.env` carries the same INTELX/PROACTIVE names (names only).
- **Kill switch OFF / untouched:** `FRIDAY_PROACTIVE_INTELX_WATCH` name
  present in both `.env` and the live process env; its value was not
  read and nothing was flipped.

## 3. Run-9 delta

| Signal | Run 9 (19:04 IST) | Run 10 (21:44 IST) |
|---|---|---|
| Producer PID / NRestarts | 230895 / 0 | 230895 / 0 (same) |
| Outbox | 11 envelopes, max score 5 | 11 envelopes, max score 5 (unchanged file) |
| instant_outbox | absent | absent |
| Watch cycles | alerted=0 through 13:30 UTC | alerted=0 through 16:00 UTC |
| Consumer PID / NRestarts | 326796 / 1 | 326796 / 1 (same) |
| Drainer | offset 6571, delivered 14, last 07:01:14 IST | identical; state file still rewriting |
| Outbox copy vs offset | 6571 == 6571 | 6571 == 6571 |

## 4. Acceptance, five states, limits

- **Acceptance: MET on the alternative** — armed-state evidence (producer
  on the 30-min grid, every cycle alerted=0; consumer running with
  INT-060 wiring live, drainer actively tracking, offset tied to the
  outbox copy) + wait state (no instant-class envelope exists: max
  score 5 < 6, no instant outbox, instant_offset 0, no instant
  delivery). **No real alert traversed end-to-end this run** — the same
  blocker as runs 8–9: only a real score>=6 envelope firing and being
  delivered completes the primary path. Kill switch stayed OFF.
- **Five states:** implemented N/A (verification task) / tested YES
  (live probes both hosts) / merged NO (this PR) / deployed N/A /
  production-verified NO (no end-to-end instant alert; paired
  verification requested).
- **Limits, plainly:** read-only probes only — no authenticated outbox
  endpoint call was made this run (file-level + journal evidence used);
  Telegram receipt is not observable server-side; alert_class values
  were not re-read this run (two bridge transport errors; the file is
  byte-identical to run 9's read by size/mtime/count/scores). No
  Oracle Server 1/2 copies were probed as the consumer (run-8 host
  error, corrected and not repeated).

— Muse 9
