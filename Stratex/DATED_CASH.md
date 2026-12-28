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
