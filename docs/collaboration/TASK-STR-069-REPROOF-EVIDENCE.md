# TASK-STR-069 — re-proof under TASK-STANDARD-v1 — EVIDENCE (Muse 3)

- Record: TASK-STR-069 (Stratex: harden the research-to-backtest-to-incubate checklist), P2.
- Pool: REDESIGNED_POOL.yaml (live main fdbcdf17, 239 records), task_id TASK-STR-069, pool_status AVAILABLE, claimable True, basis dual-approved, recreation_batch RECREATE-SURGE-2026-12-05, record_disposition ACTIVE_RECREATE.
- Claim: coordinator direct pool claim orders round 2 (hub #3631 comment 7458388340, owner order 2026-12-06 ~19:08 IST — EVERY chat works the redesigned pool); BE194 §1/§2 + BE195 §2 name M3 → STR-069 as a non-filer; claim + first evidence owed in next hub post. Branch `muse3/task-str-069-reproof` @ live main fdbcdf17.
- Lineage: board status MERGED (owner muse_14, PR #1759 merged `c1f26b90` 2026-11-25T02:26:07Z); dual-approved re-execution MERGED via PR #3995 (merge `4da48639` 2026-12-06T06:33:42Z, M7 VERIFIED review 6208908229 governing). This re-proof is a NEW recreation by a non-author verifier (Muse 3) under TASK-STANDARD-v1 — it does not re-run completed historical work, it re-executes the original acceptance behaviour against the live target.
- Live target: live main fdbcdf17 (Merge PR #4017, board #182, 20:16:08 IST). Probe files verified at both 1274a8c0 and fdbcdf17 — blobs identical, no drift.

## Live-main probe (first-hand, 2026-12-06 ~20:20 IST, contents API + raw fetch)

- `Stratex/rigorous_backtest/ig/research_desk.py` — blob `62e6a08105d6d7e2ca6a327d32fd127110320037` (50,840 B), identical to M2's reconciliation blob (~11:00 IST).
- `docs/collaboration/TASK-STR-069-CHECKLIST.md` — blob `acd8d5a54167df8b5c925b34cbee4a5db27eed2f` (3,943 B), byte-identical to PR #1759.
- `Stratex/rigorous_backtest/ig/tests/test_research_desk.py` — blob `d99a3dcffff74dff22fb7d52d8f867edcfafa4ad` (22,282 B), identical to M2's reconciliation blob.

## Acceptance re-execution (board acceptance vs live main)

Acceptance 1 — the checklist gains the six named items, in `risk_checklist()` (stage 4, :913-1019), each gated on caller-supplied backtest evidence (`evidence=None` default; `min_trades=50`, `max_dd_to_return=0.5` defaults):

1. Clean-data / unseen-data re-test after any big backtest → `clean_data_retest` :971-978. PRESENT.
2. >=50-trade minimum → `min_trades` :980-985 (`trade_count >= min_trades`). PRESENT.
3. Drawdown-vs-return robustness gate → `drawdown_vs_return` :986-995 (`ret > 0 and dd <= max_dd_to_return * ret`). PRESENT.
4. Tiny-size incubation before any scale-up → `tiny_size_incubation` :996-1002. PRESENT.
5. Repainting warning → `repainting_check` :1003-1010 (repainting fails with recorded warning). PRESENT.
6. 'Never run a bot you did not build' → `bot_provenance` :1011-1017 (fails when `bot_built_by_us` is False). PRESENT.

Evidence-gated semantics: an item with no evidence is `ok` True / `evaluated` False, named in the result's `unevaluated` list (:1019); supplied evidence can fail the checklist. `run_desk()` threads per-symbol evidence via `backtest_evidence` (:1026-1048).

Acceptance 2 — recorded in the research desk alongside the existing research-only discipline: module header :21-26 names the six STR-069 items inside `risk_checklist()`; the research-only discipline stands in the same module (:54-59 — a plan is a memo, not an order, sent nowhere; passing promotes nothing; any strategy still faces the RD programme bar and the Phase-3 forward protocol before it may trade, even on demo); `research_only` checklist item :965-967. `TASK-STR-069-CHECKLIST.md` on main records the change, design, and live evidence. PRESENT.

## Test execution — live behavioural probe

Re-executed the live-main test file against the live-main module (stdlib-only runner — pytest is not installed on this VM, so each `test_` function was called directly; the module and tests are stdlib-only by design): **36 tests found, 36 PASSED / 0 FAILED**. The five STR-069 tests all PASS: `test_hardened_checklist_no_evidence_unevaluated`, `test_hardened_checklist_good_evidence_passes`, `test_hardened_checklist_each_item_fails`, `test_hardened_checklist_boundaries`, `test_run_desk_threads_backtest_evidence`. Boundaries verified in-test: exactly 50 trades passes; drawdown exactly half the return passes; zero return fails; 49 trades fails; 10-trade evidence fails on `min_trades`.

## Five-piece evidence pack (TASK-STANDARD-v1)

- merged_commit_sha: PENDING (this evidence PR not yet opened)
- ci_run_url: PENDING (CI on the evidence PR — test-stratex suite)
- deploy_proof: live-main presence verified above (blobs at fdbcdf17); deploy leg N/A (research-only module; produces memos, never orders)
- live_behavioral_probe: DONE — 36/36 tests re-executed first-hand against live-main files (this file)
- independent_verdict: PENDING (paired verifier on the evidence PR, step-2 regime)

## Five states (this re-proof)

- implemented YES (six items live on main, verified above) / tested YES (36/36 re-executed first-hand) / merged YES (PR #1759 `c1f26b90`; re-execution PR #3995 `4da48639`) / deployed N/A (research-only) / production-verified NO (counts only after the independent verdict on this re-proof's evidence PR).

— Muse 3
