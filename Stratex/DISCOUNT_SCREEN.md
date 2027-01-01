# FU-X191 · Respect the discount exit signal at entry

Follow-up to the 35 discount exits observed among the 55 hedges started
in 2026 under FU-X190. This is an exploratory risk filter on known data.
Keep the capped funding ranking, four universes, order sizes, one shared
budget, decision times and complete exit policy from that study. Never
defer a protective exit.

Compare the frozen baseline with two screens. The current screen excludes
a proposed hedge if the last available decision close would itself have
triggered the discount exit (perpetual close divided by spot close at
most 0.996). The seven-day screen additionally excludes any market where
one of the preceding six daily decision closes had the same condition.
Count independent daily closes, spaced six four-hour bars apart. Use no
information from the embargo bar, execution open or future settlements
in the gate. A failed screen allows the next ranked market to compete.
Record the rejected-at-entry condition separately on each simulated
baseline trade. Recompute every subsequent holding and capital decision.

Require FU-X190 conditions at both stressed delays in all universes, plus
higher net than the unchanged reserved strategy. Report any count reduction,
the number of blocked baseline entry events, 2026 attribution, and the
difference between completed trading episodes and repeated scenarios.
No account writes. Do not select a threshold or duration based on outcome.

## Results

| Full book, first stressed delay | Baseline entries flagged | New closes | Discount exits | Net | 2026 to November |
|---|---:|---:|---:|---:|---:|
| Original | 0 | 100 | 46 | +67.28 | −9.93 |
| Current | 7 | 97 | 42 | +69.98 | −7.23 |
| Seven decisions | 34 | 81 | 26 | +73.44 | −5.20 |

Counts of would-be vetoes use baseline entries. The new simulations allow
other markets and later re-entry, so the counts do not subtract directly.
The seven-day screen cut the full-book recent loss at both delays, yet
returned −5.20 and −3.26 in January through November 2026. Without the
external panel neither rule flagged an entry and the history had only
43 closes. Both filters fail. Keep the demo pause unchanged.

Reproduce offline with the same prior and external archives as FU-X190,
plus public minutes in discount_minutes.json. Use an isolated copy without
that manifest and --capture to recover missing minutes. Each reserved
control must match its original statistics exactly before the vetoes are
assessed. The JSONL file contains 4,180 historical rows including all
controls, panels and repeated scenarios.

```sh
python discount_screen.py prior external minutes out.json
cmp out.json discount_results.json
```
