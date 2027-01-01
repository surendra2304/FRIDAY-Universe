# FU-X179 · Price rejection and downside resilience

Offline research only. Reuse the two known FU-X171 panels separately, the 42
market set and the 24 market set. Both cover January 2024 through November 2026
and have already been used for other experiments. Membership reflects surviving
contracts and present lot limits. Neither is untouched evidence. No strategy
can be deployed from this comparison.

Freeze both rules before evaluating either. Decide daily at 00:00 UTC using a
window of 181 four-hour opens ending at the prior 20:00 UTC and only the 180
highs ending before that last open. This gap keeps even the most recent
return observable before selection. Use log returns throughout.

* **Rejection** tests whether a failed upside move attracts selling. For each
  asset take the largest log excursion above both adjacent opens during the
  last seven days, divided by its trailing 30-day four-hour return volatility.
  Short the largest standardized rejection and buy the smallest.
* **Resilience** tests how contracts react to common selling pressure.
  Calculate the cross-market median return in every four-hour interval.
  Regress each asset on that median with an intercept over the full trailing
  30 days. Rank by the mean residual in the 18 weakest intervals less its
  mean in the 18 strongest. Buy the most resilient, short the least.

Require pair correlation of at least 0.6 over the same 180 returns. Maximize
the score difference among free contracts, break ties alphabetically and skip
zero differences or zero volatility. No replacement for an unfillable pair.
Reserve both symbols through the full five days even after a protective exit.
Use up to three slots sharing 125 simulated USDT per side, exchange lot rounding
and a maximum 10/3 USDT hedge imbalance. Compare with the exact opposite
directions at the same quantities and times. One 5,000 USDT book per case.

Use the existing FU-X171 execution and independent decimal cash-flow audit.
Base fills at 04:00 UTC with 10 bp per fill, stress at 04:00 with 20 bp per fill
and twice adverse funding, then stressed fills at 08:00. Charge each side
separately. The adverse range includes opposing extremes and costs. Exit the
next open after a loss bound of 10/3 USDT per pair, including funding and gaps.
Observe the 3% daily and 5% drawdown breakers.

Require all six panel and execution combinations to have at least 100 closed
pairs per candidate, net above its reversed control, profit factor at least
1.2, positive results in each entry year and after removing the two best trades
or any one symbol. Reject any candidate with a breaker. Report every scenario
and both controls. Do not promote the reverse side after seeing results.
