# FU-X181 · Checking a gap in demo account access

This is an offline risk diagnostic for a previously reconciled, paused USDT demo
account. It cannot see fills or positions at the end of the gap. It sends no
orders and cannot release an entry pause. Keep **every input and report**
outside Git. A scenario is never a verified balance or a reason to trade.

Use the private snapshot format in stop_budget_audit.py. The collector needs
only two public epoch millisecond boundaries, no account file. Set START_MS
to the start of the UTC minute containing the prior sample. Set END_MS to a
subsequent fully closed boundary. The collector gets the complete fixed
30-contract market cohort. It never sends the list of positions to an API.

    umask 077
    python protection_gap.py collect "$START_MS" "$END_MS" "$PRIVATE/marks.gz"
    python protection_gap.py review "$PRIVATE/snapshot.json" "$PRIVATE/marks.gz" "$DIGEST"

Use the printed SHA-256 of the decompressed data for DIGEST. Store that
observation separately for replay. Up to fourteen days are supported with
at most 1,500 candles per request. The review uses no network. It fails on
missing candles, invalid stops, incomplete pause evidence, a changed digest,
an entry minute not containing the account mark, unsupported funding intervals,
payments outside the corresponding minute range or a snapshot overlapping a
minute boundary. Allow one unit of mark-price rounding at eight decimals.

Compare every original long with minute lows and every short with highs,
including equality. A touch in the first minute could precede the snapshot.
Any touch, including an ambiguous one, suppresses the scenario for the entire
portfolio. Treat the first touch as a time to inspect in the fill ledger.
A mark crossing alone cannot prove a stop executed. A clean range cannot
prove that protection remained active, or that positions were unchanged.

The hypothetical equity assumes unchanged inventory at the supplied entry
prices and original wallet plus subsequent eight-hour mark-based funding.
It excludes any new trades, account adjustments, and the fees and slippage
of a future unwind. Reconcile actual private receipts, fills, current inventory,
active exits and the wallet separately when access returns. The public
candles cannot replace any of those checks.
