# FU-X87 — historical replay only

Run `python monthly_replay.py ARCHIVE_ROOT` with the pinned inputs from REVERSAL_REPLAY.md. After each UTC day, compare the closing price to the high and low of the preceding 180 four-hour bars. Take the breakout at next open with a stop four times the mean true range of the last 24 prior bars away from signal close. Target three times that distance. Size for 0.25% initial risk including modeled execution friction. Eight-hour funding uses the four-hour mark open. Stress triples slippage and spread. No orders, selector or daemon changes.

Reject promotion. BTC loses its edge under stress and SOL loses in both continuous runs. ETH warrants further research only. This was a three-asset comparison on previously examined history. The ETH sample is small and losses exceeded modeled risk on 11 of 26 continuous trades. The backtest does not establish forward performance. The same history is replayed across cost cases, never pooled.

Each continuous replay spans January 2024 through November 2026 with one warmup and one terminal liquidation. The annual sensitivity check restarts equity at 10,000 and closes out at each period end. Returns are cumulative per row, not annualized.

|Period|Asset|Costs|Trades|Net %|Drawdown %|Profit factor|Over budget|
|---|---|---|---:|---:|---:|---:|---:|
|Continuous|BTCUSDT|taker|20|0.014|2.559|1.004|11|
|Continuous|BTCUSDT|stress|20|-0.216|2.532|0.939|11|
|Continuous|ETHUSDT|taker|26|3.216|1.559|1.823|11|
|Continuous|ETHUSDT|stress|26|2.863|1.562|1.734|11|
|Continuous|SOLUSDT|taker|20|-1.366|2.717|0.668|13|
|Continuous|SOLUSDT|stress|20|-1.492|2.729|0.637|13|
|2024|BTCUSDT|taker|7|0.050|0.871|1.039|5|
|2024|BTCUSDT|stress|7|-0.038|0.876|0.970|5|
|2024|ETHUSDT|taker|7|0.952|1.082|1.893|3|
|2024|ETHUSDT|stress|7|0.861|1.067|1.809|3|
|2024|SOLUSDT|taker|5|-0.419|1.078|0.622|4|
|2024|SOLUSDT|stress|5|-0.446|1.071|0.597|4|
|2025|BTCUSDT|taker|6|-0.649|1.609|0.509|4|
|2025|BTCUSDT|stress|6|-0.693|1.581|0.474|4|
|2025|ETHUSDT|taker|9|0.615|0.761|1.404|4|
|2025|ETHUSDT|stress|9|0.534|0.754|1.351|4|
|2025|SOLUSDT|taker|8|-1.062|1.388|0.397|5|
|2025|SOLUSDT|stress|8|-1.088|1.378|0.383|5|
|2026|BTCUSDT|taker|6|0.873|0.713|2.224|1|
|2026|BTCUSDT|stress|6|0.775|0.714|2.085|1|
|2026|ETHUSDT|taker|9|1.876|0.846|2.817|3|
|2026|ETHUSDT|stress|9|1.702|0.839|2.651|3|
|2026|SOLUSDT|taker|6|0.365|0.864|1.357|3|
|2026|SOLUSDT|stress|6|0.290|0.868|1.284|3|
