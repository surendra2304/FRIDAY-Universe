# UTP-033: FRIDAY batch dispatch continues around an open circuit

[Review-branch code and regression](https://github.com/surendra2304/FRIDAY-Universe/commit/61437341df12fa76efdd0b5aa3f4ba2c0ff9af24). The published tree matched the tested tree.

- Before: the batch route returned 503 and omitted results for the entire batch when the Inference or IntelX circuit was already open. Later independent items were not sent.
- After: the blocked attempt is explicitly `not_dispatched`, with no invented receipt or ledger mutation. The other eight synthetic specialist requests receive their own completed receipts, readable through FRIDAY's receipt API. The single-dispatch route still returns 503.
- Evidence: 12 dispatch tests and four subtests passed; the new test exercised the mounted FRIDAY router and actual HTTP to a disposable loopback specialist fixture. External sockets were blocked. Both first-position and mid-batch circuit failures were tested. No live agents, account operations, or deployment were involved.

This closes the observed open-circuit batch failure, not all of UTP-033. Slow-lane isolation under parallel workloads, dependency-aware scheduling, and isolated owner-server staging remain unverified. S1/S2 are production, not staging candidates.
