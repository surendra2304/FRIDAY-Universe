# FU-X118 · Demo execution feasibility

Sensitivity study only. Keep the momentum direction, stops, timing, funding and cost assumptions from FU-X117. Use one public demo exchangeInfo snapshot as a modern constraint scenario, not historical rules. Apply both LOT_SIZE and MARKET_LOT_SIZE, intersect quantity bounds and use the common step. Floor round sizing to that step. Skip invalid initial targets. If a nonzero carried-position adjustment would be below market quantity or minimum notional at the boundary, model closing and opening separately with both costs. This conservative fallback is for simulation only. Zero adjustments require no order. Validate the resulting cash ledger against signed inventory changes. Keep the protective exit assumption for full closes, including dust. Report this assumption and distinguish eligibility estimates from fills. Include one extra basis point per execution on unchanged quantities as an additional sensitivity. No optimization or promotion.

## Follow-up sensitivity

The first replay is archived in lot_initial.json. The forced split assumption removed much of the savings. Some venues may exempt reductions from a notional floor, so that assumption can be pessimistic. Test one explicitly exploratory alternative on the same data. When the adjustment is too small and would increase exposure, retain the smaller existing quantity, reset its risk stop on the regular schedule and pay no fill cost. Always use the actual retained quantity at the next boundary. Keep the conservative split rule for undersized decreases. Never carry more than the new risk-sized target. The smaller position changes gross P&L and funding. Recalculate both. No promotion based on this comparison.

## Evidence

Run `python lot_replay.py ARCHIVE_ROOT` for lot_initial.json and add `--retain` for lot_retained.json. Use FU-X117's archive directory. Public demo filters in demo_filters.json reflect the exchange server timestamp on December 22, 2026. ICP was absent. The new panel is therefore reported as an incomplete seven-market subset. No zero return was imputed for ICP.

| Market group | Split small changes | Skip small additions | Additions skipped |
|---|---:|---:|---:|
| Original four | +250.80 | +276.16 | 44 |
| Prior eight | +15.91 | +77.46 | 83 |
| New seven available | −33.84 | +42.49 | 131 |

Results in simulated USDT per 10,000 after stressed costs. Both variants failed. The exploratory variant improved every group's total but lost 34.07 in 2025 on the prior eight and 26.89 in 2026 on the seven available. The new group differs from FU-X117 in both coverage and quantity steps. Use only same-universe comparisons. No broker orders or changes to exposure.
