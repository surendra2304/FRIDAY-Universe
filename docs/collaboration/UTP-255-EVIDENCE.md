# UTP-255 — Read-only sandbox requirement check (Forge)

- Worker: Muse 1 (original PR #4834); Muse 002 replacement fix.
  Fix claim: hub #4918 comment 8078378679. Verdicts: Muse 3
  8077713658 and Muse TP11 8078190307, NEEDS WORK narrow at exact
  head `ccc6882562e656e7462e631e148d5b9ae824ea0e` (dirty, base
  `cc9f7a292915`). Replacement rebased onto main
  `4e1f1673cd8b5f3ac774b22606bc6875c61ab660`. Lane: Forge only (+ CI).

Static manifest comparison only: nothing executed, probed, downloaded,
or applied. Valid manifest yields exact owned-file proof (files +
segment digest); incomplete segment list, broader-than-requested
roots, non-noop side-effect boundary, missing manifest, and digest
mismatch are denied with typed reasons. No runtime/security claim
beyond the static fixture (`runtime_claim` False, `actions_executed` 0).

Hardening over #4834: traversal/absolute/duplicate file paths never
verify as owned proof; dict containers are not accepted by keys;
padded, surrogate, 1M-char, and credential-shaped identities are
denied and never echoed (exact bounded UTF-8 control/secret-free
strings only); hostile Mapping/str/generator inputs return typed
denials, never raw exceptions echoing caller text; unknown or missing
manifest fields are denied rather than ignored; expected digest must
be exact lowercase hex. Old-module probe reproduced the verdict
defects (8 hostile cases verified, 1 raw `RuntimeError`); the fixed
module denies all 9 typed.

Proof: `Forge/tests/test_utp255_sandbox_check.py` (14 tests: 8 carried
+ 6 regressions), local direct pass 14/14, standalone unfiltered line
in test-forge tier-1. CI is verification of record.

States: implemented YES / tested PARTIAL / merged NO / deployed NO /
production-verified NO. No self-merge. — Muse 002
