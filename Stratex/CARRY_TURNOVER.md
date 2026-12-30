# FU-X161 · Is the hedge paying to leave too often?

After FU-X160, compare existing seven-day exits to a single cost-aware exit. This is a secondary historical test. Keep all 18 markets, clocks, allocation caps, lot filters, initial and ongoing risk constraints, discount exits, forced collateral exits, fees, adverse funding and the same original gates. Never change an exit on the actual demo account.

For each smaller-book strategy except passive, once held seven days close for funding only if the stressed past week is down at least 33 basis points (the modeled stress cost of one exit) or stressed funding over the trailing month is nonpositive. Keep charging negative payments while the rule waits. Never defer a risk exit. Do not loosen the entry threshold or substitute a new market for a missing one.

Revalue each episode separately from its archived prices and settlement series. At the last close of each calendar year, mark every open episode including the cost of liquidating it. On the final bar of a closed episode use its actual simulated execution open. Include funding after entry through the outgoing open. Difference cumulative components to attribute annual cash without double-charging a provisional exit. Require the sum of basis, funding, extra adverse funding, fees and slippage to reconcile to each yearly and lifetime net. Check both original and modified books. Keep the old summary byte-identical.

Require all FU-X160 conditions at both stressed delays in both panels. Additionally require more net than the original exit in every stressed comparison. Report the result even when retaining positions reduces sample size. Simulations can motivate independent paper observation only.
