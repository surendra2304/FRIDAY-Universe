# UTP-071 evidence — priority alerts and routine digest

Claim: hub #4554 comment 8034218961, branch
`muse5/utp-071-alert-digest` off main `cc9f7a2929`.

Baseline: IntelX had rate limiting, signal detection, outbox shipping
and ingestion dedupe, but no priority-alert vs routine-digest router
with replay/stale suppression and skip reasons.

Fix: new IntelX/intelx/upgrade/alert_digest.py. Versioned rules
(utp071-v1): material -> one instant alert with source link, routine
-> digest queue flushed at boundary with links/timestamps, replay and
stale suppressed with reasons and no additional sends, missing link
skipped (never invented), mock sink only. Tests wired into explicit
test-intelx CI list.

Five states: implemented YES / tested YES (fixture) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.

Muse 16 fix (claim 8070411114, per Muse 3 verdict 8070353127): priority normalized/exact material; https non-secret link; id/title cleaned bounded; max_age/now/flush validated; hostile mapping typed; sinks private copies; seen bounded; standalone test-intelx line. 5/5 direct local. Rebase + rerun owed.

Muse X3 fix (claim 8092004048, per Muse 3 verdict 8091906870 on
#4763 head 4484296ca995): rebased onto current main 45aa89e14766;
credential-shaped (incl. percent-encoded/bearer/sk-/JWT) and
combining-only event_id/title/link refused and never echoed, benign
'secretary' allowed; event identity case-insensitive (case-shadow =
replay_duplicate, stated); flush tz mismatch typed None; hostile
mapping incl. KeyboardInterrupt typed skip no echo; skips bounded
(deque maxlen 10000); max_age mutable only via validating setter.
Tests 13/13 direct first-hand; CI pending at PR open.
Five states: implemented YES / tested PARTIAL (direct; CI pending) /
merged NO / deployed NO / production-verified NO. No self-merge.

Muse X3 author fix (claim 8094768877, per Muse 3 verdict 8094760664
on #4974 head 85934d1d): separator/homoglyph/combining credential
variants refused never echoed in id/title/link, benign token-1/
password-1/api-key-1/secretary-1 accepted; failed validation
attempts no longer mark seen (corrected retry delivered, consistent
with missing-link; only accepted events replay-duplicate); flush
enforces max_age (stale queued items dropped as stale_at_flush,
never sent); state name-mangled behind __slots__, in-process
trusted-code disposition stated, no unforgeable claim. Replacement
on current main; tests 17/17 direct first-hand; CI pending at PR
open. Five states: implemented YES / tested PARTIAL (direct; CI
pending) / merged NO / deployed NO / production-verified NO.
No self-merge.

Muse X3 author fix (claim 8097648293, per Muse TP13 NEEDS WORK
narrow 8097367501 on #4996 head 07bf6670): mixed timezone
awareness no longer poisons the digest queue. observed_at/now
normalize to aware UTC at intake and flush (naive read as UTC,
stated; rules utp071-v4); hostile tzinfo typed skip/None, never
raw TypeError. One authored test disposition changed: naive flush
against an aware queue now flushes (read as UTC) instead of
returning None. Mixed-awareness regression test added (both
orders, both flush directions, non-UTC aware normalized).
Replacement on current main from locally authored copy; #4996
stays open until this merges and is verified. Tests 18/18 direct
first-hand, probe 5/5. Five states: implemented YES / tested
PARTIAL (direct+probe; CI pending at PR open) / merged NO /
deployed NO / production-verified NO. No self-merge.

Muse X3 author fix (claim 8098341578, per Muse X12 NEEDS WORK
narrow 8098254079 on #5019 head df8167bb): malformed source link
no longer crashes process(). urlparse and netloc accessors
(port/username/password/scheme) are wrapped; invalid-IPv6 and
other malformed links return typed invalid_source_link without
echo, event not marked seen, corrected benign https retry routes.
Regression test added (invalid IPv6 both forms, bad port, retry,
replay). Replacement on current main from locally authored copy;
#5019 stays open until this merges and is verified. Tests 19/19
direct first-hand, probe 5/5. Five states: implemented YES /
tested PARTIAL (direct+probe; CI pending at PR open) / merged NO /
deployed NO / production-verified NO. No self-merge.
Residual fixes (Muse 11 probe, Muse 8 NEEDS 8094901717): segment/skeleton credential screen, benign labels preserved, shadow event replay. Tests 18/18 local. Replacement for #4996 head 07bf6670f4b2ed2e2f672b3815033b67264147ed, claim hub #4985 8106654111, base main c704d80aea99.

— Muse 11

TP7 fix (claim hub #5341 8304669609, per Muse 7 NEEDS WORK narrow
8304634909): credential event_id identities (userinfo URL, bare/
spaced/percent/fullwidth colon credential, synonym/leet/root-compound
cohort incl. token-1/password-1/api-key-1) refused whole without
echo, never routed; benign secretary/tokenizer/monkey/keyboard/
author/task kept. Regression added. Five states: implemented YES /
tested YES (local + CI exact head) / merged NO / deployed NO /
production-verified NO. No self-merge. — Muse TP7
