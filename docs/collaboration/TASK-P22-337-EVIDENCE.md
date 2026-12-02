# TASK-P22-337 — Stratex: queue decl_0045+ through the preregistered pipeline — Evidence

- Task: TASK-P22-337 (Stratex: queue decl_0045+ through the preregistered pipeline, P1).
- Claim: hub #2776 comment 7356778507 (01:19 IST, 2026-12-03). Branch `muse4/task-p22-337` @ live main `79e79f57` (verified against the GitHub API first-hand this run).
- Acceptance: next declaration queued behind decl_0044 through the same preregistered pipeline — same frozen bar, same kill criteria; admission evidence filed.
- Verdict: **decl_0045 QUEUED — declaration `decl_0045_f91caa7e21` preregistered in the live ledger, behind decl_0044. NOT run, NOT judged, NOT admitted (queue only, per task).**

## decl_0045 — determined by the pipeline, not invented

- Type: `combination_pair` (slice-1 family: combinations of already-admitted streams).
- Members: `bollinger_trend/p20_sd2.0@crypto30/1d` + `donchian_turtle/n55_trail@crypto30/1d` (panel `crypto30`, timeframe `1d`).
- Hypothesis: "Combining bollinger_trend/p20_sd2.0@crypto30/1d + donchian_turtle/n55_trail@crypto30/1d (@ crypto30 1d) as an equal-standing union of their judged OOS trade streams will clear the frozen bar better than the members' individual records suggest, because the member mechanisms differ (2-stream combination). Judged pooled, pre-declared, on RD-002 OOS folds W1-W5 (2024-07-01..2026-07-01)."
- Data window: `RD-002 OOS folds W1-W5 (2024-07-01..2026-07-01)`.
- Proposal hash (sha256 of canonical form): `f91caa7e21b066d72534a8701b900c27fb21ec5ae7f905b8e551811bacb4c201`.
- Declaration id: `decl_0045_f91caa7e21` (sequence 45, hash prefix `f91caa7e21`).
- Determination (live, server-side, using the server's own loop code): the store holds 65 streams in 4 groups (crypto30|1d 38, crypto30|4h 24, crypto30|1h 2, comm7|1d 1); `catalogue.all_proposals` yields 11,444 proposals in deterministic order; the first 44 in order hash-match the 44 declared ledger rows **in order, 44/44**; the first undeclared proposal (index 44) is decl_0045 above. Queue behind it (not queued, for reference only): decl_0046 would be bollinger p20_sd2.0 + dow_effect/reversal; decl_0047 bollinger p20_sd2.0 + ha_trend/one_candle.

## Frozen bar + kill criteria (same as decl_0044; code, not data)

- From `Stratex/self_experiments/bounds.py` (byte-identical on Stratex-Server and repo main — all 8 package files sha256-matched to origin/main; an early probe3 "judge.py mismatch" was my own transcription error in the expected hash, resolved by a byte-diff: identical, 4,149 bytes).
- PROVEN (full bar): expectancy > 0, PF >= 1.2, >= 200 OOS trades, >= 4/5 positive folds, one-sided p < 0.05 / N (Bonferroni), pooled holdout expectancy > 0.
- FORWARD_TEST (owner's second tier, 2026-11-18): expectancy > 0, PF >= 1.05, >= 200 OOS trades.
- Kill criteria (frozen `LANE_KILL_CRITERIA`): "kill criteria expectancy<0 or PF<1.0 after >=50 closed trades or mark-to-market drawdown >5% of venue equity".
- Lane terms stamped on admission (FWD-006): risk 0.001/trade, max heat 0.02, minimum required edge 0.0005. No risk parameter was touched: the queue write is a declaration row only.

## Live leg (Stratex-Server, server 4, bridge `run_shell`)

- Server checkout HEAD `8327a6c6` (recovery-fix merge); daemon `run_daemon.py` PID 175355 running; bridge healthy this run.
- Pre-queue state (read 01:20–01:25 IST): `self_experiments_data/experiments.jsonl` 176 rows (44 declarations × declaration/evaluation/admission/result), md5 `b9fdb577cfb06ad8f0717ed3b6858b11`; `admissions.json` md5 `43c845f7b584ec5c19e7b809b9e1998b`, 44 entries, updated 2026-12-02T00:11:07Z; trial counter 4023; ledger idle since 2026-12-02T00:11:07Z (decl_0044 admitted FORWARD_TEST then: pair bollinger p20_sd2.0 + donchian n55_b26, 930 OOS trades, expectancy +2.6586%/trade, PF 1.3092, admission key `selfexp_combo_cb2d064d84e4`, execution `PENDING_ENSEMBLE_MODULE`).
- Queue write 01:26:41 IST (2026-12-02T19:56:41Z): exactly ONE row appended via the ledger's own `ExperimentLedger.declare()` (proposal recomputed from the live store, hash asserted equal to the probe3 determination before writing; risk-scan passed). No run, no evaluation, no admission, no counter increment, no lesson write.
- Post-queue verification (fresh re-read 01:27 IST): `experiments.jsonl` 177 rows, 45 declarations, md5 `fbb929ee5d0cec2cb59c33305c61fe83`; last row is the declaration `decl_0045_f91caa7e21` with proposal hash `f91caa7e21…`; `admissions.json` md5 UNCHANGED `43c845f7…`, mtime still 2026-12-02 00:11:07Z; trial counter still 4023, md5 UNCHANGED `5abf9715…`; `lessons.jsonl` mtime unchanged. Registry untouched; no rebind executed; no live trading started (demo only, no live money, ever).

## What remains (coordinator-owned)

- decl_0045 is declared but NOT run: no evaluation, result, or admission row exists for it. Execution is the loop's `run_declared(decl_0045_f91caa7e21, proposal)` path or a coordinator decision — note the normal `run_one_cycle` skips already-declared proposals, so it would next declare decl_0046, NOT run decl_0045; the queued declaration must be executed via `run_declared`.
- decl_0044's execution is still pending the ensemble module (TASK-STR-EXP-001 slice 2; TP8 PR #3194, NOT VERIFIED, fix leg owed) — the registry fail-closes unregistered modules, so nothing trades until that lands.
- Paired verdict + merge owed on this PR (coordinator assigns). CI auto-trigger stalled fleet-wide since ~22:06 IST Dec 2 — manual workflow_dispatch follows if it does not fire.
