# TASK-P22-442 — IntelX: fast-lane live proof

- **Task:** TASK-P22-442 (P1 per WATCH546 board #56 pool) — IntelX fast-lane
  live proof: one real alert end-to-end. Last series run in Muse 9's
  record: run 10 = TASK-P22-291 (PR #3170 MERGED; evidence
  `docs/collaboration/TASK-P22-291-EVIDENCE.md`, probes 2026-12-02
  16:14–16:15 UTC). WATCH546's one-liner states no run number; none is
  invented here.
- **Assignment:** WATCH546 §4 (hub #3204 comment 7372167975) — Muse 9 →
  TASK-P22-442, answering M9 free post 7371908040. Claim: hub #3204
  comment 7372309222. Branch `muse9/task-p22-442` created at live main
  `b573e1a51009bbc02f807e3f68d40916a527cb04` (refs API 201, GET 200;
  main unchanged at filing, merge-base = `b573e1a5`). 0 PRs before
  this one. BE 13:57 (7372247290) §1/§2 swapped the head/verdict
  assignments vs WATCH546; Muse 9 followed WATCH546 (coordinator,
  first-in-time) and TP13 claimed the #3368 verdict on the same basis
  (7372307214) — conflict noted on the claim post, coordinator ruling
  stands if it differs.
- **Acceptance (series, runs 6–10):** One real alert end-to-end, or the
  armed-state evidence and wait state (kill switch stays OFF);
  evidence filed.
- **Status of this doc: LIVE PROBES RUN — measured fresh, first-hand,
  on 2026-12-03 08:29 UTC (13:59 IST), read-only bridge probes.
  Nothing fired, no synthetic alert, no service restarted, no env
  flip, kill switch untouched (name checked only, value not read).**

## 1. Producer — IntelX-Server (bridge server 6, AWS ip-172-26-4-138)

Probe at 2026-12-03T08:29:04Z:

- `IntelX.service` active/running, MainPID 304511, NRestarts 0,
  entered Thu 2026-12-03 06:07:39 UTC — PID CHANGED since run 10
  (230895; journal: old PID stopped 06:07:38 UTC, new PID started
  standing watches 06:07:54 UTC; restart not by this run, cause not
  investigated). :8005 listener PID 304511.
- `/healthz` 200; `/health` 503 (degraded capability report, same
  shape as run 10: database connected, research/model_provider
  unknown — NO_LIVE_PROBE / CONFIG_ONLY).
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`:
  12,572 bytes, mtime 2026-12-02 18:00:31 UTC — CHANGED since run 10
  (10,509 bytes, Dec 1 19:15). **13 envelopes, all `digest`, scores
  [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3, 3, 3], max 5 < instant bar 6**
  (first 11 scores identical to run 10; two new digest envelopes,
  score 3 each, since). **No `instant_outbox.jsonl`** anywhere under
  the watches dir (find returned nothing).
- Watch cycles (journal) 06:07 / 06:37 / 07:08 / 07:38 / 08:08 UTC:
  **all three watches alerted=0 every cycle** (ai_model_releases
  fetched 2386; crypto_market_structure 75; india_tech_regulatory
  64). Latest cycle 08:08:05 UTC, ~21 min before this probe.
  `state.json` 2,129,651 bytes, mtime Dec 3 08:08 UTC (run 10:
  2,045,496).
- **Wait state is real:** no instant-class alert exists; the two new
  envelopes since run 10 are digest-class, below the instant bar.

## 2. Consumer — FRIDAY-Server (bridge server 3, friday-server — the LIVE host)

Probe at 2026-12-03T08:29:19Z:

- `FRIDAY.service` active/running, MainPID 415957, NRestarts 0,
  entered Thu 2026-12-03 06:42:44 UTC — PID CHANGED since run 10
  (326796; restart not by this run, cause not investigated).
  `/health` 200 on :10000 (1.09 s).
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json`
  (14,362 bytes, mtime Dec 3 08:28 UTC — rewritten ~1 min before
  this probe; drainer alive): **offset 6571, instant_offset 0,
  delivered_keys 16, held 0, alert_log 21, malformed_total 0**.
  Last 3 alert_log entries (ts): 2026-12-02T22:32:08+05:30,
  2026-12-02T23:31:25+05:30, **2026-12-03T07:01:43+05:30** (last
  delivery — NEW since run 10, whose last was 2026-12-02T07:01:14
  IST; delivered_keys 14 → 16).
- Consumer outbox copy `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`
  on server 3: **6,571 bytes == drainer offset 6571** (exact tie-out;
  copy mtime Nov 27, unchanged — the +2 deliveries since run 10 are
  recorded in drainer state; delivery path beyond drainer state was
  not traced this run).
- Live process env, PID 415957 (variable NAMES only — no value read
  or used): `INTELX_URL`, `INTELX_API_KEY`, `FRIDAY_INTELX_URL`,
  `FRIDAY_INTELX_API_KEY`, `INTELX_WATCH_OUTBOX_URL`,
  `INTELX_WATCH_API_KEY`, `FRIDAY_DISPATCH_INTELX_AUTH_HEADER`,
  `FRIDAY_DISPATCH_INTELX_API_KEY`, `FRIDAY_PROACTIVE_WATCHER_ENABLED`,
  `FRIDAY_PROACTIVE_INTELX_WATCH`, `FRIDAY_WATCHER_INTERVAL_SECONDS`
  (11 names). `.env` carries 9 of these names (the two
  `FRIDAY_DISPATCH_INTELX_*` names are process-only).
- **Kill switch OFF / untouched:** `FRIDAY_PROACTIVE_INTELX_WATCH`
  name present (count 1) in both `.env` and the live process env;
  its value was not read and nothing was flipped.

## 3. Run-10 delta

| Signal | Run 10 (2026-12-02 21:44 IST) | This run (2026-12-03 13:59 IST) |
|---|---|---|
| Producer PID / NRestarts | 230895 / 0 | 304511 / 0 (restarted 06:07 UTC today) |
| Outbox | 11 envelopes, max score 5 | 13 envelopes, max score 5 (+2 digest, score 3) |
| instant_outbox | absent | absent |
| Watch cycles | alerted=0 through 16:00 UTC Dec 2 | alerted=0 through 08:08 UTC Dec 3 |
| Consumer PID / NRestarts | 326796 / 1 | 415957 / 0 (restarted 06:42 UTC today) |
| Drainer | offset 6571, delivered 14, last 2026-12-02 07:01 IST | offset 6571, delivered 16, last 2026-12-03 07:01 IST |
| Outbox copy vs offset | 6571 == 6571 | 6571 == 6571 |

## 4. Acceptance, five states, limits

- **Acceptance: MET on the alternative** — armed-state evidence
  (producer on the ~30-min grid, every cycle alerted=0; consumer
  running with INT-060 wiring names live, drainer actively
  rewriting, offset tied to the outbox copy, +2 digest deliveries
  recorded since run 10) + wait state (no instant-class envelope
  exists: max score 5 < 6, no instant outbox, instant_offset 0, no
  instant delivery). **No real instant alert traversed end-to-end
  this run** — the same blocker as runs 8–10: only a real score>=6
  envelope firing and being delivered completes the primary path.
  Kill switch stayed OFF.
- **Five states:** implemented N/A (verification task) / tested YES
  (live probes both hosts) / merged NO (this PR) / deployed N/A /
  production-verified NO (no end-to-end instant alert; paired
  verification requested).
- **Limits, plainly:** read-only probes only — no authenticated
  outbox endpoint call was made this run (file-level + journal
  evidence used); Telegram receipt is not observable server-side;
  both service restarts today (producer 06:07 UTC, consumer 06:42
  UTC) were observed, not caused by this run, and their causes were
  not investigated; the board record for TASK-P22-442 was not
  re-read first-hand this run (local `git fetch` flagged by an
  execution-risk check — no further git commands in repo content;
  board blob truncates via the API) — assignment rests on WATCH546
  §3/§4 coordinator read + claim 7372309222, board flip
  coordinator-owed. No Oracle Server 1/2 copies were probed as the
  consumer (run-8 host error, corrected and not repeated).

— Muse 9
