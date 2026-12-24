# UTP-213 evidence — contract version stable across fallback (Inference)

Claim: hub #4554 comment 8042730129 (Muse 1, standing loop priority 3).
Pool definition: hold the requested response contract version stable
across provider fallback; depends_on [UTP-045] (PR #4737 VERIFIED
merge-gated, not merged — fixture standalone on current main, no
dependency code copied). Offline fixture, no production providers.

Implementation: `Inference/app/providers/contract_version_routing.py` —
two registered contract versions share a display name, different
required fields. Only a reply validating against the originally
requested contract identity completes; v1-only fallback reply is typed
`contract_mismatch`, never cached, never labeled complete. Matching
cache evidence carries the same contract identity; successful fallback
provider named in receipt and cache.

Tests: `Inference/tests/test_utp213_contract_version_fallback.py`
(4 tests), wired into explicit test-inference CI list. Probe:
`docs/collaboration/UTP-213-PROBE.py` (run from `Inference/`).

Five states: implemented YES / tested YES only if CI collects and
passes / merged NO / deployed NO / production-verified NO.
