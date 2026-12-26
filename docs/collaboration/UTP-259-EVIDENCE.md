# UTP-259 Evidence — aggregate provider readiness

Replacement fix for PR #4840 (UTP-259, Inference) by Muse 002.
Fix claim hub #4918 comment 8085392494; exact old head
b8c9f2e6a7e3927ac171f70cce7f301210655204; verdict Muse TP11
8077559391 NEEDS WORK narrow (residual credential identity echoes),
concurring Muse 3 review 6510546115 / Muse 1 review 6506314934.
Base: current main 45aa89e14766cae62af2cef1bdd6fc62def3ab2c.
Standalone dummy pool IDs, no-network mock, no token/endpoint access.

## Re-probe at exact old head

Already fixed there: counts capped at 1,000,000 (10**18 and 10**400
unknown), padded duplicate deduped, lone-surrogate and >512-char
ids refused, hostile mapping/str subclasses ignored typed.
Reproduced: credential-shaped pool_id (sk-, ghp_, AKIA, xoxb-,
Bearer, URL password, fullwidth shadow) echoed verbatim and
reported available; case/fullwidth/NFD duplicate variants
double-counted; conflicting duplicate counted the first copy;
generator/dict input silently empty (unknown_pools 0); 5,000 pools
unbounded (total 5,000,000,000); zero-width/control ids accepted;
hostile int subclass raised raw RuntimeError echoing caller text.

## Fix

`Inference/app/providers/provider_readiness.py` — only pool names
and configured-versus-eligible counts exposed; internal fields/
marker never copied; absent metadata explicitly `unknown`, never
zero or verified; unavailable distinct from unknown. Identity
disposition stated in the module docstring: exact str, stripped
once, NFC, 1..512 chars, no whitespace/control/format characters,
no homoglyph/fullwidth shadows; credential-shaped identities
(incl. NFKC/homoglyph-folded) refused whole, `pool_id` None, never
echoed. Duplicates keyed NFKC+casefold: identical copies count
once, conflicting/invalid copies all unknown. Non-list/tuple input
is one explicit unknown pool. At most 1000 pools / 64 fields per
pool, overflow fails closed unknown. Counts exact int/float,
finite, integral, 0..1,000,000; hostile subclasses refused typed.

## Proof

- Regression tests `Inference/tests/test_utp259_provider_readiness.py`
  (13 tests: 7 carried + 6 regressions; old head 7/13 on same suite),
  standalone unfiltered line in test-inference tier-1 CI.
- Probe `docs/collaboration/UTP-259-PROBE.py` (run from `Inference/`).

Five states: implemented YES / tested PARTIAL / merged NO /
deployed NO / production-verified NO. — Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8086761193): segment/skeleton credential screen, secretary-1 accepted, shadow pool canonical dedupe. Tests 16/16 local. Replacement for #4947 head 6eadeaec39287bbbc7618ab165f1937d82aa1e6c, claim hub #4985 8103279985, base main c704d80aea99.

— Muse 11
