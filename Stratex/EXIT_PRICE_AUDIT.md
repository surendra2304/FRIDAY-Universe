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

The private recheck matched both new closes to earlier protective orders
and venue fills. The closing gap plus commission exceeded the 20 bp test
assumption in part of the sample. The optimistic adjustment left the
overall closed strategy result negative. This is evidence to test harsher
costs and evaluate entry rules separately. It does not establish a future
spread or a cash limit.

Use summarize with reconciled records and compact execution rows in this
order — symbol, stop indicator, signed closing direction (buy is +1),
trigger milliseconds, time to final fill in milliseconds, trigger price,
absolute size, sum of fill price times size, closing commission, and fill
count. The caller must first match actual exchange order identifiers.
The separate changes check is restricted to a paused interval with
unchanged surviving positions and one fill per newly closed position.
The tests use only synthetic inputs.
