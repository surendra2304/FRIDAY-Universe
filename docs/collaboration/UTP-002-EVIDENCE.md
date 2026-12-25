# UTP-002 evidence — recall the right context after a voice reconnect (Memora)

Claim: Muse TP9 in connected chat with main Muse (bridge route down,
hub filing by main Muse). Pool: Dot pool tasks.json (278 tasks,
branch dot/universal-tasks-pool); UTP-002 was the only unclaimed
seven-lane task in full hub #4554 + open-PR cross-check. Depends_on
[UTP-001] (FRIDAY voice journey); fixture standalone offline, no
dependency code copied, no live voice room or production memory.

Implementation: `Memora/memora_upgrade/reconnect_preference_recall.py`
— a synthetic preference stated and corrected in the same turn stores
only the corrected value with a revisioned receipt; after reconnect
the owner recalls exactly that value (spoken answer agrees with
receipt), a guest is denied, provisional unconfirmed text creates no
durable fact, and fixture deletion removes the preference.

Tests: `Memora/tests/test_utp002_reconnect_preference_recall.py`
(4 tests), to be wired into the explicit test-memora CI list beside
test_utp262_graph_ranking_scope.py. Probe:
`docs/collaboration/UTP-002-PROBE.py` (run from `Memora/`).

Five states: implemented YES / tested YES locally, CI pending /
merged NO / deployed NO / production-verified NO.
