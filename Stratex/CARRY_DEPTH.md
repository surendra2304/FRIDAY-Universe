# FU-X109 · Public depth check

From Stratex run `python carry_depth.py --capture NEW_FILE` to read two public Binance order books per market, or `python carry_depth.py --replay FILE` for offline replay. A capture refuses to overwrite a file. The command needs no account or private key and contains no order path.

The estimator rounds a 2,500 USDT spot-mid allocation down to the simulated coin step and walks the top 20 levels on each side for the same coin quantity. It charges both spreads, depth impact and modeled fees of 10 bps on spot and 5 bps on futures per side. The denominator is one leg at the spot midpoint. The four theoretical fills use one pair of quotes. Latency after observation, adverse selection, exchange-specific fee schedules, quantity filters and missed fills remain unmeasured. Freshness uses HTTP Date plus local request timing, pair skew and the futures transaction timestamp. Spot HTTP Date cannot prove the matching engine update time.

| UTC on 2026-12-22, first spot receipt | BTC | ETH | SOL | LTC | BCH | XRP |
|---|---:|---:|---:|---:|---:|---:|
| 05:35:13 | unavailable | 30.87 | 34.43 | 42.31 | 45.89 | 32.69 |
| 05:35:38 | 30.02 | 30.20 | 33.50 | 40.21 | 42.06 | 32.69 |
| 05:36:01 | 31.46 | 30.48 | 33.51 | 41.39 | 44.54 | 34.03 |

Values are round-trip basis points. The first BTC spot ask book showed only about 2,390 USDT across all 20 levels. All three captures replayed exactly, including the unavailable case. Markets were sampled sequentially with concurrent requests within each pair. This short observation does not establish a stable cost distribution or achievable fills.
