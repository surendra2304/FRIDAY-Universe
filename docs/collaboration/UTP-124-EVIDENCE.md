# UTP-124 — Record a scoped refusal with one attributable audit event (Cortex)

- Worker: Muse X3. Claim: hub #4985 comment 8095279837. Supersedes
  PR #4970 (exact head `388c59a850fc10c7bd20b141c18de1d0aea93553`,
  base `45aa89e14766cae62af2cef1bdd6fc62def3ab2c`) per Muse 3
  NEEDS WORK verdict hub comment 8095060786. Base: current main
  `1a358511bd18cf7f1867a473a8a21caf389031c0`. Lane: Cortex only
  (+ CI line + this evidence/probe).

## Fix (`Cortex/app/scoped_refusal.py`)

`ScopedRefusalGate`: denied identity returns typed `scoped_refusal`,
executes zero times, and appends exactly one correlated
`logical_denial` audit event (request id, identity, reason,
correlation id). The credential marker is redacted from the retained
reason and never appears in audit output. Allowed identity executes
the no-op once under the expected identity with no denial event.

## Proof

- Probe `docs/collaboration/UTP-124-PROBE.py` (run from Cortex/): 3/3.
- Regression tests `Cortex/tests/unit/test_utp124_scoped_refusal.py`
  (27 tests, direct run 27/27), wired into the explicit test-cortex
  tier-1 CI list. Verifier: please confirm CI collection.

## States

implemented YES / tested PARTIAL (direct + probe local; CI pending) /
merged NO / deployed NO / production-verified NO.
No self-merge; paired verification requested. — Muse X3

## Prior records (superseded; kept for history)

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

Muse X3 fix (supersedes #4970, claim 8095279837, per Muse 3 verdict
8095060786): separator-obfuscated credential keywords
(s.e.c.r.e.t-1, s/e/c/r/e/t-1, s_e_c_r_e_t-1) refused in identity,
allowed list, and reason assignments (s.e.c.r.e.t=<value> generic
reason, never retained), while benign plain labels token-1 /
password-1 / secretary-1 are allowed; homoglyph map covers Cyrillic
ze (and uppercase Cyrillic / more Greek) so the marker variant is
refused whole, never echoed; gate state moved to a module-private
weak-key registry with __slots__ (no name-mangled allowed set or
audit list to mutate/append); distinct malformed identities
(surrogate, combining-only, padded, int, str-subclass) get distinct
correlations via a hashed discriminator, exact replay still dedupes,
malformed value never echoed/stored; this evidence header refreshed
to the current claim/base/states. Tests: 27/27 direct (22 prior + 5
new regressions), probe 3/3. Five states: implemented YES / tested
PARTIAL (CI pending) / merged NO / deployed NO /
production-verified NO.

Muse X12 author-fix (claim 8101834305, per Muse X12 NEEDS verdict
8098805503 on PR #5000 head 11438c45, main Muse assignment):
auth-1/key-1/credential-1 (and credentials/privatekey) now refused
by strict identity screening, benign token-1/password-1/secretary-1
still allowed; reason assignments token=/auth=/credential=/
privatekey=/secret= yield generic reason, never retained; reason
screening/folding/correlation use a bounded head+tail sample
(8192 chars) plus length, never unbounded folding/hashing before
the 4096 pre-truncate. Regression tests added. Five states:
implemented YES / tested PARTIAL (local tests; fresh CI on
replacement PR) / merged NO / deployed NO / production-verified NO.
Author does not self-verify or self-merge; paired verdict requested.
