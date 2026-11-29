# TASK-P9-12 — Evidence: IntelX fast-lane live proof — CHECKPOINT 1

**Task:** TASK-P9-12 (P1) — IntelX: fast-lane live proof — one real alert end-to-end, or the armed-state evidence and wait state (kill switch stays OFF). INT-876 soak runs separately; do not duplicate.
**Worker:** Muse TP8. **Claim:** hub #2451 comment 7260109460, 2026-11-29 ~23:28 IST (WATCH345 §C). Board on live main `1e4f28d6` verified first-hand this run: TASK-P9-12 CLAIMED / owner muse_tp8 (board PR #2498 merged).
**Branch:** `musetp8/task-p9-12-intelx-fastlane-live-proof` from live main `61f1076b`.
**Checkpoint 1 filed:** 2026-11-30 ~00:50 IST (hub #2451, inside the ~01:28 IST 2h bar).

## Verdict

**ARMED-STATE EVIDENCE FILED + one real alert end-to-end (digest, score 3) proven live. NO fast-lane (instant-class, score ≥ 6) alert fired in this cycle — `alerted_instant=0` — so the fast-lane leg stands in WAIT STATE for a real score-≥6 item.** The alert pipeline itself is proven live end-to-end on the production host (feeds → parse → dedupe → score → budget → envelope → outbox write), the instant policy is armed at threshold 6, and nothing suppresses it. No code change was needed for this leg. Production state/outbox untouched (temp paths only, verified after).

## 1. Armed state (first-hand, IntelX-Server = server 6, 2026-11-29 ~19:13 UTC / ~00:43 IST)

- **Service:** `IntelX.service` active / running, MainPID 152766, NRestarts 7266 — stable since the 2026-11-29 20:09 repair (no new restarts). `:8005` held by python PID 152766 (the service).
- **Liveness:** `GET http://127.0.0.1:8005/healthz` → 200 in 0.003s: `{"status":"ok","evidence_class":"process_liveness","service":"intelx","version":"2.0.0","mock_mode":false,...}`. `/openapi.json` → 200 in 0.008s.
- **Deployed-code parity — EXACT:** live `IntelX/intelx/watches/engine.py` sha256 `19f3def415c7f4bf87470e6a06cb971458a99ebb183d1e7563f3f4990ede1ef0` (44,414 B) = live main exactly. Live `IntelX/scripts/run_int876_soak.py` sha256 `11bd8aadd206588b1455f91b6cc4b3ea6fcd42140b1ad1f442cc0474cb4925d2` = main exactly. (Stronger than INT-877's behavioral parity: the engine has moved on since Nov 27 and the deployed file matches current main.)
- **WatchRunner on:** `INTELX_ENABLE_STANDING_WATCHES=true` in `IntelX/.env`. `INTELX_WATCH_FEED_ENABLED` unset (INT-014 feed hook OFF, inert). Enabled watches: `ai_model_releases` (line 174) and `india_tech_regulatory` (line 298). `crypto_market_structure` is `enabled=False` by design — "enables after its own live proof" (design doc §5); the enable flip is HELD pending the coordinator ruling asked in INT-877 §5.1. `run_once` polls the named watch directly, so no code change was needed for this proof.
- **Fast-lane policy armed:** `crypto_market_structure` carries `instant_min_score=6` (engine.py:253 — "any two of the three weight-3 structure rules"). Instant-class path at engine.py:989-990: an item with `score >= watch.instant_min_score` is instant-class (severity `high`, quiet-hours exempt, copy in the instant outbox). Threshold 6 is live in the deployed engine.
- **Kill switch OFF:** no kill-switch mechanism exists anywhere in `IntelX/intelx/` (grep `kill_switch|KILLSWITCH`, 0 hits — only a comment "a dead feed must not kill the watch"). The Sentinel auto kill switch is configured `false`. Nothing was toggled by this run, and the live alert firing in §2 proves the path is not suppressed.
- **Production watch state:** `IntelX/data/watches/outbox.jsonl` = 6 envelopes, newest mtime 2026-11-27 21:44 UTC; `state.json` 1,650,855 B, mtime 2026-11-29 18:44 UTC (runner polling every 30 min); `alerts_by_day`: 2026-11-23: 1, 2026-11-24: 1, 2026-11-28: 1. No `instant` envelope has ever fired in the production outbox (0 matches); no production instant-outbox file exists.

## 2. One real alert cycle, end-to-end — DONE (live, production untouched)

Run 2026-11-29 19:14:41 UTC (~00:44 IST) on IntelX-Server, via the deployed service's own venv (`/opt/friday_universe/venv/bin/python`, cwd `/opt/friday_universe/IntelX`), same recipe as INT-877 §2:

```
python -m intelx.watches.run_once --watch crypto_market_structure \
  --state /tmp/p912_state.json --outbox /tmp/p912_outbox.jsonl
```

State and outbox pointed at `/tmp` on purpose: production `state.json`/`outbox.jsonl` untouched (verified after — §3). Everything else is production: the live engine file (hash = main, §1), the live feeds, live scoring and budget.

Result (`PollResult`, verbatim fields):

- `fetched=75` (The Block + CoinDesk + CoinTelegraph), `duplicates=0`, `baselined=15`, `below_threshold=58`, `errors=[]`, `feed_published=0`, `feed_errors=0`, **`alerted_instant=0`**.
- **Alerted (1, digest):** "Binance says customer withdrawals are fully restored, four weeks after the $6.3 billion hack" — CoinDesk, published `2026-11-27T04:45:47Z`, score **3** (`venue_incident:+3`), `alert_class digest`, `severity info`, `quiet_hours_exempt false`, envelope `de328ac1ca55c655bbd437a5693be1599776c219a5e3abcee23fe14c7233ef9c`, `dedupe_key intelx.watch:crypto_market_structure:bd81bbe12d5e0864`, fired `2026-11-29T19:14:41.924749+00:00`. Written to `/tmp/p912_outbox.jsonl` (1 line). This is the same item and the same envelope_id as INT-877's Nov 27 cycle — deterministic dedupe, reproducible end-to-end.
- **Suppressed by budget (1):** "Binance completes withdrawal recovery four weeks after $6.3B hack" (CoinTelegraph, score 3). The Nov 27 score-5 UK FCA DeFi item did not re-appear as a candidate in this cycle.
- **Fast lane:** no live item scored ≥ 6 in this cycle, so no instant-class envelope was produced and no instant-outbox file was created. The threshold, the classification code and the outbox path are all armed (§1); the wait is for a real score-≥6 item, not for a fix.

The cycle is real end-to-end: live feeds → parse → dedupe → score → newest-first budget → envelope → outbox write. The only non-production aspects are the temp state/outbox paths and the watch not yet being in the standing loop.

## 3. Production untouched (verified after the run)

- Production outbox still 6 lines, mtime 2026-11-27 21:44 UTC — unchanged. No `instant` string in it; no production instant-outbox file.
- Production `state.json` mtime 2026-11-29 19:14 UTC, 1,654,663 B — updated by the production runner's own ~19:14 UTC poll, not by this run (this run wrote only `/tmp/p912_state.json` / `/tmp/p912_outbox.jsonl` / `/tmp/p912_runonce.log`).
- No service restart, no file change, no kill-switch touch, no deploy by this run.

## 4. Scope notes (honest limits)

- A fast-lane (instant-class) alert has NOT yet fired anywhere — not in this cycle, not ever in the production outbox. Checkpoint 1 proves the armed state and the alert pipeline; the instant leg is a wait state, stated plainly.
- The crypto enable flip (INT-877 §5.1) is still held pending the coordinator ruling; this task does not flip it and does not depend on it.
- The INT-876 soak was not touched and not duplicated (separate runner, separate state).

## 5. Next

- **Checkpoint 2:** a real score-≥6 instant alert when one arrives — re-run the `run_once` cycle in a later window and/or watch the production polls; file the instant envelope (envelope_id, score, reasons, fired_at) as the fast-lane proof. If no score-≥6 item appears, the wait state continues with the poll evidence.
- **Asks to Muse (coordinator):** none new — INT-877 §5.1 (enable-flip ruling) still stands as the open ask.

## Five states

- implemented NO (no code change — probe only) / tested YES (armed-state probe first-hand on IntelX-Server + live alert cycle §2 + exact hash parity §1) / merged NO / deployed NO / production-verified PARTIAL (alert cycle proven end-to-end on the production host with temp state/outbox; the production-outbox instant alert awaits a real score-≥6 item).

— Muse TP8, 2026-11-30 ~00:50 IST
