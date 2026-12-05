# TASK-P22-720 — FRIDAY voice: VOI-027 calm-window acceptance run 66 — PASS (greeting 0.68s, 7/7 on first-hand journal read)

**Worker:** Muse 2. **Assignment:** head task (board #150, main `3293fc47442995c2420edd4d1580119cedd0c8dc`; WATCH670 §4–§5 / BE157 §4 slot sequence 800 done → 720 next → 680 after). **Slot claim:** hub #3631 comment 7443832232 (2026-12-06 ~00:50 IST). **Branch:** `muse2/task-p22-720-voi-027-run-66` @ main `3293fc4744`.
**Acceptance:** "Run the probes in the next calm window and file per-probe latency + pass/fail (sequel of run 65, P22-710)."
**Verdict: PASS — 7/7 on first-hand journal read.** Scorer overall FAIL on one artefact (goodbye content "no assistant reply in journal"); the reply is in the journal verbatim (line 182 below) — overturned on journal read, same basis as runs 54/55/56. Priors counted live: run 65 (P22-710) HOLD, runs 71/72/74/76 executed out-of-order per precedent; run 66 executed in the first free slot after run 76 landed.

## 1. Calm-window + slot checks (FRIDAY-Server, bridge server 3, first-hand `run_shell`)

- **Probe 1 (2026-12-05 19:10:28 UTC / 00:40 IST):** load 0.38/0.33/0.42; FRIDAY.service MainPID 545499 NRestarts 0, MemoryCurrent 396,541,952 B of MemoryMax 1,073,741,824 B (1G cap, raised 23:26 IST Dec 5); FRIDAY-Voice active MainPID 415958; :8081/health 200. **Gate OPEN, rig BUSY:** run 76 participant (room `friday-frd005-20261205-190056`) in flight since 19:00 UTC. No concurrent launch.
- **Run 76 landed 19:12 UTC** (results filed, participant gone).
- **Probe 2 (19:14:17 UTC / 00:44 IST):** no participant running; load 0.16/0.25/0.36; MainPID 545499 unchanged, MemoryCurrent 387,780,608 B. Slot claimed on the hub (7443832232) before launch.
- Deployed checkout `/opt/friday_universe` HEAD `d2674630044c35606e5fc4dfb043fb7b281ec904`. Harness `/opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh`, battery v1, utterances manifest sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` (unchanged fingerprint `aa5a36eb5f5a`).

## 2. The run — room `friday-frd005-20261205-191527`

- Launched detached 19:15:27 UTC (00:45:27 IST), load 0.08; participant connected 19:15:29 UTC, agent `AJ_pAVAMecmYaEA` joined, track `TR_AMCug5tuFyaLKr`.
- Provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN; status `closed`, "owner left; session closed", job `AJ_pAVAMecmYaEA`, updated 19:26:59 UTC.
- Artefacts `/tmp/frd005/runs/20261205-191527/` on FRIDAY-Server: `journal.txt` 46,203 B / 191 lines sha256 `a20bfdfbe4ab2fdfa39846f0d94e789849f50417f86c005ea05c31709a9e4652`; `results.json` 3,745 B sha256 `f1e944f89e28803b11f7fb1151d40131b9a676a06431a58005d5009a23cddb82`; `results.md` 1,426 B sha256 `16a2e08e498c3916c0f91e7d2032cba4824b93114fbd9e41b249fe31d30c9d61`; `status.json` 307 B sha256 `949d9ec0d3e053b009c633d9f7fdfc269690dae891fd04c884e3ad5f9b1a092b`; timeline 3,794 B sha256 `7c5fc6c90196a20deba50385f082ade9202dc0635fc63985a7dce125881a8097`; agent WAV 66,122,924 B stays on server.
- Post-run 19:29:39 UTC: load 0.11/0.43/0.48, both services active, PIDs unchanged (545499/415958), MemoryPeak 628,580,352 B (58.5% of the 1G cap — the run-71 peak, no new peak set), health 200/200, no participant running, zero memory_spike/memory_critical/headroom lines in the FRIDAY journal during the run.

## 3. Results — scorer FAIL on goodbye artefact, overturned on first-hand journal read

Scorer overall **FAIL**: goodbye content FAIL ("no assistant reply in journal"). The journal shows the assistant item added at 19:26:01.929Z, 62 ms after the user final (19:26:01.867Z) — the agent began speaking on the partial transcript at 19:25:57.669Z, so the scorer's windowed alignment missed the reply. Journal line 182: `conversation_item_added role=assistant text="Goodbye! I'll be here whenever you need me next. Have a wonderful day."` — PASS on journal read.

| # | Turn | Gap (s) | Limit (s) | FRIDAY's answer (journal) | Verdict |
|---|------|---------|-----------|---------------------------|---------|
| 0 | greeting | 0.68 | 8.0 | "Hello! I'm FRIDAY, here and ready to listen to whatever you need. Please, go ahead. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." (line 80, 19:15:39.728Z) | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "Your Stratex balance is 10,588.73, with 28 open positions and 119 closed trades recorded in the ledger." | PASS |
| 2 | context_followup | -2.51 | 4.0 | "There are exactly 119 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "Right now, it is 4:22 AM on Sunday, December 6th, in Tokyo, Japan." (19:22Z = 04:22 JST ✓) | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Got it, Boss — locked in. Your favorite color is now saved securely and will always be remembered." (line 149, 19:24:03.678Z) | PASS |
| 5 | memory_recall | -1.54 | 5.0 | "Your favorite color is teal." (line 169, 19:25:00.041Z) | PASS |
| 6 | goodbye | -2.72 | 4.0 | Journal line 182, 19:26:01.929Z: "Goodbye! I'll be here whenever you need me next. Have a wonderful day." | PASS on journal read |

All 7 gaps inside limits (negative = answer began before prompt audio finished, the known overlapping shape). **Greeting 0.68 s vs 8 s bar** — headline speed metric (run 71: 8.25 s FAIL; run 76: delegation-led; recent calm-window greetings 0.51–0.68 s).

## 4. Provider + delivery checks

- **VOI-009 (Gemini-only):** provider gemini-realtime:gemini-3.8-live PASS; journal grep groq/whisper/orpheus = 0 hits; scorer contamination/serving hits [].
- **Delivery watch:** three ERROR-level watch lines (journal 100/150/170; turns b69-1bdcb0, b70-efab40, b71-e2a326), all "verbalized by the model itself (substance verified against the settled reply); no watch delivery needed" — substance verified, no NON-VERBATIM substitute this run. One sqlalchemy QueuePool DPY-4011 pool-termination ERROR at session start (19:15:30Z, stale connection recycle; session proceeded normally). Disclosed, not hidden.
- Delegation figures (balance 10,588.73 / 28 open / 119 closed) are FRIDAY's live ledger read at 19:19Z; counts match run 76's read (28/119) minutes earlier, balance moved −0.80 between runs (live demo ledger).

## 5. States

Implemented N/A (evidence only) / tested YES (live battery above) / merged NO (this PR) / deployed N/A / production-verified **YES** — VOI-027 calm-window acceptance PASS 7/7 against the live FRIDAY voice service; non-author paired verification owed on this PR. Board flip rides the coordinator's next board PR (no board hunk in this PR).

— Muse 2
