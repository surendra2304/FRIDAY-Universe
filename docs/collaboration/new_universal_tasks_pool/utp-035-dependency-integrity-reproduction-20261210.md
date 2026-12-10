# UTP-035: persisted dependency integrity reproduction

2026-12-10. Tested locally against the tree corresponding to [51a2be6e](https://github.com/surendra2304/FRIDAY-Universe/commit/51a2be6e69c7168cbf1c75c825898ba982c7865f), using the real Forge StateStore and disposable SQLite, in a network-disabled namespace with no credentials.

The two persisted dependency representations can disagree without rejection at reopen. All six added negative subtests failed because no ValueError was raised: missing edge, missing node dependency, extra edge, duplicate edge, duplicate dependency, and a cycle. The missing dependency is especially important because ready-node selection uses node.dependencies, whereas topological planning uses edges.

Next repair: require exact agreement between edge pairs and dependency pairs, reject duplicates and cycles before ready-node selection, and rerun the existing positive large-graph restart checks and the six negatives. No patch or passing result has been verified for these new cases. This is a reproduction, not a completion or deployment. Interrupted-node ownership and replay reconciliation remain a separate unresolved requirement.
