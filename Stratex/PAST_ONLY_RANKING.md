# FU-X183 · Weekly forecasts learned from completed baskets

## Protocol

This test replaces a fixed laggard rule with a single weekly model. It uses
previously examined public histories from FU-X171. The dates and names have
been seen. Only the fit for a particular week is out of sample with respect
to its labels. No unseen market or forward performance claim is warranted.

Exclude BTC. Train on the same 41 contracts only. Each Monday at 00:00 UTC
use past four-hour opens through Sunday 20:00 and the 180 preceding complete
highs, lows and funding observations. Compute eight cross-sectional features.

1. Log price changes over 1, 7 and 30 days.
2. Standard deviation of 30 days of four-hour log returns.
3. Position of the last observed open in the preceding 30-day trading range,
   bounded to that range, using its midpoint for zero range.
4. Seven-day sum of funding per unit divided by each corresponding open.
5. Fraction of positive four-hour moves over seven days.
6. Recent seven-day volatility divided by the 30-day measure, zero if flat.

Transform each column to a centered percentile between −1 and 1 with average
ranks for ties. Label each past week with a contract's six-day simple return
for a long position less funding at its actual payment schedule, divided by
the opening price. Include the exit settlement, exclude the entry one. Rank
those outcomes within their own week. Labels always use Monday 04:00 to Sunday
04:00 UTC. Fit a linear ridge model minimizing mean squared error plus 0.05
times the sum of squared coefficients, with no intercept. Use the most recent
52 eligible weeks, starting after 26 complete training weeks. Refuse any
label closing at or after the forecast timestamp. Do not tune parameters on
any results. Apply exactly the same coefficients to the 24 separate contracts
with features ranked inside their own group. Never use their outcomes for fit.

Trade the highest three against the lowest three scores. Use the same basket
with reversed signs and a seven-day momentum ranking as controls. Resolve ties
by symbol except for a tie straddling the third slot, which invalidates that
week. Each leg is limited to 50 simulated USDT and rounded down to venue lots.
Require both rankings to satisfy lot constraints and 5 USDT maximum net
exposure. Count one basket per eligible week. Each case starts with 5,000
USDT. Keep the FU-X182 six-day holding period, primary and delayed entry
times, separate fees and funding, next-open guard, risk and rejection limits.
Use the same weekly predictions for all execution delays.

Require both panels to pass every case with at least 100 closed baskets,
profit factor of at least 1.2, positive annual net, no 3% daily or 5% overall
breach, positive net excluding the best two weeks or every week with any
single asset, and higher net than both controls. A halted control vetoes
the comparison. Report every failure. No order interface, approved trading
rule or automatic rollout.

## Results

The protocol was published at 55bfd9e73. Use the FU-X171 inputs from the
other historical panels. Compare stdout against research/pair_stress/rank.json.

    python past_only_ranking.py archive49 archive164 archive171 rank-ledger.json

The ledger records all 122 coefficient vectors and the last label timestamp
used for each. Every fit was checked separately against an augmented least
squares system with a square root penalty. All coefficients agreed to within
1e-11. The first prediction on August 5, 2024 used data through August 4
at 04:00 UTC for the latest training label. The last forecast on November 30,
2026 lacked an exit inside the archive. Exactly 121 forecasts had a complete
evaluation horizon. Every case uses its own 5,000 simulated USDT book.

| Panel | Case | Closed baskets | Net | Profit factor | Drawdown | Without best two |
|---|---|---:|---:|---:|---:|---:|
| 41 | Base | 69 | −85.18 | 0.72 | 3.50% | −120.96 |
| 41 | Stress | 69 | −114.39 | 0.63 | 3.94% | −148.55 |
| 41 | Delay | 69 | −115.45 | 0.64 | 4.02% | −145.23 |
| 24 | Base | 121 | −16.86 | 0.97 | 3.92% | −145.58 |
| 24 | Stress | 98 | −179.29 | 0.66 | 5.01% | −304.95 |
| 24 | Delay | 118 | −220.15 | 0.69 | 5.17% | −329.86 |

Both panels fail. The transfer run had 33.01 of gross price profit and 22.24
of funding, less 72.11 of modeled costs at base execution. Both higher-cost
cases hit the drawdown limit. Control halts prevent matched comparisons in
several cases. Alternative executions and directions overlap. All 1,605
basket outcomes passed the six-leg decimal cash audit.

On the 41-contract panel 52 primary weeks were ineligible because of the
net exposure limit after lot rounding. The model failed the limit on 33
weeks, momentum on 36, and both on 17. No invalid lot was accepted.
The historical result remains rejected even if a different sizing plan
could have traded more often. Nothing was deployed.
