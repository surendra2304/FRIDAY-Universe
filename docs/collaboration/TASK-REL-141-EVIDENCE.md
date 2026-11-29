# TASK-REL-141 — Evidence

- **Claim:** WATCH320 (hub #2451 comment 7253892012) + follow-up ruling 7253901971, re-slotted from muse_tp11. Hub claim #2451 comment 7254000154 (~15:20 IST). Branch `muse1/task-rel-141-ci-test-selection`.
- **Takeover:** WATCH331 §D (hub #2451 comment 7256891735) — REL-141 stays with Muse 20; follow-ups on branch `muse20/task-rel-141-ci-test-selection`; PR #2475 is the work PR (head `99fd2d7f`).
- **Task:** Reliability — CI test selection: pytest-testmon on the PR path with cached data, full suite on merge-to-main/nightly (Speed Round 2 section 5c). Acceptance: PR-path CI runs pytest-testmon (affected tests only) with cached data; merge-to-main and nightly run the full suite; a PR run + a main run prove both paths, evidence filed.
- **Checkpoint 1:** audit of the current testmon wiring + gaps, `docs/collaboration/TASK-REL-141-CHECKPOINT-1.md` (commit `9b3e3545`, hub #2451 comment 7255090713, 16:54 IST; rebased onto main `996c86fb` at PR time — the one rebase, same content).
- **Checkpoint 2:** gap (c) evidence below, filed 2026-11-29 ~19:45 IST (hub #2451, WATCH331 §D owed it next run).

## Change (this PR, checkpoint 2)

Decision on gaps (a)–(b) from checkpoint 1: **a separate `.testmondata` file per pytest invocation**, via the documented `TESTMON_DATAFILE` environment variable (testmon.org: "If you need to keep `.testmondata` anywhere else than in pytest rootdir please use `TESTMON_DATAFILE`"). A second invocation sharing one data file would see "nothing changed" and deselect everything; separate files keep each invocation's selection independent. No `--testmon-datafile` CLI flag exists in pytest-testmon — the env var is the supported mechanism.

- `test` job, HTTP-tests invocation: now `--testmon` with `TESTMON_DATAFILE=.testmondata-http` (45 tests, first-hand from run 46268136069 — the "~172" estimate in checkpoint 1 was wrong — in `tests/test_real_http_api.py`, `tests/test_real_deep_http_api.py`, `tests/test_real_deep_workflow_http.py`, `tests/test_real_dashboard_http.py`). Cache restore path adds `.testmondata-http`; full-suite reset removes it too.
- `test-memora` job, viking invocation: now `--testmon` with `TESTMON_DATAFILE=.testmondata-viking` (`tests/test_viking_context_durability.py`, kept as its own invocation for the REL-001 in-process isolation reason).
- `test-memora` job, tier-1 invocation: now `--testmon` with `TESTMON_DATAFILE=.testmondata-tier1` (pre-existing `--deselect`s unchanged).
- Cache restore path for `test-memora` adds `Memora/.testmondata-viking` + `Memora/.testmondata-tier1`; full-suite reset removes all three.
- Engine-suites invocation and all other per-agent jobs unchanged (single invocation each, already selecting).

## Gap (c) — cache save verification (from this PR's run)

Source: CI run 46268136069 on PR #2475 (head `99fd2d7f`, merge SHA `43b6b7cc`), 2026-11-29 13:34–13:36 UTC; job logs read first-hand via the Actions logs API. All 19 checks green (17 success + 2 skipped, 0 failed); TP7 VERIFIED review 6103188892 on the same head.

- **`test` job (141362737663):** cache restore lists paths `.testmondata` + `.testmondata-http`, key `testmon-2475/merge-43b6b7cc211cac2241c612586d406e51fa9a461e` → "Cache not found" (miss, expected — first run on the new files). Main invocation: "testmon: no cached data - full run (cache miss)", "testmon: new DB", **221 passed in 66.09s, 0 deselected**. HTTP invocation (`TESTMON_DATAFILE=.testmondata-http`, the 4 files above): "testmon: no cached HTTP data - full run (cache miss)", "testmon: new DB", **45 passed in 18.35s, 0 deselected**. Post-job: "Cache saved with key: testmon-2475/merge-43b6b7cc211cac2241c612586d406e51fa9a461e".
- **`test-memora` job (141362737653):** cache restore lists paths `Memora/.testmondata`, `Memora/.testmondata-viking`, `Memora/.testmondata-tier1`, key `testmon-memora-Linux-refs/pull/2475/merge-43b6b7cc211cac2241c612586d406e51fa9a461e` → "Cache not found" (miss, expected). Base invocation (`Memora/.testmondata`, `--testmon`): **73 passed in 12.80s, 0 deselected**. Viking invocation (`TESTMON_DATAFILE=.testmondata-viking`): **9 passed in 3.20s, 0 deselected**. Tier-1 invocation (`TESTMON_DATAFILE=.testmondata-tier1`): **76 passed, 2 deselected in 5.64s** — the 2 deselected are the two pre-existing explicit `--deselect`s (`test_health_probe_contract`, `test_ready_probe_contract`), not testmon selection. Post-job: "Cache saved with key: testmon-memora-Linux-refs/pull/2475/merge-43b6b7cc211cac2241c612586d406e51fa9a461e".
- **Verdict on gap (c): PASSED.** All three new per-invocation data files (`.testmondata-http`, `.testmondata-viking`, `.testmondata-tier1`) were created by their invocations and saved under their own cache keys. Every invocation ran full on this first run (0 testmon deselections) — the safe direction for a cache miss.
- **Not yet proven (honest):** affected-only selection on a cache HIT — that needs a second CI run with the cache present (next push). The PR body already states this; the second-push proof is owed after the next run.

## Live proof

- **PR run (this PR):** FILED above — per-invocation counts from run 46268136069 (main 221/0, HTTP 45/0, Memora base 73/0, viking 9/0, tier-1 76/2-explicit). First run after landing was a cache miss on the new data files (full run, safe direction); the second push proves affected-only selection.
- **Main / nightly run (after merge):** pending — full-suite run proving the reset path (all data files deleted, zero deselects).

## Files

- `.github/workflows/friday-universe-ci.yml` (workflow only; no board hunk)
- `docs/collaboration/TASK-REL-141-CHECKPOINT-1.md` (checkpoint 1, rebased)
- `docs/collaboration/TASK-REL-141-EVIDENCE.md` (this file)
