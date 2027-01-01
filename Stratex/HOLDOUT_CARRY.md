# FU-X192 · Transfer the funding rules to the remaining names

Freeze the eleven remaining names in carry_external_filters.json after
the cohort and exclusions in carry_external_calendar.json. None is in
the 30-market portfolio from FU-X190. This split tests transfer to
other symbols. It shares historical dates and uses a surviving-asset
snapshot. It cannot establish prospective performance.

Use January 2024 through December 2026 inclusive, 4-hour Binance spot,
USDT perpetual and mark candles. Fetch public REST records. First check
every scheduled 8-hour payment on every symbol. Include every name with
one receipt within the first second of each boundary and no additional
receipts. Keep the first discrepancy for each excluded name. An HTTP
failure is never evidence of ineligibility. Require all three complete
candle series in each included name. Pin the data and use the same
mark-open settlement estimate as FU-X190.

Freeze two candidates, the reserved rule and its seven-decision discount
screen. Test each alone in the FU-X190 book against passive, cash and
plain funding. Keep original sizing, eligibility, clocks, exit rules,
cost assumptions and margin safeguards. Require at least eight eligible
markets and the original FU-X190 conditions including year-by-year gains,
100 closes and superior net to both invested controls at both stress
delays. The discount screen must also beat reserved. Report even a
failed or small panel without substitution. No trading actions.

## Transfer result

Of the eleven symbols six met the payment calendar requirement. RVN,
SKL, TRB, ZIL and ZRX had extra or off-schedule payments. Each first
divergence is preserved in holdout_results.json. All six included markets
had 6,576 four-hour candles per leg and mark series and 3,288 payments.
The minimum of eight markets already fails. The six-market replay provides
diagnostics only.

| Stressed comparison | Closed | 2024 | 2025 | 2026 | Net |
|---|---:|---:|---:|---:|---:|
| Funding, midnight | 53 | 49.54 | 8.94 | −5.61 | 52.87 |
| Reserved, midnight | 48 | 49.23 | 9.01 | −0.48 | 57.75 |
| Seven-day screen, midnight | 45 | 49.23 | 9.20 | −1.11 | 57.31 |
| Funding, four hours later | 51 | 53.47 | 8.90 | −6.49 | 55.88 |
| Reserved, four hours later | 46 | 53.10 | 8.93 | −5.81 | 56.22 |
| Seven-day screen, four hours later | 43 | 53.10 | 9.12 | −6.66 | 55.55 |

Both candidates also failed the count and positive annual net conditions.
The passive control earned 42.56 at the first stressed delay over just
six episodes. Do not infer robustness from a large profit factor on so few
losses. The 596 entries across all runs include overlapping cases.

Run python holdout_source.py data to recover the public responses. Compare
data/holdout_sources.json to holdout_sources.json. Then reproduce offline
using the 58 pinned public minute files in holdout_minutes.json. A separate
copy without that manifest accepts --capture for missing minute records.

```sh
python holdout_carry.py data minutes report.json
cmp report.json holdout_results.json
```
