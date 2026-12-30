# FU-X155 · Can several fully funded hedges pay their way?

Locked before scoring. Each episode buys spot and shorts exactly as many units of a linear USDT perpetual. Use a 5,000 USDT simulation, six isolated 700 USDT budgets, and a maximum of 175 USDT per spot leg and per short. Reserve the remainder of each budget for that short only. Keep 800 unallocated at inception. Use the common quantity step and the observed market lot and notional constraints. No leverage on spot, transfers, forced turnover to increase sample size or favorable assumptions about financing idle funds.

At midnight UTC require a full 30 days of rates, using the last bar that finished at least four hours earlier. For projections, count negative funding twice. Compare three predeclared entry rules.

* **Funding** projects the last 30-day total twice.
* **Basis** adds the last known futures premium over spot, capped at ±30 basis points.
* **Persistence** adds the same capped premium to the lower of the 60-day projections from trailing seven and 30 days.

Demand a score above 66 basis points and positive trailing seven-day funding. Sort descending, breaking ties alphabetically. Each market remains ineligible while held. Leave on a futures discount of at least 40 basis points or after seven days if the trailing stressed week is nonpositive. No same-day replacement of a closed symbol. Also measure holding the first six alphabetically from the same starting date. No rate or basis exits for that control. De-risk all rules at the next open if a short's mark high exceeds twice its entry. Stop on a failed collateral check, 3% daily loss or 5% drawdown. Flatten remaining holdings at the next open after a risk stop and at sample end. Treat a margin failure as an invalid simulation.

Run each rule independently at the decision open and a four-hour delay. Pay spot taker 10 and futures taker 5 basis points per side, plus two basis points per side per leg normally or nine under stress. Stress doubles negative funding without boosting positive receipts. A payment on an execution boundary belongs only to outgoing inventory. Check synchronized open and close liquidation equity and a separate conservative risk bound pairing within-bar adverse extrema, with favorable extrema first. Use the adverse bound for rejection. Mark short maintenance at 1% plus closing costs. Never report a simulated hedge as a demo trade.

Run January 2024 through November 2026. Development uses BTC ETH SOL BCH LTC XRP ADA DOT LINK BNB. Replication uses AAVE ATOM AVAX DOGE ETC NEAR TRX UNI. These data have appeared in different historical studies. A candidate needs 100 completed hedge episodes per panel at each stressed delay, positive annual marked results, net profitability above cash and the passive control, PF at least 1.2, positive net after the best two are excluded and no risk stop. Report every arm. No authority for demo orders. A future untouched panel and execution proof remain necessary regardless of outcome.

## First pass

Run `python concurrent_carry.py ARCHIVE_ROOT report.json` from Stratex. Use the same Binance Vision klines, markPriceKlines, fundingRate and spot files pinned in the original and replication carry manifests and both family manifests. Spot trading constraints are in concurrent_spot.json. Futures quantity constraints come from the existing demo_filters.json and neutral_filters.json. These are snapshots. They do not establish historical fillability, short access, current collateral availability, fees charged in base currency, recovery from leg failure or simultaneous execution.

Both panels stopped in February 2024 after six hedges. At the first delay the stressed funding rule returned +9.24 simulated USDT on development and +2.63 on replication. The conservative bounds reached 5.66% drawdown and 3.79% daily loss respectively. The bound pairs a spot low with a perpetual high and the reverse, even if those prices occurred at different times. It cannot establish an actual intrabar breach. All candidates fail this test. Any finer-grained follow-up must retain these original results, synchronize prices and disclose residual uncertainty.

## FU-X156 · Intrabar verification protocol

The four-hour bound already rejected every rule. In this separate follow-up keep identical signals, symbols, capital, costs, funding, position limits, exit rules and qualification gates. When a portfolio candle spans at least 200 USDT from best to worst or the coarse interval could trigger a daily or drawdown stop, require all 240 one-minute bars for both legs of each open hedge. Require exactly aligned timestamps and reconcile each leg's open, high, low and close to the four-hour archive. Reject partial responses and mismatches. Use no later information for order decisions. Price intrabar risk only after the original orders have been set. Apply opening-boundary funding once. Retain the original four-hour margin guard.

For each minute sum simultaneous adverse extrema and separately sum favorable extrema across all legs. Keep the conservative favorable-first sequence even within a minute. Use the maximum and minimum across those synchronized minutes as a conservative bound for this four-hour window. Never relax the risk limits when the finer bound also fails. No candidate earns credit from a truncated replay or unresolved evidence. Publish the original and refined outcomes separately.

### Minute replay

Run `python concurrent_minutes.py ARCHIVE_ROOT MINUTE_ROOT result.json` in the Stratex directory. The 1,070 files in concurrent_minute_files.json cover 256,800 one-minute observations across both legs. Each file contains a gzipped compact JSON array of 240 Binance OHLC records with the opening millisecond first. The manifest pins uncompressed bytes. For a fresh capture, use an isolated copy without the minute manifest, an empty directory and `--capture`, then compare the new manifest and report with the committed ones. The default offline replay requires complete digest coverage. The original four-hour run still produces concurrent_results.json.

The following are independent historical simulations with adverse funding and transaction costs at the first decision open. The account size in each case is 5,000 simulated USDT. Net includes final liquidation. DD and daily loss are conservative upper bounds, not exchange observations.

|Panel|Rule|Hedges|Net USDT|DD %|Daily loss %|
|---|---|---:|---:|---:|---:|
|Development|Funding|42|134.84|6.59|2.59|
|Development|Basis|40|137.39|6.59|2.59|
|Development|Persistence|36|143.18|5.31|1.96|
|Development|Passive|6|82.57|3.88|1.99|
|Replication|Funding|52|102.43|5.76|2.55|
|Replication|Basis|51|102.36|5.77|2.55|
|Replication|Persistence|44|108.39|5.76|2.54|
|Replication|Passive|6|56.96|4.26|1.97|

The refined bounds clear the February 2024 artifact. All three active rules stop during the 10 October 2025 shock in both groups, including the delayed runs. With no completed 2026 and fewer than 100 hedges, none qualifies. For example, the replication funding rule's bound during the 20:00 UTC bar narrowed from 1,041.58 to 304.05 USDT. Minute highs and lows can still occur at different times. The adverse bound alone cannot prove an actual breach. The complete report in concurrent_refined.json includes each affected interval and the separate control paths. Replaying the pinned input twice produced identical summaries and event ledgers.
