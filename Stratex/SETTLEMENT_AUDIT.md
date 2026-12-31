# FU-X142 · Demo settlement attribution

This is read-only evidence for an independently established flat demo reset. Use a local copy of the position tags and the existing DemoFuturesReader in the private Stratex runtime. Never put account exports, credentials, balances or position records in this repository.

Call `measurement.demo_settled_book.collect(reader, tags, grant_time_ms)`. Use the exact timestamp of a verified 5,000 USDT re-grant with zero starting inventory. Neither a reset inferred from ledger times nor an arbitrary rolling window is supported. All relevant instruments must be linear USDT demo futures in one-way mode. Require fee or realized receipts for every market. If a trade with neither receipt could precede the earliest identified fill, supply the complete independently exported trades to `reconcile` instead. Refuse saturated pages, moving wallets and settlement ambiguity. The reader cannot infer omitted zero-cost flat cycles.

Each commission and realized payment must agree with the venue trade ID, symbol, sign, amount and UTC second. Funding belongs to the active position. If a trade shares the funding second the ownership is uncertain and the report is refused. Position tags may assign a strategy only by a unique demo symbol, entry order and matching direction. Ambiguous or mixed ownership stays unattributed. Exposure added to an existing position and partial exits remain in the same episode until quantity returns to zero.

The closed and open groups separately include realized P&L, paid commissions and signed funding. The open group's net excludes unrealized P&L. The cash identity must match the wallet exactly, and the signed inventory must match open positions. This does not certify the local fill ledger, fill prices, available collateral or forward eligibility. It cannot clear a latch, change a stop or authorize trading.

## FU-X143 · Private replay of pre-entry loss controls

Use the optional include_episodes flag and feed the returned episodes to measurement.preentry_study.simulate. Keep the caller's raw data private. Control excludes the two proof trades. Budget stops an owner when cumulative closed loss reaches 25 USDT on a 5,000 grant. Streak stops after three negative closing timestamps in a row. Either applies both. A close becomes eligible only after a full minute. Never remove an already opened sibling position. Same-time settlements are combined for each owner.

Two exploratory concentration checks were added after observing the first comparisons. One active episode per owner and one new episode per UTC day per owner use independent simulations. Exact timestamp ties are suppressed for the limited policies. An incomplete episode remains open for the concurrency check. Report open counts separately, with no open-position profit credited. These are historical diagnostics on the observed opportunity set. They cannot forecast the signals that the daemon might have selected after rejecting a trade. Existing exclusions and the global pause remain unchanged.

## FU-X147 · Private ledger comparison

Pass the private parsed fill ledger as `booked_rows=rows` to collect or reconcile. Only Binance futures FILL rows exiting since the verified grant enter the comparison. Local times are epoch seconds. Exchange times are milliseconds. Rows spanning the grant are reported separately. Match order references by exact symbol and role, keeping all fills through the return to zero inventory. Conflicting and duplicate claims cannot take credit. A single known order can identify the relevant episode for diagnosis but cannot earn a matched classification. Inspect linked_issues separately for mismatched economic fields, owner, size, side and local exits more than one second before the last venue fill. Cash differences over one USDT atomic unit are flagged, with even smaller differences included in the arithmetic.

Reproduce with `python -m pytest -q tests/test_demo_reconciliation.py -k 'bridge or settlement'`. Subtract stale and unlinked local net from reported net. Add the gross, fee and internal arithmetic adjustments, linked closed funding, unlinked exchange net including its funding, and open settled cash. The sum must reproduce the independently reconstructed wallet movement. Private account evidence stays outside version control. A zero residual measures arithmetic coverage only. It neither fixes historical booking errors nor proves that forward requirements were met.

## FU-X150 · Preserve an observed equity breach

For one independently verified flat 5,000 USDT demo grant, obtain the complete private USDT income history through the last observation. In stop_budget_audit.py call wallet_path with those receipts, the grant timestamp in milliseconds and a chronological list of snapshot (t, end) pairs in epoch seconds. Reject any additional transfer, duplicated receipt, overlapping window or settlement while a snapshot was being gathered. Call observed_drawdown with the same stop-budget snapshots and the wallet path. It rejects mismatched wallets, mark checks that differ by over one cent and changing daily baselines. Preserve the list of excluded observations separately with the reason each failed.

The peak begins at the grant and incorporates marked equity including floating P&L. Use the full history each time. The first observed 5% breach survives recovery. The reported maximum is a lower bound when captures are sparse. An unobserved daily breach remains possible even when the observed daily flag is clear. Supply independent source and completeness evidence outside the public repository. This diagnostic never certifies coverage or authorizes entries. The tests use synthetic snapshots only.

## FU-X157 · Was the loss caused by exit execution?

Call `measurement.demo_bracket_cost.fetch_brackets(reader, trades, start)` with a read-only demo reader and trades from the same grant as the settlement audit. Recheck the wallet after both reads. Call `diagnose(income, trades, positions, tags, wallet, start, brackets)` on the coherent snapshot. Keep raw fills, stop histories, owner labels and account results private. The output never authorizes entries.

The diagnostic first requires the complete exchange cash and inventory reconciliation. It pairs closing fills only by symbol and actual exchange order ID. Only finished close-position mark-price stops and take profits are eligible. A mismatched side, quantity, timestamp or average invalidates the result. The aggregate price must be exact for a single fill. A multi-fill average can differ by half the final decimal place as published, capped at 0.000005. All calculations use individual fills.

Positive gap is adverse for either side. For a sell, the gap is the sum of quantity times trigger minus execution price. Reverse the sign for a buy. Actual plus signed gaps is a sensitivity calculation holding commissions, funding, order sizes, entry prices and unmatched execution prices fixed. Mark versus contract basis, price movement through the threshold and execution all contribute. A market order does not guarantee the trigger price. Incomplete coverage remains explicit and cannot establish the effect across all orders.

Run `python -m pytest -q tests/test_demo_reconciliation.py -k bracket`. The fixtures include a split short exit, partial matches, other markets reusing order IDs, duplicate claims, inconsistent terms, a saturated page and a non-demo reader.

## FU-X166 · Does an earlier funding exit improve actual demo entries?

Freeze a read-only historical sensitivity study on the same reconciled grant before pricing. Use every flat-to-flat episode and each position still open, retaining the two gate probes separately in the accounting total. Do not use a closed-trades-only subset to select a rule. Compare two independent triggers and their union.

* Cumulative net funding cost reaches 20 basis points of outstanding entry notional.
* Three consecutive settlement debits, reset by a zero or a credit.

Apply only the first trigger in each episode. Price the outstanding quantity at the first whole-hour contract opening strictly after the trigger, and again in a separate scenario one hour later. Require an available, completed demo minute candle at the exact instant. If the original position was already closed, changed quantity, or had another payment before or in the execution second, keep actual results unchanged and count it as superseded. Treat an unobserved future execution as pending. Keep all realized receipts, commissions and funding to that point. Apply a new all-in exit allowance of 20 basis points, repeated at 40 basis points. No replacement positions.

Reconcile actual cash and marked equity first. Other than hypothetical exits, value the original open positions at their observed unrealized profit with no added closing cost. Keep closed and open effects separate. Require an improvement even without the best intervention, at both delays and both costs, before considering a prospective test. This is an exploratory diagnosis of known orders. It cannot establish drawdown safety, alter a position, reset alerts or certify profitability.

### Reproduction

Use an internally consistent demo account snapshot. Each nonzero position needs positionAmt, positionSide, entryPrice, notional, symbol and unrealizedProfit. Supply the same income, trades including prices, tags, USDT wallet and grant start used by the reconciliation. Check for a moving balance. Run `measurement.demo_funding_exit.needed(income, trades, positions, observed)` to enumerate exact (symbol, minute start in milliseconds) keys. Supply each entry in quotes as a three-element list of opening timestamp, opening price and closing timestamp from the public demo contract one-minute kline. The observation cutoff is an integer millisecond at or after the original snapshot. Supply the account's total unrealized USDT profit separately as floating. Call `compare(income, trades, positions, tags, wallet, start, observed, floating, quotes)`. Refuse a moving balance on collection. Keep the underlying exports and results private.

The calculations compare marked equity at a single point. They cannot reconstruct a continuous drawdown path. The gain from an earlier close may shrink or reverse when an open baseline position closes. A positive sensitivity can reflect a shorter time in the market rather than information in the funding direction. Check against a time-based control before using the finding. Run `python -m pytest tests/test_demo_reconciliation.py -k funding_exit` for synthetic replay tests.

## FU-X167 · Matched holding-time control

The previous repeated-debit comparison had no time control. Freeze one before examining it. For every original episode, contrast the first three consecutive debits with the third recorded funding settlement of any sign, regardless of rate or amount. Keep all exposures and timings, quantity changes, budget, fees, missed targets, marked open inventory and prior evidence checks as in FU-X166. Both rules get the same snapshot.

Count a different effect per episode only once. A rule with no intervention retains that episode's actual result. Subtract the time-only result from the debit-rule result on that same episode. Reconcile the aggregate difference to the difference of both independent cash totals. Also remove the single largest positive difference and report the residual. Require no pending target and positive debit-rule improvement over the original book and over the time control, even after removing the best contribution, for every delay and cost scenario. A positive pass would still need an independent prospective evaluation.

For the comparison pass `timing_control=True` to both `needed` and `compare`. The original default behavior is unchanged. The separate control counts recorded funding events, including credits. It can differ from 24 clock hours depending on funding schedule and missing zero-amount receipts. In the observed replay the third recorded payment alone reduced the hypothetical loss more than waiting for three debits at both delays and costs. Neither result establishes profitability or supersedes the live protective exits. Raw results stay private.

## FU-X168 · One forward funding settlement, demo only

Before 08:00 UTC on December 31, 2026 take one read-only account snapshot and capture demo premiumIndex for the open USDT positions. Preserve the first eligible snapshot privately with its exact input digest before payment. Use the displayed lastFundingRate as an estimate, never as the payment. Compute estimated cash as negative signed quantity times mark times rate. Project separately how many debits could exceed a one-way exit allowance of 20 or 40 basis points in the absence of price changes. No orders.

Require fresh, aligned inputs no more than 10 minutes before that settlement. Reject moving inventory, a second grant, non-funding income, duplicates or receipts outside the expected settlement, and require whole-wallet reconciliation. Compare per-market estimates to actual demo income. Report all missing receipts, sign errors, summed absolute and signed errors, the largest absolute error, and whether any projected debit would cover a 20 or 40 basis point exit. An incomplete receipt set cannot validate a rate forecast. Do not infer a zero payment from an absent record. Recheck the original input digest before scoring. This is a single prospective pricing check. It cannot verify a strategy, approve an exit or establish profitability.
