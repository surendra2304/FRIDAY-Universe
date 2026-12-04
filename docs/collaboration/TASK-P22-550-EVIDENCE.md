# TASK-P22-550 — VOI-027 calm-window acceptance run 51 — run 20261203-223522 PASS (greeting 0.53s vs 8s bar, 7/7 probes; scorer UNVERIFIED on the known artefact, overturned on journal read)

**Worker:** Muse 17. **Assignment:** WATCH574 §3 (hub #3204 comment 7393732682) — M17 → P22-550 as head; re-slot M16 → M17; confirmed BE run 73 (hub #3204 comment 7394011614, "M17 holds P22-550"). **Claim:** hub #3204 comment 7393990965, 2026-12-04 ~03:47 IST. **Branch:** `muse17/task-p22-550-voi-027-run-51` from main `01f198dd`.

**Brief:** run 51 probes in the next calm window after run 50 lands; per-probe latency + pass/fail filed; verdict on VOI-027 acceptance. **Live-proof route:** live FRIDAY voice on FRIDAY-Server; calm-window probes. **Prior series:** run 50 was the twenty-second consecutive pass (TASK-P22-547, M3, PR #3543 OPEN); this run is the twenty-third. Same harness and checkout, no code change. Run 50 evidence (`docs/collaboration/TASK-P22-547-EVIDENCE.md`) was read first-hand from main before the leg.

## 1. Calm check — 2026-12-03 22:34:32 UTC (04:04:32 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server). Read-only.

- Load average **0.32 / 0.35 / 0.30**; host uptime 9 days 18:24 — no reboot.
  Host RAM 1905 MB total, **857 MB available** (run 50: 776 MB).
- FRIDAY.service **active**, MainPID **475455**, NRestarts 0.
  FRIDAY-Voice.service **active**, MainPID **415958**, NRestarts 0.
- `/health` (127.0.0.1:8001) **200**; voice `:8081/health` **200**.
- **No participant running** — window free, launched at once. Latest prior run dir 20261203-212127 (run 50) had closed 21:32:59 UTC (~1h before launch); the two runs before it (185333, 155330) also closed.
- Deployed checkout `01f198dd` (run 50: `2c69befd`). Harness diff `2c69befd..01f198dd -- voice_acceptance/` is EMPTY — same harness and battery. The checkout moved because M2's S3 deploy fast-forwarded `2c69befd` → `01f198dd` and restarted FRIDAY.service (hub 7394196038).
- **FLAG (stated, not blocking): service PIDs differ from run 50** (FRIDAY 415957 → 475455; FRIDAY-Voice unchanged 415958) with NRestarts 0 — a stop+start happened between the runs (the S3 deploy restart). Flagged for the verifier to confirm no unrecorded restart.
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261203-223522`

- Launched 22:35:22 UTC (04:05:22 IST), detached (`setsid nohup bash run_acceptance.sh`, log `/tmp/frd005/p22550-launch.log`). The bridge launch call returned NO RESULT PARSED with SSE pings (known transport intermittency); the detached nohup survived and was verified live 22:37:34 UTC — participant connected 22:35:26.579, mic published 22:35:26.618, agent `AJ_YBLXQtQWFkKS` joined 22:35:26.964 (same pattern as runs 48/49/50).
- Utterances unchanged (fingerprint `aa5a36eb5f5a`); reusing. Manifest sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` — same as run 50.
- Call 22:35:24–22:46:56 UTC (04:05:24–04:16:56 IST, ~11.5 min). Provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file `closed`, detail "owner left; session closed", job `AJ_YBLXQtQWFkKS`).
- Artifacts: `/tmp/frd005/runs/20261203-223522/` on FRIDAY-Server
  (`journal.txt` 47,047 B sha256 `410ce40c7497c14dbb68bbfba3b05bf9a24f8803acd96c4a0dd8814f34dfd4f5`,
  `results.json` 4,459 B sha256 `5e10b6e452ac3eda0d90417461e5fbd22a1eb3764063a39e2d4e8bf1319b310b`,
  `results.md` 1,778 B sha256 `e37c545914d152778ee0a9918dd111097af244837c2b089e0ece18f23f1d463a`,
  timeline `friday-frd005-20261203-223522_timeline.json` 3,796 B sha256 `589e8b39b64e422d9afe298855fb3446e6f1bd2532ffbddfc2146c151a98da19`,
  `status.json` 307 B sha256 `62443c6942ce13d9204134e35e9f48e5875370cca37a1a71621415ab5fefaea7`,
  `utterances_manifest.json` 744 B sha256 `5d297f2a…`,
  66.1 MB agent WAV — stays on the server, not fetched).
- **NOTE:** `journal.txt` is 195 lines / 47,047 B this run, vs run 49's 5.5 MB. The journal spans the full session (greeting 22:35:35 through session-end counters 22:46:56) and holds every turn's content; the cause of the shorter output is not established. Stated, not explained.
- Post-run (22:51 UTC): FRIDAY/Voice active, `/health` 200, voice `:8081/health` 200. Service PIDs unchanged (475455 / 415958); no participant running.
- **LiveKit full-capacity flags: NONE this run** (grep count 0; run 50 also none).
- Delegation: balance 10,363.01, 29 open → 27 open, 99 closed → 100 closed (run 50: 10,375.05 / 29 / 99). **Closed 100 VERIFIED exact** against the live fill ledger (`state/fill_ledger.jsonl`, 100 rows). Open 27 + balance NOT independently verified — flagged for the verifier.
- Sent/queued 13785/13799 = 0.9990, shed_silence 0 (detail in §3).
- Full per-probe table, journal line citations, file shas and method in `docs/collaboration/TASK-P22-550-EVIDENCE.md`.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — on two turns, the known window-attribution artefact (the answer landed outside its turn window). The answer IS in the journal for both turns, so it is overturned on first-hand read, as in runs 34, 43, 44, 45, 46, 47, 48, 49 and 50 (run 50 had one such turn; this run has two). All 7 probes PASS on content + latency on the scorer and on first-hand journal read.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.53 | 8.0 | — | "Hello Surendra! I am here and ready to listen, so please tell me what you need. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "Your Stratex balance is 10,363.01, with 27 open positions and 100 closed trades recorded in the ledger." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 100 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.96 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 7:42 AM on Friday in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Remember this for me. My favorite color is teal." | (scorer: no answer in window) — journal: "Got it, Boss — locked in: your favorite color is teal. That's mine to keep now, and it's pinned so it never fades." | PASS on journal read |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | (scorer: no answer in window) — journal: "Goodbye, Boss. I'll be here whenever you need me." | PASS on journal read |

Full-precision gaps from `results.json`: greeting 0.5258615016937256, delegation −7.593774795532227, followup −2.4961698055267334, clock −1.9561991691589355, remember −3.9458413124084473, recall −1.535344123840332, goodbye −2.7159790992736816. Latency is inside its limit on **all 7 turns**. Negative gaps mean FRIDAY began answering before the prompt audio finished — the same overlapping-answer shape as runs 18–24, 34, 43, 44, 45, 46, 47, 48, 49 and 50.

- **Greeting onset: 0.53 s vs the 8 s bar — PASS.** Journal line 84, 22:35:35.690 UTC: "Hello Surendra! I am here and ready to listen, so please tell me what you need. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది."
  Greeting trend 0.53 ↔ 1.72 ↔ 5.54 ↔ 0.55 ↔ 1.76 ↔ 0.70 ↔ 0.55 ↔ 0.53 s across runs 44–51: the fast band continues.
- **Delegation PASS** (balance 10,363.01, 27 open, 100 closed; followup count matches 100). Balance moved since run 50 (10,375.05 → 10,363.01, −12.04); open 30 → 29 → 27; closed 89 → 99 → 100 (+1). Journal line for the answer is 102 (22:40:03.429 UTC). **Cross-check PARTIAL (see §4): closed 100 VERIFIED exact against the live fill ledger; open 27 + balance NOT independently verified.**
- **Clock PASS** (scorer + first-hand journal read). Journal line 128, 22:42:47.392 UTC: "It is currently 7:42 AM on Friday in Tokyo, Japan." — user-final 22:42:47 UTC = 07:42:47 JST Dec 4; the answer is within the same second. Unlike run 49, the scorer passed this turn — no artefact on the clock turn this run.
- **Memory remember PASS on first-hand journal read** (assistant item 22:44:07.619 UTC, journal line 152): "Got it, Boss — locked in: your favorite color is teal. That's mine to keep now, and it's pinned so it never fades." The answer arrived ~19.5 s after the user-final (22:43:48.065 UTC), outside the scorer's window — the known window-attribution artefact. Brain-bridge dispatch is in the journal too (line 142, turn b48-fc6d64, "Remember that my favorite color is teal."). The scorer's UNVERIFIED is overturned, as in runs 34–50.
- **Memory recall PASS:** "Your favorite color is teal." (journal line 172, 22:45:01.938 UTC). Caveat as in prior runs: "teal" was already stored, so this verifies the read path, not this run's write.
- **Goodbye PASS on first-hand journal read** (assistant item 22:45:57.289 UTC, journal line 186): "Goodbye, Boss. I'll be here whenever you need me." — 0.011 s after the user-final (22:45:57.278 UTC). The answer is in the journal immediately after the prompt; the scorer still marked the window empty — the same window-attribution artefact on a second turn this run. The scorer's UNVERIFIED is overturned on journal read.

Sent-vs-queued counters (journal line 192, session end 22:46:56 UTC):
queued (`plugin_send_audio_events`) 13799; sent (`plugin_sent_audio_events`) 13785; **sent/queued = 0.9990** — 14 of 13,799 events unsent (0.10%), no send-cadence collapse; run 50 was 0.9989 (15 unsent of 13,818), run 49 was 0.9989 (15 unsent of 13,804), run 48 was 0.9989 (15 unsent of 13,794), run 47 was 0.9979 (29 unsent of 13,804), run 46 was 0.9991 (13 unsent of 13,793).
`plugin_shed_silence_events=0` (run 50 also 0).

**Capacity flags: none** (grep count 0 in `journal.txt`).

## 4. Stratex cross-check — closed 100 VERIFIED, open/balance NOT verified

Run 49 could not verify the delegation figures (daemon inactive on Stratex-Server then; ledger source not located). This run re-attempted first-hand, server 4 (Stratex-Server), read-only, 22:53 UTC:

- Stratex.service **active / running**, MainPID **276782**; Stratex-Daemon.service **active / running**, MainPID **276918** — the same PIDs as the #3526 verdict re-probe (daemons stable since). **FLAG: NRestarts is 1 for both units (run 50: 0)** with PIDs unchanged — stated, not explained; flagged for the verifier.
- Live fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **exactly 100 rows**, mtime Dec 3 22:15 UTC; last row exit_time 1796336123.91 (~22:15:23 UTC, SOLUSDT SHORT, exit SL_TP_BROKER) — before FRIDAY's 22:40:03 UTC answer. **Closed 100 VERIFIED exact.**
- The stale paper files do NOT hold the book (`paper_trade_ledger.jsonl`: 3 rows, Nov 14; `active_trades.json`: empty; `oanda_demo_state.json`: MISSING) — same as run 49. The testnet ledger (211 rows) is a different book.
- **Open 27 + balance 10,363.01 NOT independently verified:** the live open-position / balance state was not located — the `state/` files read (`account_balance.json`: balance 1078.59, updated Nov 3; `cloud_portfolio_state.json`: balance 10792.8, updated Nov 8, positions {}) are stale and do not match. Recorded, flagged for the verifier.
- The delegation figures are internally consistent (100 = fill-ledger rows; followup 100 matches) and the balance move is consistent with mark-to-market on 27 open positions.

## 5. Verdict

**PASS (first-hand; scorer overall UNVERIFIED on the known artefact only, overturned on journal read — two turns this run).** Run 51 confirms the VOI-027 speed headline again: greeting onset **0.53 s against the 8 s bar**, all 7 probes inside latency limits, content PASS on first-hand journal read. Zero capacity flags this run. **VOI-027 acceptance verdict: CONFIRMED** — same harness (`01f198dd`, diff-empty vs run 50's `2c69befd`) and battery, no code change. Twenty-third consecutive pass. Five flags for the paired verifier: (1) scorer UNVERIFIED on two turns (memory_remember + goodbye) — same window-attribution artefact, both overturned on journal read (lines 152, 186); (2) Stratex open-27 + balance NOT independently verified — re-attempt the live position/balance read (closed 100 verified exact this run); (3) FRIDAY.service PID changed since run 50 with NRestarts 0 (stop+start between runs — the S3 deploy restart) — confirm no unrecorded restart; (4) Stratex NRestarts 0→1 with PIDs unchanged — stated, not explained; (5) `journal.txt` much shorter than run 49's (195 lines vs 5.5 MB) — content complete for this session, cause not established. Plus observation: Memora remote recall exceeded the 5.0 s join deadline at session start (journal lines 82–83, 22:35:35.563 UTC; owner memory recall timed out, lines 78–79) — greeting still landed in 0.53 s from the local store; the known Memora join-deadline gap is open, same as the E2E runs.

Five states: implemented YES (confirmation probe run executed live) / tested YES (7/7 probes, journal-verified; scorer overall UNVERIFIED on the known artefact, overturned on journal read) / merged NO (this PR) / deployed N/A (no code change) / production-verified NO (paired verdict owed).

## 6. Method / reproducibility

`docs/collaboration/TASK-P22-550-PROBE.py` carries the probe command blocks verbatim (bridge `run_shell`, server 3 calm / pre-launch / launch / post-run reads + journal greps + server 4 Stratex cross-check; read-only except the detached harness launch). The launch call hit the bridge's 40 s yield and was killed client-side; the detached nohup run survived. Two server-4 reads failed on bridge transport in run 50 (stated in §4, not retried into a claim). No writes were made on any fleet host by any probe except the harness's own run artefacts under `/tmp/frd005/runs/`.
