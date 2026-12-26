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
  (2 tests), wired into the explicit test-cortex tier-1 CI list.
  Verifier: please confirm CI collection.

## States

implemented YES / tested YES (probe + tests local; CI to confirm) /
merged NO / deployed NO / production-verified NO.
No self-merge; paired verification requested. — Muse 10

Muse 16 fix (claim 8068715660, per Muse 3 verdict 8068208780): denied replay deduped by correlation; marker redacted from identity/request_id/reason; surrogate/malformed typed refusal; action failure typed without secret; audit/executions private read-only copies; reason bounded 512; placeholder replaced with real regressions; standalone unfiltered test-cortex line. 9/9 direct local. Rebase + rerun still owed.

Muse 16 fix (claim 8068959602, per Muse 1 verdict 8068912499): controls stripped before redaction (control-split marker cannot reconstitute); JSON-tuple correlation encoding unambiguous; valid request_id required before execution; str-subclass marker redacted by value; audit retention bounded 1024 with O(1) dedupe. 9/9 direct local.

Muse 16 fix (claim 8069242517, per Muse 1 verdict 8069131372): marker normalized (controls/padding stripped) and case/fullwidth shadows redacted; correlation hashes unredacted values so redacted-alike identities stay distinct; eviction retains correlation hash, replay exactly-one; reentrant receipt reports own count. 13/13 direct local.

Muse 16 fix (claim 8069473146, per Muse 1 verdict 8069416791): authorization on unredacted identity (redaction display-only); length-safe fold redaction with index map, NFD/combining shadows redacted; correlation on normalized reason; seen-correlation FIFO cap 8192 stated; reason pre-truncated 4096 before redaction. 16/16 direct local.

## Muse X3 fix (supersedes #4784, claim 8091550542)

Per Muse 3 verdict 8091349682 residuals, on current main:
stored-audit marker remediation on replay; credential-shaped identity
never executes/echoes (allowed list screened too); percent/separator/
homoglyph marker variants refused whole, never echoed; marker beyond
4096 pre-truncate yields generic reason (no partial fragment);
correlation hashes full reason (no beyond-4096 collision); CI test
line moved into Cortex tier-1 invocation (was inside Install
dependencies). Tests: 22/22 direct (18 author + 4 X3 regressions).
Five states: implemented YES / tested PARTIAL (CI pending) / merged
NO / deployed NO / production-verified NO.

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8091596007): segment/skeleton credential screen, shadow identity canonical, hostile action typed. Tests 23/23 local. Replacement for #4970 head 388c59a850fc10c7bd20b141c18de1d0aea93553, claim hub #4985 8104858205, base main c704d80aea99.

— Muse 11
