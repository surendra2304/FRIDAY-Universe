# FU-X173 · Can the public reference reproduce demo signal directions?

Before consulting feed results, fix the comparison to the last 336 completed four-hour candles ending December 31, 2026 at 12:00 UTC. Include 598 additional completed bars before the first signal to reproduce the 599 completed bars from the daemon's 600-bar request. Collect the same historical grid from the public Binance USD-M demo and reference kline endpoints for each of the 30 study symbols. Do not fetch account information in the research module. Reject missing, repeated, future or malformed candles. Pin exact public source digests.

Test the one- and two-candle Heikin-Ashi masks, 20-bar Donchian breakout and both Ichimoku variants. Count matching directions, missing signals on each side, opposite signals, intersecting signals and the union of active events. Report the proportion of matching directions among events with a signal on either feed. Avoid inflating agreement with flat observations. Keep zero-volume bars visible. Verify direction at the time of prior actual demo entries separately and privately. For each eligible held episode compare the signal at the last bar closed before the first fill with the original side and the corresponding public reference signal, then attribute final settled net once per closed episode.

The reference can only stand in for the demo signal if directions agree for every observed event. The private comparison is a diagnostic, never an entry filter or a counterfactual allocation. A stale order, a changed strategy version or an entry crossing a candle boundary can also explain a discrepancy. No order, promotion or changes to the engine.

## Reproduction

Run `python demo_signal_parity.py archive --capture` in the Stratex directory with a fresh output folder to capture public kline responses. The two hosts are demo-fapi.binance.com and fapi.binance.com on /fapi/v1/klines. The collector never needs credentials. Reproduction uses the original, decompressed response digests in demo_parity_files.json. A changed public response must be examined separately. Run `python demo_signal_parity.py archive > result.json` and compare with demo_parity_results.json.

The optional private path takes separately reconciled first fills in memory and returns signal directions only. Use `attribute` with closed owner counts and net in integer units of one hundred millionth USDT. Episodes for unrelated strategies and open episodes do not enter the realized attribution. Missing amounts must never be supplied as zero. Do not attach those inputs or outputs to a public record.

## Findings

All 60 response grids passed checks and all 10,080 paired evaluation bars had nonzero volume. The largest close difference was 68.62 basis points relative to the reference. Counts use the union of signals. Common flat bars are excluded. Overlapping rules can count the same time and market.

| Rule | Active | Same side | Demo only | Reference only | Opposite | Agreement |
|---|---:|---:|---:|---:|---:|---:|
| One-candle HA | 4,848 | 4,210 | 456 | 179 | 3 | 86.84% |
| Two-candle HA | 2,756 | 2,297 | 317 | 142 | 0 | 83.35% |
| Donchian 20 | 1,088 | 841 | 118 | 129 | 0 | 77.30% |
| Raw Ichimoku | 752 | 368 | 202 | 182 | 0 | 48.94% |
| Ichimoku with cloud | 368 | 185 | 98 | 85 | 0 | 50.27% |

No rule had full direction agreement. At the saved first-fill times the registered strategy methods agreed with the rolling-window masks on both feeds. Historical public reference experiments cannot establish the path of the demo signal, even on the same symbols and dates. This comparison does not establish the profitability of a confirmation filter.
