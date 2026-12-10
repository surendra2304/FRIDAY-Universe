# UTP-034: provider admission is still separate from quota reporting

Isolated baseline against the reviewed Inference provider gateway and its real quota ledger. The gateway used a counted no-network synthetic adapter with a declared five-request daily cap. Other routing and configuration dependencies were fixture doubles; no provider key, quota or external network was used.

After four seeded attempts the ledger reported `warning`. The fifth synthetic request ran and changed the state to `exhausted`. The sixth request still reached the counted adapter and returned a response while the ledger remained exhausted. That is an observed admission gap, not evidence of any real provider limit or cost. No product code was changed for this baseline.

Next: enforce the applicable local cap before a provider attempt across the relevant execute and stream paths, with a concurrent last-slot test and replay/reset controls. Keep full/no-allowed-candidate and ordinary timeout distinguishable, and do not count a fallback or unseen provider usage as measured local capacity. The production provider and actual usage remain out of scope.
