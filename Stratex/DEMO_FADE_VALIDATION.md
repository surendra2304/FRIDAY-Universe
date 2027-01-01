# FU-X176 · Time transfer and predeclared paper control

FU-X175 failed on additional contracts. Nothing here changes that result. Freeze its rules with no adjustment to gates, entries, sizing, turnover, stops or cost stress. Do not use money or submit orders.

1. Test four older consecutive, non-overlapping windows on the original 30 demo contracts. Each covers 56 days, ending 112, 168, 224 and 280 days before December 31 at 12:00 UTC. Preserve missing histories and never replace an unavailable market. Require full coverage, every original criterion and both half windows positive independently in each period. The earlier failed market transfer remains a veto.
2. Freeze a separate, prospective paper observation for the original 30. Signal candle zero starts December 31 at 08:00 UTC and closed at 12:00 UTC. Record the 599-bar input for each signal through that close, exact ranked first choice or no signal and the lot snapshot before 16:00 UTC. Use no earlier fill. Enter at 16:00 UTC or 20:00 UTC for the first hypothetical trade if eligible at that price. The 336-bar evaluation grid ends on February 25, 2027 at 08:00 UTC. Apply the FU-X175 reservation schedule to each later signal without changing the rules. Only completed paths may be scored. No automatic promotion or exchange connection for orders.
3. Recheck original input identities and initial ranks before scoring. Reject changed source history, stale market constraints, premature evaluation, incomplete candles, unverified settlement coverage or revised rules. Keep the paper result separate from the historical windows and from actual demo forward trading. A prospective rule scored after maturity is still a paper simulation.

## Observations

The initial observation was sealed at 14:43:05 UTC on December 31, before the first hypothetical fill. No contract signaled at the first decision. The correct action was flat. The published data digest and file identities live in demo_fade_forward.json at da224896d. Replacing the file and recomputing an internal digest cannot pass the independent file check.

The two complete historical periods both lost under stress. Below are net simulated USDT for the mirror variant. The first closed-trade count covers the earlier execution at stressed cost.

| UTC period, noon to noon in 2026 | Trades | Base | Stress | PF under stress | Delayed stress |
|---|---:|---:|---:|---:|---:|
| January 29 to March 26 | 154 | +3.87 | −14.35 | 0.92 | −7.63 |
| March 26 to May 21 | 164 | −129.43 | −153.03 | 0.46 | −133.11 |
| May 21 to July 16 | Unscored | | | | |
| July 16 to September 10 | Unscored | | | | |

For each of the last two periods all 30 markets lacked two expected funding observations. Public demo history was absent on June 15 at 00:00 and 08:00, August 17 at 08:00 and September 1 at 08:00 UTC. The separate public queries in fade_history_gap_checks.json cover 16 hours on each side of the specified time for each symbol. All 120 confirmed the absences. This does not establish a zero debit or credit. The validator refuses to score either period. The 3,816 scenario rows cover only the two complete periods and include repeated controls. These results reject the historical robustness hypothesis independently of the missing data.

## Replay and paper scoring

Use a clean output folder for each collection. Frozen history is pinned to fade_history_files.json. Public responses can change. Use the exact digest-matching archive from the original study to reproduce it. For the initial paper input use the same archive173 as FU-X173.

```sh
python demo_fade_validation.py collect-history archive176
python demo_fade_validation.py history archive176 --ledger earlier.json > history.json
python demo_fade_validation.py verify archive173
```

Compare history.json to fade_history_results.json. The last command verifies only the initial commitment. For the future paper observation, use the pinned versions of all rule files. The following operations refuse to run before February 25, 2027 at 08:00 UTC.

```sh
python demo_fade_validation.py collect-forward paper176
python demo_fade_validation.py score paper176 --ledger paper-trades.json > paper-summary.json
```

This is a read-only scoring tool. It has no scheduled process and does not submit orders. No result is available yet. A paper observation, even when complete, does not qualify as actual forward demo trades.

## FU-X178 · January 1 checkpoint

At 08:15 UTC the demo market API reproduced the original 17,970 sealed candles
and lot filters across 30 markets. The five additional complete four-hour
candles per market run through 08:00 UTC exclusive. The two paper timelines
both had observed entry opens for TRX and AAVE. MANA and APT had provisional
selections. Their entry prices remain unset until the relevant bar has closed.
Future reservations and lot checks can still disqualify a provisional selection.
The normal and delayed timelines are alternatives. Do not pool them or count
the three matched arms as separate signals. No profit was calculated.

Reproduce using the original FU-X173 and FU-X176 public archives.

    python demo_fade_checkpoint.py archive173 research/jan01_forward/fade.json
    PYTHONPATH=. python research/checkpoints/compare.py archive176

The first checkpoint digest is
`a39c23ec97b6f9aa7f38c32845923bfedf7c8607f184ccd262ae80b5ba8ae276`.
The second command compares eight prefix lengths at both execution delays
for each complete historical period. All 32 matched the full scheduler.

For each later observation, pass all prior files in chronological order
followed by `--append NEW_FILE`. The capture checks the full original seal
and every archived candle before extending the chain. Replaying checks
for premature prices, revised candles, broken links and altered decisions.
Compare the first file with this published digest. Each checkpoint adds
evidence during the trial and leaves the February scoring gate intact.
