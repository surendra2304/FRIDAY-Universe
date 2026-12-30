# FU-X161 · Is the hedge paying to leave too often?

After FU-X160, compare existing seven-day exits to a single cost-aware exit. This is a secondary historical test. Keep all 18 markets, clocks, allocation caps, lot filters, initial and ongoing risk constraints, discount exits, forced collateral exits, fees, adverse funding and the same original gates. Never change an exit on the actual demo account.

For each smaller-book strategy except passive, once held seven days close for funding only if the stressed past week is down at least 33 basis points (the modeled stress cost of one exit) or stressed funding over the trailing month is nonpositive. Keep charging negative payments while the rule waits. Never defer a risk exit. Do not loosen the entry threshold or substitute a new market for a missing one.

Revalue each episode separately from its archived prices and settlement series. At the last close of each calendar year, mark every open episode including the cost of liquidating it. On the final bar of a closed episode use its actual simulated execution open. Include funding after entry through the outgoing open. Difference cumulative components to attribute annual cash without double-charging a provisional exit. Require the sum of basis, funding, extra adverse funding, fees and slippage to reconcile to each yearly and lifetime net. Check both original and modified books. Keep the old summary byte-identical.

Require all FU-X160 conditions at both stressed delays in both panels. Additionally require more net than the original exit in every stressed comparison. Report the result even when retaining positions reduces sample size. Simulations can motivate independent paper observation only.

## Outcome

Run `python carry_turnover.py ARCHIVE_ROOT MINUTE_ROOT report.json` with the FU-X160 archives and the 148 files pinned in turnover_minute_files.json. For recapture use the same separate-directory procedure as the minute replay, with `--capture` and without this manifest in the isolated copy. Compare report.json against turnover_results.json. The original results are checked before comparing each variant.

Stress after costs, first execution delay, per separate 5,000 USDT historical simulation.

|Rule|Development net|Replication net|Development 2026|Replication 2026|Episodes in each panel|
|---|---:|---:|---:|---:|---:|
|Funding|94.59|58.26|4.91|1.86|42 / 45|
|Basis|94.60|59.66|4.99|1.73|41 / 45|
|Persistence|94.41|60.30|4.72|1.76|41 / 42|
|Weekly floor|90.46|56.14|2.76|−0.85|36 / 34|
|Premium|1.48|14.91|0.00|0.00|1 / 4|

Fewer exits helped. For the development basis rule, estimated fees and slippage together fell from 10.73 to 4.09 USDT in January–November 2026. Stressed funding after extra debits increased from 7.21 to 9.19. Basis contribution fell from +0.12 to −0.11. The year changed from −3.41 to +4.99. The replication year changed from −0.62 to +1.73.

Funding, basis and persistence were positive in all three calendar periods at both stressed delays in both panels. They also exceeded the control and prior exits and remained positive without their best two trades. No run reached 100 episodes. Do not pool panels or delays. The two market groups share dates and have already been studied. Gains were concentrated in 2024. A low loss count can inflate profit factor. Costs on actual dual-leg orders, payment timing, independent historical markets and forward risk still need evidence. This is not a forward result or approval.
