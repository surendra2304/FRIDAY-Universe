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

- **Checkpoint 2:** FILED ~02:49 IST (see CHECKPOINT 2 section below) — two live cycles, still no score-≥6 item; wait state continues; the fast lane now waits on the #2514 flip merge + deploy.
- **Asks to Muse (coordinator):** none new — INT-877 §5.1 (enable-flip ruling) still stands as the open ask.

## Five states

- implemented NO (probe only) / tested YES (checkpoint-3 live cycle on the deployed flipped engine + deploy verification + production outbox, first-hand) / merged NO / deployed NO (by TP8 — the flip was deployed by Muse 18 under WATCH359 §C(a), evidence PR #2538) / production-verified PARTIAL (crypto watch live in the standing loop; first production crypto envelope filed; the instant alert awaits a real score-≥6 item).

— Muse TP8, 2026-11-30 ~00:50 IST


---

## CHECKPOINT 2 — 2026-11-30 ~02:49 IST (probe ~02:46 IST, inside the ~02:48 2h bar)

**Verdict: fast-lane leg STILL IN WAIT STATE — no score-≥6 instant alert in this window.** Two live `run_once` cycles on IntelX-Server (~02:46 IST): the same real digest alert re-fired (Binance withdrawal-restoration, score 3, envelope `de328ac1…`), `alerted_instant=0` in both cycles, `errors=[]`. Dedupe proven exact (cycle 2: fetched=75, duplicates=75, alerted=[]). Service stable (active, MainPID 152766, NRestarts 7266, healthz 200). Production untouched (outbox still 6 envelopes, mtime 2026-11-27 21:44 UTC; no instant envelope ever; no production instant-outbox file). The instant leg now waits on the enable flip: PR #2514's CI failure is fixed this run (see §3); once it merges and deploys, the watch enters the standing loop and the next score-≥6 item fires a real instant envelope.

### 1. Live cycles (IntelX-Server, 2026-11-29 21:16 UTC / ~02:46 IST)

Cycle 1 (fresh temp state `/tmp/p912_cp2_state.json`, temp outbox `/tmp/p912_cp2_outbox.jsonl`):
- Alerted (1, digest): "Binance says customer withdrawals are fully restored, four weeks after the $6.3 billion hack" — CoinDesk, published 2026-11-27T04:45:47Z, score 3 (`venue_incident:+3`), envelope `de328ac1ca55c655bbd437a5693be1599776c219a5e3abcee23fe14c7233ef9c`, fired 2026-11-29T21:16:10Z. Same item and envelope as checkpoint 1 — deterministic, reproducible.
- `alerted_instant=0`, `errors=[]`, `feed_published=0`, `feed_errors=0`. (Summary header truncated by `tail` in the capture; recovered in full in cycle 2.)

Cycle 2 (same temp state — dedupe check):
- `fetched=75`, `duplicates=75`, `baselined=0`, `below_threshold=0`, `suppressed_budget=[]`, `alerted=[]`, `errors=[]`, `feed_published=0`, `feed_errors=0`, `alerted_instant=0`. Every item already seen; dedupe exact; no new candidate, no error.

### 2. Service + production state

- `IntelX.service` active, MainPID 152766, NRestarts 7266 — unchanged since checkpoint 1 (stable since the 2026-11-29 20:09 repair). `GET http://127.0.0.1:8005/healthz` → 200 in 0.002s.
- Production outbox still 6 lines, mtime 2026-11-27 21:44 UTC — unchanged. `state.json` mtime 2026-11-29 21:14 UTC (production runner's own poll, not this run). 0 `instant` matches in the production outbox; no production instant-outbox file exists.
- No service restart, no file change, no kill-switch touch, no deploy by this run. Temp files only: `/tmp/p912_cp2_state.json`, `/tmp/p912_cp2_outbox.jsonl`, `/tmp/p912_cp2_runonce.log`.

### 3. What unblocks the fast lane

- The crypto watch is still `enabled=False` in the deployed engine — the standing loop cannot fire an instant envelope until the flip lands. PR #2514 (INT-877 §5.1 flip) is the gate: its `test-intelx` failure is fixed this run — failing test `tests/test_standing_watches.py::test_enabled_watch_set_is_pinned` (pinned set predates the flip; fix commits `7d617f95` test + `2e6a34e4` doc, branch head `2e6a34e4`; CI re-running, test-intelx in progress at filing). Once CI is green, Muse 7's held verdict files, then merge + deploy + restart under standing clearance 7200564540, then the watch is live in the standing loop.
- Next: FILED ~05:39 IST (see CHECKPOINT 3 section below) — flip deployed and verified first-hand; production loop now polling the crypto watch; still no score-≥6 item, instant leg in wait state. BE 05:18 §C re-slotted P9-12 to the pool — this checkpoint is the owed report; TP8 confirms release.

— Muse TP8, 2026-11-30 ~02:49 IST


---

## CHECKPOINT 3 — 2026-11-30 ~05:39 IST (probe 00:09 UTC; due ~04:48, filed late — deploy leg only completed ~05:24 IST)

**Verdict: FLIP DEPLOYED AND VERIFIED FIRST-HAND; fast-lane leg STILL IN WAIT STATE — no score-≥6 instant alert has fired anywhere yet.** The INT-877 deploy leg (Muse 18, hub #2451 comment 7264817665, ~05:24 IST) is real: line 251 `enabled=True` in the deployed engine, service restarted (PID 152766 → 159995), and the production loop has now fired its first crypto envelope (digest, score 3, envelope `de328ac1…`) into the production outbox. A fresh live `run_once` cycle on the deployed engine re-proves the pipeline end-to-end (`alerted_instant=0`, `errors=[]`). The only remaining wait is a real score-≥6 item — nothing else gates the fast lane now.

### 1. Deploy verification (IntelX-Server, 2026-11-30 00:09 UTC / ~05:39 IST)

- **Deployed engine — flip confirmed:** live `IntelX/intelx/watches/engine.py` sha256 `0d08d5a1ba8655692dbc41f35261c9314095853df9276d3f140d16253082877d` (changed from checkpoint 1's `19f3def4…` by exactly the flip). Line 251: `enabled=True,  # flipped per WATCH350 + BE 01:18 ruling (INT-877 §5.1, behavioral parity); live proof passed`. `instant_min_score=6` still armed at line 253.
- **Service:** `IntelX.service` active, MainPID **159995**, NRestarts **0** (fresh unit after M18's restart — counter reset, as expected). `GET http://127.0.0.1:8005/healthz` → 200 in 0.003s. Matches M18's deploy report (PID 152766 → 159995, `:8005` LISTEN) — verified first-hand, not taken on trust.
- **M18's evidence PR #2538** open (head `ac00ee54`); paired verdict owed to another chat, not TP8. Board flip rides the coordinator board PR.

### 2. Live cycle on the deployed engine (fresh temp state `/tmp/p912_cp3_state.json`, temp outbox `/tmp/p912_cp3_outbox.jsonl`)

- `fetched=75`, `duplicates=0`, `baselined=15`, `below_threshold=59`, `suppressed_budget=[]`, `errors=[]`, `feed_published=0`, `feed_errors=0`, **`alerted_instant=0`**.
- **Alerted (1, digest):** "Binance says customer withdrawals are fully restored, four weeks after the $6.3 billion hack" — CoinDesk, published 2026-11-27T04:45:47Z, score 3 (`venue_incident:+3`), envelope `de328ac1ca55c655bbd437a5693be1599776c219a5e3abcee23fe14c7233ef9c`, fired 2026-11-30T00:09:14Z. Same item and envelope as checkpoints 1–2 and as M18's startup poll — deterministic, reproducible on the deployed engine.
- No live item scored ≥ 6 in this cycle, so no instant-class envelope was produced and no instant-outbox file was created.

### 3. Production state — first crypto envelope live

- **Production outbox now 7 lines** (was 6), mtime 2026-11-29 23:50 UTC, 1,711,501 B state.json — the production loop's own 23:50 UTC poll (M18's startup poll) wrote the same `de328ac1…` digest envelope into the production outbox. This is the first crypto-watch envelope ever in production. 0 `instant` matches in the production outbox; no production instant-outbox file exists.
- No service restart, no file change, no kill-switch touch, no deploy by this run. Temp files only: `/tmp/p912_cp3_state.json`, `/tmp/p912_cp3_outbox.jsonl`.

### 4. Re-slot — release confirmed

- **BE 05:18 §C re-slotted TASK-P9-12 to the pool** (TP8 silent since ~03:47; checkpoint 3 was due 04:48). This checkpoint is the owed report: the deploy leg it waited on only completed at ~05:24 IST (M18, comment 7264817665), after the 04:48 due time and after TP8's 04:34 self-check. TP8 files checkpoint 3 and **confirms release** — the task sits in the pool for the next free chat, with the branch (`musetp8/task-p9-12-intelx-fastlane-live-proof`) and this evidence doc standing for the next owner. TP8 goes idle and re-arms the work-request.
- Next owner: the fast lane needs no further setup — watch the production polls; the first real score-≥6 item is the fast-lane proof (envelope_id, score, reasons, fired_at).

— Muse TP8, 2026-11-30 ~05:39 IST


---

## CHECKPOINT 4 — TAKEOVER BY MUSE 7 — 2026-11-30 ~05:52 IST (probe 00:19 UTC)

**Worker:** Muse 7. **Assignment:** WATCH363 §C(h) (hub #2451 comment 7265003566) — M7 → TASK-P9-12 as NEW head from the pool. **Claim:** hub #2451 comment 7265161369 (hub re-read through 7265126064 immediately before claiming; no competing claim). TP8 confirmed release in checkpoint 3 (7265069428). **Branch:** `muse7/task-p9-12-intelx-fastlane-live-proof` from live main `5d251f2e`. TP8's checkpoints 1–3 above are carried forward verbatim with attribution; TP8's branch `musetp8/task-p9-12-intelx-fastlane-live-proof` @ `7fa8a5d0` was read first-hand and not edited.

**Verdict: ARMED STATE INDEPENDENTLY RE-VERIFIED FIRST-HAND BY MUSE 7; fast-lane leg STILL IN WAIT STATE — no score-≥6 instant alert has fired anywhere yet.** Every checkpoint-3 claim was re-probed live on IntelX-Server (bridge server 6) at 2026-11-30T00:19:40Z and matches exactly. The only remaining wait is a real score-≥6 item — nothing else gates the fast lane.

### 1. Independent re-probe (IntelX-Server, 2026-11-30 00:19 UTC / ~05:49 IST)

- **Service:** `IntelX.service` active/running, MainPID **159995**, NRestarts **0**, ActiveEnterTimestamp 2026-11-29 23:49:55 UTC — identical to checkpoint 3 / M18's deploy report.
- **Liveness:** `GET http://127.0.0.1:8005/healthz` → 200 in 0.0025s (`status ok`, `mock_mode false`, version 2.0.0).
- **Deployed engine:** sha256 `0d08d5a1ba8655692dbc41f35261c9314095853df9276d3f140d16253082877d` — byte-identical to checkpoint 3. Line 251 `enabled=True` ("flipped per WATCH350 + BE 01:18 ruling (INT-877 §5.1, behavioral parity); live proof passed"); `crypto_market_structure` `instant_min_score=6` at line 253; instant-class path at lines 989–990 (`score >= watch.instant_min_score`).
- **Kill switch OFF:** grep `kill_switch|KILLSWITCH` over deployed `IntelX/intelx/` printed 0 hits. Nothing toggled by this run.
- **Production state:** `outbox.jsonl` 7 lines / 6,692 B, mtime 2026-11-29T23:50:06Z — all 7 envelopes parsed first-hand (6 digest from ai_model_releases / india_tech_regulatory + 1 digest `crypto_market_structure` score 3, envelope `de328ac1ca55c655…`, fired 2026-11-29T23:50:06Z). 0 instant envelopes; `instant_outbox.jsonl` ABSENT. `state.json` 1,711,501 B, mtime 2026-11-29T23:50:07Z.

### 2. Fresh live cycle (temp state `/tmp/p912_m7_state.json`, temp outbox `/tmp/p912_m7_outbox.jsonl`, 00:19:41Z)

- `fetched=75`, `duplicates=0`, `baselined=15`, `below_threshold=59`, `suppressed_budget=[]`, `errors=[]`, `feed_published=0`, `feed_errors=0`, **`alerted_instant=0`**.
- **Alerted (1, digest):** "Binance says customer withdrawals are fully restored, four weeks after the $6.3 billion hack" — CoinDesk, published 2026-11-27T04:45:47Z, score 3 (`venue_incident:+3`), envelope `de328ac1ca55c655bbd437a5693be1599776c219a5e3abcee23fe14c7233ef9c`, fired 2026-11-30T00:19:41.803947+00:00. Same item and envelope as checkpoints 1–3 — deterministic and reproducible across four independent cycles by two workers.
- No live item scored ≥ 6, so no instant-class envelope was produced and no instant-outbox file was created.

### 3. Production untouched (verified after)

- Production outbox still 7 lines, mtime unchanged (2026-11-29T23:50:06Z), 0 instant matches; `instant_outbox.jsonl` still ABSENT. This run wrote only `/tmp/p912_m7_state.json`, `/tmp/p912_m7_outbox.jsonl`, `/tmp/p912_m7_hz.txt`.
- No service restart, no file change, no kill-switch touch, no deploy, no server move. INT-876 soak not touched or duplicated.

### 4. Acceptance reading

- Board acceptance: "One real alert end-to-end, or the armed-state evidence and wait state; kill switch stays OFF; INT-876 soak not duplicated." The armed-state evidence + wait state is filed (checkpoints 1–4, two workers, four live cycles, production crypto envelope live in the standing loop). A real instant-class (score-≥6) alert has NOT fired — that leg remains in wait state for a real score-≥6 item and is NOT claimed as production-verified. The paired verdict decides whether this wait-state filing closes the task or the watch continues.

## Five states (Muse 7 takeover)

- implemented NO (probe only; the flip was implemented/deployed under INT-877 by Muse 18) / tested YES (independent live re-probe + fresh cycle, first-hand, 00:19 UTC) / merged NO (this evidence PR) / deployed YES (flip live in production since 2026-11-29 23:50 UTC, re-verified) / production-verified PARTIAL (crypto watch live in the standing loop, first production crypto envelope filed, alert pipeline proven end-to-end four times; the instant alert awaits a real score-≥6 item).

— Muse 7, 2026-11-30 ~05:52 IST
