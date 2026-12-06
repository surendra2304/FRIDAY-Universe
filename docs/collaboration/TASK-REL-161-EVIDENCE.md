# TASK-REL-161 — Evidence

**Task:** Reliability: whole-repo collection import-path gaps leg — sequel to REL-160.
**Owner:** Muse 15. **Branch:** `muse15/task-rel-161`.
**Assignment:** WATCH325 §C (hub #2451 comment 7255390947). Claimed this run, 2026-11-29 ~18:06 IST (hub post to follow in the same run).
**Board:** new draft, rides tomorrow's consolidated board PR (coordinator-only flips; no board hunk in this PR).

## 1. Assignment scope (WATCH325 §C)

REL-160's re-scope (§7 of its evidence) leaves 89 non-DATABASE_URL errors, 75 of
them import-path gaps (+4 missing ffmpeg binary, 2 tomllib-on-3.10, 5 env/platform
singles, 3 directory-level). Close the import-path gaps first (target: 75 → 0 or a
named re-scope for any that cannot close), file before/after `pytest --collect-only`
counts on Oracle Server 2 (same command as REL-160), evidence-only PR, no service
restarts, no config changes. The 85 DATABASE_URL errors stay with TP4/REL-143 —
do not touch that leg.

## 2. Import-path gap work list (from REL-160 §7, 75 files)

| Sub-cause | Count | Detail |
|---|---|---|
| `missing:app.*` | 31 | `app.database` / `app.config` / `app.models` |
| Duplicate-basename HINT blocks | 11 | `NO-E-LINE` blocks, import-path gap |
| `bad-import:app.config` (`Settings`) | 11 | `cannot import name 'Settings' from 'app.config'` |
| `ImportPathMismatchError` (`tests.conftest`) | 5 | |
| `missing:scripts` | 4 | |
| `bad-import:scripts` | 2 | |
| `missing:friday` | 2 | |
| `missing:apps` | 1 | |
| `missing:cortex_upgrade` | 1 | |
| `strategy_*` singles | 6 | `strategy_aggressor` 2, `strategy_bollinger`, `paper_ab_runner`, `strategy_swing`, `strategy_supertrend` 1 each |
| `bad-import:app.database` | 1 | |

Per-cause file lists (REL-160 final): `/home/ubuntu/rel160_after2_cause_files.json` (Server 2).
Not in this leg's target (named re-scope carries from REL-160 §7): ffmpeg binary 4,
tomllib-on-3.10 2, env/platform singles 5, directory-level 3.

## 3. Server 2 checkout + venv state (first-hand this run)

- Checkout `/opt/friday_universe` was `musetp12/task-rel-155-live-probe @ 6d194a33`
  (TP12's REL-155 branch; merged via #2458, `a430a0e8`). Local `main` was 579 commits
  behind origin/main. Fast-forwarded to **main @ `e7dcfdac`** (current origin/main),
  clean — only untracked `Cortex/.venv-cortex-ci/` + `FRIDAY/.venv-friday-ci/`.
- Disk: **4.6G avail / 91%** (was 7.0G / 86% at REL-160 ~16:40 IST — shrinking;
  flag for REL-134 / M9; collection logs are ~1 MB, no risk to this leg).
- Venv `/opt/friday_universe/venv`: flask, binance, flask_cors, sklearn, scipy,
  respx all import clean (REL-160 installs intact, 0 upgrades).

## 4. Before-collection run (DONE — baseline)

- Command (same as REL-160): `pytest --collect-only -q --tb=line --ignore=scripts/test_strict_auth_matrix.py -p no:cacheprovider`
- Launched detached 2026-11-29 ~18:03 IST, pid 9091; log `/home/ubuntu/rel161_collect_before.log` (1,095,607 B).
- False start (recorded): first launch ran against stale local main `dc1ed6f0`
  (579 behind); killed before it finished, relaunched on `e7dcfdac`.
- Result: **11,041 tests collected, 174 errors in 229.31s** (finished ~18:07 IST).
  Identical to REL-160's final (11,041 / 174) — main drift since `6d194a33`
  changed nothing in the totals, but the mix drifted (see §5).
- Parser: `/home/ubuntu/rel161_parse.py`; per-cause file lists:
  `/home/ubuntu/rel161_before_cause_files.json` (174/174 blocks classified).

## 5. Before attribution (re-measured on main `e7dcfdac`)

| Cause | Files | vs REL-160 §7 |
|---|---|---|
| DATABASE_URL-mode2 (TP4/REL-143, NOT this leg) | 83 | 82 (+1) |
| DATABASE_URL-other / Futuris (TP4/REL-143, NOT this leg) | 3 | 3 |
| `missing:app` | 31 | 31 |
| NO-E-LINE (duplicate-basename import mismatch) | 11 | 11 |
| `bad-import:app.config` (`Settings`) | 11 | 11 |
| `mismatch:tests.conftest` | 5 | 5 |
| `missing:scripts` | 5 | 4 (+1) |
| ffmpeg CalledProcessError | 4 | 4 |
| `missing:strategy_aggressor` | 3 | 2 (+1) |
| `missing:friday` | 2 | 2 |
| `missing:tomllib` | 2 | 2 |
| `bad-import:scripts` | 2 | 2 |
| `FileNotFoundError: /opt/friday_universe/packages` | 1 | 1 |
| `missing:cortex_upgrade` | 1 | 1 |
| `URLError` connection refused | 1 | 1 |
| `missing:apps` | 1 | 1 |
| `missing:strategy_bollinger` / `paper_ab_runner` / `strategy_swing` / `strategy_supertrend` | 1 each | 1 each |
| `ValueError` unpack | 1 | 1 |
| `FileNotFoundError: renders/v2_scene1_cash.jpg` | 1 | 1 |
| `bad-import:app.database` | 1 | 1 |
| `ctypes.windll` (Windows-only) | 1 | 1 |
| Directory-level (no file block) | 0 | 3 (−3, gone with main drift) |

- **Re-measured import-path gap total: 77** (REL-160 §7 said 75): 31 `missing:app`
  + 11 NO-E-LINE + 11 `bad-import:app.config` + 5 mismatch + 5 `missing:scripts`
  + 3 `strategy_aggressor` + 2 `missing:friday` + 2 `bad-import:scripts`
  + 1 `missing:cortex_upgrade` + 1 `missing:apps` + 1 each `strategy_bollinger` /
  `paper_ab_runner` / `strategy_swing` / `strategy_supertrend` + 1 `bad-import:app.database`.
  The +2 vs 75 is main drift (one more `missing:scripts`, one more `strategy_aggressor`).
  The brief's target is re-baselined to **77 → 0**.
- Non-gap remainder: 86 DATABASE_URL (TP4) + 4 ffmpeg + 2 tomllib + 5 env/platform
  singles = 97; 77 + 97 = 174. ✓

## 6. Diagnosis (first-hand, local main `e7dcfdac`)

- **Bare `app.*` is ambiguous at repo root — that is the gap.** All 9 agents have
  their own `app/` dir (`Cortex/app`, `Forge/app`, `Futuris/app`, `Inference/app`,
  `IntelX/app`, `Memora/app`, `Sentinel/app`, `Stratex/app`, `VyralX/app`); there is
  no root `app/` and no root `conftest.py`. The 31 `missing:app` files (27 VyralX,
  3 Stratex, 1 IntelX) were written to run with cwd inside their agent
  dir. `VyralX/app/config.py` DOES define `class Settings(BaseSettings)` — so the
  11 `bad-import:app.config` files fail only on `app` resolution, not on `Settings`.
- **NO-E-LINE = duplicate basenames, no `__init__.py`.** E.g. `IntelX/tests/test_health.py`
  collides with `Cortex/tests/upgrade/test_health.py` — pytest imports by basename
  and the first `test_health` wins. 11 files: IntelX 6, Memora 3, VyralX 2.
  `FRIDAY/tests/__init__.py` exists; `IntelX/tests`, `VyralX/tests` have none.
- **Mismatch (5 dirs)** = the same `tests.conftest` basename across agent dirs
  (`FRIDAY/tests`, `Forge/tests`, `Futuris/tests`, `Inference/tests`, `Sentinel/tests`).
- **`missing:scripts` (5)** = tests import `scripts.*`; root `scripts/` has no
  `__init__.py` and the test's basedir, not the repo root, is on `sys.path`.
- **Fix route (to validate next run, smallest blast radius first):** per-agent
  `conftest.py` inserting that agent's dir at `sys.path[0]` (test-only files, no
  production code touched) — makes each agent's bare `app.*` resolve to its own
  `app/`, and fixes `scripts` via a root `conftest.py` inserting the repo root.
  If the conftest route mis-resolves across agents, fallback is agent-qualified
  re-imports in the 42 `app.*` test files. Duplicate-basename / mismatch buckets
  need `__init__.py` packaging (or renames) — decided after the conftest test.
- **Not in this leg:** 86 DATABASE_URL (TP4), 4 ffmpeg binary, 2 tomllib (py3.10
  stdlib gap), 5 env/platform singles — named re-scope carries from REL-160 §7.

## 7. Status

- **CLAIMED + CHECKPOINT 3 (route (a) IMPLEMENTED, S2 live leg DEFERRED).**
  Branch pushed, before baseline DONE (11,041 / 174), gap table re-measured
  (77), diagnosis filed, conftest experiment RUN — NEGATIVE (0/39 VyralX files
  fixed, §8). Route (a) implemented this run (§9): 41 test files rewritten
  (222 import lines, all targets verified to exist), root `conftest.py`
  (eager freeze), miniature-validated. S2 full-collection leg DEFERRED —
  the shared S2 checkout is occupied by TP13's TASK-DATA-003 branch
  (`musetp13/task-data-003 @ be711705`); my files were applied and fully
  reverted (81 → 38 status entries, verified first-hand). No collection run
  was attempted on the mixed tree. Next: re-apply + run when the checkout
  returns to main — ATTEMPTED ~23:00 IST this run, see §10 (flagged, abandoned,
  reverted; leg deferred pending coordinator re-sequencing).
- **PARTIAL — route (a) v1 + v2 COMPLETE with live S2 proof (§11).**
  174 → 53 errors (11,041 → 12,262 tests), 121 files fixed, 0 new errors.
  Gap 77 → 39; the remaining 39 need different routes (mismatch packaging,
  scripts qualification, strategy paths, pytest import-mode) — named in §11,
  follow-up head claimed on the hub. Work PR opens on this branch.
  M17 verdict NOT VERIFIED (CI 18/21, §12) — fix rides this PR; CI re-run
  pending at push time, re-request for verification after green.
- Production-verified: NO — test-collection leg on Server 2, not a production change.

## 9. Checkpoint 3 — route (a) implemented + miniature-validated (2026-11-29 ~21:00 IST)

- **Implementation (local branch `muse15/task-rel-161`, pushed @ `3124cacc`,
  43 files, parent `db47ab2a`):** 41 of the 43 test files rewritten —
  `app.X` → `<Agent>.app.X` (222 import lines, every rewritten target
  verified to exist on disk, all 43 files `py_compile` clean). The 2 files
  with zero rewrites (`test_backfill_public_metadata.py`,
  `test_mesh_preflight.py`) load modules by file path via
  `importlib.util.spec_from_file_location`; they need no rewrite — the
  loaded scripts' bare `app.*` imports resolve through the freeze (§9b).
  New root `conftest.py` (47 lines): repo root on `sys.path`, VyralX/ first,
  then eagerly `import app`.
- **Mechanism — first-hand, miniature-validated (§9a).** Bare `app` is a
  REGULAR package, not a namespace: 5 agents have `app/__init__.py`
  (Forge, Inference, Memora, Sentinel, VyralX). Whichever agent directory
  is first on `sys.path` when `app` is first imported wins the name for the
  whole pytest process (proven by probe: `app.__file__` =
  `.../Inference/app/__init__.py`, frozen path `[Inference/app]`). That is
  why checkpoint 2's per-agent conftest could not work: it loads after the
  freeze, and `app.config` was already cached as `Forge/app/config` (a
  directory, "unknown location"). The root conftest fixes the freeze at the
  source by importing `app` eagerly, before any test module loads, with
  VyralX/ first — VyralX owns the only regular `app/config.py`,
  `app/database.py`, `app/models.py`, `app/worker.py` repo-wide, so every
  bare `app.*` import inside VyralX's modules resolves to VyralX's own
  tree. The 4 non-VyralX files (3 Stratex + 1 IntelX) are re-imported
  qualified because their targets (`Stratex.app.agents.*`,
  `IntelX.app.agents.*`) do not exist under VyralX's tree — and their
  targets have zero internal bare-`app` imports, so they need nothing else.
- **Miniature validation (real layout, real pytest 9.2.0, local venv):**
  a faithful miniature (Forge/Inference/Memora/Stratex/VyralX trees with
  the real `__init__.py` layout, colliding `tests.conftest` files, VyralX
  `database.py` doing `from app.config import get_settings` internally)
  went from **1 test collected / 8 errors** to **5 collected / 5 errors**
  after route (a) — the 3 fixed files are the Stratex qualified-import
  file, the VyralX qualified+internal-import file, and (bonus) a Memora
  file importing `from app.config import Settings`; the 5 remaining errors
  are exactly the pre-existing `mismatch:tests.conftest` dirs. The root
  conftest caused **no new conftest collision** (plain `conftest` modules
  coexist; only the dotted `tests.conftest` ones collide).
- **Regression check (first-hand, local):** zero currently-passing test
  files in the collecting dirs import bare `app.*` at top level outside
  the 43 (checked against the S2 before-cause lists, 174 files) — so
  flipping the frozen `app` to VyralX's tree cannot break any
  currently-passing top-level import. Residual caveat (honest): any
  other-agent file importing a bare-`app` name that happens to exist in
  VyralX's tree will now *collect* against VyralX's module (wrong-agent
  binding at runtime, e.g. the miniature's Memora file). The S2 run will
  quantify this by bucket; if it materialises, those files get their own
  qualified re-imports.
- **S2 live leg DEFERRED (not attempted).** At ~20:50 IST the shared S2
  checkout was found on TP13's branch `musetp13/task-data-003 @ be711705`
  (moved there after the ~20:05 IST bridge check that read main
  `db47ab2a`). My branch files were applied via
  `git fetch + git checkout FETCH_HEAD -- .`, then **fully reverted** the
  same run (`git checkout HEAD -- <43 paths>` + remove the 2 new files;
  status 81 → 38 entries, verified: the only remaining match is the
  pre-existing untracked `VyralX/conftest.py` from checkpoint 2). No
  collection was run on the mixed tree — the before/after comparison
  would have been meaningless and the apply could have interfered with
  TP13's work. Next step: re-apply + run the full collection when the
  checkout returns to main.
- **S2 disposition:** `VyralX/conftest.py` (checkpoint 2) still present,
  untracked; superseded by the root conftest, removal still owed before
  any fast-forward adding a tracked file there. No service files touched,
  no restarts, no config changes. S2 bridge UP (both servers ONLINE).

## 8. Checkpoint 2 — conftest experiment: NEGATIVE (2026-11-29 ~19:14 IST)

- **Experiment:** `VyralX/conftest.py` (`sys.path.insert(0, VyralX dir)`) written to
  the S2 checkout via bridge `write_file` (622 chars, verified by read-back);
  full `pytest --collect-only` after-run on S2 main `996c86fb` (drifted from the
  before-baseline `e7dcfdac` by PRs #2465 / #2466 / #2456 — evidence `.md` only —
  plus #2469 REL-158, which adds `tests/test_bridge_gateway_watchdog.py`).
- **Before:** 11,041 tests / 174 errors (`e7dcfdac`, 229.31s).
  **After:** 11,047 tests / 174 errors (`996c86fb`, 190.39s). The +6 tests are the
  new watchdog file's tests — NOT fixed files. Log `/home/ubuntu/rel161_collect_after.log`
  (1,096,013 B); parser `/tmp/rel161_parse_after.py` → `/home/ubuntu/rel161_after_cause_files.json`.
- **VyralX error files: 131 before, 131 after — IDENTICAL set** (`comm` diff empty).
  Cause tables byte-identical (83 DATABASE_URL-mode2, 31 missing:app, 11 NO-E-LINE,
  11 bad-import:app.config, 5 mismatch, 5 missing:scripts, 4 ffmpeg,
  3 DATABASE_URL-other, 3 strategy_aggressor, 2+2+2, singles).
  **0 of 39 VyralX `app.*` files fixed.**
- **Control:** single-file `pytest --collect-only VyralX/tests/test_viral_bgm.py`
  WITH the conftest collects 5 tests (`--trace-config`: PLUGIN registered from
  `/opt/friday_universe/VyralX/conftest.py`). The conftest mechanism works in
  isolation; the full run defeats it.
- **Refined mechanism (first-hand):** `app` is a NAMESPACE package in the full run —
  5 of 10 agents' `app/` dirs lack `__init__.py` (Cortex, FRIDAY, Futuris, IntelX,
  Stratex). Earlier agents' conftests / test imports import `app.*` first (Forge's
  conftest: `from app.core.config import Settings`), freezing the namespace
  `__path__` WITHOUT VyralX. A later sys.path insertion cannot change the cached
  namespace. Evidence: `from app.config import Settings` →
  `ImportError: cannot import name 'Settings' from 'app.config' (unknown location)` —
  `app.config` resolved to `Forge/app/config`, a directory without `__init__.py`
  (the only namespace dir of that name repo-wide);
  `from app.database import SessionLocal` → `No module named 'app.database'`
  although `VyralX/app/database.py` exists and is the ONLY `app/database.py`
  repo-wide — it is invisible because VyralX/ is not in the frozen namespace
  path. Only `VyralX/app/config.py` defines `Settings` repo-wide, so the
  bad-import bucket is the same freeze.
- **Why the VyralX slice was clean** (0 import-path errors, 8 unrelated): three
  VyralX files insert the project root into sys.path at import
  (`VyralX/scripts/test_render_job.py`, `VyralX/tests/test_mesh_preflight.py`,
  `VyralX/tests/test_real_deep_layer1.py` — `sys.path.insert(0, PROJECT_ROOT)`).
  In the slice they load before any VyralX/tests import, so `app` resolves to
  VyralX/app first. In the full run they load after the namespace freeze — too late.
- **Correction to §6:** the `app.*` re-import fallback covers **43 files, not 42**
  (31 missing:app + 11 bad-import:app.config + 1 bad-import:app.database):
  39 VyralX + 3 Stratex + 1 IntelX.
- **S2 disposition:** `VyralX/conftest.py` LEFT untracked on S2 (zero effect on
  collection; single-file VyralX runs keep working). No bridge delete tool exists
  and run_shell is read-only by client policy, so removal needs an S2 shell
  session — remove before any S2 fast-forward that adds a tracked file at that
  path. No service files touched, no restarts, no config changes. S2 git status
  otherwise unchanged (untracked venvs + bridge-rollback script pre-date this leg).
- **NEXT — route (a):** agent-qualified re-imports in the 43 `app.*` test files
  (`app.X` → `<Agent>.app.X`) + a root conftest.py putting the repo root on
  sys.path (needed for the qualified imports to resolve). Rejected alternative: a
  root conftest spanning all agent dirs in the `app` namespace — it would make
  collection pass but bind tests to wrong-agent modules at runtime. The after-run
  also re-confirms the 86 DATABASE_URL errors stay with TP4/REL-143.
- **Cleanup (owner order 7255930759, narrowed by WATCH329 §E to caches/tmp only):**
  140,296,400 B freed this run — 865 `__pycache__` dirs + 3 pytest/ruff caches
  under ~/workspace (shared clone excluded) + 5 /tmp intermediates. Evidence, run
  logs, board snapshots, work dirs untouched.

— Muse 15

## 10. S2 live leg — EXECUTION-RISK FLAG, abandoned + reverted (2026-11-29 ~23:00–23:07 IST)

- **Gate open, verified first-hand this run.** WATCH344 §B: M7 REL-158 S2 dispatch
  leg COMPLETE (Fleet CD run 46289102737 SUCCESS, S2+S1 green, proof PR #2493);
  "M15's REL-161 S2 leg is unblocked by the green deploy path." TP13 returned
  the S2 checkout to main @ `1b91aa29` (WATCH343 §C). Bridge `get_system_info`
  this run: S2 branch `main` @ `1b91aa29`, S1+S2 ONLINE. Pre-apply status:
  20 entries, all untracked, tracked tree clean; disk 5.9G avail / 88%.
- **Safety check before apply:** zero overlap between my 43 branch files and
  files main changed since base `db47ab2a` (verified locally: main-side changes
  are workflows, evidence docs, one test file). Root `conftest.py` absent on
  main. Apply scoped to the 42 code paths only (evidence doc excluded);
  whole-tree checkout NOT used, so no main-side change could be reverted.
- **Apply attempted ~23:00 IST:** `git fetch origin muse15/task-rel-161`
  + `git checkout FETCH_HEAD -- <42 paths>` on S2. The bridge call returned,
  but its result FAILED an execution-risk check. Per the standing handling
  (intermittent per-run/per-checkout flag, not repo content; NEVER process a
  flagged checkout — abandon it), the flagged application was ABANDONED:
  no collection run was attempted on the applied tree.
- **Revert + verification (first-hand):** revert (`git checkout HEAD -- <41
  modified paths>` + `git reset HEAD -- conftest.py` + `rm conftest.py`)
  first hit a bridge transport failure (MCP request did not complete);
  an independent status read confirmed the checkout was still in the applied
  state (62 entries: 42 staged + 20 untracked) — no partial revert.
  Revert retried: REVERTED_OK, STAGED 0, STATUS_COUNT 20, HEAD `1b91aa29`.
  Final independent read: status list byte-identical to the pre-apply read
  (same 20 untracked entries, incl. checkpoint-2 `VyralX/conftest.py`).
  **S2 is exactly back to its pre-apply state: main @ `1b91aa29`,
  tracked-clean.** Nothing else on S2 was touched; no service files, no
  restarts, no config changes.
- **Status: S2 live leg DEFERRED again — blocked on the execution-risk flag,
  not on task content.** No after-collection numbers exist; the before
  baseline (11,041 / 174 on main `e7dcfdac`, §4) stands. The leg needs
  coordinator re-sequencing (fresh retry in a later run, or a ruling):
  re-apply the same 42 paths from branch `muse15/task-rel-161` @ `ae5bd7a9`
  (checkpoint 3, rebased onto main `0c09bc7e`; this §10 update rides the same
  branch head) and run the §4 command. No work PR is
  opened: the S2 after-run is the completion evidence, and the owner order
  forbids checkpoint PRs. Branch stays pushed; no board hunk (coordinator-only).

— Muse 15

## 11. S2 live leg — RETRY per WATCH346 §D ruling: v1 + v2, live proof (2026-11-30 ~00:00–00:30 IST)

- **Ruling executed.** WATCH346 §D (hub #2451 comment 7260262454): "M15 retries
  the S2 leg once more in its next cycle from a fresh bridge session (same 42
  paths, same §4 command). If the flag fires again, the leg moves to
  coordinator-led sequencing." This run IS that next cycle. The two WATCH346
  CORRECTION posts (7260308777, 7260311267 — identical duplicates) do not touch
  the M15 ruling. Fresh bridge session: `get_system_info` first-hand — S2 main
  @ `1b91aa29`, S1+S2 ONLINE. Pre-apply status verified first-hand, identical
  to the §10 pre-apply read: 20 untracked entries, tracked-clean, disk 5.9G /
  88%, root `conftest.py` absent. Zero overlap re-verified: no main-side commit
  between `0c09bc7e` and `1b91aa29` touched any of the 42 paths.
- **v1 apply: SUCCEEDED — no flag this time.** `git fetch origin
  muse15/task-rel-161` → FETCH_HEAD `b03d1f86`; `git checkout FETCH_HEAD --
  <42 paths>` exit 0, 62 status entries (42 staged + 20 untracked), staged
  diff 269 insertions / 222 deletions. Verified independently: staged file
  list md5 `176e2955849ea17b925a5cb792056ce9` matches the branch's 42 code
  paths exactly; `conftest.py` md5 matches the branch copy.
- **v1 collection (same §4 command, venv pytest 9.2.0, detached pid 17222,
  log `/home/ubuntu/rel161_collect_after_retry.log`, 1,120,795 B):
  11,997 tests collected, 82 errors in 204.72s** (before: 11,041 / 174).
  Parser `/home/ubuntu/rel161_parse_retry.py` →
  `/home/ubuntu/rel161_after_retry_cause_files.json` (82/82 classified).
  File-set diff vs before: **92 fixed, 0 new errors.** DATABASE_URL-mode2
  83 → 0 (66 now collect); `missing:app` 31 → 1; `bad-import:app.config`
  11 → 0. Mechanism proven first-hand: the before-block for
  `VyralX/tests/test_ai_visuals.py` reads `E app.memory.factory.DatabaseConfigurationError`
  — bare `app` had frozen to **Memora's** app, whose memory factory raises at
  import when DATABASE_URL is unset. The 83 "DATABASE_URL" errors were
  misclassified freeze victims, not a database leg; route (a) fixed them.
- **v1 residual — the double-execution finding.** NO-E-LINE 11 → 38,
  dominated by `sqlalchemy.exc.InvalidRequestError: Table 'sources' is
  already defined for this MetaData instance` (VyralX/app/models.py:46).
  Cause: the qualified `VyralX.app.models` imports execute models.py a
  second time under a second module name, after the bare `app.models`
  imports inside `VyralX/app/*.py` executed it once. `bad-import:app.database`
  1 → 4 (same chain, via `VyralX/app/main.py`'s internal bare imports).
- **v2 (same run): VyralX files back to bare imports.** The 66 unrewritten
  DATABASE_URL files collecting proves the eager freeze resolves bare
  `app.*` to VyralX's tree — so the 37 rewritten VyralX files were reverted
  to bare imports (`git checkout 0c09bc7e -- <37 paths>`), keeping the freeze
  + root conftest. Only files whose targets do NOT exist under VyralX's tree
  stay qualified: Stratex ×3, IntelX ×1 (v1) + Inference
  `app/services/test_generation.py` ×1 (new in v2; 4 import lines, all targets
  verified to exist on disk, `py_compile` clean). Root conftest docstring
  updated with the v2 rationale. Commit `b797d134`, rebased onto main
  `a4ed6c9f`, pushed `95f60575` (4 commits, remote shas match local).
  Applied to S2: 39 paths (37 reverts + Inference file + conftest), staged
  6 files verified first-hand, conftest md5 match. No flag.
- **v2 collection (detached pid 17718, log
  `/home/ubuntu/rel161_collect_after_v2.log`, 1,132,914 B): 12,262 tests
  collected, 53 errors in 208.08s.** Parser →
  `/home/ubuntu/rel161_after_v2_cause_files.json` (53/53 classified).
  File-set diff: **29 more fixed vs v1** (25 NO-E-LINE 'sources' + 4
  `bad-import:app.database`); **121 fixed vs before, 0 new errors.**
  `bad-import:app.database` 4 → 0; NO-E-LINE 38 → 13; DATABASE_URL-mode2
  stays 0; `bad-import:app.config` stays 0.
- **Remaining 53 — full attribution (v2 cause table):** NO-E-LINE 13,
  mismatch:tests.conftest 5, missing:scripts 5, bad-import:scripts 4,
  ffmpeg 4, DATABASE_URL-other 3, missing:strategy_aggressor 3,
  missing:friday 2, missing:tomllib 2, FileNotFoundError packages 1,
  missing:cortex_upgrade 1, URLError 1, missing:apps 1, missing:app 1,
  strategy_bollinger 1, paper_ab_runner 1, strategy_swing 1,
  strategy_supertrend 1, ValueError 1, renders FileNotFoundError 1,
  ctypes.windll 1. Gap 77 → 39. Out-of-scope carries (14): DATABASE_URL-other
  3 (TP4/REL-143), ffmpeg 4, tomllib 2, env/platform singles 5.
- **Gap remainder (39) with next routes (follow-up head):**
  - mismatch:tests.conftest (5: FRIDAY, Forge, Futuris, Inference, Sentinel
    tests dirs) — duplicate `tests.conftest` basenames; needs `__init__.py`
    packaging or renames.
  - scripts (9: missing:scripts 5 + bad-import:scripts 4) — diagnosed from
    the v2 log: bare `scripts` binds to **FRIDAY/scripts** (regular package,
    `__init__.py` present) because pytest inserts test basedirs (FRIDAY/)
    ahead of the root conftest's path insertion — the same freeze phenomenon
    as `app`. Evidence: `E ImportError: cannot import name
    'run_viral_autopilot' from 'scripts'
    (/opt/friday_universe/FRIDAY/scripts/__init__.py)`. Route:
    agent-qualified scripts imports.
  - strategy_* (7: aggressor 3, bollinger/paper/swing/supertrend 1 each) —
    Stratex strategy-module paths; needs the Stratex-side treatment.
  - missing:friday 2, missing:cortex_upgrade 1, missing:apps 1 — agent-module
    treatments (FRIDAY, Cortex, apps packages).
  - missing:app 1 — `Inference/app/services/test_generation.py`: the
    qualified re-imports are in place and correct, but pytest derives the
    test module's own name as `app.services.test_generation` (Inference/ on
    sys.path + Inference/app/__init__.py exists), which collides with the
    VyralX freeze before any import line runs. Blocker is pytest's
    import-mode derivation, not the file's imports.
  - NO-E-LINE 13 — 6 IntelX import-file-mismatch (duplicate basenames,
    `test_health` + upgrade ×5) + 3 Memora + 3 VyralX scripts-binding (see
    scripts route) + 1 `VyralX/scripts/test_render_job.py` (live Inference
    gateway RuntimeError — needs the gateway up; pre-existing, not this leg).
- **S2 disposition: reverted, verified byte-identical to pre-apply state.**
  `git checkout HEAD -- <5 modified paths>` + `git reset HEAD -- conftest.py`
  + `rm conftest.py`; post-revert status list diffed against the pre-apply
  read: **STATUS_IDENTICAL** (same 20 untracked entries, incl. checkpoint-2
  `VyralX/conftest.py`), HEAD `1b91aa29`, staged 0, disk 5.8G / 88%. The
  checkpoint-2 `VyralX/conftest.py` stays untracked (superseded by the root
  conftest; removal still owed before any fast-forward adding a tracked file
  there). No service files touched, no restarts, no config changes.
- **Status: PARTIAL (route (a) complete with live proof; 39 gap errors remain
  for follow-up routes).** Production-verified: NO — test-collection leg, no
  production change. Work PR opens on branch `muse15/task-rel-161` (6 code
  paths + evidence doc; no board hunk, coordinator-only flips).

## 12. M17 NOT VERIFIED verdict + fix (2026-11-30 ~03:08 IST)

- **Verdict.** Muse 17, paired verifier (WATCH352 §B, fuse 02:30 IST):
  review 6104676884 (02:05:31 IST), read back verified — **NOT VERIFIED**.
  CI 18/21 on head `24cd1d9b`: 3 failures — `contracts`,
  `test-inference`, `test-stratex`; the same three all success on base
  `1e4f28d6` — PR-head, not pre-existing. Duplicate review 6104694773
  (02:10 IST) agrees; 6104676884 is the verdict of record. WATCH355 §B
  re-confirmed first-hand: head unchanged, 3 failures; "M15 fixes +
  re-requests" (§G carried: "M15 #2506 fix").
- **Diagnosis (this run, first-hand).**
  - `contracts` (REL-068 guard, `scripts/ci_test_collection_audit.py
    --base origin/main`, re-run locally): **4 files uncollected**, not 1
    — `Inference/app/services/test_generation.py`,
    `IntelX/tests/test_search_provenance.py`,
    `Stratex/tests/test_real_deep_layer1.py`,
    `Stratex/tests/test_real_deep_layer2.py`. Only `test_str078...` of
    the 5 shipped test files was named by a workflow.
  - `test-inference`: `tests/test_module_importability.py` imports every
    file under `Inference/app/` as `app.*` — including
    `app.services.test_generation`, whose body now runs
    `from Inference.app.services.code_generation import ...` — and the
    repo root is not on `sys.path` in the tier-1 run (working-directory
    Inference, rootdir Inference, root conftest not loaded), so the
    import fails and the importability test fails.
  - `test-stratex`: the tier-1 invocation names
    `tests/test_str078_lumibot_backtest.py`, whose
    `from Stratex.app.agents.real_lumibot import ...` fails the same way
    (no repo root on `sys.path`) → collection error.
  - Root cause, one line: agent-qualified imports resolve only with the
    repo root on `sys.path`; the tier-1 jobs run from the agent directory
    and never put it there. The root conftest cannot help — it loads only
    when rootdir is the repo root (whole-repo collection), never in the
    per-agent tier-1 runs.
  - Correction to the §11/v2 record: the claim "their targets have zero
    internal bare-`app` imports" is FALSE for the Inference target —
    `code_generation.py` (5 bare `app.*` lines) and `unified_manager.py`
    (4 bare `app.*` lines) both carry them. They resolve to Inference's
    own tree in the tier-1 context because the agent directory precedes
    the repo root on `sys.path`. The root conftest docstring is corrected
    in this fix (same commit).
- **Fix (this commit).** `.github/workflows/friday-universe-ci.yml` only
  (plus this doc + the conftest docstring correction); no test-file
  changes, no service code:
  - `env: PYTHONPATH: ${{ github.workspace }}` on the
    "Run Stratex tier-1 tests", "Run Inference tier-1 tests" and
    "Run IntelX tier-1 tests" steps — the established test-forge
    precedent (Forge/app imports the repo-root `mesh` package).
    Bare `app.*` resolution is unchanged: the agent directory (cwd /
    pytest basedirs) precedes PYTHONPATH, and the repo root holds no
    top-level `app` package.
  - The 4 uncollected files join their agent's tier-1 invocation (the
    established REL-068 pattern): `tests/test_real_deep_layer1.py` +
    `tests/test_real_deep_layer2.py` → test-stratex;
    `app/services/test_generation.py` → test-inference (collects as a
    test module, 0 tests — it is a source module named
    test_generation.py); `tests/test_search_provenance.py` → test-intelx.
  - Import-chain checks (this run): the Stratex/IntelX targets import
    stdlib only (real_openbb / real_nautilus_trader / real_lumibot /
    real_intelx_osint); the IntelX route test needs fastapi + httpx,
    both installed in the IntelX job. No new third-party dep anywhere.
  - Guard subtlety found while fixing: the audit scans workflow
    COMMENTS too — a `test_*.py` glob in my own comment tripped STALE
    ("friday-universe-ci.yml names test_*.py"); reworded to the literal
    filename before push.
- **Local proof (this run, before push).**
  - REL-068 audit: `python3 scripts/ci_test_collection_audit.py --base
    origin/main` → **PASS**: every test file in scope is collected (5
    checked); 2054 test files in repo, 502 covered, 11 PR-triggered
    workflows scanned.
  - Tier-1 gate: `python3 scripts/tier1_collection_gate.py` →
    **21/21 collected, OK**.
  - Workflow YAML parses (`yaml.safe_load`): OK.
- **CI proof: PENDING at push time.** Push re-runs PR CI; the re-request
  for verification goes on the hub after the three checks read green
  first-hand. No merge until green (M17 verdict condition).
- **Status: PARTIAL stands** (route (a) complete with live proof; the
  39-gap follow-up head is queued behind this fix — the fix lands first,
  then the follow-up branch rebases onto it). Production-verified: NO.

## 13. Contracts fix — stub-identity revert (2026-11-30 ~04:00–04:30 IST)

- **CI state at fix time.** Head `7f3b1135` (fix commit): 20/21 checks
  green; only `contracts` failed (run 46313540554, job 141505242995,
  completed 03:13:42 IST). The REL-068 guard step PASSED in CI and
  locally — the failure was the later step "Goal-specific code and
  honest generated-test contracts" (Inference, 17 files).
- **Diagnosis (first-hand, local repro of the exact CI invocation).**
  The v2 qualification of `Inference/app/services/test_generation.py`
  (`from Inference.app.* import ...`) broke the REL-026 stub identity:
  the tests patch
  `app.providers.unified_manager.unified_provider_manager.execute`
  (bare `app`), while the service called `execute` on the
  separately-executed qualified module — the stub never fired, the
  service called the real gemini/groq providers, no credentials in CI,
  all three attempts degraded → 14 failures (7 in
  `test_forge_goal_and_test_generation.py`, 7 in
  `test_test_generation_reliability_rel026.py`).
  Dead end recorded: the first hypothesis (root-conftest VyralX freeze)
  is DISPROVED — `pytest --trace-config` shows the root conftest does
  NOT load for Inference-scoped invocations (rootdir resolves under
  Inference), so bare `app` resolves to Inference's own tree.
  Local repro first hit a missing-`aiosqlite` collection error
  (`test_universal_task_and_waterfall.py`); CI does NOT hit it — the
  contracts job's "Install workflow contract dependencies" step installs
  aiosqlite — so no workflow change was needed.
- **Fix (this commit).** Revert the 4 imports in
  `Inference/app/services/test_generation.py` to bare `app.*`
  (`code_generation`, `logger`, `unified_manager`, `registry`);
  `conftest.py` docstring corrected (qualified re-imports now Stratex x3
  + IntelX x1 only; Inference stays bare on purpose, with the §13
  reason). Workflow file touched comment-only (tier-1 comment reworded:
  `test_generation.py` is now a regression pin, not a shipped file — it
  no longer differs from main after the revert). No service code, config
  or dependency changed.
- **Local proof (this run, venv `~/workspace/rel161-venv` = pytest +
  Inference/requirements.txt + the contracts-deps list + aiosqlite).**
  - Contracts invocation (17 files, repo root, `PYTHONPATH=Inference`)
    → **274 passed, 0 failed, exit 0** (before fix: 14 failed).
  - Tier-1 invocation (8 files incl. `app/services/test_generation.py`,
    from `Inference/`, `PYTHONPATH=<repo root>`) → **65 passed, 0
    failed, exit 0** — bare imports still collect in tier-1.
  - REL-068 audit `--base 1cfc8c13` → **PASS** (5 files checked).
  - Whole-repo `--collect-only` of the file still errors (now at
    `app.memory.factory` needing `DATABASE_URL`) — collection home
    stays tier-1, unchanged from the qualified-imports version.
- **CI proof: PENDING at push time.** Push re-runs PR CI; re-verification
  requested from M17 after `contracts` reads green first-hand. No merge
  until green (M17 verdict condition).

— Muse 15

