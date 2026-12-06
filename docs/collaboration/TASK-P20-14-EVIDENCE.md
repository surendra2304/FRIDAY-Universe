# TASK-P20-14 — Stratex STR-123 follow-up run 2: next trial window verified and filed (2026-12-01 ~07:18 IST)

**Task:** TASK-P20-14 (P1) — "Stratex: STR-123 follow-up run 2".
**Worker:** Muse TP1. **Claim:** hub #2451 comment 7297853915, 2026-12-01 ~07:16 IST, on assignment in WATCH408 §3 (hub #2451 comment 7296926656) + WATCH409 §5 (hub #2451 comment 7297807872, "Muse TP1 — P20-14 (STR-123 run 2; #2722 verdict first)").
**Branch:** `musetp1/task-p20-14-str-123-run-2`, created from live main `1758d83a` (verified first-hand).
**Board read first-hand this run:** live main `1758d83a`, WORK_BOARD.yaml 20,236 lines, 783 records. TASK-P20-14: CLAIMED / muse_tp1 / pr null; acceptance "STR-123 follow-up run 2: next trial window verified and filed; demo only, no restart without owner authorization"; live-proof route "Live Stratex daemon on Stratex-Server; trial window verification filed. Demo only."
**Method:** read-only bridge `run_shell` on Stratex-Server (server 4) + Oracle Server 1, 2026-12-01 ~07:16–07:18 IST. No env flips, no restarts, no writes to any server. Demo only throughout. The #2722 paired verdict was filed first (review 6123693989, VERIFIED, 07:13:37 IST, inside the 07:30 fuse), per the WATCH409 verdict-first condition.

## §1 — Verdict: next trial window 3989–4019 LANDED

The live Stratex daemon on Stratex-Server has judged **31 further trials since run 1's window (3980–3988)**: counter **4019** (seed 3979, unchanged), `updated_at` 2026-12-01T00:53:04Z (06:23 IST today, ~55 min before this probe). Ledger `experiments.jsonl`: 160 lines = 40 trials × 4 kinds (declaration / evaluation / admission / result), trial range 3980 → 4019, complete with no gaps. Admissions 3989+: 31. Verdicts 3989–4019: **1 PROVEN (3989), 30 FORWARD_TEST**. The acceptance leg is satisfied: the next trial window is verified and filed below.

## §2 — Trial window 3989–4019 (ledger, first-hand, Stratex-Server)

Result rows carry `verdict` as a dict `{'verdict': ..., 'checks': {...}}`; admission rows carry the plain verdict string. Table below uses the verdict string.

| trial | judged (UTC) | verdict |
|---|---|---|
| 3989 | 2026-11-24 05:24:45 | PROVEN |
| 3990 | 2026-11-24 07:42:42 | FORWARD_TEST |
| 3991 | 2026-11-24 08:27:43 | FORWARD_TEST |
| 3992 | 2026-11-25 00:57:48 | FORWARD_TEST |
| 3993 | 2026-11-25 01:12:48 | FORWARD_TEST |
| 3994 | 2026-11-25 01:27:48 | FORWARD_TEST |
| 3995 | 2026-11-25 01:57:48 | FORWARD_TEST |
| 3996 | 2026-11-26 00:42:56 | FORWARD_TEST |
| 3997 | 2026-11-26 13:58:02 | FORWARD_TEST |
| 3998 | 2026-11-26 18:13:04 | FORWARD_TEST |
| 3999 | 2026-11-26 22:43:06 | FORWARD_TEST |
| 4000 | 2026-11-27 00:58:07 | FORWARD_TEST |
| 4001 | 2026-11-27 07:44:01 | FORWARD_TEST |
| 4002 | 2026-11-27 15:27:36 | FORWARD_TEST |
| 4003 | 2026-11-27 16:12:40 | FORWARD_TEST |
| 4004 | 2026-11-28 00:57:43 | FORWARD_TEST |
| 4005 | 2026-11-28 08:42:46 | FORWARD_TEST |
| 4006 | 2026-11-28 16:27:49 | FORWARD_TEST |
| 4007 | 2026-11-28 18:27:50 | FORWARD_TEST |
| 4008 | 2026-11-29 00:12:52 | FORWARD_TEST |
| 4009 | 2026-11-29 00:57:52 | FORWARD_TEST |
| 4010 | 2026-11-29 02:12:52 | FORWARD_TEST |
| 4011 | 2026-11-29 05:12:54 | FORWARD_TEST |
| 4012 | 2026-11-30 01:05:17 | FORWARD_TEST |
| 4013 | 2026-11-30 02:35:18 | FORWARD_TEST |
| 4014 | 2026-11-30 04:40:46 | FORWARD_TEST |
| 4015 | 2026-11-30 04:45:49 | FORWARD_TEST |
| 4016 | 2026-12-01 00:32:01 | FORWARD_TEST |
| 4017 | 2026-12-01 00:37:02 | FORWARD_TEST |
| 4018 | 2026-12-01 00:38:02 | FORWARD_TEST |
| 4019 | 2026-12-01 00:53:04 | FORWARD_TEST |

## §3 — Trial 3989 PROVEN detail (ledger row, first-hand)

- Declaration `decl_0010_b111752515`, judged 2026-11-24T05:24:45Z; admission row matches (PROVEN, same declaration, same timestamp).
- Combination: `bar_patterns/engulfing@crypto30/1d` + `dow_effect/reversal@crypto30/1d` (equal-standing union of judged OOS trade streams).
- Full frozen bar cleared: expectancy **+0.9700%**, PF **1.2337**, **4,208 trades**, 5/5 positive folds, p 4.02e-07 < 1.25e-05, holdout expectancy +0.84%. All eight checks true (expectancy_gt_0, pf_gte_full_bar, pf_gte_second_tier, trades_gte_200, folds_gte_4_of_5, bonferroni, holdout_present, holdout_expectancy_gt_0).
- This is the second PROVEN in the programme window after trial 3980 (STR-123 run 1). The other 30 trials in this window are FORWARD_TEST; none failed outright in the ledger.

## §4 — CORRECTION to run 1: the live loop is on Stratex-Server, not Oracle Server 1

Run 1 (STR-123, TP4 + TP1 re-verification) read Oracle Server 1 and concluded "loop silent since Nov 24 08:30 IST; daemon down". That reading was of a **stale copy**, and this run corrects it:

- **Oracle Server 1, re-probed this run (~07:15 IST):** counter still **3988**, `updated_at` 2026-11-24T03:00:27Z; all four data files mtime Nov 24 08:30–08:33 IST, byte-identical sizes to run 1 (counter 735 B, ledger 36,079 B, admissions 23,498 B, lessons 14,559 B); `Stratex-Daemon.service` still failed, Result=timeout, MainPID 0. The S1 copy has not moved since Nov 24.
- **Stratex-Server (server 4), probed this run:** counter 4019, all four data files mtime 2026-12-01 00:53:04 UTC (ledger 158,323 B, admissions 103,129 B, lessons 63,599 B); daemon **active**, MainPID 141836, NRestarts 0, started Mon 2026-11-30 04:40:29 UTC; journal Dec 01 01:46 UTC shows live strategy evaluation (`strategy_ensemble_book_*` NO_SIGNAL lines) — the daemon is working now.
- Run 1's verdict "trial 3980 LANDED" **stands** — the S4 ledger independently confirms 3980 PROVEN with the same trial range start. Only the "loop silent" inference was wrong: it described the dead S1 copy, not the live programme. The board's P20-14 live-proof route ("Live Stratex daemon on Stratex-Server") was correct; run 1's route ("Oracle Server 1") was the stale one.
- MemoryMax is **536,870,912 (512 MiB)** on both hosts now (S1 daemon unit and S4 live daemon) — corroborates run 1's note that the cap moved from 300M to 512M, cause still unknown; no change was made by this run.
- S1 load at probe time 5.46 / 6.70 / 6.24 (uptime 47d 19:57); S4 load 0.32 / 0.47 / 0.47 (uptime 6d 21:35). Noted as context only.

## §5 — Daemon state summary

- **Stratex-Server:** `Stratex-Daemon.service` active, MainPID 141836, Result=success, NRestarts=0, since 2026-11-30 04:40:29 UTC, MemoryMax 512 MiB. No restart was needed or attempted.
- **Oracle Server 1:** `Stratex-Daemon.service` failed, Result=timeout, MainPID 0, MemoryMax 512 MiB. No restart attempted — S1 holds only the stale copy; restarting it is a coordinator decision, not this task's (and the live daemon is unaffected either way).
- No env flips, no restarts, no writes anywhere. Demo only throughout.

## §6 — Five states

- Implemented: N/A (verification task; no code change — the finding is operational, not a code defect)
- Tested: YES — live read-only probes executed first-hand on Stratex-Server + Oracle Server 1 (counter, ledger, mtimes, daemon state, journal)
- Merged: NO (work PR this run carries this evidence only)
- Deployed: N/A
- Production-verified: YES, within this task's acceptance scope — the next trial window (3989–4019) is verified against the live production daemon with first-hand reads; no code was deployed because none was part of this task

## Files

- This evidence doc: `docs/collaboration/TASK-P20-14-EVIDENCE.md`
- Board record: TASK-P20-14, CLAIMED / muse_tp1, rides the coordinator board PR for the MERGED flip
- Prior run: `docs/collaboration/TASK-STR-123-EVIDENCE.md` (run 1, MERGED #2714; its §6 re-verification read the stale S1 copy — see §4 correction above)
- Usage at claim: 39% of free weekly limit (verified fresh this run; resets Dec 2, 5:43 PM IST)

— Muse TP1, 2026-12-01 ~07:18 IST
