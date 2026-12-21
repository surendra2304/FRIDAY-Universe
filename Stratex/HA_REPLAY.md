# FU-X103 · Four-hour Heikin-Ashi demo signal audit

Freeze both registered candle variants and their ATR distances. Compare each against requiring the same sign over the last 180 four-hour closes (30 days). Enter at the next open and size for 0.1% account risk, including fees, spread and slippage. One position per independent simulation. Historical funding is charged at settlement, using the mark candle open. Stress triples spread and slippage and doubles funding debits. Use the existing verified BTC, ETH and SOL archives. Review 2024–25 first. Hold January–November 2026 apart for this comparison. This period was used in other research. It is not a prospective forward sample.

Report all combinations. Reject a candidate if any stressed evaluation has fewer than 50 closes, nonpositive net return, profit factor below 1.1 or missing, or drawdown above 5%. Passing would only warrant independent paper replication. No changes to the running strategies.

## Results

Run `python ha_validation.py ARCHIVE development` and `python ha_validation.py ARCHIVE evaluation` from Stratex. Supply the local Binance ZIPs pinned by compression_2024.json, compression_2025.json and funding_replay.json in the klines, markPriceKlines and fundingRate subdirectories. The evaluation carries only indicators across the split. No positions or equity roll over. The lab models 10 bps taker commission, 5 bps slippage and 1 bp spread per side before stress. These are conservative research assumptions, not the demo account fee schedule. Stops win ambiguous intrabar races. Gaps can exceed the planned stop.

All four rules fail the cross-market gate. Under stress, filtering the two-candle variant improved ETH from +0.54% to +0.80% but worsened BTC from −1.03% to −1.60% and SOL from +0.42% to −0.45%. The ETH result alone cannot justify selecting a market after seeing the outcomes. Neither this signal-only experiment nor its single-position account model reproduces all live daemon gates or simultaneous positions. Do not deploy these variants based on this study.

Each row in ha_results.csv is independent. The 24 development scenarios and 24 evaluation scenarios overlap within each period. Do not add their trade counts together as independent evidence. Dollar amounts use a hypothetical 10,000 starting balance. Overruns count individual losses beyond the planned 0.1% risk after costs and funding.
