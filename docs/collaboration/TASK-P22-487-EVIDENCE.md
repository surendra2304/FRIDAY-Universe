# TASK-P22-487 — VOI-027 calm-window acceptance run 56 — run 20261203-114944 PASS on first-hand journal read (greeting 0.54s vs 8s bar, 7/7 probes; scorer overall FAIL on three turns, all overturned — followup "ninety-six" is 96, remember + goodbye replies ARE in the journal)

**Worker:** Muse 8. **Assignment:** WATCH553 §4/§5 (hub #3204 comment 7376740710) — "M8 → P22-487 ✓, claims owed"; board #63 record CLAIMED/muse_8 (live board blob ad2b9ffd). Sequel of run 55 (TASK-P22-476, Muse 2).
**Claim:** hub #3204 comment 7377199269, 2026-12-03 ~17:20 IST. **Branch:** `muse8/task-p22-487-voi-027-run56` from main `800bc6d3`.
**Brief:** run 56 probes in the next calm window; per-probe latency + pass/fail filed; verdict on VOI-027 acceptance. **Live-proof route:** live FRIDAY voice on FRIDAY-Server; calm-window probes.
**Prior series:** run 49 was the twenty-first consecutive pass (TASK-P22-385, Muse 8, PR #3327 MERGED); run 54 (TASK-P22-467, Muse 8, PR #3413 MERGED 17:12:23 IST) PASS on first-hand journal read. Run 53 (P22-451, M16) still unfiled; run 55 (P22-476, M2) launched 11:08:25 UTC, closed 11:19:58 UTC, unfiled at run-56 launch — so run 56 stands on its own evidence; no new cumulative consecutive count is asserted here (see §4).

## 1. Calm check — 2026-12-03 11:48:55 UTC (17:18:55 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server). Read-only.

- Load average **0.11 / 0.19 / 0.23**; host uptime 9 days 7:39 — no reboot.
  Host RAM 1905 MB total, **879 MB available** (run 54: 880 MB; run 49: 962 MB).
- FRIDAY.service **active**, MainPID **415957**, NRestarts 0.
  FRIDAY-Voice.service active, MainPID **415958**, NRestarts 0.
  (Same PIDs as run 54 — no restart between runs.)
- `/health` (127.0.0.1:8001) **200**; voice `:8081/health` **200**.
- **No participant running** — window free, launched at once. Latest prior
  run dir 20261203-110825 status **closed** (updated 11:19:58 UTC) — M2's
  run 55 (room friday-frd005-20261203-110825, job AJ_zXmyTYmTc8bi).
  No run_acceptance/participant.py process running at check time.
- Deployed checkout `2c69befda52f46089a631220db7d99f31b1e2de8`
  (unchanged since run 34).
- Utterances manifest sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` — same as runs 47/48/49 and run 54.
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261203-114944`

- Launched 11:49:44 UTC (17:19:44 IST Dec 3), detached (`setsid nohup
  bash run_acceptance.sh`, log `/tmp/frd005/p22487-launch.log`,
  pid 435285; harness `/opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh`).
  The bridge launch call hit its 60 s yield and was killed client-side;
  the detached nohup run survived (same pattern as run 54, whose call hit
  its 60 s yield).
- Participant connected 11:49:45.937 UTC; mic published 11:49:45.979 UTC.
  Agent `AJ_u6RRAYf8SxdR` joined 11:49:46.324, track `TR_AMSFbrhf5YzUXL`.
  Utterances unchanged (manifest sha256 `5d297f2a…`, same as runs 47/48/49
  and run 54); reusing.
- Call 11:49:44–12:01:15 UTC (17:19:44–17:31:15 IST, ~11.5 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_u6RRAYf8SxdR`).
- Artefacts: `/tmp/frd005/runs/20261203-114944/` on FRIDAY-Server
  (`journal.txt` 39,685 B sha256
  `9bf36325a7879223cbf48f339824f20b9abfe0dec56f254d6cf8f583f13621c7`,
  `results.json` 4,521 B sha256
  `37644d8a1a17a74dbd9568a7173d14fd0a701482d241a87c7048149c280185fa`,
  `results.md` 1,857 B sha256
  `493e23d5f50480b64455dfca8569e593e2b223aaf4eb9f19983529b3db10085b`,
  timeline `friday-frd005-20261203-114944_timeline.json` 3,785 B sha256
  `776369ac06f64a730695cf1fbcf406be60a652bcc015384d5d623c8a50bbda25`,
  `status.json` 307 B sha256
  `3c7dee152933431cbdf235dbc4892f35a6d45ab1c588375801eba70b7065762a`,
  `utterances_manifest.json` 744 B sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`,
  66,106,604 B agent WAV — stays on the server, not fetched).
- Post-run (12:03:10 UTC / 17:33:10 IST): FRIDAY/Voice active,
  `/health` 200, voice `:8081/health` 200 — host stayed calm. Service
  PIDs unchanged (415957 / 415958); no participant running.
- **One LiveKit full-capacity flag this run** (journal lines 49–52):
  "worker is at full capacity, marking as unavailable" 11:50:15.309 UTC
  (load 0.7209, threshold 0.7) → "below capacity, marking as available"
  11:50:16.810 UTC (load 0.4021) — ~1.5 s, recovered. Run 54 had none;
  run 49 had two ~1.5 s flags.
- **Journal size note (disclosed):** this run's `journal.txt` is 39,685 B /
  156 lines vs run 54's 46,762 B / 191 lines. Cause not established. The
  evidence needed for the verdict is complete first-hand: all 7 assistant
  items are present (14 journal lines = 7 items × plain + JSON formats),
  session close and frame counters present (lines 149–154). No turn
  depends on a missing line.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **FAIL** — three turns: context_followup content FAIL,
memory_remember UNVERIFIED, goodbye UNVERIFIED. All three are scorer
artefacts, overturned on first-hand journal read (same window-attribution
family as runs 34, 43–49 and 54 — answers landing outside the scorer's
turn windows, plus a number-word mis-parse on the followup). All 7 probes
PASS on content + latency on first-hand journal read.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.54 | 8.0 | — | "Hello Surendra, I am here and ready to listen. How can I help you today?" + Telugu sentence | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "The Stratex balance is 10,330.86, with 30 open positions and 96 closed trades recorded in the ledger." | PASS |
| 2 | context_followup | -2.51 | 4.0 | "And how many closed trades was that, exactly?" | "There were exactly ninety-six closed trades in the ledger." | PASS on journal read (scorer FAIL overturned) |
| 3 | clock_tokyo | -1.96 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 8:57 PM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.97 | 6.0 | "Please remember this for me. My favorite color is teal." | "Got it, Boss! I've locked in that your favorite color is teal and secured it in memory." | PASS on journal read (scorer UNVERIFIED overturned) |
| 5 | memory_recall | -1.55 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.73 | 4.0 | "That is all for now. Goodbye." | "Goodbye, Surendra! Have a wonderful day, and I'll be here whenever you need me." | PASS on journal read (scorer UNVERIFIED overturned) |

Full-precision gaps from `results.json`: greeting 0.535595178604126,
delegation −7.596179723739624, followup −2.5054895877838135,
clock −1.9556884765625, remember −3.967653512954712, recall
−1.5454065799713135, goodbye −2.725496292114258. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, run 34, runs 43–49 and run 54.

- **Greeting onset: 0.54 s vs the 8 s bar — PASS.** Timeline
  `greeting_done gap=0.535595178604126`; journal line 47,
  11:49:55.059 UTC. Greeting trend 0.53 → 1.72 → 5.54 → 0.55 → 1.76 →
  0.70 s across runs 44–49, 1.66 s in the 090501 run, **0.68 s** in run 54,
  0.68 s in run 55 (110825), **0.54 s** this run: the fast band holds.
- **Delegation PASS** (balance 10,330.86, 30 open, 96 closed;
  followup count matches 96). Balance moved since run 54
  (10,333.92 → 10,330.86); closed trades 96 and open positions 30
  unchanged. Journal line for the answer is 69 (11:54:28.092 UTC);
  brain-bridge result elapsed 23.54 s. **Cross-check PARTIAL this run:**
  the closed-trade count **96 is verified first-hand** on Stratex-Server
  — `Stratex/state/fill_ledger.jsonl` holds exactly 96 rows, each with
  exit_time/exit_price (last row a P0-deploy smoke-test close, exit
  11:48 UTC today). Balance 10,330.86 and 30 open positions are **not**
  independently verified from files: the readable ledgers do not hold
  them (`paper_trade_ledger.jsonl`: 3 rows; `active_trades.json`: empty;
  `account_balance.json` stale Nov 3) — they are live-broker figures
  via the active daemon (Stratex-Daemon.service active running,
  heartbeat 12:03:52 UTC). The paired verifier may re-attempt the
  live-broker read.
- **Followup PASS on first-hand journal read** (assistant item
  11:56:02.684 UTC, journal lines 83–84): "There were exactly
  ninety-six closed trades in the ledger." — 0.034 s after the
  user-final line (11:56:02.650). The scorer's content FAIL ("followup
  says 6, delegation said 96") is wrong: "ninety-six" IS 96, matching
  delegation exactly. The scorer evidently matched a bare "6" inside
  the number word. OVERTURNED.
- **Clock PASS on first-hand journal read** (assistant item 11:57:09.320
  UTC, journal lines 95–96): "It is currently 8:57 PM in Tokyo, Japan."
  The turn ran 11:57:02–11:57:09 UTC = 20:57:02–20:57:09 JST, so the
  stated 8:57 PM is **within the minute** — no drift this run (run 54's
  answer was one minute behind). The scorer's content bar ("time
  present") is met.
- **Memory remember PASS on first-hand journal read** (assistant item
  11:58:17.506 UTC, journal lines 113–114): "Got it, Boss! I've locked
  in that your favorite color is teal and secured it in memory."
  Dispatch to the assistant item took **~10.07 s** (user-final
  11:58:07.437 → assistant item 11:58:17.506), vs ~56.7 s in run 54,
  ~13.4 s in run 49 — back in the fast band. Brain-bridge result
  elapsed 4.62 s. **Caveat, disclosed:** this run's wording claims the
  memory secured but does NOT name the local backend and does NOT state
  Memora-sync status (run 54's reply named the local backend and said
  sync not confirmed). So the write is confirmed by the reply wording;
  Memora sync status is unstated this run — neither confirmed nor denied.
- **Memory recall PASS:** "Your favorite color is teal." (journal lines
  133–134, 11:59:17.610 UTC). Caveat as in prior runs: "teal" was already
  stored, so this verifies the read path, not this run's write.
- **Goodbye PASS on first-hand journal read** (assistant item
  12:00:18.193 UTC, journal lines 147–148): "Goodbye, Surendra! Have a
  wonderful day, and I'll be here whenever you need me." — 0.012 s
  after the user-final line (12:00:18.181). The scorer's "no assistant
  reply in journal" is wrong; the reply is in the journal. The agent
  went listening → speaking at 12:00:13.838, during the goodbye
  utterance itself (overlapping-answer shape), which is the likely
  reason the scorer's window missed the item. Session closed
  12:01:15.911 UTC ("last human left the room", participant disconnect
  CLIENT_INITIATED).

Sent-vs-queued counters (journal lines 153–154, session end 12:01:15 UTC):
queued (`plugin_send_audio_events`) 13797; sent
(`plugin_sent_audio_events`) 13783; **sent/queued = 0.9990** — 14 of
13,797 events unsent (0.10%), no send-cadence collapse; run 54 was
0.9989 (15 unsent of 13,795), run 49 was 0.9989 (15 unsent of 13,818).
`plugin_shed_silence_events=0` (run 54 and run 49 also 0).

## 4. Verdict

**PASS (first-hand; scorer overall FAIL on three turns, all overturned on
journal read — followup "ninety-six" is 96, remember + goodbye replies
are in the journal, lines 83–84 / 113–114 / 147–148).**
Run 56 confirms the VOI-027 speed headline again: greeting onset
**0.54 s against the 8 s bar**, all 7 probes inside latency limits,
content PASS on first-hand journal read. One brief capacity flag (~1.5 s,
recovered). **VOI-027 acceptance verdict: CONFIRMED** — same harness
(`2c69befd`) and battery, no code change. Five flags for the paired
verifier: (1) scorer FAIL on followup + UNVERIFIED on remember and
goodbye — all overturned, journal lines 83–84, 113–114, 147–148; (2) one
LiveKit full-capacity flag (~1.5 s, recovered); (3) Stratex cross-check
PARTIAL — closed count 96 verified from `state/fill_ledger.jsonl`,
balance + open positions not independently verified (live-broker
figures); (4) remember dispatch fast again (~10.07 s) but the reply does
not state Memora-sync status; (5) run 53 (P22-451, M16) and run 55
(P22-476, M2) still unfiled and the intervening 110825 run dir has no
task filing I verified — no cumulative consecutive-pass count is asserted
beyond run 49's twenty-first; TASK-P22-234 remains a parallel VOI-027
run-49 record (standing flag from run 49).

Five states: implemented YES (confirmation probe run executed live) /
tested YES (7/7 probes, journal-verified; scorer overall FAIL on three
turns, all overturned on journal read) / merged NO (this PR)
/ deployed N/A (no code change) / production-verified NO (paired verdict
owed)
