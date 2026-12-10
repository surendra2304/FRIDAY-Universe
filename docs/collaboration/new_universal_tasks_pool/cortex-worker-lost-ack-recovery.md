# Cortex recovery when Redis replies are lost

Review commit [`2ce3ce5d206c6e876affe9f45b7fdb6347f8a49c`](https://github.com/surendra2304/FRIDAY-Universe/commit/2ce3ce5d206c6e876affe9f45b7fdb6347f8a49c), parent `4cd89ad2a13b0b3ab0d8436de599eeec7afdc7ca`.

The previous Cortex fix preserved failed events while quarantine storage was down, but a successful write followed by an interrupted acknowledgment could put the same event into quarantine twice. Both the quarantine write and the source acknowledgment now run in one Redis operation, guarded by the event's pending status. The development Redis double mirrors only this named operation and does not execute arbitrary scripts.

Real Redis 7.2.10 on a private loopback port, actual worker processes, disposable queue. Wrong-type quarantine storage still leaves the failed event pending and the fresh worker recovers it once. In a second fixture, a client wrapper simulated an interruption at acknowledgment, discarding the reply after Redis executed the new atomic operation. A retry and worker reopen left one quarantine receipt and zero pending. Running the same test against the parent produced two quarantine receipts and failed. The scoped test suite passed all 22 checks. No real customer event, external contact, production Redis, or rollout.

Before rollout, confirm the configured Redis server permits this Redis-side operation and that both streams are on the same shard if applicable. This covers the quarantine path, not arbitrary CRM action replay, the normal owner workflow, or Redis failover persistence. Nothing deployed; no owner-path tasks counted complete.
