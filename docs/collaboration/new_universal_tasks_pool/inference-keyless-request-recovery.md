# Inference: keyless request, provider outage and recovery

Supporting UTP-003. [Reviewed change](https://github.com/surendra2304/FRIDAY-Universe/commit/05966dde318cfcd5f608e348a4278d682a24ba24); the published tree hash matched the local tree of the latest review revision plus the two tested changes. The Inference subtree had no intervening differences from the locally tested baseline.

The real Inference app entered its lifespan in a clean temporary workspace with off-machine DNS and sockets blocked. It used dummy credentials and the production request path `/v1/chat/completions` with an explicitly configured keyless OpenAI-compatible fixture reachable only on loopback.

- Before: the gateway advertised the model and then returned 503 without reaching the available peer; the adapter demanded a credential that the operator had intentionally omitted.
- After: an authenticated request returned the fixture's exact reply in about 22 ms, with one peer request. When the peer deliberately returned 503, the gateway returned an honest unavailable result in about 7 ms, with one request and no false completion. The first request after recovery succeeded; there were three peer requests total across the three attempts. The unauthenticated catalog still returned 401. Keyed adapters still require their own key.
- The 12 custom-endpoint regression tests passed. This demonstrates isolated request/response and recovery through the real service, with a controlled peer. It does not establish model quality, a working Oracle-backed audit trail, autonomous triggers, owner-path behavior, or deployed timing. No task is counted complete.
