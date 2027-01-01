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
