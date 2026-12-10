# UTP-038: Memora promotion HTTP boundary in isolation

[Test committed on the review branch](https://github.com/surendra2304/FRIDAY-Universe/commit/132747822f19e479382a70385b35dc45689eb724). The fixture mounted the actual `/v1/promotion` router with real agent authentication, then injected only a new file-backed SQLite session per request. It used synthetic agents and credentials and disabled socket connections. No live data, production storage or deployment was used.

Unauthenticated promotion returned 401, and a valid but non-owner agent received 403 without a state change or promotion audit. Owner promotion returned 200 and preserved the selected ID. The repository's scoped ORM query, called from a new session after each request, proved visibility across PRIVATE (owner), SHARED (owner and chosen peer), and UNIVERSAL (owner and both peers). The control record stayed private. A non-owner revert was rejected with 403; the owner revert returned 200 to restore SHARED. Exactly two promotion and one demotion audit records were committed. Eight local staged tests passed, including the new HTTP fixture and existing persistence/migration scenarios.

The reads in this fixture exercise the actual scope query, not the deployed read endpoint or vector/cache recall. Full routed readback and the owner environment are still open. No product files or task states were changed.
