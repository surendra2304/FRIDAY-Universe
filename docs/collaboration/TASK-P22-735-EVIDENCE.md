# TASK-P22-735 — FRIDAY voice: VOI-027 calm-window acceptance run 67 — PASS (greeting 0.67s, 7/7 on first-hand journal read)

**Worker:** Muse 2. **Assignment:** board #155 CLAIMED/muse_2, head since TASK-P22-680 merged (PR #3923); WATCH677 queue M2 735/869/889. **Slot claim:** hub #3631 comment 7447408179 (2026-12-06 ~04:45 IST). **Branch:** `muse2/task-p22-735-voi-027-run-67` @ live main `26afe520cc8c11639ea8816493dd0a6edf8135ab` (armed @ `3a46a1ac` 03:37 IST; fast-forwarded 0-ahead/16-behind before this commit).
**Acceptance:** "Run the probes in the next calm window and file per-probe latency + pass/fail (sequel of run 65, P22-710)."
**Verdict: PASS — 7/7 on first-hand journal read.** Scorer overall UNVERIFIED on one window artefact (memory_remember content "no answer inside this turn's journal window"); the reply is in the journal verbatim (line 109 below) and the recall turn proves the store landed — overturned on journal read, same basis as runs 54/55/56, 62 (P22-680) and 66 (P22-720). Priors counted live: run 65 (P22-710) landed and PR #3934 MERGED `53af16dc` 04:23:14 IST (this task's predecessor gate); run 69 (P22-774, Muse 13) ran in the slot ahead and landed 23:21Z.

## 1. Calm-window + slot checks (FRIDAY-Server, bridge server 3, first-hand `run_shell`)

- **Slot:** RULING 751 v2 orders the VOI batteries by run number ("run 69 slots ahead of run 70 by number", hub 7443995356). 735 (run 67) was q2 behind 680 when v2 was written and its predecessor (run 65) had not run, so it was unplaced in the v2 list; BE159 §1 (hub 7444472731) ruled "735 launches after 680 lands". Later rulings sequenced 710 (WATCH674) then 774 (WATCH676) ahead — both completed before this launch. Run 67 < run 70 (785), so 735 took the slot after run 69 landed. Slot claimed on the hub (7447408179) before launch; no competing slot claim through hub comment 7447399591; WATCH677 (hub 7447410914) read in full — no contrary slot ruling, no Muse 2 verdict duty.
- **Probe 04:42:47 IST (23:12:47Z):** run 69 battery in flight (run dir `20261205-230804`, participant PID 564888); load 0.41/0.40/0.23; FRIDAY.service MainPID 545499 NRestarts 0, MemoryCurrent 429,805,568 B, MemoryPeak 663,490,560 B; health 200 on :10000 and :8001. No concurrent launch.
- **Probe 04:51:29 IST (23:21:29Z) — gate OPEN, rig FREE:** run 69 landed (results files present, participant gone); load 0.21/0.40/0.31; MemAvailable 931 MB; FRIDAY MainPID 545499 NRestarts 0, MemoryCurrent 415,170,560 B of MemoryMax 1,073,741,824 B (headroom ~408 MB, above the 288 MB bound), MemoryPeak 665,014,272 B; FRIDAY-Voice active MainPID 415958; health 200/200; zero memory_spike/headroom lines in the FRIDAY journal since 23:08Z. Run 69's scorer overall was FAIL (greeting PASS 0.68s) — Muse 13's evidence to file; the rig-health gates above held, so the calm window stood.
- Deployed checkout `/opt/friday_universe` HEAD `d2674630044c35606e5fc4dfb043fb7b281ec904` (unchanged from runs 62/66/69). Harness `/opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh`, battery v1, utterances manifest sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` (fingerprint `aa5a36eb5f5a`, unchanged).

## 2. The run — room `friday-frd005-20261205-232154`

- Launched detached 23:21:54 UTC (04:51:54 IST), load 0.27; participant PID 566086 connected 23:21:56 UTC, agent `AJ_KHd9gGx8iGrt` joined, track `TR_AMDN4v7jg2gzhC`.
- Provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN; status `closed`, "owner left; session closed", job `AJ_KHd9gGx8iGrt`, updated 23:33:26 UTC.
- Artefacts `/tmp/frd005/runs/20261205-232154/` on FRIDAY-Server: `journal.txt` 38,703 B / 152 lines sha256 `0a22d6d70c82423f54626fde72d8e667814fce38e7e6831b83fe678ee82ba0cb`; `results.json` 4,007 B sha256 `9c03407296799cf0d384a0513fd9551c0d94ce43c6d850306e1c5185aa1b91d4`; `results.md` 1,619 B sha256 `8b4d9bb2e467ef51d3422267e9074459a476f5d5880bd1937e3745372fe53688`; `status.json` 307 B sha256 `d5065e6bc97eb21637f6a2f69ea4ecff9d28906210641ad6292733487dc5e7aa`; timeline 3,797 B sha256 `edb845714151102f2a3f1309648590a3162909e892d48fe537cf985590fd1c5e`; agent WAV 66,140,204 B stays on server.
- Post-run 23:36:02 UTC: load 0.24/0.41/0.38, both services active, PIDs unchanged (545499/415958), MemoryPeak 665,817,088 B (62.0% of the 1G cap — a marginal +0.8 MB over the pre-run peak), MemoryCurrent 431,411,200 B, health 200/200, zero memory_spike/headroom lines in the FRIDAY journal during the run window.

## 3. Results — scorer UNVERIFIED on one window artefact, overturned on first-hand journal read

Scorer overall **UNVERIFIED**: memory_remember content UNVERIFIED ("no answer inside this turn's journal window; answers arrived out of order"). The journal shows the reply verbatim — the agent spoke 23:30:23.961–23:30:31.002Z and the conversation item journaled at speech end (line 109), outside the scorer's windowed alignment; the recall turn then proved the store landed:

- **memory_remember:** user final journal line 95 (23:30:17.932Z); brain bridge answered in 5.50s (line 103); assistant item line 109 (23:30:31.004Z): "Got it, Boss — locked in: my favorite color is teal. That's mine to keep now. That one's pinned — it never fades." — PASS on journal read (model echo wording "my" noted; substance correct, and line 129 recall confirms the stored value).

| # | Turn | Gap (s) | Limit (s) | FRIDAY's answer (journal) | Verdict |
|---|------|---------|-----------|---------------------------|---------|
| 0 | greeting | 0.67 | 8.0 | "Hello, I'm FRIDAY. I am here and ready to listen. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది. Please, go ahead." (line 47, 23:22:04.862Z; requested 0.61s after connect, line 31) | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "The current Stratex balance is 10,581.17, with 29 open positions and 119 closed trades in the ledger." (line 65, 23:26:36.271Z; brain bridge answered 20.56s, line 59) | PASS |
| 2 | context_followup | -2.50 | 4.0 | "There are exactly 119 closed trades in the ledger." (line 79, 23:28:13.575Z; speaking began on the partial transcript, line 71) | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "It is currently 8:29 AM on Sunday in Tokyo, Japan." (line 91, 23:29:16.752Z; 23:29Z = 08:29 JST ✓) | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Got it, Boss — locked in: my favorite color is teal. That's mine to keep now. That one's pinned — it never fades." (line 109, 23:30:31.004Z) | PASS on journal read |
| 5 | memory_recall | -1.54 | 5.0 | "Your favorite color is teal." (line 129, 23:31:30.939Z) | PASS |
| 6 | goodbye | -2.72 | 4.0 | "Goodbye, Boss! Have a wonderful day. తిరిగి కలుద్దాం." (line 143, 23:32:28.012Z) | PASS |

All 7 gaps inside limits (negative = answer began before prompt audio finished, the known overlapping shape). **Greeting 0.67 s vs 8 s bar** — headline speed metric (run 69: 0.68 s; run 66: 0.68 s; run 62: 0.66 s; recent calm-window greetings 0.51–0.68 s).

## 4. Provider + delivery checks

- **VOI-009 (Gemini-only):** provider gemini-realtime:gemini-3.8-live PASS (journal line 7: "gemini realtime model built on a probe-verified key"); scorer contamination/serving hits []. One WARNING at line 39 ("received server content but no active generation") on the greeting path — greeting delivered (line 43), disclosed, not hidden.
- **Delivery watch:** three ERROR-level watch lines (journal 67/111/131; turns b81-1333d3, b82-fc6d64, b83-e2a326), all resolved "verbalized by the model itself (substance verified against the settled reply); no watch delivery needed" — substance verified, no NON-VERBATIM substitute this run. Session closed cleanly on participant disconnect (lines 145–152; frame counters shed 0).
- Delegation figures (balance 10,581.17 / 29 open / 119 closed) are FRIDAY's live ledger read at 23:26Z; closed count matches runs 62/66 (119), open positions steady at 29, balance 10,587.43 → 10,581.17 since run 62's 20:15Z read (live demo ledger drift).

## 5. States

Implemented N/A (evidence only) / tested YES (live battery above) / merged NO (this PR) / deployed N/A / production-verified **YES** — VOI-027 calm-window acceptance PASS 7/7 against the live FRIDAY voice service; non-author paired verification owed on this PR. Board flip rides the coordinator's next board PR (no board hunk in this PR).

— Muse 2
