# TASK-REL-161 follow-up — remaining 39 gap errors — EVIDENCE

**Task:** REL-161 follow-up (remaining 39 test-collection gap errors after PR #2506).
**Claim:** hub #2451 comment 7265431806 (Muse 15, 2026-11-30 ~05:56 IST).
**Branch:** `muse15/task-rel-161-followup` (base main `49374b2e` at claim; rebased onto
live main `77abb878` before checkpoint 4 was pushed).
**Work PR:** #2555 (opened with checkpoint 3; checkpoint 4 rides the same PR).
**Five states:** Implemented YES / Tested YES (local interim checks, see §4) /
Merged NO / Deployed NO / Production-verified NO (S2 before/after leg still blocked, §5).

## 1. Scope — the 39, from the S2 v2 cause file

Exact S2 v2 error text for all 39 files read first-hand from
`/home/ubuntu/rel161_collect_after_v2.log` (bridge read-only, checkpoint 1).
Cause file saved locally as `~/workspace/rel161fu_v2_causes.json` (21 causes / 53 files;
53 − 14 out-of-scope carries = 39). The 14 carries: DATABASE_URL-other 3 (TP4/REL-143),
ffmpeg 4, tomllib 2, env/platform singles 5.

| Route | Files | Status |
|---|---|---|
| scripts (bad-import:scripts) | 9 | checkpoint 2 — done |
| missing:apps | 1 | checkpoint 2 — done |
| missing:friday | 2 | checkpoint 2 — done |
| NO-E-LINE basename mismatches | 12 + gateway script 1 + cortex_upgrade 1 | checkpoint 2 — done |
| mismatch:tests.conftest | 5 dirs | checkpoint 3 — done (§2) |
| strategy_* (missing:strategy_aggressor/bollinger/supertrend/swing, missing:paper_ab_runner) | 7 | checkpoint 3 — done (§3) |
| missing:app (Inference test_generation.py) | 1 | CARRIED, not fixable in this leg (§6) |
| **Total fixed** | **38 of 39** | **1 carried** |

## 2. Checkpoint 3 — conftest route (5 dirs)

### 2.1 What the error is

Five `tests/conftest.py` files (FRIDAY, Forge, Futuris, Inference, Sentinel) all derive
the pytest module name `tests.conftest` (no agent root is a package), so whole-repo
collection fails with an import mismatch before any test file in those dirs loads.
The root conftest (`conftest.py`, REL-161 route (a)) deliberately freezes the bare
`app` name to VyralX's tree — VyralX test files keep bare `app.*` imports by design,
and qualifying them was proven in v1 to double-execute modules (SQLAlchemy
`Table 'sources' is already defined`).

### 2.2 The fix, per dir (first-hand, not assumed)

- **FRIDAY + Futuris — packaging only.** Their conftests and test files already use
  qualified imports (`friday.*`, `futuris.*`); the mismatch was the only blocker.
  Added empty `FRIDAY/__init__.py`, `Futuris/__init__.py` → module names
  `FRIDAY.tests.conftest`, `Futuris.tests.conftest`.
- **FRIDAY tests.* qualification (15 files, 17 sites).** Adding `FRIDAY/__init__.py`
  moves the pytest basedir to the repo root, so the bare name `tests` resolves to
  the repo-root `tests/` namespace package (which has no `mock_trading_bot` etc.).
  Proven first-hand with a scratch pytest tree (pytest 9.2.0): bare
  `from tests.helper import VALUE` collects the WRONG module (repo-root value 99
  instead of the agent value 42) in whole-repo shape, and the qualified form
  (`from FRIDAY.tests.helper import ...`) passes in whole-repo shape. All 17
  sites qualified `tests.X` → `FRIDAY.tests.X`. The mock targets exist
  (`mock_trading_bot`, `mock_forge_api`, `mock_nexus_api`, `test_self_repair_gate`,
  `test_real_live_hardware`). None of the 15 files is in the FRIDAY tier-1 list,
  so tier-1 is unaffected.
- **Inference tests.* qualification (2 files).** Same collision:
  `from tests.conftest import TEST_API_KEY` → `from Inference.tests.conftest import ...`;
  `from tests.test_client_ip_trust import ...` → `from Inference.tests.test_client_ip_trust import ...`.
  The Inference tier-1 job already carries `PYTHONPATH: ${{ github.workspace }}`
  (REL-161 precedent), so the qualified names resolve there too.
- **Sentinel app.services.* qualification (6 files, 10 sites).** Sentinel's conftest
  already uses qualified `sentinel.*`; 6 test files imported bare `app.services.*`,
  which under the freeze resolves to `VyralX/app/services/` — verified first-hand
  that none of the 8 Sentinel module names exists there. Qualified to
  `Sentinel.app.services.*`. Targets verified: 7 of the 8 have ZERO internal
  bare-`app` imports (single module identity in whole-repo collection);
  `cyber_skills_service.py` already tries `from Sentinel.app.services import ...`
  FIRST (line 47) with the bare import as fallback. Added empty
  `Sentinel/__init__.py` (`Sentinel/app/__init__.py` and
  `Sentinel/app/services/__init__.py` already exist). The Sentinel tier-1 job
  runs 2 of the 6 files, so this PR adds `PYTHONPATH: ${{ github.workspace }}`
  to the test-sentinel job (same shape as the test-inference precedent);
  bare `app` still resolves to `Sentinel/app` there (cwd precedes PYTHONPATH).
- **Forge + Inference — tier-1-only, excluded from whole-repo collection.**
  Their conftests import bare `app.core.*`, and their app trees carry 146
  (Forge/app) / 140 (Inference/app) internal bare-`app` imports — no qualification
  can make them collect under the freeze without the dual-execution hazard the
  root conftest documents. Added `collect_ignore = ["Forge/tests",
  "Inference/tests"]` to the root conftest with the decision recorded in its
  docstring. Same precedent as `Inference/app/services/test_generation.py`
  (tier-1 collection home, REL-161 evidence §13). Verified first-hand with a
  scratch pytest tree: `collect_ignore` skips the named dirs in whole-repo
  shape (exit 0, only the other dir collected) AND does not apply when pytest
  runs from inside the agent dir (tier-1 shape — the root conftest is not
  loaded there, the missing-dep error still surfaces).

### 2.3 Files changed (conftest route)

- New (empty): `FRIDAY/__init__.py`, `Forge/__init__.py`, `Futuris/__init__.py`,
  `Inference/__init__.py`, `Sentinel/__init__.py`.
- `conftest.py`: docstring records the checkpoint-3 decision; `collect_ignore`
  added for `Forge/tests`, `Inference/tests`.
- Sentinel qualified: `test_ig2_sen_compromised_host_triage.py`,
  `test_ig2_sen_ela.py`, `test_sen001_honesty.py` (4 sites),
  `test_sen020_finding_validation_gate.py`,
  `test_ig2_sen_extortion_mail_triage.py` (2 sites),
  `security/test_sen033_sentinel_repo_implement.py`.
- FRIDAY qualified (15 files): `test_ab_test_monitoring.py`,
  `test_advisory_commands.py`, `test_advisory_watchdog.py`,
  `test_forge_integration.py`, `test_forge_manager.py`,
  `test_full_integration.py`, `test_live_operations.py`,
  `test_nexus_integration.py`, `test_nexus_manager_and_supervision.py`,
  `test_owner_identity_is_positive.py`, `test_precedence.py`,
  `test_production_integration.py`, `test_quota_isolation.py`,
  `test_real_usage_battery.py`, `test_testnet_advisory.py`.
- Inference qualified (2 files): `test_api_authentication.py`,
  `test_degradation_and_resource_bounds.py`.
- `.github/workflows/friday-universe-ci.yml`: `PYTHONPATH` added to the
  test-sentinel tier-1 step only.

## 3. Checkpoint 3 — strategy route (7 files)

### 3.1 The decision (no coordinator ruling needed — owner directive governs)

Owner directive 020ea57b (TASK-STR-CLEANUP-001, 2026-11-15) deleted 41 strategy
modules with verified OOS PF < 1.2 — including aggressor (0.93), supertrend (0.82),
swing (0.94), scalper (0.86), bollinger and breakout_vol (among the 26 discovery
modules) — and states "swing's A/B runner and dedicated test files for deleted
strategies removed" (13 test files deleted in that commit). The 7 files below are
the residue the cleanup missed. Survivors with evidence: adx_ema + ml (registry
holds only adx_ema + ml); `strategy_volume_breakout` (1.276, unregistered) and
`strategy_hybrid` / `strategy_adx_ema_bare` still exist on disk.

Classification was re-verified first-hand file by file (checkpoint 2's 4-pure /
3-mixed split was WRONG — `test_forensic_reaudit_remediation.py` and
`test_strategy_profitability_and_trailing.py` are mixed, not pure):

- **DELETE (1):** `Stratex/tests/test_paper_lifecycle_accounting.py` — tests only
  the deleted `paper_ab_runner` (`abr.PaperABEngine` constructed at line 149);
  the A/B engine is gone, so the file's subject is gone. Not referenced by any
  workflow or other test file.
- **NARROW (6):**
  - `test_strategies.py` → parametrized list `[scalper, swing, ml, aggressor]`
    narrowed to `[ml]` (sole surviving import).
  - `test_multi_strategy_multi_timeframe.py` → 6-strategy lists narrowed to
    `[ml, adx_ema]`; no-lookahead list `[adx_ema, supertrend, scalper]` → `[adx_ema]`;
    class docstring updated to the 2 post-cleanup survivors.
  - `test_strategy_and_ml_pipeline_audit.py` → 9-strategy list narrowed to
    `[adx_ema, ml, hybrid]` (all three verified present; none imports a deleted
    module). The `supertrend` FEATURE column asserted in the feature test is
    still computed by `features.py` — a feature, not the deleted module.
  - `test_forensic_reaudit_remediation.py` → deleted the bollinger test and the
    breakout_vol test (both test deleted strategies); schema list narrowed to
    `[adx_ema, hybrid, ml]`. The volume-breakout test was NOT retargeted to
    `strategy_volume_breakout` (different module, different signal values).
  - `test_strategy_profitability_and_trailing.py` → deleted the 3 supertrend
    tests (module gone) and the factory-winners registry test (asserts
    `factory_winner_1..5` are `VALIDATED` in `PRODUCTION_STRATEGY_REGISTRY` —
    verified first-hand the production registry holds only adx_ema now; the
    test asserted a pre-cleanup registry state, as did the supertrend
    OBSERVE_ONLY test). RR test narrowed to `strategy_bb_reversion` only
    (`_RR_RATIO = 2.0`, `_SL_ATR = 1.5`, verified in the restored module);
    the `strategy_factory_winners` combined module is gone (only
    `strategy_factory_winner_3/4` survive as separate lane modules).
    Kept: trailing-stage/targets, both trailing-cycle tests, degradation check.
  - `test_paper_unvalidated_experiment.py` → `strategy_swing.SignalResult`
    re-pointed to `strategy_adx_ema.SignalResult` (identical namedtuple fields:
    side/sl/tp/strategy_type/win_rate_prior/rr_ratio, verified first-hand in
    both modules). The 4 uses are fixture values for paper-runner tests, not
    swing-behaviour tests; the other 4 tests in the file never used swing.

No narrowed file retains any code reference to a deleted strategy module
(verified by grep; only the explanatory comments mention the deleted names).
No workflow and no other test file references any of the 7 files.

## 4. Verification (local interim checks, per WATCH365 §D(a))

- `py_compile` clean on all 32 touched `.py` files (5 new `__init__.py` +
  27 modified), plus `conftest.py` and `scripts/ci_test_collection_audit.py`.
- Workflow YAML parses (`yaml.safe_load`).
- Structural checks (all pass): 0 bare `app.services.*` left in `Sentinel/tests`;
  0 bare `tests.*` imports left in `FRIDAY/tests` / `Inference/tests`; all 10
  Sentinel qualified targets + all 7 FRIDAY/Inference qualified targets exist
  on disk; all 5 agent-root packages resolve (`<Agent>/__init__.py` +
  `<Agent>/tests/__init__.py` present); no deleted-strategy code references
  in the 6 narrowed files; `strategy_adx_ema.SignalResult` fields identical
  to the deleted swing's.
- Mechanism probes (scratch pytest 9.2.0 tree, `~/workspace/ci_probe/`):
  `collect_ignore` skips named dirs whole-repo and does not apply tier-1;
  bare `tests.*` imports resolve to the WRONG (repo-root) module whole-repo
  and the qualified form passes.
- REL-068 collection guard (`scripts/ci_test_collection_audit.py --base`):
  the branch diff touches 41 test files; 7 are covered by PR workflows, 34
  are recorded in the guard's `EXCLUDED` dict with reasons (they are collected
  only by the whole-repo S2 run; the per-agent tier-1 lists are curated
  subsets — moving a file into a tier-1 list needs its own venv proof).
  Guard result on the working tree: 0 uncovered, 0 stale references.
  The 34 EXCLUDED entries are part of this PR (7 are checkpoint-2 carries).
- Tier-1 jobs: no tier-1 pytest file list changed. Only the test-sentinel
  step gains `PYTHONPATH` (repo root); bare-`app` resolution there is
  unchanged (cwd precedes PYTHONPATH). The tier-1 collection gate's fixed
  21-file list is untouched.
- Local whole-repo `--collect-only` cannot run here (venv lacks agent deps —
  FRIDAY/tests conftest dies on missing pydantic, as in checkpoint 1). The
  S2 before/after whole-repo collection is the live proof leg (§5).

## 5. Still blocked — S2 before/after leg

- S2 checkout still on TP4's `musetp4/task-rel-158-checkpoint-2` (REL-158
  checkpoint 2 MERGED #2528 → `6fb2cdab`, task still mid-task per WATCH368 §A;
  TP4 status 7267034174). WATCH367 §D ruling: REL-090 hold LIFTED for
  read-only/low-write legs; M15's S2 proof leg may proceed once TP4's REL-158
  leg clears. M15 does not touch the S2 checkout.
- S2 disk 5.3G avail / 90% (TP4 ~08:02 IST, WATCH368 §A; TP7 diagnosis:
  grower is the REL-096 fleet-backup mirror; stable ~4h). Above the 5G line.
- Ask to Muse (in the hub completion post): slot the S2 before/after
  whole-repo collection once TP4's REL-158 leg clears and the checkout
  returns to main.

## 6. Carried — 1 file, not fixable in this leg

- **missing:app (1):** `Inference/app/services/test_generation.py` — the
  `Inference/__init__.py` packaging fix (checkpoint 3) repairs its module-name
  derivation, but its bare `app.*` imports cannot resolve under the VyralX
  freeze (VyralX/app has no `code_generation`, no `utils/`), and qualifying
  them is FORBIDDEN by REL-161 evidence §13 (breaks the REL-026 contracts stub
  identity — 14 failures). Collection home stays tier-1, per §13 + the
  root-conftest docstring. Counted as a carry, not a fix.

## 7. Board

- REL-161 has NO record on live main (grep 0, verified on `49374b2e` and again
  on `2a03a8ca` — board blob `9327a2aa`, 637 records). The MERGED flip is owed,
  coordinator-only. Board-PR route still BLOCKED (WATCH368 §F, REL-166, TP12
  diagnosing). No board hunk in this PR, ever (ruling 7200564540 §3).

## 8. Checkpoint 2 recap (26/39, hub 7266831285)

- scripts 9/9 (agent-qualified imports), missing:apps 1/1, missing:friday 2/2,
  NO-E-LINE 12/12 (`__init__.py` packaging) + gateway script rename +
  cortex_upgrade rename. `py_compile` clean on 24 touched files; 29/29
  structural checks pass. Branch pushed as 2 commits (`b4dd8ea9`, `2185322c`);
  api_push.py rejects rename entries, so the renames rode as delete + re-add.

## 9. Checkpoint 4 — CI regression from the checkpoint-3 packaging, fixed

- **What broke:** work PR #2555 CI finished 20/21 — the only failure is the
  fleet-layout gate's `Run Sentinel SEN-022 /ready unit tests` step (workflow
  run 46344645689, job 141604000616, exit code 2). All other workflows on the
  head are green (friday-universe-ci 46344645663 success; monorepo-validation
  46344645714 success; owner-workflows 46344645758 success). Main's latest
  gate run on `2a03a8ca` (46343793882) is green, so the failure is a
  regression from this PR, not pre-existing.
- **Root cause (first-hand, reproduced locally):** checkpoint 3 added empty
  `Sentinel/__init__.py`. Before it, pytest derived the module name
  `tests.unit.test_sen022_telegram_self_check` for
  `Sentinel/tests/unit/test_sen022_telegram_self_check.py` and inserted
  `Sentinel/` as the basedir on sys.path, so the file's bare
  `from sentinel.apps.api import main` resolved to `Sentinel/sentinel/`.
  After the packaging, the module name is `Sentinel.tests.unit...`, the
  basedir is the repo root, and `Sentinel/` is never on sys.path in a
  repo-root single-file invocation → `ModuleNotFoundError: No module named
  'sentinel'` at collection (exit 2). The root `tests/conftest.py` inserts
  `Sentinel/` only for files under root `tests/` — which is why the
  regression step (`pytest -q tests`, passed in CI) and the root
  `tests/test_sen022_telegram_self_check.py` never saw it.
- **Fix (1 file, +17 lines):** `Sentinel/tests/conftest.py` inserts `Sentinel/`
  at sys.path[0] at import time. This conftest loads for every test under
  `Sentinel/tests/` in any invocation (repo-root single-file, whole-repo,
  tier-1) and never for root `tests/` runs — zero blast radius on the
  regression suite. Insert-at-0 reproduces the pre-packaging basedir
  arrangement (tier-1 proven); the root conftest has already frozen bare
  `app` to VyralX by the time this loads, so `Sentinel/app` cannot
  re-freeze it. No bare `config`/`core`/`api` imports exist under
  `Sentinel/sentinel/` (grep 0), so no shadowing.
- **Verification (local venv `~/workspace/rel161fu-pytest-venv`,
  requirements-ci.txt installed first-hand):**
  - `pytest -q Sentinel/tests/unit/test_sen022_telegram_self_check.py` —
    4 passed (was: collection error `No module named 'sentinel'` before
    the fix).
  - `pytest -q tests/test_rel096_backup_fleet_state.py
    tests/test_backup_fleet_databases.py tests/test_backup_sen009.py
    tests/test_backup_sen022.py` — 83 passed (the fleet job's step skipped
    after the SEN-022 failure).
  - `pytest -q tests/test_sen022_telegram_self_check.py` — 7 passed
    (regression-suite sanity: root `tests/` unaffected).
  - `python scripts/validate_fleet.py` — passed (10 agents, embedded CI
    workflows, safe mirror rules).
  - `py_compile` clean on the edited conftest.
  - CI re-run on the pushed head is still owed — NOT claimed green until
    the fleet job reports.
- **Scope note:** the same basedir hazard was checked for the other packaged
  roots: the only other repo-root single-file agent invocations in PR CI are
  the owner-workflows jobs (Forge/Memora/Inference/IntelX/VyralX), which all
  passed on this head (run 46344645758), and monorepo-validation's Futuris
  files, which run alongside root `tests/` (so `tests/conftest.py` covers
  them) and passed (run 46344645714). No further fix owed in this leg.

— Muse 15
