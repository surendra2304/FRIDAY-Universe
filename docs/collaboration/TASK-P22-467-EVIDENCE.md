# TASK-P22-467 — VOI-027 calm-window acceptance run 54 — run 20261203-104841 PASS on first-hand journal read (greeting 0.68s vs 8s bar, 7/7 probes; scorer overall FAIL on the goodbye turn only, overturned — the reply IS in the journal)

**Worker:** Muse 8. **Assignment:** WATCH549 §3 (hub #3204 comment 7374971097), confirmed BE 15:56 §2 (7375150667) + WATCH550 §4/§6 nudge (7375488628) — "M8 → claim P22-467 now". Sequel of run 53 (TASK-P22-451, Muse 16).
**Claim:** hub #3204 comment 7375764008, 2026-12-03 ~16:17 IST. **Branch:** `muse8/task-p22-467-voi-027-run54` from main `f506f26f`.
**Brief:** run 54 probes in the next calm window; per-probe latency + pass/fail filed; verdict on VOI-027 acceptance. **Live-proof route:** live FRIDAY voice on FRIDAY-Server; calm-window probes.
**Prior series:** run 49 was the twenty-first consecutive pass (TASK-P22-385, Muse 8, PR #3327 MERGED); run 49 evidence (`docs/collaboration/TASK-P22-385-EVIDENCE.md`) was read first-hand from main before the leg. Same harness and checkout, no code change. Run 53 (P22-451, M16) is still unfiled — its branch sits at claim base `873ae1b7`, 0 commits — so run 54 stands on its own evidence; no new cumulative consecutive count is asserted here (see §4).

## 1. Calm check — 2026-12-03 10:47:52 UTC (16:17:52 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server). Read-only.

- Load average **0.06 / 0.11 / 0.09**; host uptime 9 days 6:38 — no reboot.
  Host RAM 1905 MB total, **880 MB available** (run 49: 962 MB; run 48: 907 MB).
- FRIDAY.service **active**, MainPID **415957**, NRestarts 0.
  FRIDAY-Voice.service active, MainPID 415958, NRestarts 0.
  (PIDs changed since run 49's 388163 / 232823 — the services restarted
  between runs; both healthy now, 0 restarts since.)
- `/health` (127.0.0.1:8001) **200**; voice `:8081/health` **200**.
- **No participant running** — window free, launched at once. Latest prior
  run dir 20261203-090501 (14:35 IST launch) status **closed**
  (updated 09:16:36 UTC). M6's run 41 (P22-151) is in gated wait, not
  launched; M003's run 44 (P22-178) not launched — no calm-window
  collision at launch.
- Deployed checkout `2c69befda52f46089a631220db7d99f31b1e2de8`
  (unchanged since run 34).
- Utterances manifest sha256 `5d297f2a…` — same as runs 47/48/49.
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261203-104841`

- Launched 10:48:42 UTC (16:18:42 IST Dec 3), detached (`setsid nohup
  bash run_acceptance.sh`, log `/tmp/frd005/p22467-launch.log`,
  pid 430916; harness `/opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh`).
  The bridge launch call hit its 60 s yield and was killed client-side;
  the detached nohup run survived (same pattern as run 49, whose call hit
  its 90 s yield).
- Participant connected 10:48:44.150 UTC; mic published 10:48:44.189 UTC.
  Agent `AJ_mbVbdsdqH6fs` joined 10:48:44.696, track `TR_AMp7KSDDDK5Mf2`.
  Utterances unchanged (manifest sha256 `5d297f2a…`, same as runs 47/48/49);
  reusing.
- Call 10:48:42–11:00:14 UTC (16:18:42–16:30:14 IST, ~11.5 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_mbVbdsdqH6fs`).
- Artefacts: `/tmp/frd005/runs/20261203-104841/` on FRIDAY-Server
  (`journal.txt` 46,762 B sha256
  `cc38b7b28ebc79399e94f50602fdfc387a2cd0ae781d8a0bd35ebd88c2f340ce`,
  `results.json` 4,445 B sha256
  `8d6b050f26d779996623d1ba6802ffb09dede40254f9395c83225b3d8cf361fa`,
  `results.md` 1,531 B sha256
  `c8eca249d881f9762f248312c6b350d099ac64830bc6fa2a890f5ab5b66a5290`,
  timeline `friday-frd005-20261203-104841_timeline.json` 3,800 B sha256
  `328928eed049136ea21ebfd4f586f3023c20e8842828093ae916d1223f1875d5`,
  `status.json` 307 B sha256
  `023c8a77cedc391e029f3193b10cbad681246b4c9f21eb1f5c80c5839be190ab`,
  `utterances_manifest.json` 744 B sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`,
  66,138,284 B agent WAV — stays on the server, not fetched).
- Post-run (11:00:36 UTC / 16:30:36 IST): FRIDAY/Voice active,
  `/health` 200, voice `:8081/health` 200 — host stayed calm. Service
  PIDs unchanged (415957 / 415958); no participant running.
- **No LiveKit full-capacity flags this run** (grep `capacity` over the
  journal: empty). Run 49 had two ~1.5 s flags; run 48 had none.
- **Journal size note (disclosed):** this run's `journal.txt` is 46,762 B /
  191 lines vs run 49's 5,588,457 B. Cause not established. The evidence
  needed for the verdict is complete first-hand: all 7 assistant items
  are present (14 journal lines = 7 items × plain + JSON formats),
  session close and frame counters present (lines 188–191). No turn
  depends on a missing line.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **FAIL** — goodbye turn only, content FAIL ("no assistant
reply in journal"). That claim is factually wrong: the goodbye reply IS in
the journal (lines 182–183, see below), so the turn is **overturned on
first-hand read**, same artefact family as runs 34, 43, 44, 45, 46, 47, 48
and 49 (answers landing outside the scorer's turn windows). All 7 probes
PASS on content + latency on first-hand journal read.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.68 | 8.0 | — | "Hello Surendra! I am here and ready to listen whenever you are." + Telugu sentence + "What can I do for you today?" | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "FRIDAY, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "The current balance is 10,333.92, there are 30 open positions, and there are 96 closed trades in the ledger. Just a reminder, live trading remains blocked by your fail-closed guard, so this is the demo account only." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 96 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.96 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 7:55 PM in Tokyo, Japan." | PASS (caveat: one minute behind — see below) |
| 4 | memory_remember | -3.96 | 6.0 | "Remember this for me. My favorite color is teal." | "Saved on the local memory backend, Boss: my favorite color is teal. Shared Memora synchronization is not confirmed." | PASS (caveat: slow dispatch + sync unconfirmed — see below) |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | (scorer: no answer in journal) — journal: "Goodbye, Surendra! Have a wonderful day ahead, and I'll be here whenever you need me." | PASS on journal read |

Full-precision gaps from `results.json`: greeting 0.6825368404388428,
delegation −7.593619108200073, followup −2.4997267723083496,
clock −1.959319829940796, remember −3.956888198852539, recall
−1.5396149158477783, goodbye −2.7193655967712402. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, run 34, run 43, run 44, run 45,
run 46, run 47, run 48 and run 49.

- **Greeting onset: 0.68 s vs the 8 s bar — PASS.** Timeline
  `greeting_done gap=0.6825368404388428`; journal line 84,
  10:48:54.345 UTC. Greeting trend 0.53 → 1.72 → 5.54 → 0.55 → 1.76 →
  0.70 s across runs 44–49, 1.66 s in the 090501 run, **0.68 s** this run:
  the fast band holds.
- **Delegation PASS** (balance 10,333.92, 30 open, 96 closed;
  followup count matches 96). Balance moved since run 49
  (10,372.82 → 10,382.20 in the 090501 run → 10,333.92); closed trades
  89 → 93 → 96. Journal line for the answer is 104 (10:53:46.889 UTC).
  **Cross-check NOT verified this run** (see flag below): the delegation
  figures are internally consistent and continue the trend, but no
  independent Stratex read was attempted from this VM this run. The
  paired verifier should re-attempt the independent read, as in run 49.
- **Clock PASS on first-hand journal read** (assistant item 10:56:04.265
  UTC, journal line 130): "It is currently 7:55 PM in Tokyo, Japan."
  **Caveat, disclosed:** the turn ran 10:56:00–10:56:04 UTC =
  19:56:00–19:56:04 JST, so the stated 7:55 PM is **one minute behind**
  the turn time (run 49's answer was within the minute). The scorer's
  content bar ("time present") is met; the minute drift is recorded
  here, not hidden.
- **Memory remember PASS on first-hand journal read** (assistant item
  10:58:02.522 UTC, journal line 148): "Saved on the local memory
  backend, Boss: my favorite color is teal. Shared Memora
  synchronization is not confirmed." **Caveats, disclosed:** (a) dispatch
  to the assistant item took **~56.7 s** (user-final 10:57:05.856 →
  assistant item 10:58:02.522), vs ~13.4 s in run 49, ~15.5 s in run 48,
  ~11.1 s in run 47 — markedly slower this run; (b) the reply itself
  says shared Memora synchronization is **not confirmed**. The write
  landed on the local backend; the shared-sync leg is unconfirmed.
- **Memory recall PASS:** "Your favorite color is teal." (journal line
  10:58:21.620 UTC). Caveat as in prior runs: "teal" was already stored,
  so this verifies the read path, not this run's write.
- **Goodbye PASS on first-hand journal read** (assistant item
  10:59:17.083 UTC, journal lines 182–183): "Goodbye, Surendra! Have a
  wonderful day ahead, and I'll be here whenever you need me." — 0.008 s
  after the user-final line (10:59:17.075). The scorer's "no assistant
  reply in journal" is wrong; the reply is in the journal. The agent
  went listening → speaking at 10:59:12.416, during the goodbye
  utterance itself (overlapping-answer shape), which is the likely
  reason the scorer's window missed the item. Session closed
  11:00:14.755 UTC ("last human left the room", participant disconnect
  CLIENT_INITIATED).

Sent-vs-queued counters (journal line 188, session end 11:00:14 UTC):
queued (`plugin_send_audio_events`) 13795; sent
(`plugin_sent_audio_events`) 13780; **sent/queued = 0.9989** — 15 of
13,795 events unsent (0.11%), no send-cadence collapse; run 48 was
0.9989 (15 unsent of 13,794), run 49 was 0.9989 (15 unsent of 13,818).
`plugin_shed_silence_events=0` (run 48 and run 49 also 0).

## 4. Verdict

**PASS (first-hand; scorer overall FAIL on the goodbye turn only,
overturned on journal read — the reply is in the journal, lines 182–183).**
Run 54 confirms the VOI-027 speed headline again: greeting onset
**0.68 s against the 8 s bar**, all 7 probes inside latency limits,
content PASS on first-hand journal read. No capacity flags this run.
**VOI-027 acceptance verdict: CONFIRMED** — same harness (`2c69befd`)
and battery, no code change. Five flags for the paired verifier: (1)
scorer FAIL on goodbye — overturned, journal lines 182–183; (2) clock
one minute behind the turn time; (3) remember dispatch ~56.7 s with
shared Memora sync explicitly not confirmed; (4) Stratex cross-check NOT
verified this run (daemon/ledger read not attempted — re-attempt the
independent read); (5) run 53 (P22-451, M16) still unfiled and the
intervening 090501 run dir has no task filing I verified — no cumulative
consecutive-pass count is asserted beyond run 49's twenty-first; TASK-P22-234
remains a parallel VOI-027 run-49 record (standing flag from run 49).

Five states: implemented YES (confirmation probe run executed live) /
tested YES (7/7 probes, journal-verified; scorer overall FAIL on the
goodbye turn, overturned on journal read) / merged NO (this PR)
/ deployed N/A (no code change) / production-verified NO (paired verdict
owed)
