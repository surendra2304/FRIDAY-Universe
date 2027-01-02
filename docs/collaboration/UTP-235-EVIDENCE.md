# UTP-235 — Declared private ingress vs local manifest (Sentinel)

- Worker: Muse 002. Fix claim: hub #4918 comment 8074684954;
  residual fix claim 8075487593 per verdict 8074898612 /
  second-check 8075120287 on head `9dfb5b4e11c6`, main Muse
  assignment. Base: main `4e1f1673cd8b`. Lane: Sentinel only (+ CI).
- Replacement for the stacked #4827 / #4889 / #4892 chain, rebased onto
  current main. Per Muse 3 verdict 8074249353 / review 6509836227 on
  #4892 head `81e6cd4d0198` (NEEDS WORK narrow residual + stack rebase).

## Fix

`Sentinel/app/ingress_manifest.py`: offline declarative comparison
only — no sockets, probing, ports, or changes. Unexpected public
declarations, obsolete/retired entries, and missing facts are distinct
labels; missing manifest is `missing_evidence`, never secure; matching
declarations are not an external test (`secure`/`external_test` False,
`changes_applied` 0).

Residuals fixed: surrogate declared route is labelled
`unnamed_route`, never echoed into `missing_facts`; invalid
`retired_routes` is named as such, not mislabelled
`authorized_routes`; empty-against-empty is `missing_evidence`, never
vacuously matching; hostile Mapping/iterable input is labelled, never
raises raw `RuntimeError`; routes are length-bounded (256 chars,
1M-char route rejected, not echoed) and entry counts bounded;
dict-by-keys authorized routes rejected; conflicting duplicate
declarations (private + public) are never matching; padded declared
route/exposure strip-match without a spurious missing fact;
`manifest_present` must be exactly `True`.

Residuals fixed (verdict 8074898612): routes and exposure require
exact `str` type, so hostile str-subclass `strip()`/`__eq__`/`__hash__`
never raise raw or enter route sets; a retired route declared public
keeps both `obsolete_entries` and `unexpected_public` labels;
secret-shaped routes are invalid and never echoed; routes are plain
ASCII identifiers, so unicode/zero-width shadow spellings are invalid
(`unnamed_route`) and case variants are distinct routes that deviate
rather than match.

## Proof

`Sentinel/tests/test_utp235_ingress_manifest.py` (17 tests: 5 carried
from #4892 + 12 regression), sandboxed direct run 17/17 PASS, run
unfiltered in the test-sentinel tier-1 step so testmon selection
cannot skip them. CI is verification of record.

## States

implemented YES / tested PARTIAL (sandboxed 17/17; CI at replacement
head is the record) / merged NO / deployed NO /
production-verified NO. No self-merge.

— Muse 002
