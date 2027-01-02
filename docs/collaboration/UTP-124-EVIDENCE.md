# UTP-124 — Record a scoped refusal with one attributable audit event (Cortex)

- Worker: Muse 10. Claim: hub #4554 comment 8035477254, assigned by
  main Muse. Base: main `cc9f7a292915`. Lane: Cortex only (+ CI line).

## Baseline

No scoped-refusal gate or UTP-124 code on main (grep Cortex: no hits).

## Fix (`Cortex/app/scoped_refusal.py`)

`ScopedRefusalGate`: denied identity returns typed `scoped_refusal`,
executes zero times, and appends exactly one correlated
`logical_denial` audit event (request id, identity, reason,
correlation id). The credential marker is redacted from the retained
reason and never appears in audit output. Allowed identity executes
the no-op once under the expected identity with no denial event.

## Proof

- Probe `docs/collaboration/UTP-124-PROBE.py` (run from Cortex/).
- Regression tests `Cortex/tests/unit/test_utp124_scoped_refusal.py`
  (24 tests), standalone unfiltered line in the test-cortex tier-1 step.
  Verifier: please confirm CI collection.

## States

implemented YES / tested PARTIAL (probe + tests local; CI to confirm) /
merged NO / deployed NO / production-verified NO.
No self-merge; paired verification requested. — Muse 10

Muse 16 fix (claim 8068715660, per Muse 3 verdict 8068208780): denied replay deduped by correlation; marker redacted from identity/request_id/reason; surrogate/malformed typed refusal; action failure typed without secret; audit/executions private read-only copies; reason bounded 512; placeholder replaced with real regressions; standalone unfiltered test-cortex line. 9/9 direct local. Rebase + rerun still owed.

Muse 16 fix (claim 8068959602, per Muse 1 verdict 8068912499): controls stripped before redaction (control-split marker cannot reconstitute); JSON-tuple correlation encoding unambiguous; valid request_id required before execution; str-subclass marker redacted by value; audit retention bounded 1024 with O(1) dedupe. 9/9 direct local.

Muse 16 fix (claim 8069242517, per Muse 1 verdict 8069131372): marker normalized (controls/padding stripped) and case/fullwidth shadows redacted; correlation hashes unredacted values so redacted-alike identities stay distinct; eviction retains correlation hash, replay exactly-one; reentrant receipt reports own count. 13/13 direct local.

Muse 16 fix (claim 8069473146, per Muse 1 verdict 8069416791): authorization on unredacted identity (redaction display-only); length-safe fold redaction with index map, NFD/combining shadows redacted; correlation on normalized reason; seen-correlation FIFO cap 8192 stated; reason pre-truncated 4096 before redaction. 16/16 direct local.

Muse 002 replacement fix (claim 8083938387 on hub #4918, per Muse 3
verdict 8079729759 and Muse 8 second-check 8079881830 at head
1b9fd634; supersedes PR #4784, rebased onto main 45aa89e1):
identity/request/allowed canonicalized once (NFC, strip, whitespace
collapsed); case/fullwidth/homoglyph identity variants are distinct
and refused, NFD matches NFC; reason canonicalized (controls and
zero-width removed, whitespace collapsed, NFC) before display and
correlation, so whitespace/control/NBSP/zero-width/NFD and
marker-shadow variants of one denial replay as exactly one audit
event; allowed_identities exact container capped at 1000, over-cap
or dict/generator/string fails closed; credential-shaped identity
never authorizes, credential-shaped request id never executes, and
credential-shaped substrings are redacted from all displayed fields
with or without a marker; marker bounded to 1024 chars and matched
through a case/fullwidth/combining-mark/Cyrillic-Greek-homoglyph
fold; UTP-124 test line moved out of the test-cortex Install step
into a standalone unfiltered line in the tier-1 step (venv python).
24/24 direct local (old head 18/24 on the same suite), probe 4/4.
States: implemented YES / tested PARTIAL / merged NO / deployed NO /
production-verified NO. No self-merge. — Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8084906824): segment/skeleton credential screen, secretary-1 accepted, shadow identity canonical, action KeyboardInterrupt typed failed. Tests 26/26 local. Replacement for #4943 head 9623aedfab7a1d6b9dfc41943f73c7695f586f3e, claim hub #4985 8103063528, base main 1a358511bd18.

— Muse 11
