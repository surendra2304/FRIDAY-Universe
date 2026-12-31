# FU-X172 · Ichimoku replication with matched entry timing

Pre-specified research. No orders. Evaluate raw and cloud-filtered Tenkan/Kijun signals with the two existing four-hour strategy modules unchanged. Use the 42 development markets and the 24 independently selected contracts sealed at 9b48c5e4e before the separate-panel calculations. Both panels span January 2024 through November 2026. They use the same calendar period, so transfer across symbols is weaker than a future test.

* Require module mask parity with a separate trailing-window calculation including the 26-bar displacement of the cloud and 260 bars of warmup. Use only completed candles. Of simultaneous signals take the strongest ATR divided by close, tie by alphabetical symbol. Only one active position. Reserve 72 hours plus the terminal bar irrespective of the exit. Compare opposite directions with the same reservation, absolute sizes and prices.
* Wait one whole bar after the signal close, repeat with two bars. Size down to current lot limits and minimum notional, with a 125 USDT cap and 5 USDT stop budget including a 20 bp per side execution allowance before funding or gap risk. Keep two ATR stop and four ATR take profit. Fill through a stop at a worse opening gap and cap upside at the target. On ambiguous candles take the adverse exit. Use a 72-hour time exit. Include actual archived funding estimated at four-hour mark opens, charged after entry through exit inclusive.
* Use 5,000 USDT initial equity, 10 bp per side then 20 bp and doubled negative funding. Stop if adverse equity reaches 5% drawdown or a 3% UTC daily loss. Track gross price, both trading costs, funding, per-entry-year results, drawdown and symbol concentration independently. End both directions after either risk halt. Require positive net after removing the top two trades and any single market, every year positive, PF at least 1.2, at least 100 trades, no halt and outperformance of both cash and the opposite side in all costs, delays and panels. Never combine the runs as additional independent trades.

## Reproduction

Use the same public archives and hash checks as FUNDING_DIVERSIFICATION.md. The two calls reproduce the entries of cloud_transfer_results.json and write individual ledgers.

```sh
python cloud_transfer.py archive49 --external archive164 --ledger dev-trades.json > dev.json
python cloud_transfer.py archive171 --ledger extra-trades.json > extra.json
```

Every signal from the registered modules agreed with the separate rolling-window calculation after warmup. Tests also alter later candles and require earlier directions and ATR values to remain unchanged. Across the two groups 9,180 overlapping scenario results were reproduced using an isolated copy of the pinned inputs. These observations do not represent independent trades.

## Outcome

Simulated USDT, original direction. The reverse column uses the same stressed entry times as the stress column. The delay is one additional four-hour bar. The table gives entry counts for the stress case before that delay.

| Markets | Variant | Count | Base | Stress | Stress PF | Delayed stress | Reverse stress |
|---|---|---:|---:|---:|---:|---:|---:|
| 42 | Raw | 307 | +93.22 | +36.66 | 1.05 | −14.16 | −143.55 |
| 42 | Cloud | 277 | −65.07 | −118.99 | 0.83 | −57.58 | +53.93 |
| 24 separate | Raw | 300 | −18.65 | −71.69 | 0.90 | −88.82 | −30.09 |
| 24 separate | Cloud | 256 | −168.45 | −221.65 | 0.66 | −171.10 | +0.47 |

All four directions failed. Raw lost 45.82 in the 2026 portion of its strongest development run. The cloud variant on separate markets hit 5.03% drawdown under stress and ended both sides early. Reversing the cloud signal also failed once entries moved four hours later. Four-hour OHLC cannot establish exact within-bar sequencing or execution depth. The shared reservation and time limit make this a controlled test of entry signals. It cannot reconstruct the demo account.
