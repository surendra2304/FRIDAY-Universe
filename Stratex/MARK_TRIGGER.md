# FU-X189 · Breakouts after quiet mark prices

Freeze before testing. Compare the original 30 markets, the prior 56 days
and the other 24 markets from FU-X175. Use the same four-hour traded bars,
funding, demo lot rules and one or two bars of delay after signal close.
Pin the aligned public demo mark candles separately. Reject incomplete panels.

First replay the FU-X188 trend control on identical entries. Replace trade
highs and lows with mark triggers and report changes in exit time or reason.
Then test a distinct rule. At each close require the previous six mark
candles' combined range to be at most twice the mean true range of
the preceding 14 bars immediately before those six. Follow a mark close
outside the six-bar range if the traded close confirms the same boundary.
Limit the absolute closing basis to 20 bp. Pick the strongest breakout in
units of the pre-compression mean range, alphabetically on ties. Allow
one new market per bar and six concurrent positions. Reserve through
the eight-bar exit. Use a two-range stop and four-range target, sizing
and rounding as in FU-X188. Compare the opposite direction on the same
entries. No replacement after a failed lot check.

Use traded opens for entries and time exits. Model mark-triggered exits
at the trigger or worse on gaps. Charge 10 bp each way, then 20 bp and
double negative funding. Also test an adverse bound using the worst
traded extreme in the trigger bar. Stops take priority within ambiguous
bars. Include marked drawdown and a gross loss check with trading costs.
Require 100 closes, PF at least 1.2, positive net in each half, after
removing the top two trades, and after removing any single market,
outperformance of the opposite direction, drawdown below 5% and daily
loss below 3% in every panel, cost and delay. Report failures without
refitting. This is historical research on reused periods. No orders.

## Findings

The exit comparison below uses the first delay under cost stress on the
same trend entries. No market or position was dropped. A change means the
exit bar, reason or both changed. P&L amounts are simulated USDT.

| Panel | Changed | Trade trigger | Mark trigger | Breakout base | Stress | Stress PF | Adverse |
|---|---:|---:|---:|---:|---:|---:|---:|
| Recent | 26 / 206 | −132.47 | −73.92 | −14.72 | −46.82 | 0.80 | −131.16 |
| Earlier | 7 / 205 | −87.45 | −77.68 | −0.18 | −31.98 | 0.88 | −150.02 |
| Additional | 4 / 202 | +33.51 | +45.68 | +49.16 | +10.48 | 1.04 | −81.86 |

Reject. In the recent panel, 149 exits returned 15.41 gross against
54.96 in stressed execution costs and 7.27 in net funding debits. In the
additional panel the stressed result with the longer delay fell to 3.44
and PF 1.01. Only the additional panel at base cost and the first delay passed individually.
The strategy failed the required cross-panel and stress tests. Do not combine
overlapping windows or variants into a forward record.

Mark bars measure trigger conditions. Their timestamps cannot identify
the simultaneous traded quote. The base and stress models approximate
an intrabar fill at the trigger with the specified cost. Adverse uses
the worse of that and the whole traded bar's unfavorable extreme, even
when that extreme may have preceded the trigger. Both use a conservative
full mark range for risk if exposed intrabar. Opening gaps precede timed
exits. Inside a bar with both levels crossed, assume the stop occurred first.
The mark simulator leaves the original last-price comparison unchanged.

## Offline reproduction

Use FU-X173, FU-X174 and FU-X175 public archives. Collect the demo marks
with python mark_source.py MARKS and compare MARKS/marks.json with
mark_files.json. Each panel needs 336 mark bars plus exactly 21 prior
bars for the first signal. Longer history is unnecessary and included
gaps outside this range. No gaps are filled. With pinned files run

```sh
python mark_trigger.py CANDLES FUNDING TRANSFER MARKS new-ledger.json > summary.json
cmp summary.json mark_trigger_results.json
```

The simulator requires exact reproduction of all six original stressed
trend summaries. Each case includes funding and cash reconciliation.
