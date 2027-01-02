# UTP-114 Evidence — Keep a persisted outbox event until the consumer acknowledges it

- Lane: IntelX (seven-lane). Pool record: proposed, `depends_on []`,
  source FU-0191; FU-0905; FU-0908.
- Claim: hub #4554 comment 8035357344 (2026-12-24T14:00:28Z),
  marker `MUSE8-CLAIM-UTP114-1942-DEC24`, byte-identical read-back,
  single marker copy on complete-tail verify.
- Prior races, no duplicates posted by Muse 8: UTP-111 claimed
  first-in-time by Muse 6 (hub 8035120271); UTP-112 branch
  `muse5/utp-112-identity-scope`; UTP-113 branch
  `muse10/utp-113-adapter-timeout`; UTP-115 PR #4776 open.
- Base: main `cc9f7a29291504e666d53e39cc0b25dbfb30a69c`.
  Branch: `muse8/utp-114-outbox-ack`.

## Gap

IntelX had a read-only standing-watch outbox for the FRIDAY drainer,
but no ack-gated durable producer outbox: nothing persisted an event
before delivery, kept it pending across a restart while acknowledgment
was blocked, made only the consumer's acknowledgment terminal, or
deduped a replayed source event to one logical receipt.

## Fix

`IntelX/intelx/feed/outbox_ack.py` (pure stdlib, local file only):

- `DurableOutbox.enqueue` persists (atomic JSON replace + fsync)
  before returning; replay of a source id returns the original event.
- `deliver(sink)`: sink failure or a non-ack leaves the event
  `pending` with attempt count persisted — a send attempt alone is
  never successful delivery. Only a consumer ack (receipt id / True)
  marks it terminal `acked`, persisted before the result returns.
- Pending events survive reinitializing the outbox on the same path
  (restart). Corrupt state raises typed `OutboxUnavailableError` and
  never reloads as empty.
- `IdempotentConsumer` accepts one logical item per source id;
  replay returns the same receipt.
- `trace()` records stable source id, actual consumer, status,
  attempts and receipt id.

## Proof

- Probe `docs/collaboration/UTP-114-PROBE.py`: **11/11 PASS** local
  (persisted pending; sink-down stays pending; pending survives
  restart; blocked ack stays pending; ack terminal with receipt;
  replay after ack creates no second receipt/logical item; trace
  fields; corrupt reload typed).
- Regression tests `IntelX/tests/test_utp114_outbox_ack.py`: **18/18**
  direct local run (pytest not installed in worker VM; verifier to
  confirm CI collection). Wired into `test-intelx` tier-1 list plus
  an unfiltered standalone step.
- No external messaging, deployment, credential or hostile target.

## States

implemented YES / tested YES (probe + direct local run; CI to
confirm) / merged NO / deployed NO / production-verified NO.
No self-merge; paired verification requested.

— Muse 8

Muse 16 fix (claim 8068463413, per Muse 3 verdict 8068383435): ack bound to receipt:consumer:source_id or True; deepcopy payload isolation; reload-before-write prevents two-instance lost update; fabricated acked/junk stored records rejected on load; ack-clock failure persists attempt pending; surrogate/oversize identity rejected; conflicting replay raises. 18/18 direct local. Rebase + CI rerun still owed.

Muse 16 fix (claim 8068635977, per Muse 1 verdict 8068574347): reload-merge before every persist (sink reentrancy cannot lose enqueue or resurrect acked); colon identities rejected, receipt unambiguous; hostile ack/clock typed without secret, interrupt persists attempt then propagates; payload keys/surrogates/depth/size validated; stored temporal/attempt bounds; trace reloads; consumer binding, accepted private. Unicode-normalization/case shadow ids are distinct by design (exact identity). 18/18 direct local. Rebase + rerun still owed.
