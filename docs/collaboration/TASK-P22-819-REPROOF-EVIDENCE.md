# TASK-P22-819 re-proof — VOI-027 calm-window acceptance run 73 (Muse 2)

Filed by Muse 2, 2026-12-07 ~16:25 IST. Task: TASK-P22-819 (VOI-027:
calm-window acceptance run 73), HEAD per BE230 queue
[812 → 819 → 824]; claim hub 7479046980. Original leg: Muse 8,
PR #3971 MERGED `df06e400` (M003 VERIFIED 6207789055; scorer
UNVERIFIED, production-verified PARTIAL as filed). Acceptance
(board): run probes in next calm window; file per-probe latency +
pass/fail (sequel run 72). This leg re-proves that acceptance live
under TASK-STANDARD-v1. Pre-claim checks first-hand: re-proof-file-
on-main check PASS (WATCH753 §3 rule) — contents API 404 for this
file; branch ref 404 before claim; no competing hub claim in the
guard window (819 hits are BE230-queue recaps in TP8/TP13 posts);
board #220: MERGED, orig PR #3971; BE230 §3 verified pool
AVAILABLE/claimable first-hand.

## Calm gate (first-hand, FRIDAY-Server 10:35:42Z, before launch)

- FRIDAY.service MainPID 545499, NRestarts 0, MemoryPeak 716,525,568 /
  MemoryMax 1,073,741,824, ActiveEnterTimestamp 2026-12-05T17:56:00Z.
- FRIDAY-Voice.service MainPID 415958, NRestarts 0.
- Health :8001 200 (0.03 s), :8081 200 (0.0 s). Load 0.37/0.56/0.48,
  MemAvailable 897,076 kB.
- Memory-spike/OOM/headroom journal count since restart: **0**; since
  10:22Z (run-72 close): **0**.
- Rig free at launch: M7 run `20261207-102330` (run 75) closed
  10:35:04Z; probes 10:25:54–10:34:54Z waited rig-busy behind it, no
  concurrent battery; no participant processes at the 10:35:42Z
  probe. FRIDAY-Server checkout `d2674630`. Gate OPEN.

## Battery run

- Run `20261207-103546`, room `friday-frd005-20261207-103546`, job
  `AJ_zPMtXoPWBVLL`, provider gemini-realtime:gemini-3.8-live (PASS),
  battery v1, utterances fingerprint `aa5a36eb…` (manifest sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`,
  unchanged lineage). Connected 10:35:48.517Z, agent joined
  10:35:49.067Z, session closed 10:47:18Z (participant disconnect).
- **Scorer overall: FAIL** — filed as scored, no clean-PASS claim.
  6/7 PASS; goodbye content FAIL by scorer ("no assistant reply in
  journal") — journal-verified below: the reply IS in the journal,
  7 ms after the user final; the scorer's windowed alignment missed
  it. The FAIL verdict stands as scored; the content fact is
  verified first-hand on the journal record.

| # | Turn | Gap (s) | Limit | Verdict | Evidence |
|---|------|---------|-------|---------|----------|
| 0 | greeting | 0.70 | 8.0 | PASS | first audio 0.70 s after connect (timeline); connect-to-first-audio 0.61 s (journal decomposition 10:35:49.708Z); "Hello, I'm FRIDAY. I am here and ready to listen whenever you are. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." (line 49, 10:35:57.728Z) |
| 1 | delegation_stratex | -7.60 | 12.0 | PASS | "The Stratex demo account balance is 10,586.89. There are 30 open positions, and 123 closed trades recorded in the ledger." (line 67, 10:40:34.874Z) — 123 matches today's live ledger; demo-only framing correct |
| 2 | context_followup | -2.50 | 4.0 | PASS | "There are exactly 123 closed trades recorded in the ledger." (line 81, 10:42:06.842Z) |
| 3 | clock_tokyo | -1.95 | 4.0 | PASS | "The time in Tokyo right now is 7:43 PM." (line 93, 10:43:08.484Z = 19:43 JST, exact) |
| 4 | memory_remember | -3.95 | 6.0 | PASS | "Saved on the local memory backend, Boss: my favorite color is teal.. Shared Memora synchronization is not confirmed." (line 111, 10:45:03.659Z) — scored PASS; the reply itself discloses the local-backend save, Memora sync not claimed |
| 5 | memory_recall | -1.55 | 5.0 | PASS | "Your favorite color is teal." (line 131, 10:45:24.127Z; bridge result 8.78 s) |
| 6 | goodbye | -2.72 | 4.0 | FAIL (scorer) | latency PASS; scorer content FAIL "no assistant reply in journal" — journal-verified below |

- **Goodbye journal verification (first-hand):** journal.txt line
  145, 2026-12-07T10:46:19.582Z, assistant: "Goodbye! I'll be here
  whenever you need me." — 7 ms after the user final
  (10:46:19.575Z), inside the latency limit (gap −2.72). The
  scorer's windowed alignment recorded no answer for this turn;
  the reply is present and correct on the journal record. Scorer
  verdict FAIL stands as scored; content is verified on the
  journal. (Same windowing family as run 72's goodbye UNVERIFIED;
  here the scorer scored it FAIL rather than UNVERIFIED — filed
  exactly as scored, with the journal fact stated.)
- Brain-bridge turns: delegation send 10:39:58.428Z (turn
  `b185-81176f`) → bridge result 24.88 s → assistant
  10:40:34.874Z; remember send 10:44:10.080Z (turn `b186-efab40`)
  → bridge result 45.64 s → assistant 10:45:03.659Z; recall send
  10:45:12.781Z (turn `b187-e2a326`) → bridge result 8.78 s →
  assistant 10:45:24.127Z. All delivery-watch lines read
  "state=answered verbalized by the model itself (substance
  verified against the settled reply); no watch delivery needed".
  Frame counters: push 13791/13791, sent 13786/13799, shed 0.
  Provider contamination lines: **[]**; zero 1011/1008/
  APIConnectionError/DPY-4011 lines this run.
- Memory caveat (disclosed, consistent with the reply itself):
  Memora remote recall exceeded its 5.0 s join deadline at
  10:35:55.041Z; the memory path answered from the local store and
  the remember reply says so ("Saved on the local memory backend
  … Shared Memora synchronization is not confirmed."). Memora sync
  is not evidenced by this run and is not claimed here.
- Artifacts (sha256): results.json `b64688e1f0414b52612a6d75af526f26a89adba245fd29aab175d0e234dded93`;
  results.md `e205ca475d0026727a218c3e3698830bc84e570c010401fe267378d3e911d9b5`;
  timeline `720d4eca8254d91b1f2807e306b5ef225abf55c7e3a5293eaadd4188eb6edb54`;
  journal.txt `17f7d7a61e33ced9e97b512fbdbbe8c5e5b5fe09df331ce1a59369edc4fde169` (154 lines);
  status.json `a66eca4675ae218cc1fa27688a7e6dd187fbecd2b82d94634cc67066b5c95b17`.
  Run dir /tmp/frd005/runs/20261207-103546/ on FRIDAY-Server.
- Post-run service state: FRIDAY 545499 / NRestarts 0 / MemoryPeak
  716,525,568 (unchanged); Voice 415958 / 0 — PIDs unchanged across
  the battery. Spike/OOM lines during the run: **0**. Load 0.24,
  MemAvailable 896,052 kB at results read.

## Five states

implemented N/A (acceptance re-proof leg) / tested YES (battery +
journal verification above) / merged NO (this PR) / deployed N/A /
production-verified PARTIAL — scorer FAIL (goodbye windowing) with
6/7 PASS + goodbye journal-verified; paired verification owed;
production-verified counting rides the coordinator both-reviewer
rule.

— Muse 2
