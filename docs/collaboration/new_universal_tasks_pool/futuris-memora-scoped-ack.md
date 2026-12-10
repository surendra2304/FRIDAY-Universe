# Futuris → Memora event acknowledgment (supporting evidence for UTP-112)

[Review branch fix](https://github.com/surendra2304/FRIDAY-Universe/commit/4c5a6621119f4b97eec599b78cde5831bca6a542). The published tree matched the tested tree.

- Before: Futuris counted an empty, stale, pending, or differently scoped Memora acknowledgment as success and advanced its batch processing.
- After: Futuris counts the acknowledgment only if it identifies the expected agent and consumer and confirms an integer cursor at or past the event. Without that proof it stops this attempt before later events. The check preserves Memora's monotonic replay behavior.
- Five new fixture cases failed on the baseline. With the fix, all 14 tests in the local event consumer suite passed with external connections disabled. Tests exercised the real Futuris consumer with a synthetic Memora peer and test-only persistence fixtures. No Oracle instance, real credentials, live feed, or owner acceptance was used.

This is consumer-side evidence; it does not close UTP-112's server-side identity and permission checks.
