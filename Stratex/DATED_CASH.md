# FU-X137 · Fully funded spot and short quarterly futures

Freeze the rules before viewing later BTC or ETH outcomes. The historical formation sample is BTC 2022–24. Compare BTC 2025–26 and ETH 2022–26 separately. These markets were used in other research. Results are historical replications and do not qualify as prospective trades.

For each quarterly contract observe the completed daily session at midnight UTC starting on the third day. Buy spot and sell an equal quantity of the same asset's USD-M quarterly contract. Only one entry per quarter. Compare an unconditional day-three benchmark, a 1.3% close premium, six consecutive four-hour closes with at least 1.3% premium, and a 2% close premium. The six-close rule is primary. Stop looking for entries 30 days before the fixed exit. Enter four hours after the decision, or eight hours for the lag test. Exit both legs five calendar days before the last Friday of the quarter at 00:00 UTC. There is no delivery, recurring funding or spot borrowing.

Start each rule and sample with 5,000 USDT. Cap each leg at 500 USDT and reserve 2,500 for futures collateral. Apply spot and futures costs of 15 and 10 basis points per fill respectively, rising to 25 and 20 under stress. Also charge another 25 basis points per futures fill in a thin-book case. Reject on margin exhaustion, 5% drawdown or 3% daily loss. Require positive stressed, delayed and thin-book net on every sample before further consideration. Compare against cash and the ungated control. Keep real-money trading disabled. No simulated result substitutes for 8 weeks and 100 independent forward demo trades.

## Reproduction and limits

Run from Stratex with Python 3.12, pandas and NumPy. The archive root contains spot, klines and markPriceKlines subdirectories. dated_files.json pins the exchange files by SHA-256 including five daily mark supplements for holes in monthly data. Dated limits are the demo venue's Dec 28 snapshot for the March 2027 contract and current spot pairs, applied as a sizing proxy. Historical exchange eligibility is unproven.

```sh
for split in formation later transfer
do
  python dated_cash.py "$ARCHIVE" "$split" > "replay-$split.json"
  cmp "replay-$split.json" "research/dated_cash/$split.json"
done
```

Training was frozen at 4221527c3. BTC 2025–26 returned 16.62 USDT after stress across three primary episodes, 19.15 with delay and 10.28 on thin books. The ungated control returned 12.44, 15.02 and -4.92 respectively. But the primary training and ETH samples both failed the conservative daily range test. **Rejected on the four-hour screen.** The test uses the high and low of opposite legs within a bar, including futures marks, and sums no funding. It can produce unattainable combinations. The halted reports retain the scheduled outcome of the flagged episode for diagnosis and omit later quarters. Those totals are not realized stop exits. No assertion of an actual daily breach follows from a range bound.

The Dec 28 public observation in research/demo_pair_132/mark02.json is a second mark of the original perpetual hedge, separate from the quarterly study. Use the FU-X132 replay command with mark02.json. Both net values remained negative after two funding settlements.

## FU-X138 · Refined loss bounds

Replay each split with `python dated_minute.py "$ARCHIVE" formation` or substitute later or transfer. Compare with research/dated_minute. The script changes only the risk calculation. It selects every contract day whose four-hour high/low spread envelope times the greatest eligible size across the original rules and lags reaches 100 USDT. All 58 such contract days use 174 additional checksum-pinned one-minute archives. The minute data is never used to select an entry. Each 240-minute block must reproduce its source candle. Four ETH futures blocks started with one to three silent minutes. Their first trades matched the original opens. Silent minutes remain in the risk bound. A decimal recalculation checks the paired cash flows, lags and expiry buffer.

| Same persistent premium rule | Episodes | Stress net USDT | Later entry | Thin book | Stress drawdown | Daily range bound |
|---|---:|---:|---:|---:|---:|---:|
| BTC 2022–24 | 8 | 55.95 | 56.33 | 36.69 | 1.64% | 1.64% |
| BTC 2025–26 | 3 | 16.62 | 19.15 | 10.28 | 1.32% | 1.32% |
| ETH 2022–26 | 9 | 75.35 | 74.85 | 53.93 | 2.01% | 1.92% |

The original four-hour risk screen remains in the repository. Using synchronized minute extremes resolves the high range estimates, allowing later quarters to be tested. The later BTC and separate ETH histories are positive across the three cost or timing challenges. The 20 total episodes span overlapping dates. No forward demo trades were made. This is a low-turnover research candidate. Historical opens alone cannot prove tradability.

The fixed March 2027 demo contracts can be sampled with `python dated_depth.py fresh.json`. The saved Dec 28 observation in research/dated_minute/quotes.json showed executable entry premiums of 0.8834% for BTC and 0.6507% for ETH using displayed quantities. Neither approached the 1.3% requirement. These books were outside the scheduled signal window and do not indicate an opportunity to transact.

## FU-X139 · Five-minute participation check

Run `python dated_execution.py "$ARCHIVE"` and compare with research/dated_minute/execution.json. This audit uses 80 one-minute daily files for the 20 original primary episodes. Both sides must sustain the full quantity on entry and exit. In each of the first five minutes, round 1% of the lesser traded volume down to the shared lot increment. Charge the least favorable prices over the full five minutes and the frozen cost model. This is an ex-post capacity screen. Public bars do not guarantee a fill or synchronous execution.

Only three of eight training episodes, zero of three later BTC episodes and four of nine ETH episodes had the required capacity. **Reject five-minute execution.** No sample qualifies for a volume-supported net. Hypothetical totals assume all quantities could be filled. Never drop the hard-to-exit trades to report a higher profit.

## FU-X140 · Paced execution sensitivity

Run `python dated_pacing.py "$ARCHIVE"` and compare with research/dated_minute/pacing.json. This is an exploratory follow-up to the failed five-minute screen. It reuses the same prices. No new independent sample is implied.

Both the entry and exit have one four-hour window. Observe the first minute and plan each following quantity from the prior minute. Cap at 1% of the smaller traded volume, respecting the 0.001 lot and 5 USDT minimum on each leg. The dated leg fills at most 1% of current volume. Insufficient spot capacity after a dated fill invalidates that window. Report incomplete positions and failed budgets without assigning them a net profit. Complete portions use adverse extrema of their respective execution minute. Volume is a proxy. Queue position, actual simultaneous fills, venue rejects and a guaranteed recovery from a missing leg remain unproven.

- All eight formation BTC episodes fit the windows. They yielded 49.51 USDT after stress and 30.25 in the thin-book case.
- All three later BTC episodes fit. They yielded 15.84 USDT after stress and 9.51 with thin books. These three came from 2025. No qualifying BTC entry occurred in 2026. The slowest BTC exit across the five years took until minute 236 of the 240-minute window.
- Seven of nine ETH episodes fit. The March 2022 contract exceeded the notional budget. The March 2025 contract had 0.001 ETH remaining at the exit deadline. No ETH total is credited.

This is a feasibility replay. The range estimates for simultaneous opens in FU-X138 cannot be carried over to this schedule as proof of intraday risk. Eleven BTC episodes over five years cannot meet the forward gate. Neither the demo daemon nor its orders were changed.

## FU-X141 · Asynchronous spot execution

Run `python dated_latency.py "$ARCHIVE"` and compare with research/dated_minute/latency.json. First reprice completed scheduled fills using decimal arithmetic and verify the synchronized net under both fee schedules. Then delay each spot trade by one and three minutes. Hold dated quantities, direction, prices and scheduled times fixed. Require the same minimum notional, 1% volume cap, 500 USDT entry budget and four-hour deadline. Any missing or late spot leg invalidates the whole result. Preserve the original incomplete ETH episodes. Temporary unmatched inventory is recorded at minute resolution. A zero at zero delay cannot rule out sub-minute exposure.

| BTC sample | Synchronized | One minute | Three minutes |
|---|---:|---:|---:|
| 2022–24 stressed | 49.51 | 49.62 | 50.24 |
| 2025–26 stressed | 15.84 | 16.08 | 16.32 |
| 2022–24 thin book | 30.25 | 30.36 | 30.98 |
| 2025–26 thin book | 9.51 | 9.75 | 9.99 |

All BTC windows fit the tested delays. The direction of price moves happened to help the simulated net. Do not infer that delaying the hedge improves future returns. No ETH total passed. This exercise provides no guarantee of attainable prices and no evidence of eight weeks or 100 forward demo trades.
