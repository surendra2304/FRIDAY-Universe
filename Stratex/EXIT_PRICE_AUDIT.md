# FU-X194 · Are trigger-based exit simulations understating execution costs?

Analyze only completed demo orders whose venue-generated order identifier
links to the actual trades on the same symbol. Require a finished closing
mark-trigger order, verified side, total quantity and fee currency. Retain
the fill quantity weighted price, latest fill time, exit fee and trigger.
For a buy, adverse cash equals filled quote less trigger times quantity.
Reverse the sign for sells. A positive gap costs money. Include favorable
gaps and report costs above the 20 bp stress assumption by order type.

Pair each row to an independently reconciled closed episode by exact symbol,
opposing side and last fill millisecond. Reject duplicate matches, unknown
amounts and time inconsistencies. Report coverage and keep any unmatched
episodes visible. Compare actual strategy outcomes with an optimistic
diagnostic that removes every adverse gap and every matched closing fee
while retaining favorable gaps. Never infer that such prices were available.

For new closes separately compare the preceding snapshot and first ledger
afterward. Require unchanged retained quantities, a single full close per
departed symbol, a matching previous target or stop, matching completed
venue order, and exact wallet, commission and funding movements. Account
records, symbols traded and cash values stay private. No order changes.
