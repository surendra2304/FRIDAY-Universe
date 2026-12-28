# Futures flow and premium experiments

These are offline simulations. Every candidate has a separate 5,000 USDT account and holds at most one position or pair. All dates are UTC. No exchange credentials are needed. Run in the Stratex directory with Python 3.12, pandas and NumPy. The archive directories contain the original checksum-pinned Binance monthly and supplemental daily zip files in subfolders named for each data type.

## FU-X130

Fit the relationship between aggressive buying and price movement separately for each asset on the preceding 60 complete days. Trade a pair only when the strongest and weakest standardized signals are opposite, both exceed 1.5 in absolute value and both exchange lot constraints can be met. Cap each leg at 125 USDT with at most 10 USDT imbalance. The simulation enters after four hours or eight hours of delay. A 10 USDT adverse excursion triggers paired closure at the following open, including gaps. The time exit is after 48 hours. Base execution costs 10 basis points per fill. Stress costs 20 basis points per fill and doubles negative funding.

Run these commands with the four-hour archive path set in ARCHIVE.

```sh
python response_lab.py "$ARCHIVE" formation
for sample in transfer later history
do
  python response_lab.py "$ARCHIVE" "$sample" --frozen latent_demand
done
```

Formation uses 13 markets from 2022–23. The diagnostic leader was frozen at 5885a23e7. The subsequent checks use 17 separate markets, the original 13 in 2024 through November 2026 and eight earlier markets in 2021. The candidate failed all three checks. The paired simulation assumes both legs execute and uses adverse four-hour ranges. Its maximum trade range is a separate conservative risk screen. It cannot establish full UTC daily breaker compliance.

## FU-X131

Use hourly premium index candles and perpetual price candles with the corresponding funding marks. For both archives, files are addressed by their Binance names and SHA-256 digests in the manifests. The premium archive includes 32 daily supplements for incomplete monthly data. No interpolation is allowed. Load the USD-M klines and premiumIndexKlines data under HOURLY, leaving the existing four-hour archive under ARCHIVE.

```sh
for split in train transfer later
do
  python premium_lab.py "$ARCHIVE" "$HOURLY" "$split"
done
```

Eight alternatives use deviations from the prior 336-hour premium distribution. Entry follows the signal candle by one hour, with three hours as a stress check. All pay execution costs, with negative funding doubled under stress. Stop orders are priced adversely at gaps and win ambiguous bars. The daily UTC breaker uses opening equity before boundary funding. An additional 3% maximum episode range guard is conservative.

The primary diagnostic frozen at 6654efda8 sells when premium is unusually high and the underlying perpetual price fell over six hours. The training panel had 39 stressed trades. The other markets had a positive result with one hour of delay but lost with three. The later sample in the original markets lost in both cases. Neither the frozen candidate nor any other rule qualified. No trades were transmitted.
