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
