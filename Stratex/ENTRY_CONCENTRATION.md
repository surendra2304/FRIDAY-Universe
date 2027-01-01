# FU-X187 · Did simultaneous entries magnify losses?

Freeze four replays against the same private, independently reconciled ledger.
Use every strategy episode including open positions, excluding only the two
labeled exchange proofs. Baseline retains all original trades. Second, allow
only the first accepted episode in each four-hour UTC entry bar. Third, keep
at most three active episodes. Fourth, enforce both limits. Process in actual
first-fill order. Reject ambiguous timestamps. Count a position as active until
its recorded exit is strictly in the past. Never use a later exit, return, or
whether it is still open to decide an admission. Reuse no skipped trades.
Do not infer signals or extra capacity beyond the original entry stream.

For each case report accepted, skipped, outstanding, peak concurrency, settled
net, realized profit factor and end-of-snapshot total with the original marked
value of the remaining positions. Split the uncapped ledger by first versus
subsequent entries within a bar. Reconcile both partitions and every open
mark. Compare net per closed episode, not just lower losses from taking fewer
trades. Also remove the two biggest closed winners. A profitable candidate
requires positive settled and marked net, profit factor at least 1.2, at
least 100 closed trades, and positive settled net without the two best.
This replay alone cannot qualify any rule for trading. It preserves historical
exits and costs but cannot reproduce feedback from capacity, risk halts or
fill quality. It is not a chronological drawdown or execution simulator.

## Offline checks

Call `entry_concentration.review(entries, book, snapshot)` using the private
settled signal review schema. Each episode also needs its exit time in ms
or null if outstanding. Include exchange-reported unrealized profit per
symbol under floating_by_symbol in the stop budget snapshot. Require the sum
of the reported amounts to match account floating P&L exactly. The independent
quantity and entry-price calculation is only a cross-check because the venue
rounds individual mark prices. The private inputs and results stay out of Git.
All amounts in the result except profit factor and counts use units of 1e-8 USDT.
The minus_two diagnostic removes up to two positive outcomes only.
