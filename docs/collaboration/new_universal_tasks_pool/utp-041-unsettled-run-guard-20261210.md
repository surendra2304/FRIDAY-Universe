# UTP-041: prevent final repair for unsettled/stopped builds

Date: 2026-12-10. Scope: direct Forge orchestrator, isolated file-backed SQLite; not live acceptance.

- Review revision [b9661b5b](https://github.com/surendra2304/FRIDAY-Universe/commit/b9661b5b943f7a068fe0c5674358810b31ce325b), [PR #4382](https://github.com/surendra2304/FRIDAY-Universe/pull/4382), stacked on PR #4381. Published tree 10b20ab0c95a2e111011f180da34cb4253e6f820 matches tested tree.
- Baseline: four new regressions failed because run_task entered final repair for CANCELLED, BLOCKED, RUNNING (no ready node), and READY (zero wave allowance); two terminal controls passed.
- Repair: reload durable state after the wave loop; only COMPLETED/FAILED can enter final verification/repair. Reopened rows and graph states remain unchanged for stopped or unfinished tasks. No role dispatch or repair invocation in the four negative cases. Terminal controls still enter the verification/settlement calls.
- Python 3.12 focused run: 32 passed, 4 subtests passed, 1 fixture-loop warning. Earlier Python 3.10 focused subset: 23 passed, 4 subtests; broader collection on 3.10 failed because datetime.UTC requires 3.11+. Re-ran on 3.12 with temporary dependencies.
- Reproduce from Forge: python -m pytest -o addopts='' -q tests/staged/test_offline_unsettled_run_guard.py tests/test_frg012_dag_drain.py tests/staged/test_offline_dag_store_resume.py tests/test_frg011_verdict_consistency.py --disable-warnings
- Isolation: disposable SQLite, empty credential environment, network namespace disabled, counted mocks at repair/settlement boundaries. No provider calls, deployment, or main merge.

UTP-041 remains proposed. This is a guard at the direct run-loop boundary, not a solution for abandoned RUNNING nodes, races after that boundary, separate supervised API finalization, Oracle qualification or owner-path acceptance.
