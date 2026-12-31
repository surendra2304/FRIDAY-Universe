# FU-X165 · Require evidence of recent cost recovery

This is an exploratory follow-up after inspecting FU-X164. All three market groups have already been used. Compare two additional gates against the unchanged FU-X161 funding rule and cash, using the same distinct 10, 8 and 12 market panels and the same eight allocations. Retain the passive and original-exit results from the parent studies. No asset substitutions. A positive historical result does not authorize a trade.

At each existing decision use exactly the 180 four-hour bars ending four hours before midnight. Price an equal-quantity hypothetical hedge from the first spot and perpetual opens to the final closes. Include basis changes, the actual quantity-normalized settled payments after the opening bar through the last completed bar, double funding debits, and subtract 19 and 14 basis points per spot and perpetual execution respectively. A payment at the hypothetical opening is excluded. This comparison describes recent market conditions, with no retroactive position or trade count.

* **Month** requires this trailing hedge to be net positive.
* **Both halves** additionally requires gross stressed hedge cash in each consecutive 15-day half to exceed half the total projected execution bill. Attribute price changes from the opening marks to the midpoint closes and from those same closes to the final closes. Allocate a midpoint boundary payment to the second half.

Both gates retain the original 66 basis point rate projection threshold and positive weekly rate, original rankings among passing markets, common lot checks and cost-aware exits. Signals are identical between base and stressed paths. Charge the full cost model to actual simulations even though the historical signal included costs.

Before crediting either gate, require every original risk and annual condition and at least 100 episodes separately for each panel, at both stressed delays. Require superior net to both the unchanged funding rule and passive. Keep the baseline outcomes byte-equivalent numerically to their published profiles. Keep controls and negative results. No pooling, forwarding signals to the trading daemon or relaxing the pause.

## Reproduction and outcome

Run `python carry_payback.py prior external minutes report.json`. Use the original FU-X161 and external FU-X164 public price and calendar stores, respectively. The combined minute manifest pins 278 files. An isolated fresh capture requires the same separate-copy procedure as FU-X164, this time with no carry_payback_minutes.json and passing `--capture`. Compare report.json to carry_payback_results.json. The code checks the baseline, independent cash reconstruction and annual components before determining whether a rule passed.

Stressed results at the first execution open, in USDT per independent 5,000 USDT simulation. The columns marked 2026 cover January through November. Every row uses the same funding projection and cost-aware exit.

|Panel and gate|Hedges|Total net|2026 net|Drawdown %|
|---|---:|---:|---:|---:|
|Development baseline|42|94.59|4.91|3.57|
|Development month|30|86.99|1.41|3.54|
|Development both halves|27|84.69|0.73|3.54|
|Replication baseline|45|58.26|1.86|3.81|
|Replication month|31|56.21|1.40|3.40|
|Replication both halves|27|54.49|0.84|3.48|
|External baseline|133|44.08|−22.53|3.79|
|External month|117|45.70|−19.50|3.62|
|External both halves|96|49.09|−11.49|3.62|

Both gates failed. The stricter rule reduced the external loss during 2026 while dropping below 100 episodes. It had negative external results in both 2025 and 2026, at both delays. The additional filters also reduced overall net in both of the other panels. Performance on a known path cannot prove a future cash advantage. No operational change.
