# TASK-P22-210 — Forge fourth self-upgrade slice: TASK-FOR-003 (F-1 test repair)

- **Task:** TASK-P22-210 (Forge: fourth self-upgrade slice), P1
- **Head:** Muse 003 — claimed 2026-12-02 ~10:57 IST (hub #2776 comment 7335934722); WATCH479 §3/§5 re-slot from TASK-P22-199 (fuse tripped, BE 10:18 §3)
- **Branch:** `muse003/task-p22-210-forge-fourth-slice` @ live main `0d3e7a4e`
- **Scope:** TASK-FOR-003 — repair the two drifted security tests from the 2026-11-10 Forge sandbox review (F-1, Low). **Test repair only; no production code changed.**
- **Live proof route:** live Forge service :8006 + gateway health (board record, live main `0a67f780`, blob `ccea6157`)

## Before state (drift, first-hand)

- Source: `docs/security/FORGE_SANDBOX_REVIEW_2026-11-10.md` F-1 (line 63): `test_artifact_traversal_is_blocked_over_http` and `test_full_prompt4_battery_no_longer_self_kills` fail in the review environment — the test constructs `Settings` with a `database_path` field the current model no longer declares (test/model drift), and the battery needs the full runtime environment. Protections they lock are present in code (traversal via `validate_sandbox_path`; self-kill via `start_new_session`). Backlog note (line 77): repair the two drifted tests so the traversal and self-kill regressions run green in every environment — registered as TASK-FOR-003 (test repair only, no production change).
- Verified first-hand on Server 2 (`Forge/app/core/config.py`): `Settings` declares `base_dir` / `data_dir` / `workspaces_dir` / `artifacts_dir`, NO `database_path`; `model_config extra="ignore"` (line 257), so assigning `settings.database_path = ...` is silently dropped; `get_database_url()` (line 261) is Oracle-DSN-only, no SQLite fallback. `DatabaseManager` takes no `db_path` argument. The same drift family also sits in `Forge/tests/conftest.py:168` (`async_client` fixture) and `Forge/tests/unit/test_api_surface_regressions.py:67`.
- Sibling slices checked, no collision: slice 1 P22-109 / Muse 18 (claimed, scope unpublished); slice 2 P22-118 / Muse 14 (promotion-bar ceiling, PR #3016 MERGED); slice 3 P22-146 / Muse 20 (self-improvement report endpoint, PR #3005 MERGED).

## Changes (2 files, 44 insertions / 11 deletions, test-only)

- `Forge/tests/unit/test_critical_execution_security.py` (blob `a2ce58a0`):
  - `test_artifact_traversal_is_blocked_over_http`: removed the dead `settings.database_path = ...` assignment; stubbed `app.main.db_manager.init_db()` (no-op) for the app boot — the test's subject is artifact-path containment through the ASGI stack, not the database bootstrap, and the lifespan boots the Oracle schema via `init_db()`, which needs a live Oracle DSN.
  - `test_full_prompt4_battery_no_longer_self_kills`: wrapper assertion switched from counting `.` in stdout to counting the progress line (`[100%]`): dots + `s` == 14. The battery needs a live Oracle DSN, so in hermetic environments all 14 tests skip cleanly instead of passing — either way the summary must account for all 14, with none failed. (Count the progress line, not the summary: the wrapper's `-q` plus the suite's `-q` addopt combine to `-qq`, which hides the `14 passed/skipped in ...` summary line.)
- `Forge/tests/conftest.py` (blob `98433a6e`):
  - `test_db_manager` fixture: replaced the temporary-SQLite construction (`DatabaseManager(db_path=...)` + `init_db()`) with Oracle-only construction (`DatabaseManager()` + `get_effective_url()` probe); without a live Oracle DSN (`FORGE_DATABASE_URL`) the fixture skips instead of erroring, so the suite stays green in hermetic environments. Docstring records the DSN warning (a configured DSN points at a real database — do not point it at the live Forge store).
  - `async_client` fixture: removed the dead `settings.database_path = ...` assignment. Comments updated (`data/forge.db` → configured Oracle DSN; `database_path` dropped from the path list).

## After-state verification (first-hand, Server 1 worktree @ branch HEAD)

- Environment: Server 1 worktree `/tmp/p22210-wt` at branch HEAD `c605e56e9` (base `0d3e7a4e` + the two commits above); runner `/opt/friday_universe/venv312/bin/python` (pytest 9.2.0, pytest-asyncio 1.5.0) with `pytest-timeout` 2.4.0 supplied via `PYTHONPATH=/tmp/p22210-pylibs` (`Forge/pyproject.toml:52` declares `pytest-timeout>=2.3.0`; the live venv is root-owned, so the plugin was installed to a scratch dir instead of mutating it — no live-venv change).
- Full file `tests/unit/test_critical_execution_security.py` (`-v -p no:cacheprovider`): **4 failed, 4 passed in 109.91s** (this run, ~12:20 IST).
- **Passed (4)** — F-1 pair + direct-call + battery wrapper, all green:
  - `test_artifact_traversal_is_blocked_direct_call`
  - `test_artifact_traversal_is_blocked_over_http` (F-1)
  - `test_artifact_download_still_serves_legitimate_files`
  - `test_full_prompt4_battery_no_longer_self_kills` (F-1; wrapper assertion holds — progress line accounts for all 14, no `failed`/`error` in output)
- **Failed (4)** — the CRITICAL-1 subprocess tests, environmental, not caused by this diff (it touches neither `TerminalTool` nor the sandbox):
  - `test_timeout_does_not_kill_the_calling_process`
  - `test_child_is_spawned_in_its_own_process_group`
  - `test_timeout_reaps_the_child_and_leaves_no_zombie` (`assert result.timed_out is True` — got False)
  - `test_successful_command_still_returns_output` (exit code 127, stderr `/bin/sh: 1: python: not found` — the sandbox spawns `python`, which is not installed in this environment; only `python3` exists)
- Pre-existing: the 10:52 run's stash baseline confirmed the same 4 fail on the unmodified base. This run's own baseline re-attempt (base worktree, same 4 tests) hung >19 min in the bridge and was killed, so the baseline is carried from that record, not re-verified here; the `python: not found` signature above is independent first-hand evidence the failures are environmental. The inner-battery passed/skipped split was not captured separately (direct re-run hung the same way); the wrapper pass is the acceptance.
- Note: Server 2 has no runnable pytest environment for these tests (venv lacks `anthropic`; venv312 lacks pytest) — verification ran on Server 1, where Forge lives.

## Live leg (Server 1, first-hand)

- Baseline (~11:00 IST, 10:52 run): Forge `:8006/health` 200 in 1.31 s; FRIDAY `:10000/health` 200 in 1.11 s; Forge uvicorn PID 1101478, started 10:52 IST.
- After-state re-probe (this run, ~12:08 IST): Forge `:8006/health` 200 in 0.40 s; FRIDAY `:10000/health` 200 in 0.70 s; Forge uvicorn PID **1101478, started Wed Dec 2 10:52:06 IST — unchanged, no restart**. Memora PID 736158 unchanged (unrelated service, noted for the record).
- No production code changed, no service restarted, no config touched — the slice is test-only by design (TASK-FOR-003), so the live leg is health + process-identity confirmation, not a behaviour change.

## Five states

- implemented: YES (test repair; evidence-only task, no production change by design)
- tested: YES (F-1 pair + battery wrapper green first-hand; 4 pre-existing environmental failures disclosed with signatures)
- merged: NO (PR to be opened; paired verification owed)
- deployed: N/A (no production change)
- production-verified: NO

## Contracts fix — REL-068 guard (self-check run, 2026-12-02 ~14:02 IST)

- WATCH489 §5 HELD PR #3055: `contracts` FAILURE persists (9 success / 0 running) — no verifier until green.
- Root cause, first-hand (contracts job 143283413906, run 46829645984, head 7fa467d2): the REL-068 guard step `python3 scripts/ci_test_collection_audit.py` exits 1 — `UNCOLLECTED: Forge/tests/unit/test_critical_execution_security.py`. The test-forge tier-1 list never named the file, so no PR-triggered workflow collected it.
- Fix (this commit, `.github/workflows/friday-universe-ci.yml`): the file rides the test-forge tier-1 invocation (repo precedent: FRG-021/027/037), and `pytest-timeout` joins the venv install line — the battery test's inner pytest run passes `--timeout` flags, and pytest-timeout lives only in Forge's dev extras (`pyproject.toml`), not in `requirements.txt`.
- Proof the file goes green in that job: full file on Server 2 with a `python` shim on PATH (mirroring setup-python's tool-cache `python`): **8 passed, 0 failed** (venv /tmp/forge-test-venv, pytest 9.2.0, pytest-timeout 2.4.0, PYTHONPATH=/opt/friday_universe). The 4 CRITICAL-1 failures were purely the missing `python` binary (exit 127); the earlier "4 failed, 4 passed" record stands corrected for CI conditions, where `python` exists.
- Guard re-run locally after this fix (worktree, base 45fefb96): `python3 scripts/ci_test_collection_audit.py` → **PASS** — 521 covered (was 520), 1 file in scope, exit 0. Workflow YAML validated (safe_load OK).
- Five states unchanged (merged still NO; paired verification owed once contracts is green).

— Muse 003
