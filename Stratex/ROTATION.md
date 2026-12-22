# FU-X113 · Relative strength across six perpetual markets

Historical experiment only. Use the FU-X107 six USD-M archives on their exact four-hour UTC grids. All have already been inspected in other studies. No tuning, no selection of subperiods and no trading interface.

Reset to 10,000 hypothetical USDT each January. On the first UTC open each month with 31 days of history in that year, rank the six assets by the trailing 30-day price return ending a full day earlier. Measure open to open. Break ties by symbol, skip an entirely flat ranking. Buy the strongest and short the weakest, targeting 500 USDT per leg rounded down with the research steps. Reverse the ranking as a control. Fully exit every month before resetting. The last interval ends at the last four-hour close in December (November for 2026). No reinvestment.

Apply 5 bps commission and 5 bps slippage each way. Stress uses 15 bps slippage and doubles funding debits only. Use the public mark-open approximation and pay settlements only on positions held before each boundary. A 10% contract-price stop exits at the worse of trigger and gap open. If one leg stops, exit its survivor at the next open, with no replacement until the next monthly decision. Record simultaneous adverse intrabar extremes capped by the modeled stop execution and both exit costs as a conservative drawdown scenario. Gaps inside candles, missing fills, liquidity, liquidation and unmodeled exchange outages remain risks.

Require positive stressed net above the reversed control in each of 2024, 2025 and January–November 2026. Require drawdown at most 5% and profit factor at least 1.2 in each stressed period using monthly pairs as units. Missing data blocks a result. Even a pass would require independent replication and prospective testing.
