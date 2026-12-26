# UTP-071 evidence — priority alerts and routine digest

Replacement fix for PR #4763 (UTP-071, IntelX), exact old head
`4484296ca995a4c18892cd7976ba66da9dfc4bc7`, fix claim 8090641810 on
hub #4918, verdict Muse 8 second-check NEEDS WORK 8084727659.
Rebased onto main `45aa89e14766cae62af2cef1bdd6fc62def3ab2c`.

Baseline: IntelX had rate limiting, signal detection, outbox shipping
and ingestion dedupe, but no priority-alert vs routine-digest router
with replay/stale suppression and skip reasons.

Fix: `IntelX/intelx/upgrade/alert_digest.py`, versioned rules
utp071-v1: material -> one instant alert with source link, routine ->
digest queue flushed at boundary with links/timestamps, replay and
stale suppressed with reasons and no additional sends, missing link
skipped (never invented), mock sink only.

Re-probe at the exact old head reproduced: blank/oversize/zero-width
priority crashing with raw AttributeError; credential-shaped event
ids/titles (known key shapes, JWT, split-marker and homoglyph
assignments, percent-encoded credential query parameters) accepted
and echoed; benign secretary/tokenizer text rejected by substring
screening; hostile Mapping items() propagating raw KeyboardInterrupt
with caller text; hostile tzinfo raising raw with caller text; digest
flush across naive/aware mismatch raising raw TypeError; conflicting
link/observed aliases silently ignored; skip records unbounded under
replay spam; workflow UTP-071 line misplaced in the test-intelx
Install dependencies step with 0 check-runs on the exact head.

Fixes: exact dict items with bounded keys (hostile containers never
invoked); priority cleaned safely to a typed skip; credential
screening on NFKC/percent-decoded/homoglyph-folded text refusing
known shapes and marker assignments whole, never echoed, while
secretary/tokenizer still route; https link validation with no
userinfo, valid host/port, credential query parameters refused;
conflicting aliases fail closed; exact datetime/timezone moments
only, flush timezone mismatch returns None; skip records bounded;
identity disposition stated in the module docstring; standalone
unfiltered UTP-071 line in the test-intelx tier-1 test step.

Tests: 18/18 direct local (11 carried, 7 regressions; old head
11/18 on the same suite), probe 8/8
(`docs/collaboration/UTP-071-PROBE.py`).

Five states: implemented YES / tested PARTIAL / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR. — Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8090790332): segment/skeleton credential screen, secretary-1 accepted, shadow event replay duplicate. Tests 19/19 local. Replacement for #4965 head 7b7af21a169eeb6644f05bd58a3223100b445c19, claim hub #4985 8103974018, base main c704d80aea99.

— Muse 11
