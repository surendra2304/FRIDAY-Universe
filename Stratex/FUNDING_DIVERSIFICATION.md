# FU-X171 · Does diversification repair dependence on a few winners?

Offline only. The earlier funding-gap rule depended on a few trades and had few entries. Keep its 40 basis point condition, both persistence windows, 30 day correlation, delay, costs, lot rounding and five-day maximum. Freeze this before examining additional prices. Use one account at a time on each of two panels from January 2024 through November 2026. The first combines all 42 later, transfer and external study markets from FU-X170. They are development data. For the second, use the first 24 alphabetically eligible USDT perpetual markets listed before January 2024 and currently trading, outside the local archived panels, including the pressure and HA panels. Require a complete calendar of UTC eight-hour boundaries with any intermediate settlements on four-hour boundaries. Require exact agreement with public funding history before trading the simulation. Select by listing, lot filters and timestamp coverage only. Current listings and schedule availability introduce survivorship bias. Results cannot establish live viability.

Compare a single 125 USDT allocation per leg to three equal slots sharing the same cap. Each day at most one additional pair can open. Reserve both markets and its slot for the full five days plus the terminal bar, including after an early exit. Pick the highest remaining eligible spread, disallow either market while reserved, skip ties. Skip a pair if its lot imbalance exceeds 8% of the slot budget. Compare against reversing the same orders. Hold no unpaired leg. Actual simultaneous fills are unproven.

Use 1, 2 and delayed 2 per mille trading costs per fill. Double negative funding in the latter two. Use the paired adverse exit at 10 USDT divided by the number of slots on the next open. Sum conservative four-hour adverse and favorable net liquidation bounds for all positions on one equity path starting at 5,000 USDT. At a 5% drawdown or 3% daily loss stop taking entries, close remaining positions on the next open and disqualify the run. Count entry year, gross movement, trading costs, funding, matched control advantage, net without the two largest wins and net after dropping each market individually. Check every exit and cash path. Report results separately by panel and cost.

Require the diversified version to beat cash, the one-slot rule and both reversed controls, net positive each year and after dropping the two best wins or any one underlying, PF at least 1.2 and 100 closed pairs per panel under each scenario. No halt in the candidate. Controls that halt retain their terminal cash. Do not treat these as matched returns beyond their halt. No demo execution.

## Replay and verdict

Run from the Stratex folder. Use the archived FU-X130 and FU-X164 inputs for the 42-market development group. The separate market files are USD-M futures monthly archives from Binance Vision plus the 24 daily supplements named in diversified_files.json. Verify against each SHA-256 digest. Price and mark candles are four-hour. Funding timestamps must reproduce the digest of the compact JSON list in diversified_calendar.json, captured from the public historical funding endpoint. The actual observed payment times can include additional four-hour settlements. A different grid fails verification.

```sh
python funding_diversified.py archive49 --external archive164 --ledger dev-trades.json > dev.json
python funding_diversified.py archive171 --ledger extra-trades.json > extra.json
```

Compare to the two entries of diversified_results.json. The calculator separately rebuilds per-trade settlement cash, charges, guard exits and the aggregate liquidation path. All 3,873 overlapping trade rows passed. Each line below represents a separate simulation. Never add the counts.

| Markets | Cost | Three-slot pairs | Three-slot net | PF | Drawdown | One slot | Opposite three |
|---|---|---:|---:|---:|---:|---:|---:|
| 42 | Base | 176 | −6.11 | 0.97 | 1.19% | −24.97 | −56.72 |
| 42 | Stress | 176 | −42.36 | 0.81 | 1.45% | −92.68 | −109.06 |
| 42 | Delayed stress | 177 | −36.48 | 0.83 | 1.50% | −98.59 | −101.76 |
| 24 | Base | 274 | −96.81 | 0.73 | 2.59% | −236.89 | −41.79 |
| 24 | Stress | 274 | −153.23 | 0.60 | 3.51% | −238.70 | −129.26 |
| 24 | Delayed stress | 276 | −139.65 | 0.65 | 3.65% | −178.72 | −87.30 |

The three-slot rule failed both groups at every cost and delay. On 24 separate markets, the stressed result included 93.58 USDT in price losses, 90.68 in trading cost and 31.03 in net funding receipts. It lost in all three years. Every single-slot control on those markets halted on drawdown. Lower drawdown alone does not justify a new entry. Further limitations include four-hour time resolution, synchronous fill assumptions, observed listing survival and the inability to certify executable depth from candles. No strategy advanced.
