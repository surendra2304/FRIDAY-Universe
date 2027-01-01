# FU-X188 · Opposing crowded trend signals

The private entry concentration diagnostic motivates a separate public demo
test. This is retrospective. No claim of untouched or forward performance.
The candidate trades against simultaneous signals from the one-candle
Heikin Ashi rule. Keep that deployed signal calculation fixed.

Use all seven FU-X175/176 public demo groups, including earlier incomplete
windows. Do not fill gaps. In each four-hour bar count the long and short
signals across the complete market group, including occupied contracts.
A crowd requires at least three agreeing signals and twice the opposing count.
Select the unreserved agreeing market with largest ATR divided by close.
Break ties alphabetically, skip failed lot checks without substitution.
Enter one or two full bars after signal close. Reserve for eight bars plus
the exit open regardless of the realized outcome. Hold at most six simultaneous
reservations. Exit on a two-ATR stop, four-ATR target or after eight bars.
Compare the opposite direction against a trend-following control on identical
entry sizes and clocks. Require positions affordable in either direction.
Cap each notional at 125 USDT and stop risk including stressed costs at 5
before gaps and funding. Use a separate 5,000 USDT book per case. Apply the
frozen FU-X174 fills, adverse stop ordering, funding, 10 bp base execution,
20 bp stressed execution with doubled funding debits, 3% daily and 5%
drawdown halts.

For both costs and both lags on every complete panel require 100 closed
episodes, positive net above the matched control, PF at least 1.2, positive
halves by entry, positive net after dropping the two best winners and after
excluding any single market, and no risk halt. Missing histories withhold
qualification. No deployment, order access or account data.

## Evidence

Protocol commit 367c72071 preceded scoring. Run from Stratex against the
same digest-matching public demo inputs used in FU-X173 through FU-X176.

    python crowded_trend.py archive173 archive174 archive175 archive176 trades.json

Compare stdout to crowded_trend_results.json. Each comparison uses the
same 5,000 simulated USDT starting balance. Net figures are after costs.

| Group | Markets | Fade trades in first stressed run | Base fade | Stress fade | Stress PF | Delayed stress fade | Stress trend |
|---|---:|---:|---:|---:|---:|---:|---:|
| Recent | 30 | 206 | −93.02 | −124.79 | 0.68 | −133.01 | −132.47 |
| Earlier | 30 | 205 | +0.13 | −28.92 | 0.91 | −56.85 | −87.45 |
| Additional | 24 | 202 | −103.32 | −145.17 | 0.62 | −154.09 | +33.51 |
| Earlier 4 | 30 | 209 | −90.48 | −133.20 | 0.66 | −236.45 | −63.44 |
| Earlier 5 | 30 | 203 | −123.29 | −156.16 | 0.58 | −92.81 | −45.80 |

The candidate lost in every stressed test. The additional markets had a
profitable trend control, but that control lost on the recent original
markets. Neither direction qualifies. The same missing funding histories
as FU-X176 blocked periods 2 and 3. The 8,192 simulated rows include both
directions, two costs and two delays. They are overlapping scenarios.
No live or demo orders were submitted.
