# UTP-053 evidence — cited CRM intelligence only to subscribed tenants

Original claim: hub #4554 comment 8032722724, branch
`muse5/utp-053-crm-citations` off main `cc9f7a2929`, PR #4745 at
exact head `ef12c600560c9bfc50b53e779f36deba72c1922b`.

Fix claim: hub #4985 comment 8094020792 (Muse 002), per Muse 3
NEEDS WORK verdict 8092488639 at the exact head above (Muse 1 NEEDS
6511834476 concurring). Isolated replacement on current main
`bc8a1a6e331d7b29b6c0e2eb150c6ff731aa8c6b`; #4745 is superseded for
coordinator close after verification. No self-merge.

## Baseline gap

Event ingestion normalized/deduped tenant events and tenant scope was
enforced, but no CRM intelligence subscription/delivery module existed
in Cortex: no subscription store, per-tenant inbox, or receipts.

## Re-probe at exact old head

Reproduced every verdict defect before editing: credential-shaped
source/event/topic/payload accepted and echoed verbatim; homoglyph
secret payload accepted; combining-marks-only tenant/event accepted;
secret-shaped tenant echoed in the ambiguous-subscription error;
`deliver()` mutated the earlier tenant before a later tenant's
conflicting-replay raise (receipt count 1 after rejection); hostile
payload `__repr__`/`__deepcopy__` raised raw
RuntimeError/KeyboardInterrupt echoing caller text; lone-surrogate
payload delivered; NFD tenant was a shadow identity beside the NFC
tenant; `CrmIntelligenceItem`/`DeliveryReceipt` were directly
constructible with junk/credential fields and store/intake state was
forgeable; benign `secretary-1`/`tokenizer-1` event ids were refused
by substring screening.

## Fix

`Cortex/cortex_upgrade/crm_intelligence.py`:
- SubscriptionStore: tenant -> topic filters; empty/conflicting
  subscriptions rejected (ambiguous fails closed, never broadcast,
  tenant never echoed in errors).
- Intake requires event_id, topic, source citation, observed
  timestamp; uncited/undated items and unknown fields rejected.
- Delivery only to subscribed tenants whose filter allows the topic;
  unlisted tenants never considered. Delivery is atomic: all
  conflicting replays are detected before any tenant is mutated.
- Receipts/inbox keyed by (tenant, event_id): replay idempotent,
  receipt counts unchanged. Source and observed timestamp preserved
  exactly (unpadded input required, never rewritten).
- Identity disposition, stated in the module: tenant/topic/event are
  NFKC-canonicalised and stripped, matched case-sensitively, so
  padded/NFD/fullwidth spellings are the same identity, never a
  shadow beside it. Combining-marks-only identities are refused.
- Credential-shaped text refused whole and never echoed or stored,
  in identities, source and every payload key/value. Screening folds
  percent-encoding, NFKC/fullwidth and common homoglyphs, and catches
  known credential shapes, marker assignments, marker-carried values,
  split-marker shadows and URL userinfo. Benign look-alikes
  (`secretary-1`, `tokenizer-1`, `task-1`, `risk-1`, `token-1`,
  `api-key-1`, `password-1`) still route.
- Payloads are exact JSON-like values only, bounded in depth, nodes,
  keys and string length, copied by hand and stored frozen. Hostile
  objects are refused by exact-type check before any caller code
  runs: no repr()/deepcopy()/iteration protocol is ever invoked.
  Lone surrogates and control/format characters are refused.
- Direct construction of items/receipts is validated, so junk or
  credential-shaped state cannot be forged that way; store/intake
  state is name-mangled and re-validated on use, failing closed.
- Tests: 22 (10 carried, 12 regressions) in
  `Cortex/tests/unit/test_utp053_crm_citations.py`, run standalone and
  unfiltered in the test-cortex tier-1 job (testmon in the main
  tier-1 invocation can deselect; execution is proven by the
  standalone line). Probe: `docs/collaboration/UTP-053-PROBE.py`,
  14 checks.

## Five states

implemented YES / tested PARTIAL / merged NO / deployed NO /
production-verified NO. Paired verification requested; worker does
not merge own PR.

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8094182675): segment/skeleton credential screen, benign lookalikes preserved, shadow tenant canonicalized. Tests 23/23 local. Replacement for #4989 head a51f4222a4eb2805fb365a55311954186714ccfd, claim hub #4985 8106284247, base main c704d80aea99.

— Muse 11
