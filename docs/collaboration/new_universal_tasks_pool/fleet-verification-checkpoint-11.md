# Fleet verification checkpoint 11

2026-12-11 UTC. No deployment, external execution, laptop use, or owner-path acceptance.

## Forge restart and duplicate-dispatch protection

[Review commit](https://github.com/surendra2304/FRIDAY-Universe/commit/df6260675f5611f3a3b72f205f32f0302f7868a4).

- **Before:** A separate worker process wrote and flushed one disposable side-effect receipt, then exited before saving the DAG. Reopening the actual SQLite store left that node `PENDING`, eligible for another attempt. Two workers reading the same ready graph both entered their fixture node.
- **After:** A conditional update commits the wave claim before any specialist or repair work starts. The replacement did not replay the side effect or run final verification. Through the real Forge task-status handler, it reported that a wave was recorded but its worker could not be confirmed by this process. It did not issue a completion receipt. With two competing worker objects and independent SQLite connections, one entered the node and one withdrew. A worker cannot overwrite a different graph version when settling the wave.
- **Regression evidence:** 11 tests and six subtests passed against the review candidate. A separate disposable three-way integration of Forge’s graph-rejection changes from #4386 plus this patch passed 13 targeted checks, including their invalid-graph and oversized-graph tests. That was not a GitHub merge or a full review of #4386.

## Still open

This protects against unsafe replay; it does not automatically resume a wave with an unknown result. Resuming needs durable per-node outcome evidence or a safe, explicit reconciliation path, not a timeout that assumes a worker and its effects are gone. Oracle row locking, multi-replica worker ownership, and the actual owner workflow remain unverified. Existing tasks whose earlier crash left no durable claim cannot be retroactively classified by this code.
