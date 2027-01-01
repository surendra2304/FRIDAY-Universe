# FU-X184 · Whole-lot hedge imbalance

## Fixed sensitivity test

The FU-X183 rule skipped 52 eligible primary weeks in the development set
when independently rounding six legs created a net imbalance above 5 USDT.
Check whether this explains the losses. Reproduce the original fit and all
original weekly decisions first. Keep every prior rejection on the record.
Change only how oversized exposure is reduced after rounding. Include the
opposite and momentum controls. Keep the same fills, cost and delay cases,
ranking, lookbacks, drawdown and annual gates as FU-X183. The names and dates
remain previously examined data.

Keep every already feasible order exactly as it was. If an individual lot
is infeasible, reject the whole basket as before. Otherwise reduce only the
larger side when the mismatch exceeds 5 USDT. Scale all three quantities
on that side in proportion to the smaller total divided by the larger total,
rounding down to whole lots again. Recheck quantity and notional constraints,
sign, per-leg cap and imbalance. Reject if still out of bounds. No second
attempt, asset substitution, sign change, increased quantity or risk reset.
Retain a common schedule for model, reverse and momentum. Report incremental
coverage and the contribution of added weeks separately from any positions
lost to earlier halts. Recompute each matched trade individually. A different
cash path can produce earlier risk halts. Do not force any trading results
past those halts. This is a simulation only.
