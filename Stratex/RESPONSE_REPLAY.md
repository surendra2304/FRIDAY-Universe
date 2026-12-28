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

## FU-X132

Use public Binance spot testnet and futures demo books. These are separate simulated venues. Each example starts with a 5,000 USDT reference balance. Hold a spot asset and short the identical quantity of its perpetual, capped at 1,250 USDT per leg. There is no assumption that accounts can transfer collateral. Check entry size against published lot and notional limits using depth prices. The exchange can apply different average-price filters. No live fill, exit permission, actual margin availability or synchronized execution is established.

```sh
python demo_pair_watch.py initial.json
# After the next eight-hour settlement, save a new file
python demo_pair_watch.py mark01.json --from-file initial.json
# Offline, with the original files
python demo_pair_watch.py initial.json --replay mark01.json
```

For Dec 28 2026 at 04:32 to 11:47 UTC, each pair crossed one settlement. Sweep displayed depth for four fills. Charge 10 basis points for spot and five for futures per fill. Stress adds nine basis points on each fill and doubles negative payments. Offline replay checks the source digest, symbols, timestamps, size, payment boundaries and saved metrics, then independently sums decimal cash flows. Check both digests below before replay. Repeated marks share one entry and do not count as new trades.

| Symbol | Size | Gross | Fees | Funding | Net USDT | Stress net USDT |
|---|---:|---:|---:|---:|---:|---:|
| BTCUSDT | 0.0258 | -1.1161 | 3.7387 | 0.1239 | -4.7309 | -9.2176 |
| XRPUSDT | 1603.3 | -0.4810 | 3.7156 | 0.1231 | -4.0734 | -8.5318 |

```text
08382775efb471b5000d4462eaf8cca339ee0ed3c41f30595e8f51325acaf3e2  initial.json
4d5162390b7ab68595511619d4da5b5ab696dfaffa3ce2850c4d6ce499e10318  mark01.json
```

Both immediate unwinds would lose money. A single settlement cannot establish long-term carry profitability. There were zero orders.

## FU-X133

Use count, quote volume and taker buy quote volume from hourly USD-M candles. Compare each hour with the prior 14 observations at the same UTC hour. Average trade size cannot identify individual traders. The first six signals require an absolute signed imbalance of at least 15%. Training yielded at most three trades per rule. Before opening the later panels, four additional rules used the top percentile of count versus size divergence weighted by imbalance over the previous 28 days. All ten rules were frozen at ea9035d8b.

All 18 markets reported a flat hour with zero volume at 2024-10-28 20:00 UTC. The first replication attempt stopped there. The correction in e0bee5986 leaves the missing activity unavailable, prohibits entries or fills during the halt, and defers an overdue time exit until reopening. No threshold changed. Training results reproduced exactly.

Use the FU-X131 paths and put the additional six markets from fragmentation_files.json in EXTRA/klines. Run inside Stratex or an empty directory with the absolute path to the script.

```sh
for split in train transfer later
do
  python fragmentation_lab.py "$ARCHIVE" "$HOURLY" "$split"
done
python fragmentation_lab.py "$ARCHIVE" "$EXTRA" extra
```

Training covers 2022–23. From January 2024 through November 2026, later uses the same six symbols, transfer uses the other FU-X131 group, and extra uses ETC, ATOM, XLM, DOT, UNI and FIL. The three groups overlap in calendar time. All rules use the same fees, gap treatment, 48-hour scheduled exit, and risk limits as the premium study. All four active rules lost under training stress. On the additional six, count_tail_follow earned 239.26 USDT at baseline costs, 26.32 under stress with PF 1.0131 and lost 136.95 with three hours of delay. The same stressed rule lost 201.55 on later and 177.24 on transfer. No candidate qualified. Halted runs stop at the first risk breach. Do not interpret them as full-period returns.

## FU-X134

At each UTC midnight compare the observed futures open ratio with 90 prior daily opens. Require return correlation of at least 0.6 in both halves of that history, log spread deviation of at least 0.03 and a two-standard-deviation shock. Pick the unique strongest eligible pair. The stability screen also requires half-window means within one standard deviation and a positive autoregression coefficient no higher than 0.95. That screen is a diagnostic and does not prove cointegration. Compare plain reversal, stability-filtered reversal and the opposite direction of plain reversal.

Use the same FU-X130 groups, sizing, funding and cost model. One open pair at a time. Entry is delayed four hours or eight in the lag test. Exit after five days or at the open following a 10 USDT adverse excursion. A conservative risk screen charges each UTC day the sum of the full ranges of all overlapping positions against the lowest equity bound that day. Stop the simulation at 3% on that bound or 5% peak-to-trough drawdown. An early stop on the range bound can overstate actual daily loss.

```sh
for split in formation later transfer history
do
  python ratio_stability.py "$ARCHIVE" "$split"
done
```

Frozen at f1ac286ce with all three formation stress results negative. Across the four samples all 12 stressed results lost. Stability-filtered reversal lost 143.66 USDT on formation, 223.89 later, 225.07 on the other markets and 85.39 on the earlier period. Each simulation now reruns a separate decimal check for timing, exposure, funding, cost, exit trigger and net cash against the archived windows. All 4,460 ledger rows across rule, cost, delay and market scenarios reconciled with unchanged reports. These rows overlap and do not count as independent forward trades. All candidates rejected.

## FU-X135

At 12:00 UTC on Dec 28, record 36 public demo spot and futures books for each symbol three seconds apart. For each consecutive triple compare entering both legs at once with entering spot first or futures first. Use the original entry quantity for the entire triple. On the second quote, abandon the second leg if the adverse change exceeds 10 basis points. On the third quote flatten whatever was opened. Charge the FU-X132 fees and stress increments.

```sh
python leg_delay.py research/demo_pair_135/delay01.jsonl
# A new bounded observation requires a fresh output path
python leg_capture.py new-series.jsonl
```

Original series SHA-256 is `b0880a933d3690f112f10db6ea0a5f7da58ae3de72015c169b60f1e28a6cf80e`. All 34 overlapping windows per symbol were available. BTC lag was 2.451–3.473 seconds, with up to 0.4262 USDT additional cost when futures came first. XRP lag was 2.328–3.720 seconds, with up to 0.9806 additional cost when spot came first. The greatest adverse second-leg change was 7.8493 basis points. No observation triggered abandonment. Both unwind paths are covered by synthetic shocks only. The best immediate unwind in every group was negative. No funding boundary crossed.

These are short execution-cost observations on public demo venues. The two possible leg orders and overlapping triples describe the same quotes. No fill probability, stop reliability during outages, long-run profitability or forward trade credit can be inferred. Missing windows are listed separately. A missing exit quote leaves exposure unresolved.

## FU-X136

Run `python stop_budget_audit.py /private/path/snapshot.json` for a private, historical demo snapshot. This tool cannot read keys, contact an exchange, change positions or authorize entry. Do not put private data in this repository. A snapshot is a JSON object with these fields.

- t and end give capture start and finish in UTC epoch seconds. heartbeat gives daemon observation time in the same units. All must fall on one UTC day. The capture may span up to 10 seconds and heartbeat may lag by up to 300 seconds.
- opening is daemon daily_start_equity. wallet and floating are USDT walletBalance and unrealizedProfit. count is daemon open_positions. paused and breaker are booleans. alerts is the measurement_alerts list.
- positions and stops are arrays of rows in the order specified by POSITION and STOP in the source. Include every nonzero position and every STOP_MARKET order. Use only the one-way linear USDT demo venue. Missing or ambiguous protection makes the snapshot unusable.

The daily breaker flag describes the reported daemon state. Separately the audit estimates outstanding risk if every stop triggers. Take the lower of marked equity minus distance to each stop and wallet plus P&L at those triggers from entries. Reserve 16 basis points on the larger of current and stop notional per position. Gaps can cost more. If the projected stress equity reaches the 3% daily floor or exhausts a 2% combined exposure allowance, report zero headroom. Also report zero for a pause, breaker, any measurement alert or more than 0.01 USDT disagreement between the two floating values. The output is historical evidence only. The daemon and existing orders are unchanged.
