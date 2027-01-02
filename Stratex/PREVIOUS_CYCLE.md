# FU-X200 · Short exposure in an earlier market cycle

Challenge the apparent advantage from the FU-X198 eight-market panel
before using it. That group was selected after inspecting its results.
Lock all eight in alphabetical order and add BTC as a regime indicator.
Use public Binance USD-M futures historical trade candles, marks and
settlement records covering January 2021 through December 2023. This
period precedes the selection study. Check coverage before scoring,
document gaps and never substitute other symbols. Selection based on
survivors and multiple testing both limit any inference.

Compare the unchanged unfiltered FU-X198 short slots with a simple
risk veto. At the final permitted close four hours before the decision,
require the BTC close to be below the arithmetic mean of the most
recent 90 daily closes at that same UTC hour. Do not open new positions
during the first 90 days without adequate history for either comparison.
Start the reservation calendar at the same point as FU-X197 and keep
earlier reservations unavailable. No change to already open positions.
Require all eight market signals for the original selection step.
Score the identical protocol on the original 2024 through November
2026 window as context. Do not train or tune on the earlier window.

Use the same 5,000 USDT, two entry clocks, three cost scenarios, all
seven contemporaneous market rotations, lot checks, funding charges
and risk limits as FU-X198. The veto must pass those criteria in each
case and beat leaving it off. Compare the original short slots to the
same criteria independently. Report annual results and exposure lost
to the filter even when activity falls below 100 trades. Keep paper
observations unchanged. No orders.

## Findings

The earlier data covered all eight tracked contracts, each with 6,570
trade candles, 6,570 mark candles and 3,285 eight-hour settlements. The
trend filter cut the earlier trade count from 247 to 188 and the more
recent count from 265 to 177. The common 90-day warmup removes the
first five trades of the original 270 before any veto.

| Window and clock | Original mixed net | Veto mixed net | Original severe net | Veto severe net |
|---|---:|---:|---:|---:|
| 2021–23 midnight | −54.20 | −26.49 | −112.85 | −68.76 |
| 2021–23 delayed | −29.98 | −13.36 | −88.63 | −55.98 |
| 2024–Nov 2026 midnight | +145.99 | +61.76 | +78.80 | +16.65 |
| 2024–Nov 2026 delayed | +123.36 | +56.21 | +56.25 | +11.39 |

All four earlier mixed and severe comparisons remained negative with
the veto. It also removed gains from the more recent period. Neither
variant passes. Do not alter or retrospectively replace the January 2
paper observation based on this result.

Reproduce from FU-X190 prior and external inputs plus the previous
directory pinned by previous_files.json. For recapture use python
previous_source.py fresh and compare digests. The ledger contains
40,452 rows across 192 paths. Compare decompressed ledgers because
the gzip container can record the local creation time.

```sh
python previous_cycle.py previous prior external ledger.jsonl.gz > results.json
cmp results.json previous_results.json
```
