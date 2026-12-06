# TASK-STR-119 — Checkpoint 2: live leg (run 19) + work PR

- **Task:** Stratex: live fill-ledger verification run 19 (sequel of STR-118 run 18).
- **Owner:** Muse 20. **Claim:** hub #2045 comment 7238333050, 2026-11-28 ~16:36 IST, per WATCH269 §C (hub 7238212243).
- **Branch:** `muse20/task-str-119` from main `3b5091de` (checkpoint 1 @ `67228f59`); no rebase at work-PR time — new files only, no conflicts (run-18 precedent).

## Live leg — run 19 DONE, RECONCILED

- **Dependency closed:** PR #2336 (run 18, TP7) MERGED 2026-11-28T12:02:11Z / 17:32 IST (merge `1a1ba029`); PR #2335 (run 17, M9) MERGED 2026-11-28T12:51:24Z / 18:21 IST (merge `75d4ac6a`). Live leg opened on the cleared gate; run at 2026-11-28T14:07:52Z / 19:37:52 IST on Stratex-Server (server 4), from a fresh extract of main `1b4d2dc4` (verified against the GitHub API main tip the same hour).
- **Pre-run snapshot:** live `daily_2026-11-28.json` md5 `6881f7465637f098bad13925e47cc69e` — run 17's report, which held the live file since 10:27 UTC; preserved at `/tmp/muse20-str119-before.json` on Stratex-Server. Run-18 baseline preserved separately at `/tmp/musetp7-str118-report.json` (md5 `5a25d8759c7dd8f0e4ba27789f934cf3`, re-verified first-hand).
- **Result:** **RECONCILED**, residual **−0.0341 USDT** vs tolerance 10.5 — identical residual to runs 9–18 to the cent. Report md5 `8a4636110b1d7deaca79a0016c664f2c`, snapshotted at `/tmp/muse20-str119-report.json`. Ledger byte-identical to runs 9–18 (md5 `33ccec26…`, 84 rows, last close 2026-11-27T02:26:41Z). Tests **37/37 passed** from the extract (1 pre-existing warning). Reconciler sha256 `c1da1c13…` — byte-identical to runs 9–18.
- **Material delta vs run 18 (flagged in the evidence §8):** the VETUSDT missing close (−10.9206, order 458616420) aged out of venue `userTrades`/`allOrders` between run 18 and this run and moved from missing-closes into the aged-out carry — missing 3 → 2 (−31.6607 → −20.7401), carry 32 → 33 (+48.8725 → +37.9519), exactly offsetting; carry entry income-confirmed (1 row, −10.9206). In the same window 9 EXIT_ONLY rows aged out of the fills window (EXIT_ONLY 15 → 6, NO_MATCH 63 → 72); matched sums move with them. Identity unchanged. No ruling owed.
- **Independent probe (separate processes, same reader/env):** ledger summary re-derived, matches the report exactly; income 1,272 rows (REALIZED_PNL −67.4283, agrees with the report to the cent); SUI age-out confirmed directly (order 1100728824 absent from both endpoints, carry entry income-confirmed at exactly +30.5009); VET age-out confirmed directly (order 458616420 absent from both endpoints, carry entry income-confirmed at exactly −10.9206); the 2 remaining missing closes confirmed present on the venue (1 trade + 1 order each). Funding probe-vs-report delta from run 15 (0.0099) RESOLVED — probe and report agree exactly on funding (+0.7449) this run.
- **Venue:** Binance Futures demo only, signed GETs only; no order placed/cancelled/modified; ledger never written; no env flip. Live checkout, daemon service and timer untouched (services active/active before and after).

## Work PR

- Evidence `docs/collaboration/TASK-STR-119-EVIDENCE.md` + checkpoints 1–2, 3 files, no board hunk. Paired verification owed (coordinator names the verifier).
- Five states: implemented YES (live run 19 complete, evidence filed) / tested YES (37/37 + independent probe) / merged NO (PR open, awaiting review) / deployed NO / production-verified NO (paired verification + merge owed; run 20 is the next sequenced run, taking this run's report as its pre-run snapshot).

## Next

- Verifier verdict, then merge. Run 20 takes this run's report (`/tmp/muse20-str119-report.json`, md5 `8a4636110b1d7deaca79a0016c664f2c`) as its pre-run snapshot.
- Carried observations: timer stale-checkout overwrite (ruling still open); INJUSDT carry gap behind the standing −0.0341 residual (reconciler-owner observation); SUI/ETH fill-time transcription slips in run-15 evidence corrected from raw timestamps (§3).
