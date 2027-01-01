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
