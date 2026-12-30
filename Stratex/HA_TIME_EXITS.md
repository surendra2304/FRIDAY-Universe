# FU-X159 · Timing and failed continuation after Heikin-Ashi signals

## Frozen replication protocol

The demo diagnosis was exploratory. A three-day reversal and a short two-candle continuation were selected after inspecting that sample. Test both directions independently, plus a failed continuation rule. Use two disjoint groups of six pre-2022 perpetual USDT contracts from currently trading markets absent from both the existing public research archive and the recent demo sample. Take the first twelve alphabetically before requesting returns. This is a survivor sample. These are separate markets for this test and share calendar risk.

1. 1000SHIB, 1000XEC, ALICE, ANKR, ARPA, AXS
2. BAND, BAT, BEL, BTCDOM, C98, CELO

Use January 2025 through November 2026, four-hour klines and exchange funding valued at mark opens. Validate archives against published digests. No market substitutions or silent gap fills.

Use the registered one-candle and two-candle four-hour masks with 260 completed bars of warmup. For each mask, compare the original sign to its inverse. One-candle trades expire after 18 bars (72 hours), two-candle trades after one bar (4 hours). The additional failure rule takes the inverse one-candle signal only when the following close has already crossed the midpoint of the signal bar against the signal. Use that following bar as confirmation. Enter at the first open at least four hours after the last input closes. Repeat with a further four-hour lag. Choose the strongest signal by largest 14-period ATR divided by signal close among simultaneous opportunities, breaking ties by symbol. No replacement choice if the selected quantity fails lot filters.

Use one open position across each panel. Budget 5,000 simulated USDT and 5 USDT of planned risk per trade including stressed costs. Cap notional at 125. Use an adverse stop two signal-bar ATRs away with adverse opening gaps, plus the time exit. Always include exit-boundary funding, exclude the entry payment and withhold uncertain intrabar credits on a stop. Charge 10 basis points per side normally, then 20 per side and twice all funding debits. Check intrabar liquidation equity, halt at 3% daily loss or 5% drawdown. Carry cash between years and through any halt. Leave the last 18 bars unavailable for initiating three-day trades. Do not overlap trades or re-enter in the exit bar.

Evaluate each arm separately at both delays under stress. Require 100 completed trades per panel, positive net results in each entry year and overall, profit factor at least 1.2, positive net without the two largest gains, no risk halt and better total net than its opposite control (compare failed continuation against both unfiltered one-candle sides). An incomplete panel precludes qualification. No orders or runtime changes. Even a historical pass would require prospective validation.
