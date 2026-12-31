# FU-X169 · Does the third payment help away from the original book?

Offline falsification, no orders. FU-X167 was a retrospective exit substitution on the account that generated the hypothesis. Use the twelve FU-X164 calendar-selected symbols, unrelated to those demo episodes. These markets have been used for carry research. This is a transfer test of a different question, not an untouched holdout or forward performance.

Use January 2024 through November 2026. Verify hourly trade candles against pinned four-hour futures OHLC and use the same mark-open proxy and rate archive as FU-X164. Use both registered four-hour Heikin-Ashi masks, 260-bar warmup, strongest ATR/close then first market wins. Wait one whole four-hour bar after signal close, repeat with a second bar of delay. No stacking. Reserve 72 hours plus one hour for each entry, regardless of actual exit. All arms share entries. Do not compare unmatched outcomes after any risk halt.

Take profit at four ATR and stop at two ATR for all paths. Resolve ambiguous hours adversely, fill stop gaps at the worse opening price, cap favorable fills at target. Compare:
* protective exits with a 72-hour maximum
* the same exits with a 24-hour maximum
* the first hourly open strictly after three future scheduled settlements of either sign
* the first hourly open after three consecutive actual funding debits, resetting on zero or credit.

Include payment at exit and exclude payment at entry. A scheduled settlement counts even at zero, unlike a receipt clock. Both payment rules retain the 72-hour cap. Start each simulation with 5,000 USDT. Size for five USDT stop risk inclusive of stressed trading costs before gaps and funding, 125 USDT notional maximum. Round down and apply the frozen venue quantity and minimum notional rules. Use 10 bp per side including execution, then 20 bp with double adverse funding and unchanged credits. Carry equity across years, trigger a permanent halt at 3% daily loss or 5% peak drawdown, monitoring hourly trade price extremes and including estimated closing costs.

Require every cost and delay run to beat both fixed horizons on paired entries, remain net positive after removing its best two trades and in each entry year, have at least 100 exits, PF at least 1.2 and no halt. Show gross P&L, fees plus execution, funding, annual net, exit reasons, drawdown and concentration. No rule can authorize entries.

Before computing returns the archive check found one zero-volume hour on each market, October 28 2024 at 20:00 UTC. Verify the full hour separately against the minute archives and ensure the remaining three traded hours reproduce the four-hour bar and volume. The published empty candle has a stale price. Do not simulate a fill at that price. Defer an order at that hour until the first reopening print. Carry any actually incurred funding and apply opening gap logic. Reject other outages or discrepancies.

## Evidence

Run `python ha_payment_exits.py ARCHIVE --trades ledger.json > result.json` and compare with `ha_payment_results.json`. ARCHIVE uses the public Binance Vision USD-M monthly price, mark and rate files and monthly spot files from FU-X164. Add the 420 monthly hourly futures archives and 12 daily minute archives named in ha_payment_hours.json and ha_payment_interruption.json under klines. All archive bytes are checked before use.

Simulated net USDT. Rows reuse historical observations. Never add their counts or P&L together.

| Mask | Extra delay | Cost | Entries | 72 h | 24 h | Three payments | Three debits |
|---|---|---|---:|---:|---:|---:|---:|
| One | none | base | 320 | −154.09 | −54.72 | −57.62 | −87.81 |
| One | none | stress | 320 | −204.75 | −100.45 | −103.36 | −134.28 |
| One | 4 h | base | 320 | −232.66 | −97.30 | −126.59 | −148.03 |
| One | 4 h | stress | 253 | −243.52 | −144.89 | −167.27 | −176.65 |
| Two | none | base | 311 | −62.85 | −51.05 | −32.32 | −39.33 |
| Two | none | stress | 311 | −114.58 | −97.65 | −78.94 | −86.90 |
| Two | 4 h | base | 311 | −40.31 | +7.17 | +49.54 | +0.96 |
| Two | 4 h | stress | 311 | −92.06 | −39.36 | +3.01 | −46.53 |

Neither rule qualified. The one-candle delayed stress comparison ended early when the 72-hour control breached 5% drawdown. The best two-candle clock result, +49.54, had PF 1.13 and fell to +3.01 with PF 1.01 and negative 2025 under stress. Moving entry four hours earlier made even the base result negative. The strongest gross effect was reducing prolonged one-candle losses. The simpler 24-hour exit beat that mask's payment clock every time. These results cannot support a new demo deployment or an instruction to close existing positions.
