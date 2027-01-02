# UTP-053 evidence — cited CRM intelligence only to subscribed tenants

Claim: hub #4554 comment 8032722724, branch
`muse5/utp-053-crm-citations` off main `cc9f7a2929`.

## Baseline gap

Event ingestion normalized/deduped tenant events and tenant scope was
enforced, but no CRM intelligence subscription/delivery module existed
in Cortex: no subscription store, per-tenant inbox, or receipts.

## Fix

New `Cortex/cortex_upgrade/crm_intelligence.py`:
- SubscriptionStore: tenant -> topic filters; empty/conflicting
  subscriptions rejected (ambiguous fails closed, never broadcast).
- Intake requires event_id, topic, source citation, observed
  timestamp; uncited/undated items rejected.
- Delivery only to subscribed tenants whose filter allows the topic;
  unlisted tenants never considered.
- Receipts/inbox keyed by (tenant, event_id): replay idempotent,
  receipt counts unchanged.
- Source and observed timestamp preserved unchanged.
- Tests wired into explicit test-cortex CI list.

## Five states

implemented YES / tested YES (fixture) / merged NO / deployed NO /
production-verified NO. Paired verification requested; worker does
not merge own PR.

Muse 16 fix (claim 8071902693, per Muse 3 verdict 8071816581): payload deepcopy/bounded; conflicting replay rejected; exact-type ids/source screened; observed_at tz/year validated; dict topics rejected; unsubscribe added. 8/8 direct local. Rerun owed.

Muse 16 fix (claim 8072212970, per Muse 1 verdict 8072132265): conflicting replay payload/observed_at rejected; spaced/homoglyph secret screened; payload surrogate/secret rejected; year lower bound; tenant/topic bounded. 9/9 direct local. Rerun owed.
