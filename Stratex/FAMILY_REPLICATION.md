# FU-X116 · Locked cross-market replication

Keep the exact FU-X115 development panel, scores, 23 monthly choices, family definitions, dates, starting cash and per-market sizing. Test AVAX, ETC, ATOM, NEAR, DOGE, AAVE, TRX and UNI USD-M independently of the original four holdouts. Use respective hypothetical quantity steps 1, 0.01, 0.01, 1, 1, 0.1, 1 and 1. Require at least six profitable markets of eight. Keep the other gates, including 100 trades and PF 1.20. Evaluate all five diagnostics and the selector, with no threshold tuning, dropped symbols, substitutions or pooling results. Only a pass on both independent panels could qualify for demo consideration. A failed diagnostic cannot be switched on. Historical windows overlap, so this tests breadth and does not add independent periods.

## Decision

No promotion. The unchanged selector earned 208.96 simulated USDT with 146 trades and a 1.425 profit factor under stress. Seven markets were positive overall. It lost 67.16 in the 2026 period and failed the monthly confidence bound. All 54 trades in that period were reversion signals. Price movement cost 22.63 before 44.16 in execution costs and 0.38 in net funding. The four-market flow result reversed from +62.75 to −118.82 on the larger panel.

## Reproduce

Run `python family_screen.py ARCHIVE_ROOT` for the original panel and add `--replica` for the second. Compare with family_results.json and family_replica_results.json. Use the FU-X107 folder layout and Binance USD-M archives listed in family_holdout.json and family_replica.json, including daily mark-price supplements for June 29, 2026. Historical choices use only the original six development assets. Overlapping dates prevent treating these panels as independent time samples. Model quantity steps are approximations.

## Forward diagnostic

Run `python family_watch.py observation.json` once to save five signals on twelve public books. Optional `--forecasts context.json` accepts a symbol-keyed map of Futuris responses with a locally recorded received_at in epoch seconds. Use only responses from the trusted client. Tags require the correct asset, live evidence, measured confidence, IntelX context and a 24-hour horizon within 30 minutes of issuance. This is a local evidence contract, not authentication. No headline or forecast authorizes an order. Absent, delayed and uncalibrated evidence is unverified.

After 24 hours and the first complete minute, run `python family_watch.py result.json --score observation.json`. This separate directional check starts at observed bid or ask and uses the first one-minute open at or after 24 hours. Include eight-hour funding, doubled debits and 20 bps per side. Report percentages per signal without stops or portfolio sizing. Do not pool these diagnostics with the 72-hour backtest. The watch runs on demand only. No automatic deployment.
