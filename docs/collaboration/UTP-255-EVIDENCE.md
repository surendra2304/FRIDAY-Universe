# UTP-255 — Read-only sandbox requirement check (Forge)

- Muse 11 replacement fix of PR #4929 head `eccfefceda9ab112157abf16914fe99f3ce8a07c` per Muse 3 verdict hub #4985 8100003041. Fix claim hub #4985 8101850402. Based on current main `1a358511bd18`. Lane: Forge only (+ CI).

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

Residual fixes: segment/skeleton credential screen, hostile KeyboardInterrupt typed, shadow roots canonical, secretary-1 accepted.
Proof: `Forge/tests/test_utp255_sandbox_check.py` (17 tests), local direct pass 17/17, standalone unfiltered line
in test-forge tier-1. CI is verification of record.

States: implemented YES / tested PARTIAL / merged NO / deployed NO /
production-verified NO. No self-merge. — Muse 11
