# FU-X160 · Lower exposure and stability of funding

This is a new historical sensitivity test after the FU-X156 shock failures. Keep those files, limits and rejections. Use the same two preselected panels, archive coverage, common lots, 5,000 simulated USDT, funding and pricing clocks, stress and base costs, margin checks and minute fallback. Do not infer future performance from exposure to these known periods.

Allocate eight independent budgets of 550 USDT each. Cap each spot purchase and matching short at 75 USDT each. Do not transfer collateral. Require the full reserve for a new market. Compare the previous funding, basis and persistence rules with passive holding at the same smaller size. Also test two new rules.

* **Weekly floor** requires the weakest of four trailing nonoverlapping seven-day periods to project more than 66 basis points over 60 days. Each funding debit counts twice. This penalizes a windfall concentrated in a single week.
* **Premium** requires a last observed perpetual premium of at least 20 basis points and the persistence score above 66 basis points. Rank on the persistence score. This checks whether the price gap can offset costs when positive funding fades.

Both use the same exit and seven-day funding review as the original rules. Entry and exit prices still come from the next execution open, with a separate four-hour delay. Never assume the premium persists until entry. Retain every year, return, control, stop and undersized sample. Use exactly the FU-X156 pass conditions. In particular, never count a pair of legs as two completed episodes, pool across panels or delays, restart a stopped book or manufacture turnover to reach 100 trades. All results are historical, without any order or account access.
