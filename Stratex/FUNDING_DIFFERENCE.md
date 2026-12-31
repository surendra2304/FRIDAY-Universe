# FU-X170 · Can differences in funding support a hedged trade?

Historical research only. Do persistent funding differences across related perpetual contracts pay enough to overcome trading costs and relative price risk? This is a different trade from a spot/perpetual hedge. There is **no guarantee of convergence**. Use existing panels with known prior usage. No strategy promotion on this evidence.

At midnight UTC take the preceding five complete days of signed per-unit payments divided by each contract's open at payment. Compute each pair's yield difference. Long the lower-cost market and short the higher-cost one. Require the same positive difference in both the first two and last three days and at least 0.6 correlation of four-hour log returns over the preceding 30 days. Use only consecutive four-hour opens strictly before the decision, including 180 differences. Rank eligible pairs by the five-day differential. Skip ties for the lead and zero spreads. Compare the largest gap both without a threshold and with a requirement that observed differential exceed 40 basis points, the base round trip on both legs. Run each in reverse as a control. No current or future payment, return or rank enters the decision.

Use FU-X134's paired execution assumptions, 125 USDT maximum on each leg, venue lots and minimums, a 10 USDT imbalance limit and first 10 USDT adverse excursion followed by exit at next open. Exit after at most five days. Reserve that entire window plus one bar for each pair regardless of early exits, with one pair maximum. No recycling into simultaneous signals. Use separate 5,000 USDT accounts. Charge 10 bp per fill, repeat at 20 bp and doubled adverse funding, then add four hours of latency under stress. Baseline delay is four hours. A 5% peak drawdown or conservative daily loss bound of 3% disqualifies a path and stops subsequent entries. Report masked comparisons when a control halts. Verify trade cash independently from the archived bars with decimal arithmetic.

Use the formation, transfer, later and earlier historical panels of FU-X130 plus the twelve separate markets of FU-X164. All thresholds and controls are fixed across panels. Require at least 100 trades for the 2024–November 2026 evaluations separately, PF at least 1.2, positive returns every entry year, positive net excluding the two largest winners, no halt and outperformance of cash and the matched reverse control in each scenario. Test both directions symmetrically. A failure anywhere rejects that rule. Counts overlap across variants. Training and shorter historical periods are diagnostics with the same checks except the count minimum. Document any shortage of qualifying trades. Historical results cannot substitute for prospective evidence.

## Results

Run `python funding_difference.py ARCHIVE SPLIT --ledger rows.json` once per row. Use the FU-X130 archive for the first four splits, the FU-X164 archive for the last. Compare stdout to the matching entry of funding_difference_results.json. Every trade is reconciled separately with decimal arithmetic. These figures show the 40 bp rule, in simulated USDT. Entries and PF are for the stress case. The final column removes the two best trades from that case.

| Split | Base | Stress | Delayed stress | Entries | PF | Stress excluding best two |
|---|---:|---:|---:|---:|---:|---:|
| formation | −1.21 | −21.14 | −45.29 | 57 | 0.88 | −55.36 |
| history | +108.10 | +79.20 | +84.07 | 37 | 1.74 | +5.36 |
| later | +56.27 | +40.87 | +64.06 | 30 | 1.51 | +2.16 |
| transfer | +129.83 | +94.47 | +59.99 | 48 | 1.74 | −18.96 |
| external | +19.70 | −34.11 | +19.34 | 58 | 0.83 | −79.65 |

All four variants failed. The 40 bp rule beat the reverse control on all five stressed panels, but lost money in formation and external. In transfer, 126.68 in price gains plus 15.49 funding paid for 47.70 trading costs. Its two best trades were worth more than the entire net return. The external group earned 24.94 funding with 1.45 gross price loss and 57.60 trading costs. No later panel reached 100 entries for this rule. The unfiltered rank exceeded 100 but lost in all three recent stress panels. Some reversed controls halted. Each paired comparison uses only the common prefix and records its count. Never pool results of the 4,974 overlapping scenario rows. No candidate qualified for deployment.
