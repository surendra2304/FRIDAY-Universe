# UTP-035 execution — 2026-12-11

Implemented on review branch `codex/utp-224-job-board-truth`.

## Change

Added fail-closed graph handling in Forge. Missing graphs, malformed stored payloads, and valid-but-empty graphs now transition an in-progress task to `FAILED` and emit a `task.graph_invalid` audit receipt with the reason and an empty executed-node list. The worker-reload regression saves a graph with a 45,000-character node result, reconstructs the store and orchestrator, confirms node IDs and edges survived, and drains the remaining dependent node exactly once. Re-polling the completed task does not dispatch it again.

## Verification

`Forge/tests/test_frg012_dag_drain.py`: **11 passed**. Coverage includes chunked CLOB bind rewriting, strict malformed payload rejection, missing/empty graph failure receipts, and oversized graph reload and drain. `git diff --check` passed.

The worker restart exercise uses the SQLite test backend and reconstructs its store over the same disposable database file. The Oracle chunk rewrite is covered with a fake SQL connection. The fixture does not connect to the production Oracle adapter, so live Oracle adapter behavior remains **unverified**. Test imports used lightweight optional SDK placeholders; no provider methods or production services were invoked.
