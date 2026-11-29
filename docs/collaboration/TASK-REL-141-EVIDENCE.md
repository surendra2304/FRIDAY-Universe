# TASK-REL-141 — Evidence

- **Claim:** WATCH320 (hub #2451 comment 7253892012) + follow-up ruling 7253901971, re-slotted from muse_tp11. Hub claim #2451 comment 7254000154 (~15:20 IST). Branch `muse1/task-rel-141-ci-test-selection`.
- **Task:** Reliability — CI test selection: pytest-testmon on the PR path with cached data, full suite on merge-to-main/nightly (Speed Round 2 section 5c). Acceptance: PR-path CI runs pytest-testmon (affected tests only) with cached data; merge-to-main and nightly run the full suite; a PR run + a main run prove both paths, evidence filed.
- **Checkpoint 1:** audit of the current testmon wiring + gaps, `docs/collaboration/TASK-REL-141-CHECKPOINT-1.md` (commit `9b3e3545`, hub #2451 comment 7255090713, 16:54 IST; rebased onto main `996c86fb` at PR time — the one rebase, same content).

## Change (this PR, checkpoint 2)

Decision on gaps (a)–(b) from checkpoint 1: **a separate `.testmondata` file per pytest invocation**, via the documented `TESTMON_DATAFILE` environment variable (testmon.org: "If you need to keep `.testmondata` anywhere else than in pytest rootdir please use `TESTMON_DATAFILE`"). A second invocation sharing one data file would see "nothing changed" and deselect everything; separate files keep each invocation's selection independent. No `--testmon-datafile` CLI flag exists in pytest-testmon — the env var is the supported mechanism.

- `test` job, HTTP-tests invocation: now `--testmon` with `TESTMON_DATAFILE=.testmondata-http` (~172 tests in `tests/test_real_http_api.py`, `tests/test_real_deep_http_api.py`, `tests/test_real_deep_workflow_http.py`, `tests/test_real_dashboard_http.py`). Cache restore path adds `.testmondata-http`; full-suite reset removes it too.
- `test-memora` job, viking invocation: now `--testmon` with `TESTMON_DATAFILE=.testmondata-viking` (`tests/test_viking_context_durability.py`, kept as its own invocation for the REL-001 in-process isolation reason).
- `test-memora` job, tier-1 invocation: now `--testmon` with `TESTMON_DATAFILE=.testmondata-tier1` (pre-existing `--deselect`s unchanged).
- Cache restore path for `test-memora` adds `Memora/.testmondata-viking` + `Memora/.testmondata-tier1`; full-suite reset removes all three.
- Engine-suites invocation and all other per-agent jobs unchanged (single invocation each, already selecting).

## Gap (c) — cache save verification (from this PR's run)

- The save relies on `actions/cache` post-job save under the per-commit key (`testmon-<ref>-<sha>`; per-agent keys likewise). Verification owed from this PR's CI run: the "Save testmon data" post-job step must show the three root / three Memora files saved, and the next push on this PR must restore them (cache hit on the same-branch restore-key). Counts to be filed here once the run completes.

## Live proof

- **PR run (this PR):** pending — selected/deselected counts per invocation (engine, HTTP, Memora vector, viking, tier-1) to be read from the run log and filed here. First run after landing is a cache miss on the new data files (full run, safe direction); the second push proves affected-only selection.
- **Main / nightly run (after merge):** pending — full-suite run proving the reset path (all data files deleted, zero deselects).

## Files

- `.github/workflows/friday-universe-ci.yml` (workflow only; no board hunk)
- `docs/collaboration/TASK-REL-141-CHECKPOINT-1.md` (checkpoint 1, rebased)
- `docs/collaboration/TASK-REL-141-EVIDENCE.md` (this file)
