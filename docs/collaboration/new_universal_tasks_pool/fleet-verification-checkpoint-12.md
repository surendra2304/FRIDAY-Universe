# Fleet verification checkpoint 12

2026-12-11 UTC. Forge only in this checkpoint; no owner laptop use, deployment, real-world side effects, schedule changes, or owner-path acceptance.

[Review commit](https://github.com/surendra2304/FRIDAY-Universe/commit/0043413006905b7c6252c2c9685c19fc7d75e136).

- **Clean checkpoint → worker exit:** One worker completed and committed a fixture step, then exited. A replacement worker used the same disposable SQLite store and ran just the next dependency. The action log contained one entry for each, in order. This tests explicit worker restart from a saved checkpoint, not automatic restart at service startup.
- **Parallel crash:** One worker ran two fixture steps concurrently. Before the repair, its fast step returned a result, but a slower sibling’s process exit left both steps recorded as running. The repair saves a known successful ordinary step before siblings settle. After a fresh process reopened the file, the fast step's receipt remained, the interrupted sibling had no receipt, and the replacement did not replay either action. The build was not certified as complete.
- A full wave still settles before a dependent wave can start. Gate outcomes keep the existing whole-wave verification rules. If a concurrent writer revises the graph, the old worker cannot overwrite it. The regression run passed 13 tests and six subtests.

The candidate adds writes for completed parallel steps. Large-wave throughput and transaction behavior on isolated Oracle still need measuring. Unknown effects are not automatically replayed; automatic service-start recovery and safety on the owner's setup remain open.
