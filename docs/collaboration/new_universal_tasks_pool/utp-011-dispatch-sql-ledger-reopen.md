# UTP-011: FRIDAY dispatch receipt after reopening the SQL ledger

[Offline regression fixture](https://github.com/surendra2304/FRIDAY-Universe/commit/cd91587241c1220810d80f9f1a17559b03009855). This is evidence from FRIDAY's real dispatch bus, receipt HTTP router, repository table schema, and SQL-backed task record store. The fixture explicitly injected file-backed SQLite, isolated both peer replies through an HTTP mock transport, and denied external socket connections.

1. One synthetic dispatch completed and one was accepted for later work. Shut down the first database engine. Opened a new engine, task store and bus over the same temporary ledger; no copy of the old in-memory bus was used.
2. The actual receipt route returned the completed result byte-for-byte as parsed JSON, including the original timestamp and latency. The completed history contained exactly submitted, dispatched and completed.
3. The pending record had no terminal receipt. A repeated request with either ID returned 409; the pending case explicitly reported an unknown outcome. The fixture saw exactly the two original outbound attempts.

One regression test passed. No production Oracle, concurrent process claim, real specialist action or post-restart completion callback was tested. The callback's current in-memory ownership check is the next recovery gap to investigate; do not change its authorization contract to make the test pass. No deployment or product code change.

## Follow-up gap reproduced

In a separate run using the same persisted accepted record and a fresh bus, a correctly configured fixture specialist sent its legitimate completion via the actual callback route. The route returned 404 instead of 200 after restart. No production or third-party action was taken. The passing receipt/replay test above is unchanged.

Next recovery slice: preserve a verifiable binding between the original dispatch and its authenticated specialist across restart, then make the first terminal outcome authoritative across independent workers. Verify the real callback route, preserving current authorization, no resends, and one ledger transition. A record that is only submitted/assigned is not proof the task was handed off.
