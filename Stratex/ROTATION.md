# FU-X113 · Relative strength across six perpetual markets

Historical experiment only. Use the FU-X107 six USD-M archives on their exact four-hour UTC grids. All have already been inspected in other studies. No tuning, no selection of subperiods and no trading interface.

Reset to 10,000 hypothetical USDT each January. On the first UTC open each month with 31 days of history in that year, rank the six assets by the trailing 30-day price return ending a full day earlier. Measure open to open. Break ties by symbol, skip an entirely flat ranking. Buy the strongest and short the weakest, targeting 500 USDT per leg rounded down with the research steps. Reverse the ranking as a control. Fully exit every month before resetting. The last interval ends at the last four-hour close in December (November for 2026). No reinvestment.

Apply 5 bps commission and 5 bps slippage each way. Stress uses 15 bps slippage and doubles funding debits only. Use the public mark-open approximation and pay settlements only on positions held before each boundary. A 10% contract-price stop exits at the worse of trigger and gap open. If one leg stops, exit its survivor at the next open, with no replacement until the next monthly decision. Record simultaneous adverse intrabar extremes capped by the modeled stop execution and both exit costs as a conservative drawdown scenario. Gaps inside candles, missing fills, liquidity, liquidation and unmodeled exchange outages remain risks.

Require positive stressed net above the reversed control in each of 2024, 2025 and January–November 2026. Require drawdown at most 5% and profit factor at least 1.2 in each stressed period using monthly pairs as units. Missing data blocks a result. Even a pass would require independent replication and prospective testing.

## Results

Run `python rotation.py ARCHIVE_ROOT` using the monthly archives and checksum manifests described in CARRY_FILTER.md. The output is in rotation_results.json. Net values below are simulated USDT, per 10,000 starting cash. Profit factor and drawdown refer to stressed relative strength.

| Period | Months | Base | Stress | Reversed stress | Profit factor | Drawdown |
|---|---:|---:|---:|---:|---:|---:|
| 2024 | 11 | +21.24 | −15.50 | −149.30 | 0.92 | 2.52% |
| 2025 | 11 | −127.60 | −157.10 | −42.41 | 0.49 | 2.49% |
| Jan–Nov 2026 | 10 | −177.57 | −204.11 | +43.69 | 0.12 | 2.21% |

Reject both directions. The signal lost before costs in 2025 and 2026. Its positive 2024 base result failed under greater execution and funding friction. The reverse control lost in the first two stressed windows. Only 32 monthly decisions occurred. A second calculation using the recorded pairs and independently locating stop crossings reproduced 128 monthly results covering two directions and two cost scenarios. These repeated scenarios share history. No forward claim or activation.
