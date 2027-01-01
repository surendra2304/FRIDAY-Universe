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
