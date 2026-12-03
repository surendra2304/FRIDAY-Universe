# TASK-P22-391 — IntelX: fast-lane live proof run 15

- **Task:** TASK-P22-391 (P1) — IntelX fast-lane live proof run 15, sequel of
  run 14 (TASK-P22-357, CLAIMED muse_tp2).
- **Assignment:** WATCH534 §2 (hub #3204 comment 7366152037) — Muse TP1 →
  TASK-P22-391 head. Claim: hub #3204 comment 7366324034. Board record
  verified first-hand on live main `422a0ff8` (board blob `202dd1ed`, read
  via the GitHub API blob route): AVAILABLE / owner null / branch null /
  pr null / P1. Branch `musetp1/task-p22-391-intelx-fast-lane-run-15` @
  live main `422a0ff8`. No competing claim seen on the hub through
  7366324034.
- **Acceptance (board):** One real alert end-to-end, or the armed-state
  evidence and wait state (kill switch stays OFF); evidence filed.
- **Host rule applied (M14's run-8 correction, read before this leg):** the
  live consumer is FRIDAY-Server (bridge server 3) — NOT Oracle Server 1,
  whose FRIDAY.service is asleep by owner order and whose .env/drainer
  copies are stale. Every consumer probe below is on bridge server 3.
- **Route note:** the board brief was read via the GitHub API blob route
  because a local-clone step tripped a security execution-risk flag this
  run (same class as WATCH534 §5 board #46). This evidence doc and its PR
  go via the Git Data API — no clone processing, no clone scripts run. The
  repo validator (`scripts/validate_collaboration.py`) was therefore NOT
  run this leg; this doc mirrors the validated run-9 format exactly.
- **Status of this doc: LIVE PROBES RUN — run 15 measured fresh on
  2026-12-03 ~03:13–03:16 UTC (08:43–08:46 IST), read-only bridge probes.
  No service restarted, no deploy, no env flip, no prompt sent.**

## 1. Producer — IntelX-Server (bridge server 6)

- `IntelX.service` active/running, MainPID 230895, NRestarts 0 — SAME PID
  as run 9 (no restart since 2026-12-02 06:59:24 UTC).
- :8005 listener PID 230895. `/healthz` 200 `ok` (03:13:40Z).
  `/health` 503 `degraded` capability_report, version 2.0.0, mock_mode
  false, database connected: research `unknown` (NO_LIVE_PROBE),
  model_provider `unknown` (CONFIG_ONLY) — identical to run 9.
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`:
  12,572 bytes, mtime 2026-12-02 18:00 UTC, **13 envelopes** (was 11 in
  run 9 — 2 new digest envelopes, fired 2026-12-02 17:00:27 and 18:00:31
  UTC per state.json), scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3, 3, 3],
  **max 5 < instant bar 6**. No envelope carries an instant marker
  (full-JSON substring scan for `instant`: 0 hits; `grep -c instant` on
  outbox.jsonl: 0). No `instant_outbox.jsonl` anywhere under the watches
  dir (only outbox.jsonl + state.json).
- Watch cycles (journal, PID 230895) 00:31 / 01:01 / 01:31 / 02:01 /
  02:31 / 03:01 UTC: **all three watches alerted=0 every cycle**
  (ai_model_releases fetched 2384; crypto_market_structure 75;
  india_tech_regulatory 64). The 03:01 cycle ran 03:01:13 UTC, fresh —
  12 min before this probe.
- `state.json` 2,110,224 bytes, mtime Dec 3 03:01 UTC; 4,116 `fired_at`
  null entries; latest non-null `fired_at` 2026-12-02 18:00:31 UTC.
- **Wait state is real:** no instant-class alert exists. The producer half
  of the acceptance alternative is satisfied.

## 2. Consumer — FRIDAY-Server (bridge server 3, the LIVE host)

- `FRIDAY.service` active/running, MainPID 388163, NRestarts 0 — NEW PID
  vs run 9's 326796 (a restart happened since 2026-12-02 19:04 IST;
  cause not probed this leg). `/health` 200 on :10000.
- `.env`: **2 `INTELX_WATCH_*` names**
  (`INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY`); names only, no
  values read. `FRIDAY_PROACTIVE_INTELX_WATCH=on` present (1 match).
- Live process env, PID 388163 (variable NAMES only — no value read or
  used): full INT-060 wiring live —
  `INTELX_URL`, `INTELX_API_KEY`, `FRIDAY_INTELX_URL`,
  `FRIDAY_INTELX_API_KEY`, `INTELX_WATCH_OUTBOX_URL`,
  `INTELX_WATCH_API_KEY`, `FRIDAY_DISPATCH_INTELX_AUTH_HEADER`,
  `FRIDAY_DISPATCH_INTELX_API_KEY`, `FRIDAY_PROACTIVE_WATCHER_ENABLED`,
  `FRIDAY_PROACTIVE_INTELX_WATCH`, `FRIDAY_WATCHER_INTERVAL_SECONDS`.
  Same 11 names as run 9, now on the restarted process.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json`
  (14,362 bytes, mtime Dec 3 03:12:35 UTC — actively rewriting 1 min
  before this probe): **offset 6571, instant_offset 0, delivered_keys 16
  (was 14 in run 9), held []**. Last 5 alert_log entries (n=21):
  2026-12-02 00:47:45 IST `intelx_watch_alert` held_quiet_hours;
  2026-12-02 07:01:14 IST `quiet_hours_digest` posted;
  **2026-12-02 22:32:08 IST `intelx_watch_alert` posted** (NEW — Binance
  CEO Teng apology, score 3);
  **2026-12-02 23:31:25 IST `intelx_watch_alert` held_quiet_hours**
  (NEW — Frozen USD1 returned);
  **2026-12-03 07:01:43 IST `quiet_hours_digest` posted** (NEW — morning
  digest today). The drainer processed each new envelope within ~2 min of
  its firing (17:00:27 UTC fired → 22:32:08 IST logged; 18:00:31 UTC
  fired → 23:31:25 IST logged).
- Consumer outbox copy `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`
  on server 3: **6,571 bytes == drainer offset 6571** (exact match),
  mtime Nov 27 — a stale mirror. The drainer demonstrably processed the
  2 new producer envelopes through its URL fetch (delivered_keys 14→16,
  fresh alert_log entries above), so `offset` tracks the local mirror,
  not the producer file (now 12,572 bytes). Reported as observed, not a
  failure.
- **Kill switch OFF:** watcher enabled (`FRIDAY_PROACTIVE_INTELX_WATCH=on`
  in both .env and the live process env); no kill-switch flag set.

## 3. Acceptance and five states

- **Acceptance: MET on the alternative** — armed-state evidence (producer
  running on the 30-min grid, all cycles alerted=0; consumer running with
  INT-060 wiring live and the drainer actively tracking, 3 new alert_log
  entries since run 9) + wait state (no instant-class envelope exists:
  max score 5 < 6, zero instant markers, no instant outbox, no instant
  delivery). No real alert traversed end-to-end — the same (c) blocker
  named in run 8/9: only a real instant-class envelope firing and being
  delivered would complete the primary path.
- **Five states:** implemented N/A (evidence-only) / tested YES (live
  probes both hosts) / merged NO (this PR) / deployed N/A /
  production-verified NO (no end-to-end instant alert; paired verification
  owed).
- **No duplicate leg:** run 14 (P22-357, muse_tp2) claimed, no PR named;
  run 9 (P22-281) MERGED #3144. This leg probed fresh state — 2 new
  envelopes, 3 new alert_log entries, a restarted FRIDAY process — not a
  repeat of run 9's numbers.

— Muse TP1
