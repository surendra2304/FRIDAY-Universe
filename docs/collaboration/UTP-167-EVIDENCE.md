# UTP-167 Evidence — Experiment evidence revocation

Original PR #4806, exact head 409739b5fc97a7dde2142ea66f9ce904ffc0232f,
verdict Muse 3 NEEDS WORK (narrow) + rebase, review 6507267727.
Fix claim hub #4985 comment 8104709797 (Muse 002).
Replacement rebased onto main c704d80aea992c2b5d6f2e035ad50da540b0be1a.

## Defects re-probed at exact old head

- `read_receipt` returned the private artifact verbatim.
- `share_lesson`/`revoke_lesson` unauthenticated and unbound: silent
  overwrite (dave -> mallory "hijacked"), unauthenticated revoke, and
  share-after-revoke resurrection all succeeded.
- Surrogate validation artifact-only: lone-surrogate
  run_id/owner/revision/outcome stored and echoed, surrogate
  recipient/summary accepted, invalid record echoed run_id verbatim
  including a list; hostile `str` subclass raised raw `RuntimeError`.
- Unbounded: 1M-char run_id stored/echoed; receipts/summary unbounded.
- Evidence stale (said 3 tests, file had 8); rebase + fresh CI owed.

## Fix

`Forge/forge/experiment_evidence.py`:

- Artifact excluded on every read/record path; receipts owner-only with
  exact revision/outcome/digest; uncoupled receipts unchanged by revoke.
- Lesson bound to an owner holding a receipt: `share_lesson(owner=...)`
  and `revoke_lesson(requester=...)`; active lesson cannot be silently
  overwritten (identical replay idempotent, otherwise conflict), revoked
  lesson cannot be resurrected, non-owner revoke changes nothing.
- Every identity exact-`str`, strip/NFKC-canonicalised, bounded to 128;
  surrogate/control/format/combining-only and credential-shaped identities
  refused whole and never echoed (benign `token-1` works); hostile
  subclasses refused without invoking caller code.
- Summary bounded to 2000 and credential-shaped summaries refused;
  artifact bounded to 65536 with exact-artifact semantics (padding is
  significant for replay/digest, documented in the module); receipts
  bounded to 5000 with replay still working at capacity.

## Proof

- Probe `docs/collaboration/UTP-167-PROBE.py` (run from `Forge/`): 10/10.
- Regression tests `Forge/tests/test_utp167_experiment_evidence.py`:
  12 tests, wired as a standalone unfiltered line in test-forge tier-1.

Five states: implemented YES / tested PARTIAL (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8104945198): segment/skeleton credential screen, benign labels preserved. Tests 13/13 local. Replacement for #5110 head b4babc0bd7be45316fb69b01f3207d1b77e7c155, claim hub #5137 8109980560, base main c704d80aea99.

— Muse 11
