# FU-X162 · Public demo quote control for smaller hedges

The funding rule in FU-X161 is the simplest of three retrospective signals that stayed profitable in each sample year in both groups. Its trade count is insufficient. Before looking at today's quotes, freeze the following prospective availability and cost control across all 18 symbols in FU-X160. No exchange account, keys, orders or changes to running code.

Use the latest UTC midnight and the same 180 four-hour funding buckets ending four hours before then. Require every scheduled eight-hour demo funding receipt and positive trailing seven-day funding after doubling debits. Compare twice the resulting 30-day total with 66 basis points. Quote each candidate once on public testnet spot and demo USDT futures, in order of the two panels and then by symbol. Keep unavailable markets visible. Retain the first snapshot even if any symbol fails. This is a quote observation after the decision, not a reconstruction of a midnight fill.

Size each independent observation at most 75 USDT per leg using common increments, both markets' quantity and notional limits and the 20 displayed price levels. Reject stale or crossed books, receipt skew above 1.5 seconds and basis dislocations over 1%. Charge both spreads and price impact, ten basis points per spot execution, five per futures execution and another nine per leg per execution under stress. Report the immediate cost of cancelling exposure and whether the historical projection covers that observed stress cost. The projection is hypothetical. No asset selection or portfolio profit claim.

For an observation at least seven days later, hash the original input, use the same quantities and price the inverse transactions including every funding payment during the interval. Reject missing, stale or off-grid marks. Report missing exposures, never substitute instruments or drop losses. A matched quote is still not an execution. These controls cannot provide eight weeks of forward trading, a commissioned fill or an independent review.

## Frozen December 30 observations

The original research/small_funding/dec30.json has SHA-256 `cf2c86b6ca97597b91b07ff3c04e33818a8121cecd3336f8f761a270f49d99ad`. Run `python paper_funding.py assess research/small_funding/dec30.json report.json` to reproduce the opening assessment. All 18 quote pairs were usable. Ten passed the rate-only screen. On NEAR the projected 74.8 basis points fell short of 90.2 basis points of stressed execution costs. Nine projections exceeded modeled costs. No investment or return was measured.

The last opening quote arrived at 12:10:13.145 UTC. The earliest permitted seven-day assessment is January 6, 2027 at 12:10:13.145 UTC. Run `python paper_funding.py follow research/small_funding/dec30.json later.json`. It rejects a changed source or a premature request before fetching the closing quotes. The output preserves failed observations. No scheduled service was installed.
