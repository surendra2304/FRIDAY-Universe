# FU-X159 · Timing and failed continuation after Heikin-Ashi signals

## Frozen replication protocol

The demo diagnosis was exploratory. A three-day reversal and a short two-candle continuation were selected after inspecting that sample. Test both directions independently, plus a failed continuation rule. Use two disjoint groups of six pre-2022 perpetual USDT contracts from currently trading markets absent from both the existing public research archive and the recent demo sample. Take the first twelve alphabetically before requesting returns. This is a survivor sample. These are separate markets for this test and share calendar risk.

1. 1000SHIB, 1000XEC, ALICE, ANKR, ARPA, AXS
2. BAND, BAT, BEL, BTCDOM, C98, CELO

Use January 2025 through November 2026, four-hour klines and exchange funding valued at mark opens. Validate archives against published digests. No market substitutions or silent gap fills.

Use the registered one-candle and two-candle four-hour masks with 260 completed bars of warmup. For each mask, compare the original sign to its inverse. One-candle trades expire after 18 bars (72 hours), two-candle trades after one bar (4 hours). The additional failure rule takes the inverse one-candle signal only when the following close has already crossed the midpoint of the signal bar against the signal. Use that following bar as confirmation. Enter at the first open at least four hours after the last input closes. Repeat with a further four-hour lag. Choose the strongest signal by largest 14-period ATR divided by signal close among simultaneous opportunities, breaking ties by symbol. No replacement choice if the selected quantity fails lot filters.

Use one open position across each panel. Budget 5,000 simulated USDT and 5 USDT of planned risk per trade including stressed costs. Cap notional at 125. Use an adverse stop two signal-bar ATRs away with adverse opening gaps, plus the time exit. Always include exit-boundary funding, exclude the entry payment and withhold uncertain intrabar credits on a stop. Charge 10 basis points per side normally, then 20 per side and twice all funding debits. Check intrabar liquidation equity, halt at 3% daily loss or 5% drawdown. Carry cash between years and through any halt. Leave the last 18 bars unavailable for initiating three-day trades. Do not overlap trades or re-enter in the exit bar.

Evaluate each arm separately at both delays under stress. Require 100 completed trades per panel, positive net results in each entry year and overall, profit factor at least 1.2, positive net without the two largest gains, no risk halt and better total net than its opposite control (compare failed continuation against both unfiltered one-candle sides). An incomplete panel precludes qualification. No orders or runtime changes. Even a historical pass would require prospective validation.

## Outcome

Run `python ha_time_exits.py ARCHIVE_ROOT report.json` with Binance Vision monthly futures/um files under klines, markPriceKlines and fundingRate, including the daily June 29 mark supplements and hourly marks flagged in ha_time_panel.json. Hashes are for original ZIP bytes. On June 24, 2026 the 04:00 UTC payment is absent for ALICE, ANKR and AXS. The public fundingRate endpoint independently returned only 00:00, 08:00 and 12:00 for the inclusive 12-hour query. The replay verifies the exact agreement of symbol, timestamps and rates with ha_time_settlements.json. No missing amount is imputed. A different gap fails validation.

Each column below is a separate simulation. Numbers are net simulated USDT under stress. The second delay adds four hours.

|Rule|First panel|First delayed|Second panel|Second delayed|
|---|---:|---:|---:|---:|
|One candle, 72 hours|−135.01|−200.95|−225.68|−250.09|
|Inverse one candle|+40.61|−161.82|−56.22|−147.64|
|Two candles, four hours|−250.03|−249.96|−249.15|−247.78|
|Inverse two candles|−241.87|−247.59|−248.37|−246.30|
|Failed continuation|−95.41|+107.17|−48.92|−166.02|

All five failed. The first inverse one-candle run had a profit factor of 1.07 over 269 trades. Its sign changed under delay and in the other panel. The failed continuation rule had one profitable stressed run, with three negative counterparts. Both four-hour rules hit the conservative drawdown stop under stress on each panel at each delay. Reported counts are per run. Scenarios overlap and must never be pooled as evidence of independent trades. The masks, ATR risk, time exits and uniform capital budget differ from the actual demo portfolio. No recommendation to trade.
