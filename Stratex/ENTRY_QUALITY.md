# FU-X117 · Entry timing and turnover

Prespecified historical tests. The FU-X115/116 selector lost on both long and short reversion trades in the second panel during 2026. Momentum lost most of its gross return to turnover. Keep both previous panels for diagnosis. Freeze XLM, VET, FIL, ALGO, SAND, ICP, INJ and HBAR as the new panel, in simulation units of 1, 1, 0.1, 1, 1, 0.01, 0.1 and 1. These are new to the family study, not necessarily new to the account. Use the same monthly decisions, 2025 through November 2026, 72-hour rounds, 4h lag, gaps, funding and cost stress as FU-X115. No orders or retuning.

1. For selected reversion trades only, require the last fully available 4h close to have moved in the direction of the signal versus the prior close. Leave funding selections unchanged. Compare against all original selector trades. Do not shift entry time.
2. For fixed momentum, carry the smaller of the old and new quantities when successive rounds point the same way and the outgoing position survived to its timed exit. Reset the stop on schedule. Charge the signed funding at the boundary only to the outgoing trade. Book fee and slippage savings on the matching quantity only. No credit after an earlier stop, missing round, symbol change or reversal. No credit for a carry if the old stop is crossed at the boundary. This is an idealized netting model, not a claim that order changes are atomic.

Each candidate must beat its own stressed control on the new panel and clear the original gates, including positive returns in both years and 6 of 8 markets. Apply a 1.25th percentile lower bound on mean monthly earnings for the two comparisons using the same seeded block bootstrap. Require the new panel to be complete. Positive historical results would require future independent validation. No selection from the diagnostic groups.

## Results

Run `python entry_quality.py ARCHIVE_ROOT` with the previous family archives and the monthly USD-M archives in entry_panel.json plus the listed June 29 daily mark supplements. Compare entry_results.json. All results below use stressed costs and independent simulated 10,000 USDT balances. Do not pool overlapping periods.

| Market group | Original selector | With confirmation | Momentum | Momentum after netting | Netting drawdown |
|---|---:|---:|---:|---:|---:|
| Original four | +33.25 | −37.02 | −95.98 | +299.62 | 4.45% |
| Prior eight | +208.96 | +104.87 | −626.14 | +132.49 | 7.45% |
| New eight | −20.79 | +10.54 | −595.24 | +22.34 | 5.85% |

No promotion. On the new panel, netting cut costs by 617.59 but lost 123.35 in 2026. Only three markets were positive overall. The combined net would be −0.81 with one additional basis point of cost on turnover of 231,564.14. The independent inventory calculation used 2,531 modeled order changes across 684 uninterrupted holdings. The 1,855 accounting rounds are not independent trades. Profit factor uses rounds. No minimum-order, queue, fill or continuous bracket replacement guarantee is implied. Confirmation also lost in 2026 and failed both earlier comparisons.
