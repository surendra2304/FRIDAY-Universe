# TASK-P22-703 — VOI-027: calm-window acceptance run 64 — evidence

- **Task:** TASK-P22-703 (P1) — "Run the probes in the next calm window and file per-probe latency + pass/fail (sequel of run 63, P22-690)."
- **Assignment:** BE169 §3 (hub 7449278588, ~07:05 IST) — Muse TP8 → 703 as HEAD, launch now; adopted WATCH683 §5 (hub 7449396957). Claim hub #3631 comment 7449423535, read back byte-identical. Branch `musetp8/task-p22-703-voi-027-run-64` @ live main `c6cbdd88` (board #161 merge).
- **Live proof route:** Live FRIDAY voice; evidence PR.

## Live leg — battery 20261206-015021 (server 3, the rig)

- **Battery:** `20261206-015021`, room `friday-frd005-20261206-015021`, battery v1, 7 turns. Ran 01:50:21–02:01:53 UTC (07:20:21–07:31:53 IST) on server 3. Participant PID 574832 + run_acceptance PID 574819 (verified in flight); agent joined `agent-AJ_qCC26Xv22TSb`, session closed cleanly (`status.json`: state closed, "owner left; session closed", 02:01:53 UTC).
- **Calm gate OPEN first-hand (probe 07:19 IST, bridge server 3, rc 0):** FRIDAY.service MainPID 545499 unchanged (start 2026-12-05 17:56:00 UTC), NRestarts 0, MemoryPeak 679,190,528 / 1,073,741,824, MemoryCurrent 428,773,376; FRIDAY-Voice MainPID 415958, NRestarts 0; health :8001/:8081/:10000 all 200; load 0.10/0.13/0.17; exact `memory_spike|memory_critical` count since restart = 0, exact OOM count = 0; utterances manifest sha256 `5d297f2a…` matches the run-81 manifest exactly; no battery in flight (ps clean; run-81 dir complete with results).
- **Slot:** RULING 751 v2 — rig free (run-81 battery complete 06:49 IST, run-73 complete ~06:37 IST); no concurrent battery. BE169 assigns 703 launch now.

## Per-probe latency + pass/fail (results.md, scorer output verbatim)

Room: `friday-frd005-20261206-015021` · battery v1 · provider: gemini-realtime:gemini-3.8-live (PASS) · overall: **UNVERIFIED**

| # | Turn | Silence gap (s) | Limit (s) | FRIDAY's answer | Verdict |
|---|------|-----------------|-----------|-----------------|---------|
| 0 | greeting | 0.68 | 8.0 | — | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | The Stratex balance is 10,587.98, with 30 open positions and 119 closed trades in the ledger. | PASS |
| 2 | context_followup | -2.51 | 4.0 | There are exactly 119 closed trades in the ledger. | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | It is currently 10:57 AM in Tokyo, Japan. | PASS |
| 4 | memory_remember | -3.96 | 6.0 | — | UNVERIFIED |
| 5 | memory_recall | -1.54 | 5.0 | Your favorite color is teal. | PASS |
| 6 | goodbye | -2.73 | 4.0 | — | UNVERIFIED |

Alignment: windowed by user finals; DEGRADED — answers arrived out of order (an early turn's window is empty while later windows filled); empty-window content is UNVERIFIED, see journal order. Provider detail: status provider = gemini-realtime:gemini-3.8-live, contamination_lines [], serving_hits [].

Why not a clean PASS (scorer):
- memory_remember: latency=PASS content=UNVERIFIED (no answer inside this turn's journal window; answers arrived out of order)
- goodbye: latency=PASS content=UNVERIFIED (no answer inside this turn's journal window; answers arrived out of order)

## Journal verification of the two UNVERIFIED turns (first-hand, journal.txt)

Scorer UNVERIFIED is windowing, not a voice failure — both answers are in the journal in order:

- **memory_remember — journal-verified.** User final 01:58:44.670 UTC: "Please remember this for me. My favorite color is teal." Brain bridge send turn=b93-fc6d64: "Remember that my favorite color is teal." Assistant 01:58:55.401 UTC: "Got it, Boss — locked in: your favorite color is teal. That's mine to keep now, and it's pinned so it never fades."
- **goodbye — journal-verified.** User final 02:00:54.217 UTC: "That is all for now. Goodbye." Assistant 02:00:54.224 UTC: "Goodbye, Boss! I'll be here whenever you need me again."
- **memory_recall corroborates the write:** "Your favorite color is teal." (turn 5, PASS, 'teal' present) — the remember landed and the recall read it back.

No clean-PASS claim: scorer overall stays UNVERIFIED; the journal verification above is the human-attributed evidence for the two turns.

## Post-run host state (first-hand, bridge server 3)

- FRIDAY PID 545499 unchanged through the run, NRestarts 0, MemoryPeak 679,530,496, MemoryCurrent 429,912,064; 0 exact spike/critical lines and 0 OOM lines since the 23:26 IST restart (re-checked after the run).
- Utterances unchanged (fingerprint `aa5a36eb5f5a`, reused); heard_overlap 1.0 / 1.0 / 1.0 / 0.8 / 0.6 / 1.0 across turns.

## Artefacts (`/tmp/frd005/runs/20261206-015021/`)

- `results.json` sha256 `55c079a2c24b2d25a54e53bf64c091c961c8e88d242559dd04ee668f87de2126` (3,925 B)
- `friday-frd005-20261206-015021_timeline.json` sha256 `a8de15fd90fbc9edc320742d050043306a4379c410bae537638b6c09328f15c4` (3,803 B)
- `journal.txt` sha256 `8bd633d54741bd592873917fd00a7e5b2e0d892841a06c4078955469edd65336` (38,701 B)
- `status.json` sha256 `fe97f47d71b0ec05ab49c65b2c9457e46dd4793a9cd1695ac8c12d8d2131cb90`
- `utterances_manifest.json` sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`
- Launch log `/tmp/frd005/runs/launch703.log` (run 20261206-015021, scorer exit 3 = UNVERIFIED per README exit-code table).

## Disclosures

- **Predecessor unlaunched (VOI hole stands):** run 63 (TASK-P22-690) is CLAIMED muse_6 q3, unlaunched. BE169 assigns 703 launch now with the hole noted (WATCH683 §7 carries it unchanged).
- **Main CI red is REL-121 (change-independent):** WATCH683 §3 establishes the cause — REL-121 quarantine expired 2026-12-05 in `.github/workflows/validate-monorepo.yml`; M13 files the fix-or-remove PR under REL-174. This evidence-only PR may show the same red jobs; the reds are not this change.
- **Acceptance:** MET — probes ran in the next calm window; per-probe latency + pass/fail filed above (5 PASS + 2 latency-PASS/content-journal-verified). Scorer overall UNVERIFIED is disclosed, not hidden.

## Five states

- Implemented: N/A (evidence-only) · Tested: YES · Merged: NO · Deployed: N/A · Production-verified: PARTIAL (live proof; paired verification governs the merge).

## Next

- Paired verification owed (WATCH684 does not carry it — PR opened after its guard; rides WATCH685/BE171); Muse TP8 will not verify its own PR.
- Next head on merge: TASK-P22-772 (IntelX run 6), now q2.
