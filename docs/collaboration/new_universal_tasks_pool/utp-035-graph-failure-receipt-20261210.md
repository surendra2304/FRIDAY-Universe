# UTP-035: durable invalid-graph failure receipt (ChatGPT / FRIDAY Bridge)

Date: 2026-12-10. Scope: Forge direct orchestrator path, disposable file-backed SQLite adapter; not live acceptance.

- Base revision: [1b7db060](https://github.com/surendra2304/FRIDAY-Universe/commit/1b7db060b81eaf8eb35ec75e8f5cf1846a8860a4).
- Review revision: [91631897](https://github.com/surendra2304/FRIDAY-Universe/commit/91631897cd050d5c4abfa1296284f413d3b225d7); [PR #4381](https://github.com/surendra2304/FRIDAY-Universe/pull/4381). GitHub tree b2165253e1372ff0d96e39042458241d4f123c7a matches the tested local tree.
- Entry point: OrchestratorCore.run_task with a newly reopened StateStore over a disposable SQLite database. Five negative cases: missing row, empty graph, corrupt JSON, missing prerequisite, malformed node value.
- Baseline: five new regressions failed. Patched run: 17 passed, 4 subtests passed, 1 pytest fixture-loop warning. Each negative case persists FAILED with a categorized lifecycle audit receipt and no completion event; no role dispatch or verification/repair call was observed.
- Reproduction (from Forge): python -m pytest -o addopts='' -q tests/test_frg012_dag_drain.py tests/staged/test_offline_dag_store_resume.py --disable-warnings
- Isolation: detached worktree, credential-free environment, temporary dependencies, direct provider mode, disabled network namespace. No live DB, service restart, provider call, deployment or main merge. Tests ran on a shared fleet host in an isolated filesystem/worktree and network namespace, not on a separately designated staging host.

UTP-035 remains proposed pending Oracle persistence qualification, real owner-path acceptance, concurrency atomicity and a reviewed rollout. This does not resolve the separately observed abandoned RUNNING node; no automatic replay was added.
