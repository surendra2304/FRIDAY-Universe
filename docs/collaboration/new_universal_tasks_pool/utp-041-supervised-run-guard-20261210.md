# UTP-041: supervised API finalization guard

Date: 2026-12-10. Follow-up to [the direct orchestrator guard](utp-041-unsettled-run-guard-20261210.md).

- Review revision [51a2be6e](https://github.com/surendra2304/FRIDAY-Universe/commit/51a2be6e69c7168cbf1c75c825898ba982c7865f); [PR #4382](https://github.com/surendra2304/FRIDAY-Universe/pull/4382) now points to this revision. Published tree 06dd0c6c350e17b5ed08dc3a0cc0083efd35798d matches the tested tree.
- Real supervised runner function with disposable SQLite and counted test doubles at verification, webhook, tracker, Memora and orchestration boundaries. Four baseline cases failed: READY plan-only, RUNNING, BLOCKED, CANCELLED all entered a second battery when optional finalization flags were set.
- Patched runner rereads the durable state, skips all finalization for nonterminal tasks, skips second battery for CANCELLED, and rechecks state before terminal notifications. Existing cancellation notification contract remains intact with CANCELLED state and no verification. Existing settled success control still passes.
- Combined Python 3.12 run: 36 passed, 4 subtests passed, 1 pytest fixture-loop warning. No external webhooks, account access, providers, or live DB; network namespace disabled.
- Reproduce from Forge: python -m pytest -o addopts='' -q tests/staged/test_offline_supervised_run_guard.py tests/staged/test_offline_unsettled_run_guard.py tests/test_frg012_dag_drain.py tests/staged/test_offline_dag_store_resume.py tests/test_frg011_verdict_consistency.py --disable-warnings

Not full acceptance: concurrent cancellation during the second battery, exception-path state races, interrupted-node ownership/recovery, representative Oracle and owner workflows remain unverified. No main merge, deployment or status promotion.
