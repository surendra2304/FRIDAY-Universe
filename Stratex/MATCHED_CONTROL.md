# FU-X153 · Matched direction exposure on the frozen Dec 29 sample

Keep the FU-X146 scoring and original entry digest. Before retrieving the exit window, add this secondary diagnostic. On each symbol compute both possible directions at the recorded bid or ask with the original funding and 20 basis point cost stress. Enumerate every assignment with exactly the countertrend rule's long and short counts. Compare the realized rule with the full mean of these assignments, including itself. Count at least equal outcomes including ties. The fraction is a descriptive rank under relabeling, with no claim that markets are exchangeable. This controls direction counts and equal starting dollars, not beta.

Also remove each market in turn without changing directions. Report the worst remaining mean and worst excess against the same subset held long. Flag any dependence on a single market when the worst excess is nonpositive. No new signals, no order credit and no claim of independent periods.

## Observation

Run `python prospective_control.py --replay research/dec29_forward/control.json` and `python matched_control.py research/dec29_forward/control.json`. Compare the second result with matched.json. Momentum averaged +1.2220% across the twelve observations, opposite momentum −2.0625%, and long only −3.3430%. The opposite rule ranked first among twelve possible assignments with eleven longs and one short, but it still lost. Removing the sole short left no advantage over all-long. This fails the original controls and the secondary sensitivity check. It is one paper window without portfolio or execution credit.

The subsequent independent entry capture at research/dec30_forward/watch.json has SHA-256 `98ab4324f05d7d9c600a27b8601245e7b8edf3502606f686010179b1769fc27c`. Do not score it before Dec 31 at 04:26 UTC. Keep the previous sample and scoring rules unchanged. No forecast data or order permissions were used.
