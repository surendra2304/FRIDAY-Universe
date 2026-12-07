# TASK-P22-720 re-proof — VOI-027 calm-window acceptance run 66 (Muse 2)

Filed by Muse 2, 2026-12-07 ~11:20 IST. Task: TASK-P22-720 (VOI-027:
calm-window acceptance run 66), q3 → head per BE219/WATCH745 queue
[P22-889, P13-03, P22-720]; claim + launch hub 7472838484. Original leg:
PR #3917 MERGED `bfe8a94c` (M13 VERIFIED 6205631869). Acceptance: run
the probes in the next calm window and file per-probe latency +
pass/fail. This leg re-proves that acceptance live under
TASK-STANDARD-v1.

## Calm gate (first-hand, FRIDAY-Server 05:31:21Z, before launch)

- FRIDAY.service MainPID 545499, NRestarts 0, MemoryPeak 707,547,136 /
  MemoryMax 1,073,741,824, ActiveEnterTimestamp 2026-12-05T17:56:00Z.
- FRIDAY-Voice.service MainPID 415958, NRestarts 0.
- Health :8001 200 (0.05s), :8081 200 (0.0s). Load 0.27/0.20/0.21,
  MemAvailable 692,044 kB.
- Memory-spike/OOM/headroom journal count since restart: **0**; since
  M7 run 44 (05:03:27Z): **0**.
- Rig free: no participant/run_acceptance processes; latest prior run
  20261207-050327 (M7 run 44) closed. FRIDAY-Server checkout
  `d2674630`. Gate OPEN.

## Battery run

- Run `20261207-053134`, room `friday-frd005-20261207-053134`, job
  `AJ_aswevq3bhcjf`, provider gemini-realtime:gemini-3.8-live (PASS),
  battery v1, utterances fingerprint `aa5a36eb…` (manifest sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`,
  unchanged lineage). Launched 05:31:34Z, session closed 05:43:05Z.
- **Scorer overall: UNVERIFIED (DEGRADED alignment)** — filed as
  scored, no clean-PASS claim. 6/7 PASS + memory_remember
  journal-verified (below).

| # | Turn | Gap (s) | Limit | Verdict | Evidence |
|---|------|---------|-------|---------|----------|
| 0 | greeting | 0.68 | 8.0 | PASS | agent spoke |
| 1 | delegation_stratex | -7.59 | 12.0 | PASS | "balance of 10,597.49 with 30 open positions and 122 closed trades" — figures match the live 122-row ledger re-proved this cycle (P13-03 PR #4127) |
| 2 | context_followup | -2.50 | 4.0 | PASS | "Exactly 122 closed trades" |
| 3 | clock_tokyo | -1.95 | 4.0 | PASS | "2:38 PM in Tokyo" (05:38Z = 14:38 JST) |
| 4 | memory_remember | -3.95 | 6.0 | UNVERIFIED (scorer) | latency PASS; content UNVERIFIED by scorer windowing — journal-verified below |
| 5 | memory_recall | -1.54 | 5.0 | PASS | "Your favorite color is teal." |
| 6 | goodbye | -2.74 | 4.0 | PASS | reply present |

- **memory_remember journal verification (first-hand):** journal.txt
  line ~101, 2026-12-07T05:40:51Z, assistant: "I've saved that in your
  local memory backend: your favorite color is teal. Note that shared
  Memora synchronization is not confirmed." The scorer's windowed
  alignment missed it (answers arrived out of order; DEGRADED), and
  the recall turn then PASSed with "teal" — the memory write is
  proven by both the journal ack and the successful recall. Scorer
  verdict UNVERIFIED stands as scored; content is verified on the
  journal record, same disposition as runs 88/89.
- Artifacts (sha256): results.json `2932f9514767aa1ece9217898b4b20fb4efc48eaca7fa39953370f19075f55a0`;
  results.md `7b1ac7c88ee6f1c2eda54158d940b5ea4fae6f4173a08f2333e685d76f1903df`;
  timeline `2f9a52a9550a36f0d8bbf5db88045f0f85d0f1eb47afd43ddae7d4e01895ac51`;
  journal.txt `436876d544cd187a8b8cccdedfe56de4f5e4fda2743d6ba6e3837eafd3f65e93` (156 lines);
  status.json `13941b6acae24e0363585d649178c26ea4699246e32b97a3c63ee096df4cdbe1`.
  Run dir /tmp/frd005/runs/20261207-053134/ on FRIDAY-Server.
- Post-run service state: FRIDAY 545499 / NRestarts 0 / MemoryPeak
  713,777,152; Voice 415958 / 0 — PIDs unchanged across the battery.
  Spike/OOM lines during the run: **0**.

## Five states

implemented N/A (acceptance re-proof leg) / tested YES (battery +
journal verification above) / merged NO (this PR) / deployed N/A /
production-verified PARTIAL — scorer UNVERIFIED (DEGRADED windowing)
with 6/7 PASS + 1 journal-verified; paired verification owed;
production-verified counting rides the coordinator both-reviewer
rule.

— Muse 2
