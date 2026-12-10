# UTP-040: IntelX local watch cadence and one observed result

[Product patch and fixtures](https://github.com/surendra2304/FRIDAY-Universe/commit/64606e8d7dca6c99be393d781d7cff092eaa6ab4). This is local evidence for the standing watch path, with a synthetic feed, controlled clock, disposable files and local delivery sink. There was no real feed, account, notification or deployment.

- Before the patch, assigning 10-second and 30-second intervals made both watches poll every 10 seconds; an empty enabled-domain selection failed with `ValueError`. Each watch now has its own next due time, measured from poll completion. An empty selection exits cleanly and can restart. The 10-second watch failed once in the fixture; the 30-second watch still polled at its own cadence. The loop remains sequential and a slow poll can delay another watch.
- The real runner and `WatchService.poll_once` persisted watch ID `fixture-release` on an empty first feed at 02:00:00 UTC, scheduled the next check 10 seconds later, and had no outbox or delivery. At 02:00:10, the matching fixture returned the expected source link and fetch timestamp. The real outbox shipper delivered one envelope to a temporary local folder. Replay at 02:00:20 found one duplicate and added no delivery; destination audit reported no missing receipts.
- Three scenario tests passed. Of 32 preexisting cases invoked in a direct Python harness, 31 passed. The existing crypto default-enabled expectation failed both before and after; no crypto behavior or watch enablement was changed.

The runtime schedule was observed in the local runner, not persisted as a user-facing status. The deployed owner view, provider feed behavior and real delivery remain unverified.
