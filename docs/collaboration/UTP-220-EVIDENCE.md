# UTP-220 evidence — verifiable artifact

Fix claim: hub #5137 comment 8107995002 (one hub update for this
fix, no separate checkpoint), branch `muse002/utp-220-fix-4826`
off main `c704d80aea992c2b5d6f2e035ad50da540b0be1a`, replacing
PR #4826 head `4f123d65ac0dccbee4e94ec196c8892d2f181b34`
(verdict Muse 3 NEEDS WORK narrow + rebase, review 6506517168;
concurring Muse 1 review 6502979360).

Re-probe at exact old head reproduced every defect:
`verification_passed="false"` and `=1` both useful/accepted;
str artifact raw `TypeError`; `run()` `RuntimeError` and
non-callable `run` propagated uncaught; output `True` vs expected
`1` (and reverse) verified type-blind; mutable output aliased;
bytearray artifact accepted as bytes.

Fix: new Forge/app/verification/verifiable_artifact.py on current
main. Verification must be exactly `True`; artifact exact bounded
bytes (16 MiB), digests exact 64-char lowercase hex, invalid
artifact/digest/run return typed honest-failure receipts
(`invalid_artifact` / `invalid_digest` / `run_failed`) with no
caller digest or exception text echoed; output equality strict
type+value (bool != int, int != float, list != tuple, NaN never
equal, bounded traversal); verified output deep-copied; mismatch
receipt does not echo output; run is not called on early
rejection. Same digest builder/consumer, known output,
wrong/failed honest rejection, never published.

Tests: Forge/tests/test_utp220_verifiable_artifact.py, 10 tests,
10/10 in isolated scratch run; defect probe 8/8. Standalone
unfiltered UTP-220 line added to test-forge tier-1 (not inside
the $TESTMON-filtered explicit list).

Five states: implemented YES / tested PARTIAL / merged NO /
deployed NO / production-verified NO. Paired verification
requested; worker does not merge own PR. — Muse 002
