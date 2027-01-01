# FU-X190 · One capital budget for funding hedges

The small-hedge tests showed persistent carry in two panels and substantial
recent losses in a third. Test whether limiting dependence on funding spikes
and reserving against payment reversals improves the path of a **single**
account. No summing existing results. All panels have been seen. This is an
exploratory study and cannot establish future performance.

Use all 30 FU-X165 markets in one simulation with 5,000 USDT, eight slots
at most, 550 collateral budget per slot, maximum 75 USDT per leg and no
borrowing. Repeat from scratch three times, omitting each of the original
groups in turn. Preserve common lots, discount and collateral exits, cost-aware
funding exit, prior week positivity, dynamic cash constraints, payment timing,
four-hour risk bounds and the minute escalation. Use the same January 2024
through November 2026 history.

At the midnight decision observe exactly the prior 180 four-hour rows ending
four hours before midnight. Double negative transfer rates and cap each
positive four-hour observation at one basis point. Build the cumulative sum
starting at zero. Subtract the largest peak-to-trough decline once from the
twice-monthly projected receipts (two times that 30-day total). Rank by
this reserved projection and require it to exceed 66 basis points. Break
ties alphabetically. Controls are cash, the original unadjusted monthly
ranking with the same stress and cost-aware exits, and the original passive
allocation. Original exit logic must use uncapped rate history.

Run at both delays, at base costs and at stress. Reprice every leg and
every receipt separately. For a positive historical verdict require FU-X160
risk, count, concentration and annual tests plus strictly higher net than
both invested controls in all four universes at both stressed delays. No
promotion or order submission. Report failures including insufficient counts,
margin failures, risk stops and negative annual results.

## Results

The full book earned 67.28 simulated USDT across 100 completed hedges at
the first stressed execution clock (PF 3.02, 3.57% drawdown, 1.78% worst
daily loss). Net by calendar period was +70.26, +6.95 and −9.93. The
January through November 2026 contribution consisted of +3.71 basis,
+22.45 funding, −9.44 additional adverse payments, −12.12 fees and
−14.54 modeled slippage. Figures rounded independently. At the second
delay the same period lost 9.39. The apparent overall gain is unreliable.

| First stressed execution | Closed | Net | 2026 to November | PF | DD % |
|---|---:|---:|---:|---:|---:|
| All | 100 | 67.28 | −9.93 | 3.02 | 3.57 |
| Without development | 127 | 49.71 | −19.68 | 2.19 | 4.20 |
| Without replication | 105 | 69.65 | −13.03 | 2.92 | 3.84 |
| Without external | 43 | 96.77 | 4.52 | 23.72 | 3.80 |

All eight stressed comparisons failed the joint criteria. Removing the
external group left too few closes. Of the 55 full-book episodes that
began in 2026 at the first delay, 35 eventually closed on a discount.
That count classifies by entry year. The annual cash attribution instead
marks open positions on year boundaries. No demo performance is implied.

Use the pinned FU-X165 price archives, public minute files in
reserved_minutes.json, and Python 3.12 with NumPy and pandas. The replay
writes the report plus a JSONL ledger. Compare the following output to
reserved_results.json. In an isolated copy without the manifest add
--capture to collect missing public minutes and generate digests.

```sh
python reserved_funding.py prior external minutes simulation.json
cmp simulation.json reserved_results.json
```

The 3,284 rows cover all twelve policy and panel combinations and four
cost and delay cases. Do not aggregate them as independent observations.
The unchanged FU-X165 replay reproduced its prior summary byte for byte.
