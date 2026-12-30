# FU-X160 · Lower exposure and stability of funding

This is a new historical sensitivity test after the FU-X156 shock failures. Keep those files, limits and rejections. Use the same two preselected panels, archive coverage, common lots, 5,000 simulated USDT, funding and pricing clocks, stress and base costs, margin checks and minute fallback. Do not infer future performance from exposure to these known periods.

Allocate eight independent budgets of 550 USDT each. Cap each spot purchase and matching short at 75 USDT each. Do not transfer collateral. Require the full reserve for a new market. Compare the previous funding, basis and persistence rules with passive holding at the same smaller size. Also test two new rules.

* **Weekly floor** requires the weakest of four trailing nonoverlapping seven-day periods to project more than 66 basis points over 60 days. Each funding debit counts twice. This penalizes a windfall concentrated in a single week.
* **Premium** requires a last observed perpetual premium of at least 20 basis points and the persistence score above 66 basis points. Rank on the persistence score. This checks whether the price gap can offset costs when positive funding fades.

Both use the same exit and seven-day funding review as the original rules. Entry and exit prices still come from the next execution open, with a separate four-hour delay. Never assume the premium persists until entry. Retain every year, return, control, stop and undersized sample. Use exactly the FU-X156 pass conditions. In particular, never count a pair of legs as two completed episodes, pool across panels or delays, restart a stopped book or manufacture turnover to reach 100 trades. All results are historical, without any order or account access.

## Results

Reproduce with `python concurrent_minutes.py ARCHIVE_ROOT MINUTE_ROOT report.json --small`. Use the existing four-hour manifests from CONCURRENT_CARRY.md. For the smaller exposures, small_minute_files.json pins 144 minute files. The same separate capture procedure applies with `--small`. The default run still uses the original sizes and manifest.

The table shows net simulated USDT after stress at the first execution open, from January 2024 through November 2026. The last two columns isolate January through November 2026 by marking the portfolio at the start of the year.

|Rule|Development count|Replication count|Development net|Replication net|Development 2026|Replication 2026|
|---|---:|---:|---:|---:|---:|---:|
|Funding|83|81|70.70|41.79|−4.61|−1.55|
|Basis|79|78|71.90|43.54|−3.41|−0.62|
|Persistence|72|69|74.11|45.74|−2.14|−0.86|
|Weekly floor|49|45|76.68|45.43|−0.39|−1.30|
|Premium|1|4|1.50|11.27|0.00|0.00|
|Passive|8|8|54.14|17.96|−1.49|−2.65|

Reducing exposure kept every candidate within the modeled drawdown and daily bounds, including delayed runs. None reached 100 episodes per panel. Earlier gains hide recent weakness. For example, the weekly floor rule earned 2.27 and 1.32 in 2026 under the base assumptions, then lost 0.39 and 1.30 under stress. The premium rule found no 2026 opportunities. All five candidates fail. No orders or permission to use the strategies.
