# FU-X199 · Frozen short-selection paper audit

The historical candidate failed. This diagnostic asks whether the
one candidate that beat its rotations on the eight-market panel has
a repeatable signal or merely shared a period of market decline.

Before the first scheduled open, freeze FU-X198 on all four panels.
Use the 36 public Binance USD-M demo markets with the existing constraints
as research proxies. First decision January 2, 2027 at 08:00 UTC, then
every 24 hours through February 26 inclusive. The 08:00 clock differs
from the historical experiments. Its four-hour signal embargo permits
the initial decision to be recorded before the first opening. Wait through
the seven-day observation period after the last entry to finalize. Require
complete closed candles through March 5 at 12:00 UTC. The longest history
is 30 calendar days of warm-up followed by the 56 daily decisions and
the final exit window. Retain the same sizes, 28-day and seven-day
returns, time/stop/target exits, and 14-day daily range. Keep four
reservations per panel including unused long slots.

Test each panel separately with the intermediate and severe FU-X198
costs. Use the next trade open after the embargo and the shared mark
trigger engine. Retain the first alphabetical cyclic market rotation
as a contemporaneous drift control. Flag missing paired entries. No
substitutions, aggregation as independent trades or post-hoc tuning.

Seal each observed public history and reject any revision to prior data.
Do not assign a past observation timestamp to later data. Allow a late
collector to evaluate closed history under this frozen rule, and label
any entry first reconstructed after its decision explicitly. Break out
signals captured before entry. A runtime gap can cost contemporaneous
coverage. Projections, reconstructed historical prices and even observed
paper signals never count as exchange fills. This test has no order path.

## Evidence and replay

The first public response set was collected January 2 at 07:17:33 UTC.
It has 179 closed four-hour candles on each of 36 symbols through the
04:00 UTC boundary. The four initial decisions still require opening
prices for sizing. One panel reserved a long-side signal subject to the
same eligibility checks. None of these is an executed order.

The observer expects a writable copy of research/jan02_forward. The
default invocation only validates the local chain. The monitor requests
closed candles at 04:02 and 12:02 UTC and after the last exit window.
It exits at the final observation. The host must be running for actual
collection. When resuming from a gap use the existing evidence directory.
The next observation rechecks the entire market history including funding
before adding a compressed suffix. A revised prefix invalidates the
extension. Keep earlier files. Missing observations cannot be relabeled
as timely. A clock or data error stops collection.

```sh
python dated_short.py research/jan02_forward
python dated_short.py /path/to/writable-copy --monitor
```

A signal is marked observed before the open only if the closed signal
bar was actually present in an observation received before that open.
The eventual simulated entry price is the archived trade open, first
available here after that entire bar closes. It is never a firm quote.
No final totals are calculated before the last seven-day exit window.
The frozen protocol permits no automatic account actions.
