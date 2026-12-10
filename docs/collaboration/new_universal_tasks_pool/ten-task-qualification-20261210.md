# Ten-task staged qualification batch — 2026-12-10

Tested review tree 06dd0c6c350e17b5ed08dc3a0cc0083efd35798d, corresponding to [51a2be6e](https://github.com/surendra2304/FRIDAY-Universe/commit/51a2be6e69c7168cbf1c75c825898ba982c7865f). A previously modified Forge staged DAG test was excluded from this batch; all executed source/test files were unchanged from that tree. No task status promotion or live deployment.

| Task | Exercised entry point | Result and remaining acceptance gap |
|---|---|---|
| UTP-003 | Inference/tests/staged/test_offline_gateway_deadline.py | 3 passed; real local gateway, fixture provider, bounded timeout and error sanitation. Owner gateway and real provider not proven. |
| UTP-034 | Inference/tests/staged/test_offline_gemini_daily_admission.py | 8 passed; counted admission, concurrent last slot, fallback, stream cancellation, reset and damaged ledger. Exact 10-call HTTP quota contract and independent provider B remain outstanding. |
| UTP-038 | Memora/tests/staged/test_offline_scope_reopen.py; test_offline_promotion_http.py; test_offline_scope_http_restart.py | Scope/restart checks and actual loopback HTTP controls passed; owner-path and full distributed backend not proven. |
| UTP-194 | Memora/tests/staged/test_offline_migration_convergence.py | 3 passed; disposable SQLite migration and replay, invalid revision-tree control. Dependency UTP-069 and actual production backend remain unverified. |
| UTP-030 | Sentinel/tests/staged/test_offline_dispatch_approval_queue.py | 4 passed; durable pending identity, expiry and revocation. Real permitted no-op execution and owner-path not proven. |
| UTP-028 | Stratex/tests/staged/test_offline_demo_fill_replay.py | 4 passed, including signed fixture HTTP read, delayed fill, duplicate/conflict and empty export controls. No real venue or owner demo reconciliation. |
| UTP-039 | Futuris/tests/staged/test_offline_score_receipt_reopen.py | 1 passed; real local async score repository readback/replay. Oracle/scheduler/owner evidence not proven. |
| UTP-065 | Futuris/tests/staged/test_offline_fit_memory_admission.py | 4 passed plus subtests; cap, no eligible work, exact boundary and fit receipt. Model adapters counted rather than real production fit and score pipeline. |
| UTP-035 | Forge/tests/test_frg012_dag_drain.py | 14 passed; prior missing/invalid graph failure receipt and large graph regression. Six separately documented dependency integrity failures and Oracle/owner proof remain outstanding. |
| UTP-041 | Forge/tests/test_frg011_verdict_consistency.py; tests/staged/test_offline_unsettled_run_guard.py; tests/staged/test_offline_supervised_run_guard.py | 19 passed; verdict and stopped-build guard checks. Remaining concurrent races and owner path unverified. |

## Execution counts and limits

67 distinct passing tests across the ten scopes and supplementary Memora forget/restart coverage, plus 5 passing subtests. Counts by command group: Inference 11, Memora migration/scope reopen 7, Memora HTTP promotion 1 and HTTP restart 2, Sentinel 4, Stratex 4, Futuris 5, Forge 33. This is a fresh rerun of existing review tests, not ten new code fixes.

Python 3.12, temporary dependencies, credential-free environment; namespace egress disabled, loopback only for real local HTTP fixtures. Initial Stratex HTTP test failed with loopback down, then all four passed with loopback enabled inside the isolated namespace. First parallel Memora HTTP attempt timed out at startup; both restart tests passed when rerun separately. The startup timeout is not a confirmed product fault or a resolved performance claim. Futuris initial import required the documented database configuration; rerun used a non-serving dummy loopback DSN and explicit disposable SQLite fixtures. Cortex exploratory collection failed because the module path was absent; not credited to this ten-task batch. No production services, external provider calls, real trades, external messages or account data were used. No change to tasks.json or index.csv.

Reproduction: from each agent directory, use Python 3.12 and pytest -o addopts='' -q with the test paths listed above, scrubbed environment, separate temporary fixtures, network namespace with only loopback, and --confcutdir=tests/staged for staged-only suites. Forge uses FORGE_ROLE_PROVIDER=direct and its own conftest. Futuris/Memora need a dummy non-serving Oracle DSN for import, never a production DSN. See earlier per-task evidence for the original fixes. All ten remain proposed under the live acceptance gate until their exact missing proof is acquired.
