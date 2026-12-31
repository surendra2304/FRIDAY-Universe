# FU-X174 · Would requiring both feeds have helped?

This hypothesis follows inspection of FU-X173 and earlier demo losses. It reuses the same 56 days of public data. It is a retrospective mechanism check and cannot pre-qualify a forward strategy.

Evaluate the five registered masks separately. Treat demo as the signal and execution venue. A filter can only reject the selected entry if the other feed disagrees, never substitute another market. Rank simultaneous eligible signals by ATR(14) divided by close, then symbol. Pick at most one per four-hour boundary. Reserve the symbol for 72 hours plus the terminal bar even if filtered or stopped. Wait one full four-hour bar after signal close and repeat with two. Controls have identical offered entries, sizes and fills until a risk halt. Compare filtered against unfiltered and the book of only discarded entries. No orders.

Use public demo prices and the observed demo funding history. Require complete settlement evidence at all UTC eight-hour boundaries for each eligible symbol and include intervening records. Use the reported mark or a separately checked hourly demo mark open if missing. No imputed rates. Document unavailable markets. Reject wrong-venue substitution. At each fill cap the notional at 125 USDT and stop risk at five including adverse execution costs, rounded down to demo lots. Apply a common 2 ATR stop, 4 ATR target and 72-hour exit for this isolation test. Adverse intrabar priority, gap stops at worse opens, cap gains at target. Apply charges after entry up to and including exit. Charge 10 bp per fill, then 20 bp and doubled adverse funding. Keep one 5,000 USDT risk account per path with a 3% daily and 5% peak stop including open liquidation bounds. No reset after a halt.

Require the filtered book to beat both controls and cash under both costs and delays with 100 closes, PF 1.2 or higher, positive first and second half by entry time, positive net after removing the two strongest trades, and no risk halt. A failed data check or a shortened sample cannot establish qualification. Do not deploy from this diagnostic.

## Replay

For the candles use the two-feed FU-X173 inputs. Run `python demo_agreement.py archive173 archive174 --capture` to collect public demo funding and filters. Re-fetching may yield different prices, settlement revisions or venue filters. Use agreement_files.json and the original funding payloads for the frozen comparison. Run `python demo_agreement.py archive173 archive174 --ledger rows.json > result.json` and compare to demo_agreement_results.json. Every one of the 30 contracts had 168 published rates and settlement marks. The UTC settlement schedule starts at the next eight-hour boundary following the first included candle open. No fallback marks were required.

All amounts below are simulated USDT. The first five columns after the rule refer to the filtered stressed path at the earlier delay. Each direction uses the demo candle. The last column adds a four-hour delay to that path.

| Rule | Count | Net | PF | First half | Second half | Delayed net |
|---|---:|---:|---:|---:|---:|---:|
| One-candle HA | 179 | −118.94 | 0.74 | −67.24 | −51.70 | −110.30 |
| Two-candle HA | 185 | −114.26 | 0.75 | +19.02 | −133.29 | −110.15 |
| Donchian | 107 | −49.30 | 0.84 | +70.27 | −119.57 | −16.36 |
| Raw Ichimoku | 95 | −127.64 | 0.53 | −53.03 | −74.62 | −138.70 |
| Cloud | 63 | +1.56 | 1.01 | +50.11 | −48.56 | −3.75 |

All five failed. The apparent positive cloud result lost 16.99 after removing two winners. Donchian discarded net winners. At least one arm reached a drawdown halt in each HA and raw Ichimoku comparison, so their ending totals are not paired estimates. For all eight unhalted comparisons the filtered and discarded trade ledgers exactly partition the unfiltered ledger. A halt marks remaining positions at the current bar close and disqualifies the path. It is not a guaranteed fill. The experiment models no live account and uses only candle-based execution.
