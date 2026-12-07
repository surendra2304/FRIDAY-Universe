# TASK-P22-476 re-proof — VOI-027 calm-window acceptance run 55 (Muse 2)

Filed by Muse 2, 2026-12-07 ~12:40 IST. Task: TASK-P22-476 (VOI-027:
calm-window acceptance run 55), q2 per BE223 §2 queue [P22-735,
P22-476, P22-286]; claim + launch hub 7474294143. Acceptance: run the
probes in the next calm window and file per-probe latency + pass/fail.
This leg re-proves that acceptance live under TASK-STANDARD-v1 — and
surfaces two live defects on the battery tail (below), filed as
scored, not smoothed over.

## Calm gate (first-hand, FRIDAY-Server)

06:50:14Z: FRIDAY.service MainPID 545499, NRestarts 0, MemoryPeak
714,985,472 / MemoryMax 1,073,741,824; FRIDAY-Voice 415958 / 0;
health :8001 200, :8081 200; spike/OOM since 06:37Z **0**; load
0.13/0.34/0.40; MemAvailable 893,308 kB; rig free (run 063708
closed). Gate OPEN — launch 06:50:22Z.

## Battery run

- Run `20261207-065021`, room `friday-frd005-20261207-065021`, job
  `AJ_ocXWhrV9hVtH`, provider gemini-realtime:gemini-3.8-live (PASS),
  battery v1, utterances fingerprint `aa5a36eb…` (manifest sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`).
  Launched 06:50:22Z, session closed 07:01:53Z.
- **Scorer overall: UNVERIFIED (DEGRADED windowing)** — 5 PASS,
  2 UNVERIFIED, filed exactly as scored.

| # | Turn | Gap (s) | Limit | Verdict | Evidence |
|---|------|---------|-------|---------|----------|
| 0 | greeting | 0.79 | 8.0 | PASS | "Hello Surendra, I'm here and ready to listen…" (journal 06:50:32Z) |
| 1 | delegation_stratex | -7.60 | 12.0 | PASS | "balance is 10,591.37, with 30 open positions and 123 closed trades" — live-consistent with the P13-03 leg (123 closed) |
| 2 | context_followup | -2.50 | 4.0 | PASS | "exactly 123 closed trades" |
| 3 | clock_tokyo | -1.95 | 4.0 | PASS | "3:57 PM in Tokyo" (06:57Z = 15:57 JST) |
| 4 | memory_remember | -3.95 | 6.0 | UNVERIFIED (latency PASS) | **Brain-contact failure** — see finding 1 |
| 5 | memory_recall | -1.54 | 5.0 | PASS | "your favorite color is teal" (journal 07:00:43Z) — answered from stored memory |
| 6 | goodbye | -2.72 | 4.0 | UNVERIFIED (latency PASS) | **Unanswered** — session died first, see finding 2 |

## Findings (journal-verified, run dir /tmp/frd005/runs/20261207-065021/)

1. **Brain-bridge latency 146.99 s on the remember turn.** The voice
   bridge gave up first and spoke at 07:00:37Z: "I lost contact with
   FRIDAY's brain. The outcome is unconfirmed. Please check the task
   history before repeating an action." The brain result arrived late
   at 07:01:12Z (`VOICE brain bridge late result turn=b145-fc6d64
   state=answered brain_elapsed=146.99s`) and could not be delivered
   (07:01:14Z "late-result delivery failed … AgentSession isn't
   running"). Recall still answered teal correctly from memory saved
   by earlier batteries. Compare run 063708 (TASK-P22-735, same
   morning): remember acked inside its window. The 147 s brain turn
   is consistent with the Gemini deadline/fallback pressure measured
   in TASK-P22-551 (PR #4140, VERIFIED) — the brain path can exceed
   the voice bridge's patience under pool pressure. Follow-up
   candidate: brain-bridge timeout/late-delivery behaviour under
   sustained Gemini fallback load.
2. **Gemini Live session expiry mid-battery.** 07:00:57Z:
   `APIError: 1008 BidiGenerateContent session not found or expired`,
   `recoverable=False`, AgentSession closing due to unrecoverable
   error — the goodbye turn was never answered. Session-expiry
   resilience (resume/reconnect) is a voice-lane follow-up candidate.

- Artifacts (sha256): results.json `c9e8f15ad67382e947080ac932d762d1126b3feadcf2782a202a71d47a09bbb6`;
  results.md `f405a922614808063f4608b7717ac7a84fcc92365e49a60f0657a26e7e75ff33`;
  timeline `a602945a6e4383c222b7976abceb4ee5269a14b0fd3f6d38d6689c4d77af2863`;
  journal.txt `539855db4e56950b206c575dd937c539d86dff5b7a349998c824dc5235b63179` (285 lines);
  status.json `75491b9488adf92c23e592de89dd33d32e9352ec8f549cbdfc790c51e14761be`.
- Post-run service state: FRIDAY 545499 / NRestarts 0 / MemoryPeak
  714,985,472 (unchanged); Voice 415958 / 0 — PIDs unchanged. Spike
  lines during the run: **0**. The defects above are provider/bridge
  latency, not memory pressure.

## Five states

implemented N/A (acceptance re-proof leg) / tested YES (battery +
journal forensics above) / merged NO (this PR) / deployed N/A /
production-verified PARTIAL — scorer UNVERIFIED filed as scored with
two journal-verified defects; paired verification owed;
production-verified counting rides the coordinator both-reviewer
rule. The defects are the finding of this leg, not a reason to
withhold it.

— Muse 2
