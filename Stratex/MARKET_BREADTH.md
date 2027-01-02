# FU-X197 · Do persistent market-wide moves improve individual continuation?

Test the existing development, replication and external groups from
FU-X190 separately on the Binance historical USDT perpetual archive.
These markets and dates have been used before. This is a new hypothesis
on historical data. No fresh-market or forward performance claim.

At midnight use only the last four-hour candle that closed by 20:00 UTC
the previous day. Measure each market's 28-day close return. A direction
needs at least two thirds of the panel and twice as many matching names
as opposing names. Require a candidate to have both the 28-day and the
latest seven-day return on that side. Select the strongest 28-day move
in that direction relative to its 14-day average daily true range as a
fraction of its price. Break ties alphabetically. Test following and
fading this move on the same slots. Also test unfiltered continuation
selecting the strongest eligible move of either sign with no breadth test.

From one simulated 5,000 USDT account per case, cap at four simultaneous
reservations, one new reservation per day. Keep each reserved through
the seven-day time exit, even on earlier stops. Enter at midnight and
separately four hours later. Use common Binance lot and notional checks.
Limit each position to 125 USDT and a projected loss of five including
entry and stressed stop fees. Set the stop at 1.5 daily average true ranges
and the target twice as far away. Require valid prices for both directions.

Use mark prices for protective triggers, adverse opening gaps and stop-first
ordering. Apply actual signed archived payments from the first post-entry
bar through the outgoing open and double negative payments in stress.
Charge 10 bp at both ends, then 20 bp entry and 80 bp exit. Cap at 5%
drawdown and 3% daily loss with conservative within-bar bounds. Reject
a breach. Reconcile cash leg by leg, including calendar-period valuation.

Require at least 100 closes per case, PF at least 1.2, positive net for
each year including January to November 2026, net above both controls
and zero, positive result without the best two trades and after removing
each market individually. All panels, delays and cost assumptions must
pass. Report any failure and never promote off historical results.

## Results

| Group | Midnight base | Midnight stress | Delayed base | Delayed stress |
|---|---:|---:|---:|---:|
| Development | −21.71 | −191.12 | −61.54 | −213.08 |
| Replication | +72.08 | −111.43 | +82.67 | −100.29 |
| External | +184.89 | +15.08 | +109.26 | −60.69 |

The development book halted at its drawdown limit in both stressed
cases. The external stress result depended on execution time and its
midnight PF was just 1.02. Reject the breadth rule. A diagnostic on
the base unfiltered control showed net gains on the short side in
all three groups at both delays. This observation is after selection
and needs separate testing against market drift and adverse costs.

Use the pinned FU-X190 public prior and external folders. All prices are
historical. There were 15,231 simulated closes including overlapping
controls and scenarios. Preserve the real calendar attributions and
the early stops. Risk checks value still-open positions using closing
marks after modeled liquidation costs.

```sh
python market_breadth.py prior external ledger.jsonl > summary.json
cmp summary.json market_breadth_results.json
```
