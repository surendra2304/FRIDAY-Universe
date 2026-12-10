# Fleet verification checkpoint 09

2026-12-10 UTC. No deployment, production load, owner-channel sends, or task-status changes. **No additional tasks accepted on the owner path.**

## IntelX → FRIDAY: historical alerts, incomplete writes and interruption

[Review commit](https://github.com/surendra2304/FRIDAY-Universe/commit/e793cd00ffb8396dc2e3b1edcf611ee95cff1b8e). The test used IntelX's real JSONL snapshot reader over loopback HTTP, FRIDAY's normal HTTP client and lane drainers, and a disposable SQLite notification store. No provider, fleet credentials or actual owner notification channel was used.

- Before the fix, both lanes tried to notify an old entry on the second poll of an unchanged 1,001-item backlog. Both also sent an otherwise valid JSON row before its newline delimiter was written. No saved HTTP cursor meant existing installations could reannounce history beyond their bounded dedupe cache.
- Both lanes now persist the count and digest of the consumed ordered keys, separately for each lane. The 1,001-item snapshot stayed silent on repeat fetch and reopen. A shortened or replaced prefix was refused rather than re-announced; restoring the verified prefix let the next real addition reach the notification store once.
- An otherwise valid JSON row stayed invisible until its newline was appended, then delivered once. After an interruption just after the first receipt in a two-alert batch, reopening produced the other receipt without duplicating the first. First healthy fetch from an older state deliberately establishes a silent prefix; it does not classify existing unread rows as fresh.
- 44 FRIDAY checks and 24 IntelX checks passed. Intended outbox rotation still needs an explicit silent rebaseline; a permanent cursor mismatch is reported, not treated as success. Repeated full snapshots are still transferred and scanned. For a future rollout, update the producer before the consumer, and verify the owned workflow using the same deployed candidate and the actual approved delivery channel.

## Forge: queued submissions no longer reported as running

[Review commit](https://github.com/surendra2304/FRIDAY-Universe/commit/b21ab7a35a337e6c2b507c647cb4adc982a23c8d). Real Uvicorn loopback served the production delegation, queue and task-status handlers, with the real semaphore scheduler and a disposable SQLite store. The planner and actual build work were controlled fixtures; no model or production tasks ran.

- Before: with no executor slot free, `POST /forge/delegate` returned `RUNNING` while the same task's queue and status showed waiting.
- After: intake returns `PENDING` with no completion receipt. The queue shows waiting until a slot becomes available, and only the started worker shows `RUNNING`. Nine Forge tests plus six subtests passed.
- This corrects acceptance reporting, not safe replay/recovery of a build interrupted after starting.

## Live read-only check

Forge health was HTTP 200; this does not prove execution. Futuris health remained HTTP 503 with `SYNTHETIC_SOURCE_DISABLED`. Neither changed the acceptance count.
