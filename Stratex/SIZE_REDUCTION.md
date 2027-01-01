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

## Results

The protocol was fixed at dba0a1ec2. Use the original FU-X171 inputs and
compare stdout with research/pair_stress/reduced.json. The program first
requires exact reproduction of the original FU-X183 report.

    python size_reduction.py archive49 archive164 archive171 reduced-ledger.json

These figures cover the model. All 1,730 basket outcomes including controls
passed the cash cross-check. The count column includes all simulated exits
before each halt. The last column excludes the two best trades.

| Markets | Case | Before | After | Added net | Total net | Profit factor | Drawdown | Without best two |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 41 | Base | 69 | 120 | +89.18 | +4.00 | 1.01 | 2.47% | −48.30 |
| 41 | Stress | 69 | 120 | +43.58 | −70.81 | 0.85 | 3.51% | −121.42 |
| 41 | Delay | 69 | 120 | +44.20 | −71.25 | 0.85 | 3.20% | −115.49 |
| 24 | Base | 121 | 121 | 0 | −16.86 | 0.97 | 3.92% | −145.58 |
| 24 | Stress | 98 | 98 | 0 | −179.29 | 0.66 | 5.01% | −304.95 |
| 24 | Delay | 118 | 120 | +7.37 | −212.78 | 0.67 | 5.10% | −322.49 |

The development replay retains each of the 69 original entries, directions,
quantities and trade cash flows at each delay. The extra 51 weeks made
a large difference, but the positive base result depends on a few weeks.
The transfer set added only one eligible delayed date. The changed equity
path allowed one additional already eligible week before the breaker, so
there are two extra executed weeks. Both stressed transfer runs still halted.
No qualification or deployment. Selection on the 51 added weeks would
use outcomes already seen and would be a separate, unvalidated hypothesis.
