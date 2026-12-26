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

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8092314209): segment/skeleton credential screen, secretary-1 accepted, shadow event replay-duplicate. Tests 15/15 local. Replacement for #4974 head 85934d1d5d29d5814bb401ca7462e21d7f4a350a, claim hub #4985 8105069938, base main c704d80aea99.

— Muse 11
