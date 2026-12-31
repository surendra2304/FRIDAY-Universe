# FU-X175 · Does fading the raw crossover survive costs and transfer?

This idea was prompted by a failed unfiltered raw Ichimoku run in FU-X174. That recent window is exploratory. Freeze the alternatives before scoring them. No orders or suggested positions.

* Use the preceding non-overlapping 56 days on the same 30 public demo markets and the recent 56 days on the 24 FU-X171 contracts as checks. End recent data at 12:00 UTC on December 31, 2026. The latter contracts have been studied historically on the reference feed. They are new to this demo signal comparison. Never pool the samples. Require a full UTC grid of published eight-hour settlements and include extra payments. Require positive volume for the whole evaluation period. List any missing history or inactive demo instruments and count incomplete panels as unqualified.
* Freeze the FU-X174 raw demo signals and original unfiltered offer times. Compare the raw direction with the opposite side using the same two ATR stop and four ATR target, plus a second opposite-side arm with a four ATR stop and two ATR target. This last rule attempts to mirror the original price boundaries. Stops have priority over targets, unfavorable gaps cost more and favorable gaps are capped. It cannot claim the original gross loss as its own gain.
* Use the smaller size required by the wider four ATR stop for **all three** arms so a comparison never benefits from extra capital. Respect venue limits and the original five USDT risk budget. Skip a failed size across the matched arms and never refill the reservation. Keep the same controls, cost and lag cases, portfolio risk limits and maturity cap as FU-X174. Rebase the UTC clock to each window. Treat halted paths as failed and unpaired.
* Require each candidate to beat both cash and matched raw, remain positive in both halves, without its two best trades and after dropping each market separately, have 100 closes and PF at least 1.2, no candidate or control halt, in every cost and delay scenario on every panel. The original diagnostic is already selected on known historical losses. No strategy is promoted on this evidence alone.

## Reproduction and results

Use the original FU-X173 and FU-X174 public archives. For the two further checks use `python demo_cross_fade.py archive173 archive174 archive175 --capture`. The first two folders remain unchanged. Require the exact pins in cross_fade_files.json. Reproduce with `python demo_cross_fade.py archive173 archive174 archive175 --ledger comparisons.json > result.json`. Compare with demo_cross_fade_results.json. All 54 additional market windows were complete. The original confirmation experiment including its detailed ledger reproduced byte-for-byte after the generalized stop/target and clock parameters.

The table uses simulated USDT at stressed costs, matched reduced size on all three arms, and an independent starting balance for each window. Labels indicate the raw crossover trigger. Both other arms reverse that direction. The mirror risk boundary is four ATR with a two ATR target. The opposite arm uses the two ATR stop.

| Window | Delay | Trades | Raw | Opposite | Mirror | Mirror PF | Mirror drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Recent 30 | 4 h | 163 | −119.06 | −13.80 | +26.99 | 1.16 | 0.93% |
| Recent 30 | 8 h | 162 | −130.94 | −27.43 | +46.52 | 1.30 | 0.61% |
| Earlier 30 | 4 h | 172 | −138.68 | +46.83 | +59.20 | 1.39 | 1.08% |
| Earlier 30 | 8 h | 171 | −129.23 | +23.95 | +56.89 | 1.38 | 1.33% |
| Additional 24 | 4 h | 148 | −16.05 | −15.64 | −54.23 | 0.72 | 1.67% |
| Additional 24 | 8 h | 147 | −26.58 | +4.87 | −42.25 | 0.78 | 1.57% |

Both variants failed. The mirror's first half in the earlier 30-market window lost 20.68 at four hours and 12.07 at eight. The recent four-hour stress result was below the PF threshold. On additional contracts it lost money in all scenarios. The two positive historical windows cannot establish a forward record or a universal rule. These 5,778 scenario rows overlap and include repeated controls. The demo account and protective stops are untouched.
