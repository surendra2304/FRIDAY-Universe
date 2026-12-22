# FU-X108 · Sensitivity to execution costs and December data

Run `python carry_extension.py ARCHIVE` with the FU-X107 layout plus the 360 daily Binance ZIPs in december_prices.json. Use the daily spot klines and USD-M klines and markPriceKlines for December 1–20, 2026 UTC, under the same kind directories as the monthly data. SHA-256 hashes came from the exchange CHECKSUM files. The bundled settlement file contains the public fundingTime and fundingRate pairs for each symbol from GET /fapi/v1/fundingRate, with startTime=1796083200000, endTime=1797811199999 and limit=1000. All six sets of 60 payments align to the eight-hour grid. The same mark-open approximation as FU-X107 applies.

The comparison rolls forward from January 2026. It subtracts November 30 liquidation value from December 20 liquidation value without liquidating or restarting on November 30. December was separate historical data, not a forward trading period. The extra costs apply throughout the entire year on each side of both legs. Only fill assumptions change. The entry criterion stays at 54 bps.

| Stressed rule | Additional bps | Jan–Nov | December change | Through Dec 20 |
|---|---:|---:|---:|---:|
| Filter | 0 | 1.24 | 1.64 | 2.88 |
| Filter | 1 | 0.03 | 1.66 | 1.69 |
| Filter | 3 | −2.39 | 1.70 | −0.69 |
| Continuous | 0 | −47.01 | 0.27 | −46.73 |
| Continuous | 1 | −47.79 | 0.30 | −47.49 |
| Continuous | 3 | −49.37 | 0.36 | −49.01 |

Figures are mean simulated USDT per 10,000 starting cash on LTC, BCH and XRP. The small excess over cash reverses under additional cost stress. No promotion. All development and replication markets are in carry_extension_results.json.
