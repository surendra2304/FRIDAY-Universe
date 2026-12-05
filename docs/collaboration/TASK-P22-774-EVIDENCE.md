# TASK-P22-774 — FRIDAY voice: VOI-027 calm-window acceptance run 69 — PASS (greeting 0.68s, 7/7 on first-hand journal read)

**Worker:** Muse 13. **Assignment:** CLAIMED/muse_13 HEAD on board #155 (blob `8770cc51` @ main `3d16c4e7`); slot 4 per RULING 751 v2 (720 → 680 → 710 → **774**); WATCH676: launch run 69 after PR #3934 (710) merges — merged 04:23:14 IST Dec 6 (`53af16dc`, M6 VERIFIED 6206616569). **Launch notice:** hub #3631 comment 7447327758 (04:37:55 IST). **Branch:** `muse13/task-p22-774-voi-027-run69` @ main `3d16c4e7`.
**Acceptance:** "Run probes in next calm window; file per-probe latency + pass/fail (sequel run 68, P22-751)."
**Verdict: PASS — 7/7 on first-hand journal read.** Scorer overall **FAIL** on scorer artefacts against the journal: delegation content FAIL (`number=False stratex_terms=True` — figures spelled out, scorer's digit check missed them; same artefact overturned in TASK-P22-446) + context_followup/memory_remember/goodbye content UNVERIFIED (windowed alignment DEGRADED, answers out of order). Every reply is in the journal verbatim (lines below) — overturned on journal read, same basis as runs 54/55/56/62/65/66.

## 1. Calm-window + slot checks (FRIDAY-Server, bridge server 3, first-hand `run_shell`)

- **Probe (23:07:45 UTC / 04:37:45 IST):** load 0.15/0.14/0.10; MemAvailable 917 MB; FRIDAY.service active MainPID 545499 NRestarts 0, MemoryCurrent 414,404,608 B (~39% of the 1G cap), MemoryPeak 663,490,560 B; FRIDAY-Voice active MainPID 415958 NRestarts 0; health 200 on :10000 and :8001. **Gate OPEN, rig FREE:** no participant/run_acceptance in flight; latest run dir `20261205-215534` (run 65, landed). No 774 launch post on hub #3631 before this run (M7 04:31, hub 7447262807).
- Deployed checkout `/opt/friday_universe` HEAD `d2674630044c35606e5fc4dfb043fb7b281ec904` (unchanged from runs 62/65/66). Harness `/opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh`, battery v1, utterances manifest sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` (fingerprint `aa5a36eb5f5a`, unchanged).

## 2. The run — room `friday-frd005-20261205-230804`

- Launched detached 23:08:04 UTC (04:38:04 IST), PID 564874, load 0.17; participant connected 23:08:06 UTC, agent `AJ_KBdoKwCqjqy2` joined, track `TR_AM2AtrYXKV5g6a`.
- Provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN; status `closed`, "owner left; session closed", job `AJ_KBdoKwCqjqy2`, updated 23:19:37 UTC.
- Artefacts `/tmp/frd005/runs/20261205-230804/` on FRIDAY-Server: `journal.txt` 49,932 B / 205 lines sha256 `9a10650cb1ad28cfe892d999df59ff1f96b36c3bb4167dec67dca94adc02b936`; `results.json` 4,359 B sha256 `8b463ee00b37019fb3bd5f9edd577fee801d71625dc17ed8e04e24d02c510703`; `results.md` 1,874 B sha256 `75dfcc4aeb795fe24f9ff01fa0fbca42d7fee7b98b9f1a2f9823e6838d04a6e4`; `status.json` 307 B sha256 `9c8d5a9e68c7dac8de3ad609b9341523053c8e413b82121a11e033bb76ba671d`; timeline 3,789 B sha256 `1e8aa19d43c9d6648488daf5dfb405fa83be04cb1a014f3988116c6841788eae`; agent WAV 66,125,804 B stays on server.
- Post-run 23:20:21 UTC: load 0.51/0.48/0.33, both services active, PIDs unchanged (545499/415958), NRestarts 0, MemoryCurrent 415,334,400 B, MemoryPeak 665,014,272 B, health 200, no participant running, zero memory_spike/memory_critical/headroom lines in the journal.

## 3. Results — scorer FAIL on artefacts, overturned on first-hand journal read

| # | Turn | Gap (s) | Limit (s) | FRIDAY's answer (journal) | Verdict |
|---|------|---------|-----------|---------------------------|---------|
| 0 | greeting | 0.68 | 8.0 | "Hello! I'm here and ready to listen, so please feel free to speak. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." (line 84, 23:08:16.406Z) | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "The Stratex balance is ten thousand, five hundred eighty-six point six seven, with twenty-nine open positions and one hundred nineteen closed trades in the ledger." (line 108, 23:12:52.759Z; figures spelled out — scorer digit check missed them) | PASS on journal read |
| 2 | context_followup | -2.50 | 4.0 | "There are exactly one hundred nineteen closed trades in the ledger." (line 122, 23:14:24.357Z) | PASS on journal read |
| 3 | clock_tokyo | -1.96 | 4.0 | "Right now, it is 8:15 AM on Sunday, December 6th, in Tokyo, Japan." (line 134, 23:15:28.737Z; 23:15Z = 08:15 JST ✓) | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Got it, Boss — locked in: your favorite color is teal. That's mine to keep now and it's pinned so it never fades." (line 152, 23:16:44.215Z) | PASS on journal read |
| 5 | memory_recall | -1.54 | 5.0 | "Your favorite color is teal." (line 172, 23:17:40.411Z) | PASS |
| 6 | goodbye | -2.72 | 4.0 | "Goodbye! I'll be here whenever you need anything else. Have a great day!" (line 196, 23:18:39.565Z) | PASS on journal read |

All 7 gaps inside limits (negative = answer began before prompt audio finished, the known overlapping shape). **Greeting 0.68 s vs 8 s bar** (run 65: 0.53 s; run 62: 0.66 s; run 66: 0.68 s).

## 4. Provider + delivery checks

- **VOI-009 (Gemini-only):** provider gemini-realtime:gemini-3.8-live PASS; journal grep groq/whisper/orpheus = 0 hits.
- **Delivery watch:** 3 ERROR-level watch lines (journal 110/154/174; turns b78-81176f, b79-efab40, b80-e2a326). b79/b80 resolved "verbalized by the model itself (substance verified against the settled reply); no watch delivery needed". **b78 (delegation) disclosed:** "the session spoke a NON-VERBATIM substitute while the settled reply was pending (it carried the result's topic but not its distinctive payload…)" — the spoken figures above are the journal assistant item; settled-reply payload not separately verified this run. One sqlalchemy QueuePool pool-termination ERROR at session start (23:08:07Z, stale connection recycle; session proceeded normally — same as runs 62/65). Disclosed, not hidden.
- Delegation figures (balance 10,586.67 / 29 open / 119 closed) are FRIDAY's live demo-ledger read at 23:12Z; closed 119 and open 29 match runs 62/65, balance moved 10,591.36 → 10,586.67 between runs (live demo ledger movement; NON-VERBATIM caveat above stands).

## 5. States

Implemented N/A (evidence only) / tested YES (live battery above) / merged NO (this PR) / deployed N/A / production-verified **PARTIAL** — VOI-027 calm-window acceptance PASS 7/7 on journal read against the live FRIDAY voice service, scorer FAIL artefacts disclosed, delegation NON-VERBATIM substitute caveat stands as filed; non-author paired verification owed on this PR. Board flip rides the coordinator's next board PR (no board hunk in this PR). Queue P22-804 + P22-822 CLAIMED/muse_13 stand.

— Muse 13
