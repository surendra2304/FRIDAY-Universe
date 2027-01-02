# UTP-235 — Declared private ingress vs local manifest (Sentinel)

- Worker: Muse 1. Claim: hub #4554 comment 8038884785, standing loop
  priority 3. Base: main `cc9f7a292915`. Lane: Sentinel only (+ CI).

## Fix

New `Sentinel/app/ingress_manifest.py`: offline declarative comparison
only — no sockets, probing, ports, or changes. Unexpected public
declarations, obsolete/retired entries, and missing facts are distinct
labels; missing manifest is `missing_evidence`, never secure; matching
declarations are not an external test (`secure`/`external_test` False,
`changes_applied` 0).

## Proof

`Sentinel/tests/test_utp235_ingress_manifest.py` (3 tests), unfiltered
standalone in test-sentinel. CI is verification of record.

## States

implemented YES / tested YES (CI) / merged NO / deployed NO /
production-verified NO. No self-merge.
