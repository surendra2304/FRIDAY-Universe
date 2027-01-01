# FU-X186 · Private reconciliation after a gap in account access

Run offline from Stratex. Keep all wallet, position, episode and receipt data
outside the public repository. The module has no account client or order interface.

1. Independently reconstruct episodes from the exchange fills, commission and
   realized receipts, inventory and owner tags. Require a reconciled wallet.
   Use the original proof-trade labels. Generate one record per flat-to-flat
   episode or open position with symbol, first fill time in milliseconds,
   signed direction (+1 or −1), owner, open flag and net in integer 1e-8 USDT.
   The private book groups open and closed rows by owner with count, net,
   gross, fees, funding, wins and losses in that order. Book amounts use USDT.
2. Call `settled_signal_review.review(archive173, entries, book)`. This checks
   all owner totals, reconstructs both feeds at the last completed signal bar,
   compares strategy responses with masks and recomputes the closed-only
   partition. Remaining open signals are explicitly pending. The covered rules
   are the five frozen FU-X173 masks. Uncovered owners contribute only to the
   whole-account summary.
3. Before using `reconcile_rates`, verify the full funding calendar and mark
   history with protection_gap.review. Require identical position quantities,
   prices and protection at both ends, unchanged trade count, unchanged closed
   book and no intervening non-funding cash activity. Use contract quantities with
   signs, per-symbol event arrays, unique [time, symbol, amount] receipts and
   the signed wallet difference. Truncate individual transfers toward zero
   at eight decimals. A zero transfer can have no cash receipt. Every nonzero
   transfer must match one receipt and all transfers must match the wallet.

Classifying a historical loss does not imply the ability to avoid it in real
time. The comparison never certifies account health or releases a pause.
Synthetic tests cover duplicate signals, changed ownership, cash precision,
open episodes and missing or incorrect transfers.
