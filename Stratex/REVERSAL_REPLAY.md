# FU-X82 — rejected historical reversal

Run `python reversal_replay.py ARCHIVE_ROOT` from Stratex. The pinned manifests are compression_2024.json, compression_2025.json and funding_replay.json. Each asset and year starts separately with 10,000 simulated units, 150 warmup bars and 0.5% initial risk. The 2026 archive ends in November. The rule fades a one-sided sweep of the previous 24 four-hour bars after a close back inside. Use the sweep extreme for the stop and twice that distance from the signal close for the target. Enter next open. Funding uses the four-hour mark open at settlement. Stress triples spread and slippage with unchanged taker fees.

All 18 runs lost money and exceeded 5% drawdown. Keep this outside the selector and demo daemon. No forward evidence. Returns below include execution costs and funding. The two cost cases reuse trade paths and are not independent trials.

|Period|Asset|Cost case|Trades|Net return %|Max drawdown %|Over budget|
|---|---|---|---:|---:|---:|---:|
|2024|BTCUSDT|taker|159|-15.50|16.47|22|
|2024|BTCUSDT|stress|159|-22.63|23.15|22|
|2024|ETHUSDT|taker|159|-20.42|22.70|19|
|2024|ETHUSDT|stress|159|-25.85|27.22|19|
|2024|SOLUSDT|taker|143|-16.98|18.87|17|
|2024|SOLUSDT|stress|143|-21.43|22.53|17|
|2025|BTCUSDT|taker|164|-25.68|27.55|25|
|2025|BTCUSDT|stress|164|-31.65|32.73|25|
|2025|ETHUSDT|taker|149|-10.45|17.87|17|
|2025|ETHUSDT|stress|149|-16.15|20.16|17|
|2025|SOLUSDT|taker|157|-11.60|15.34|12|
|2025|SOLUSDT|stress|157|-17.86|20.73|12|
|2026|BTCUSDT|taker|133|-22.09|24.25|28|
|2026|BTCUSDT|stress|133|-26.57|28.25|28|
|2026|ETHUSDT|taker|102|-4.19|7.18|17|
|2026|ETHUSDT|stress|102|-9.49|11.88|17|
|2026|SOLUSDT|taker|143|-14.12|16.79|22|
|2026|SOLUSDT|stress|143|-20.34|22.20|22|
