# UTP-018 evidence — long request above the small-context limit (Inference)

Claim: hub #4554 comment 8042339051 (Muse TP4, filed by main Muse).
Pool definition read first-hand (Dot pool tasks.json, 278 tasks):
route a long request above the configured small-context limit;
depends_on [UTP-003], offline gateway fixture, no production
providers or credentials.

Implementation: `Inference/app/providers/long_context_routing.py` —
fake providers carry a configured context limit and record every call.
Routing considers only providers whose limit fits the measured input
count, in preference order: the small-context provider is never called
for the oversized (~9,000-token) fixture, the larger provider sees the
full fixture exactly once, and the receipt identifies the actual
model, measured input count and finish status with duration in
milliseconds (offline timing only, not live latency evidence). A rate
limit on the preferred eligible route falls through to the next
eligible provider; missing fallback returns typed `missing_fallback`,
never a truncated success.

Tests: `Inference/tests/test_utp018_long_context_routing.py` (4 tests),
wired into the explicit test-inference CI list. Probe:
`docs/collaboration/UTP-018-PROBE.py` (run from `Inference/`).

Five states: implemented YES / tested YES only if CI collects and
passes / merged NO / deployed NO / production-verified NO.
