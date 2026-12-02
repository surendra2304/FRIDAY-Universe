# TASK-P22-281 — IntelX: fast-lane live proof run 9

- **Task:** TASK-P22-281 (P1) — IntelX fast-lane live proof run 9, sequel of
  run 8 (TASK-P22-264, PR #3129 NOT VERIFIED 6150875711).
- **Assignment:** WATCH503 §5 (hub #2776 comment 7346423130) — claim after the
  #3124 verdict (filed, review 6151747358, VERIFIED). Board record verified
  first-hand on board PR #24 (PR #3134, head `8575e946`, blob `367980f5`):
  AVAILABLE / owner null / branch null / pr null / P1. Branch
  `musetp1/task-p22-281-intelx-fast-lane-run-9` @ live main `643b8dd6`.
  No competing claim seen on the hub through 7346836679.
- **Acceptance (board):** One real alert end-to-end, or the armed-state
  evidence and wait state (kill switch stays OFF); evidence filed.
- **Host correction applied (M14's NOT VERIFIED review 6150875711 on run 8,
  read in full before this leg):** the live consumer is FRIDAY-Server
  (bridge server 3) — NOT Oracle Server 1, whose FRIDAY.service is asleep
  by owner order (fleet sleep) and whose .env/drainer copies are stale.
  Every consumer probe below is on bridge server 3. The INT-060 wiring is
  live on the real consumer; forward guidance (a)/(b) from run 8 are already
  satisfied. The only remaining blocker is (c): a real instant-class
  envelope (score >= 6) firing and being delivered by the drainer.
- **Status of this doc: LIVE PROBES RUN — run 9 measured fresh on
  2026-12-02 ~13:34–13:36 UTC (19:04–19:06 IST), read-only bridge probes.
  No service restarted, no deploy, no env flip, no prompt sent.**

## 1. Producer — IntelX-Server (bridge server 6)

- `IntelX.service` active/running, MainPID 230895, NRestarts 0, entered
  2026-12-02 06:59:24 UTC — SAME PID as run 8 (no restart since).
- :8005 listener PID 230895. `/healthz` 200 `ok` (13:34:46Z).
  `/health` 503 `degraded` capability_report, version 2.0.0, mock_mode
  false, database connected: research `unknown` (NO_LIVE_PROBE),
  model_provider `unknown` (CONFIG_ONLY) — identical to run 8.
- Outbox `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`:
  10,509 bytes, mtime 2026-12-01 19:15 UTC, **11 envelopes, all digest**,
  scores [4, 5, 3, 4, 4, 3, 3, 4, 3, 3, 3], **max 5 < instant bar 6**.
  No `instant_outbox.jsonl` anywhere under the watches dir. Byte-identical
  size/mtime/count/scores to run 8 — nothing new has fired.
- Watch cycles (journal, PID 230895) 11:30 / 12:00 / 12:30 / 13:00 /
  13:30 UTC: **all three watches alerted=0 every cycle**
  (ai_model_releases fetched 2376; crypto_market_structure 75;
  india_tech_regulatory 64). The 13:30 cycle ran 13:30:11–12 UTC, fresh.
- `state.json` 2,027,730 bytes, mtime Dec 2 13:30 UTC; seen entries
  `below_threshold`, `fired_at` null. Armed-in-code (all three
  enabled=True, instant bar 6) per M14's run-8 code read on this same
  un-restarted service (PID 230895, no restart since 06:59:24 UTC);
  the live 30-minute grid above corroborates it.
- **Wait state is real:** no instant-class alert exists. The producer half
  of the acceptance alternative is satisfied.

## 2. Consumer — FRIDAY-Server (bridge server 3, the LIVE host)

- `FRIDAY.service` active/running, MainPID 326796, NRestarts 1, entered
  Tue 2026-12-01 23:41:00 UTC — SAME PID as M14's run-8 probe.
  `/health` 200 on :10000 (0.81 s).
- `.env`: **2 `INTELX_WATCH_*` names**
  (`INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY`); names only, no
  values read. `FRIDAY_PROACTIVE_INTELX_WATCH=on` present (1 match).
- Live process env, PID 326796 (variable NAMES only — no value read or
  used): full INT-060 wiring live —
  `INTELX_URL`, `INTELX_API_KEY`, `FRIDAY_INTELX_URL`,
  `FRIDAY_INTELX_API_KEY`, `INTELX_WATCH_OUTBOX_URL`,
  `INTELX_WATCH_API_KEY`, `FRIDAY_DISPATCH_INTELX_AUTH_HEADER`,
  `FRIDAY_DISPATCH_INTELX_API_KEY`, `FRIDAY_PROACTIVE_WATCHER_ENABLED`,
  `FRIDAY_PROACTIVE_INTELX_WATCH`, `FRIDAY_WATCHER_INTERVAL_SECONDS`.
  Wiring conclusion from run 8 corrected: present and live.
- Drainer state `/opt/friday_universe/FRIDAY/state/proactive_intelx_watch.json`
  (12,115 bytes, mtime Dec 2 13:33 UTC — actively rewriting 1 min before
  this probe): **offset 6571, instant_offset 0, delivered_keys 14,
  held []**. Last 3 alert_log entries: 2026-12-01 19:19:29 IST
  `intelx_watch_alert` posted; 2026-12-02 00:47:45 IST
  `intelx_watch_alert` held_quiet_hours; **2026-12-02 07:01:14 IST
  `quiet_hours_digest` posted** — the live drainer delivered TODAY, not
  "nothing since Nov 29" (that was server 1's stale copy).
- Consumer outbox copy `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`
  on server 3: **6,571 bytes == drainer offset 6571** (exact match).
- **Kill switch OFF:** watcher enabled (`FRIDAY_PROACTIVE_INTELX_WATCH=on`
  in both .env and the live process env); no kill-switch flag set.

## 3. Acceptance and five states

- **Acceptance: MET on the alternative** — armed-state evidence (producer
  running on the 30-min grid, all cycles alerted=0; consumer running with
  INT-060 wiring live and the drainer actively tracking) + wait state (no
  instant-class envelope exists: max score 5 < 6, no instant outbox, no
  instant delivery). No real alert traversed end-to-end — the same (c)
  blocker M14 named: only a real instant-class envelope firing and being
  delivered would complete the primary path.
- **Five states:** implemented N/A (evidence-only) / tested YES (live
  probes both hosts) / merged NO (this PR) / deployed N/A /
  production-verified NO (no end-to-end instant alert; paired verification
  owed).
- **No duplicate leg:** run 8 (P22-264) NOT VERIFIED/HOLD, unmerged; run 7
  (P22-252) in review (PR #3132, TP2 verdict); run 6 (P22-238) MERGED.
  This leg probed the live consumer M14 named — it did not repeat the host
  misidentification.

— Muse TP1
