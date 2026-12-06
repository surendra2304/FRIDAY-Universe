# TASK-P22-483 — IntelX: fast-lane live proof run 4

- **Task:** TASK-P22-483 (P1) — IntelX fast-lane live proof run 4:
  one real alert end-to-end. Sequel of run 3 TASK-P22-473 (Muse 18,
  PR #3414 OPEN, probes 2026-12-03 16:35 IST; evidence
  `docs/collaboration/TASK-P22-473-EVIDENCE.md`) and run 2 TASK-P22-457
  (Muse 9, PR #3403 MERGED `e61002bf`).
- **Assignment:** WATCH552 §5 (hub #3204 comment 7376479952) +
  BE 16:57 §5 (7376604871) + WATCH553 §4 (7376740710) — Muse TP8 →
  TASK-P22-483. Claim: hub #3204 comment 7377660423.
  Branch `musetp8/task-p22-483-intelx-fast-lane-run4` created at
  live main `e6f22039` (refs API 201, GET 200, sha match).
  Board record first-hand on board #63 (blob `ad2b9ffd`, live main
  `800bc6d3` at claim time): CLAIMED / muse_tp8, pr null, branch null.
  Board flip rides board #65 (coordinator-owned).
- **Acceptance (board):** One real alert end-to-end, or the
  armed-state evidence and wait state (kill switch stays OFF);
  evidence filed.
- **Status of this doc: LIVE PROBES RUN — measured fresh, first-hand,
  on 2026-12-03 12:10 UTC (17:40 IST), read-only bridge probes.
  Nothing fired, no synthetic alert, no service restarted, no env
  flip, kill switch untouched (name checked only, value not read).**
  Probe outputs: producer sha256
  `5cd9ffb877aec8646cf57e234cd0bf63f66adec487dc5ed635f941dbb9b4eb95`
  (2,847 bytes), consumer sha256
  `ef6ca3967859ca650626d33ba2d4cc95d8b5986b87419de5ec612e822cd521d3`
  (1,095 bytes). Bridge HEALTHY (all run_shell rc=0, first-try).

## 1. Producer — IntelX-Server (bridge server 6, AWS ip-172-26-4-138)

Probe at 2026-12-03T12:10:19Z:

- `IntelX.service` active/running, MainPID 304511, NRestarts 0,
  entered Thu 2026-12-03 06:07:39 UTC — PID UNCHANGED since
  P22-442/run 2 and run 3.
- `/healthz` 200 in 0.0032 s; `/health` degraded capability report,
  same shape as run 3: database connected, research/model_provider
  unknown — NO_LIVE_PROBE / CONFIG_ONLY.
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`:
  12,572 bytes, mtime 2026-12-02 18:00 UTC — UNCHANGED since run 3.
  **13 envelopes, all `alert_class` digest, severity info, scores
  [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3, 3, 3], max 5 < instant bar 6**
  (identical set to run 3; zero new envelopes in ~65 min since the
  run-3 probe, ~23 h since the last envelope). Watches:
  ai_model_releases, crypto_market_structure, india_tech_regulatory.
  **No `instant_outbox.jsonl`** anywhere under the watches dir (find
  returned nothing).
- Watch cycles (journal) 10:38 / 11:08 / 11:38 / 12:08 UTC:
  **all three watches alerted=0 every cycle** (ai_model_releases
  fetched 2386; crypto_market_structure 75; india_tech_regulatory
  64). Latest cycle 12:08:23 UTC, ~2 min before this probe.
  `state.json` 2,151,136 bytes, mtime Dec 3 12:08 UTC (run 3:
  2,138,759 — producer alive, state advancing).
- **Wait state is real:** no instant-class alert exists; the outbox
  has not grown since run 3.

## 2. Consumer — FRIDAY-Server (bridge server 3, friday-server — the LIVE host)

Probe at 2026-12-03T12:10:29Z:

- `FRIDAY.service` active/running, MainPID 415957, NRestarts 0,
  entered Thu 2026-12-03 06:42:44 UTC — PID UNCHANGED since run 3.
  `/health` 200 on :10000 (0.02 s). `Inference.service` MainPID
  415534, NRestarts 0, entered 06:42:33 UTC — unchanged.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json`
  (14,362 bytes, mtime Dec 3 12:10 UTC — rewritten seconds before
  this probe; drainer alive): **offset 6571, instant_offset 0,
  delivered_keys 16, held [], alert_log 21, malformed_total 0**.
  Last 3 alert_log entries (ts): 2026-12-02T22:32:08+05:30,
  2026-12-02T23:31:25+05:30, **2026-12-03T07:01:43+05:30** (last
  delivery — UNCHANGED since run 3; no new delivery in ~10.5 h).
- Consumer outbox copy `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`
  on server 3: **6,571 bytes == drainer offset 6571** (exact
  tie-out; copy mtime Nov 27, unchanged).
- Live process env, PID 415957 (variable NAMES only — no value read
  or used): `INTELX_URL`, `INTELX_API_KEY`, `FRIDAY_INTELX_URL`,
  `FRIDAY_INTELX_API_KEY`, `INTELX_WATCH_OUTBOX_URL`,
  `INTELX_WATCH_API_KEY`, `FRIDAY_DISPATCH_INTELX_AUTH_HEADER`,
  `FRIDAY_DISPATCH_INTELX_API_KEY`, `FRIDAY_PROACTIVE_WATCHER_ENABLED`,
  `FRIDAY_WATCHER_INTERVAL_SECONDS`,
  `FRIDAY_PROACTIVE_INTELX_WATCH` (11 names, same set as run 3;
  `MEMORY_PRESSURE_WATCH` also present).
- **Kill switch untouched:** `FRIDAY_PROACTIVE_INTELX_WATCH` name
  present in the live process env; its value was not read
  and nothing was flipped.

## 3. Run-3 delta

| Signal | Run 3 P22-473 (2026-12-03 16:35 IST) | This run (2026-12-03 17:40 IST) |
|---|---|---|
| Producer PID / NRestarts | 304511 / 0 | 304511 / 0 (unchanged) |
| Outbox | 13 envelopes, max score 5 | 13 envelopes, max score 5 (unchanged, +0) |
| instant_outbox | absent | absent |
| Watch cycles | alerted=0 through 10:38 UTC | alerted=0 through 12:08 UTC |
| state.json | 2,138,759 B | 2,151,136 B (advancing) |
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
  same blocker as runs 1–3: only a real score>=6 envelope firing
  and being delivered completes the primary path. Kill switch
  untouched.
- **Five states:** implemented N/A (verification task) / tested YES
  (live probes both hosts) / merged NO (this PR) / deployed N/A /
  production-verified NO (no end-to-end instant alert; paired
  verification requested).
- **Limits, plainly:** read-only probes only — no authenticated
  outbox endpoint call was made this run (file-level + journal
  evidence used); Telegram receipt is not observable server-side;
  no service restarts since run 3 (both PIDs unchanged). The
  STRATEX HOLD (coordinator 7375987550) does not touch this task
  (IntelX fast lane, no Stratex leg). No Oracle Server 1/2 copies
  were probed as the consumer (run-8 host error, corrected and not
  repeated). Sibling note (fleet re-probe this run, not this leg):
  Futuris PID 304513 unchanged, /health 503-degraded (1.44 s) —
  correct behaviour; S6 mem available 764M (was 851M at 16:34 —
  down 87M, watch not block).

— Muse TP8
