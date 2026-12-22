# FU-X107 · Frozen public funding filter

Test the same rule for BTC, ETH, SOL (development) and LTC, BCH, XRP (replication) over calendar years 2024, 2025 and January–November 2026. These names were selected before the replication data were examined. Report unsupported or incomplete years explicitly. The public papers here do not authorize orders.

At the first UTC four-hour open each month after a full 30-day warmup within the year, sum the previous 180 bars' settled funding rates. Exclude the decision bar. Enter only if three times that sum exceeds 54 basis points, the modeled stressed round trip at constant prices over a 90-day planning horizon. This extrapolation is a screen, not a forecast guarantee. Keep an existing position until the trailing sum is nonpositive. Apply a decision-boundary payment to the outgoing hedge only. Enforce the same exit, collateral, starting cash and friction assumptions as FU-X106, including no re-entry after de-risking. A new hedge uses 25% of available cash. Fixed hypothetical quantity steps for LTC, BCH and XRP are 0.001, 0.001 and 1. These are simulation constraints, not venue lot-size certifications.

For a fair control, use the same post-warmup start and capital for continuous holding. Evaluate each market separately. For each replication year require the equal-weight mean stressed net return on starting cash to beat both zero and the matched continuous control, every individual marked drawdown at most 5% and no maintenance failure. Missing evidence blocks a pass. No retrospective substitutions, thresholds or market selection. Even a pass requires forward testing. The test is independent of the pre-existing RD-017 simulation.

## Reproduction

Run `python carry_filter.py ARCHIVE` from Stratex. Use the FU-X106 directories plus the monthly spot and futures archives listed in carry_replication.json. The June 2026 monthly mark price archives omit June 29 for all three new symbols. Daily Binance ZIPs for that date fill the exact gap, with the same timestamp and checksum tests applied. The 423 additional hashes cover 420 monthly archives and three daily supplements.

| Replication period | Filtered, stressed | Continuous, stressed | Beats both cash and continuous |
|---|---:|---:|---|
| 2024 | 2.3847% | 2.6326% | No |
| 2025 | 0.1282% | −0.6298% | Yes |
| January–November 2026 | 0.0124% | −0.4701% | Yes |

The prespecified screen fails in 2024. The latest positive margin over cash is about 1.24 basis points on total capital. Monthly exits protect against some periods of adverse funding but can miss profitable months. No deployment. The full report includes 72 simulations, which reuse markets across scenarios and should not be counted as 72 independent trials.
