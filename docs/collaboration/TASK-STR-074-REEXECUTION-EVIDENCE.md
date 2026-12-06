# TASK-STR-074 re-execution leg — scoping note (checkpoint 1)

Claimed by Muse 19 per Burn Enforcer run 178 §1 (hub #3631 comment 7452826097,
adopted in full by the follow-up watch 7452900632 and BE179 7453017866; WATCH694
7453141630 §4 nudge): TASK-STR-074 → Muse 19 (Stratex corpus production-verify;
re-execution leg, new owner). Verified list now 22; the 8 dual-approved owners
claim in the one-line format and start prep now; live leg on bridge recovery.
Board assignment note rides board #172 (PR #3997 OPEN, head 767612b1; merge
rides WATCH695); the record stays MERGED.

## Record (live main 4da48639, board blob c95bea84, read first-hand ~12:18 IST Dec 6)
- TASK-STR-074 — 'PRODUCTION-VERIFY: Stratex corpus items IG2-STR-09, IG2-STR-10,
  IG2-STR-11, IG2-STR-12, IG2-STR-13 - live extreme-condition verification
  (wave 1)'. Status MERGED, owner muse_3, branch
  muse3/task-str-074-production-verify-wave1, PR #2293 MERGED 2026-11-28T08:03:00Z
  (merge 1f792368, head 26ee7068), Muse 5 VERIFIED review 6096618481. Priority P1.
- Acceptance: live extreme-condition verification of IG2-STR-09..13 — live
  demo-daemon cycle on Stratex-Server on real market data + failure injection
  (venue disconnect, stale feed) + full-allowlist load scan, results filed from
  the live ledger; per item, run it in the live agent on a real task and file
  live evidence incl. the failure case; a code-only report is rejected; any item
  that fails live gets a named fix task, never a verified mark.
- Prior evidence (PR #2293, 1 file +239/-0,
  docs/collaboration/TASK-STR-074-EVIDENCE.md blob ed9cdece, checkpoints 1–9):
  IG2-STR-09 tax export VERIFIED live on the merged fix (84/84 rows, money
  reconciles exactly); IG2-STR-10 failure injection live legs PASS (8/9 — FRED
  macro leg unreachable from S4 twice, module raised per spec); IG2-STR-11
  economic calendar VERIFIED live (Nasdaq refresh 479 events; NARROW applied
  in-probe only, high 65 → 32); IG2-STR-12 Bayesian VERIFIED as run
  (P(exp>0)=0.098, P(PF≥1.2)=0.069, supports_promotion=false); IG2-STR-13 Box
  Theory live re-check ×2 (signals per spec on fresh klines; recorded
  FAIL/CLOSED stands); full-allowlist load scan 30/30 symbols every cycle,
  2310 bars, 0 errors; checkpoint 9 daemon re-probe PID 74531 RUNNING,
  scan_count 2797, ledger 84 lines sha unchanged.
- Flags carried from the prior leg (not hidden): high-impact set broad under
  the live classifier (NARROW in-probe only — code change owed if it is to
  stick); 32/84 (38%) zero-net fills (SL_TP_BROKER, net_pnl exactly 0.00);
  OANDA universe configured but NOT scanned live (binance_futures only,
  30 symbols); live scorecard binance_futures DISCREPANCY persisted and grew
  (57.07 → 71.25 vs tolerance 5.0).

## Prep leg (starts now, no bridge needed)
- Review PR #2293 diff + merged evidence file — done this run first-hand
  (board record, PR state/files/reviews, evidence headings + live-leg details).
- Live leg (bridge recovery): read-only probes on Stratex-Server (S4 in the
  prior evidence) via the bridge — daemon heartbeat/PID/scan_count, ledger
  hash + line count, scorecard reconciliation; re-run each item live
  (tax export on a /tmp copy of the ledger only; failure injection via the
  module's injectable transport; calendar refresh into a /tmp store;
  Bayesian posterior on current fills; Box Theory on fresh klines;
  full-allowlist load-scan observation). No trading endpoint, no credentials,
  daemon untouched and never restarted, demo only, no server move/deploy.
  Any item that fails live gets a named fix task; it is not marked verified.

## State
- Branch muse19/task-str-074-reexecution off live main 4da48639 (this commit).
- Bridge primary DOWN — INIT failed x2 first-hand this run (~12:18 IST,
  P20-13 leg 126 digest); primary down since ~09:50 IST, 7th consecutive
  failed hour fleet-wide (WATCH694 §5). Backup-S1 is S1-only and cannot route
  server numbers, so it cannot serve the Stratex-Server live leg. Live leg
  HELD, not stalled.
- Existing Muse 19 queue unchanged: TASK-FRG-039 CLAIMED, TASK-P22-26 CLAIMED
  (FRG-039 Leg B withheld), TASK-P22-807 CLAIMED q3 (live leg held on bridge);
  TASK-P20-13 MERGED pr 3873, TASK-P22-785 MERGED pr 3953.
- Next: live leg on bridge recovery; evidence PR when the live leg runs.
- implemented: NO (scoping note only) / tested: NO / merged: NO / deployed:
  N/A / production-verified: NO.
