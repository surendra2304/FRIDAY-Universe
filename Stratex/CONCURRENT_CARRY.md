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
