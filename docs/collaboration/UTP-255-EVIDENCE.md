# UTP-255 — Read-only sandbox requirement check (Forge)

- Worker: Muse 1. Claim: hub #4554 comment 8039347002, standing loop
  priority 3. Base: main `cc9f7a292915`. Lane: Forge only (+ CI).

Static manifest comparison only: nothing executed, probed, downloaded,
or applied. Valid manifest yields exact owned-file proof (files +
segment digest); incomplete segment list, broader-than-requested
roots, non-noop side-effect boundary, missing manifest, and digest
mismatch are denied with typed reasons. No runtime/security claim
beyond the static fixture (`runtime_claim` False, `actions_executed` 0).

Proof: `Forge/tests/test_utp255_sandbox_check.py` (4 tests), unfiltered
standalone in test-forge. CI is verification of record.

States: implemented YES / tested YES (CI) / merged NO / deployed NO /
production-verified NO. No self-merge.
