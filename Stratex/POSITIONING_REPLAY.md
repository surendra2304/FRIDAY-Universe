# FU-X144 · Positioning and open interest

Use the FU-X131 price and funding archives described in RESPONSE_REPLAY.md. Add the daily USD-M public metrics ZIPs in positioning_files.json under METRICS. Check each original file against its pinned exchange SHA-256. Formation is Jan–Mar 2024 BTC and ETH. Later covers Sep–Nov 2026 BTC and ETH. Transfer covers the same later period in XRP and BNB. The latter two overlap in time. These market prices have appeared in other research.

```sh
for split in formation later transfer
do
  python positioning_lab.py "$ARCHIVE" "$HOURLY" "$METRICS" "$split" > "$split.json"
  sha256sum "$split.json"
done
```

Each report digest is in research/positioning next to its statistics without per-trade rows. Use Python 3.12 with pandas 3.1.2 and NumPy 2.5.5. Public metrics are assumed available five minutes after their timestamp. Reject contradictory prints and skip signals with observations more than fifteen minutes old at the hour close. Missing or nonpositive metrics are unavailable. Two formation symbols each have 2,173 valid observations of 2,184. Later samples have full hourly coverage. Archive timestamps alone cannot guarantee live publication latency.

Compare six-hour log changes in top-trader position ratios with account counts. Use a one-week trailing distribution excluding the signal hour, a minimum 5% log gap and two standard deviations. Compare following or fading divergence, opposed changes, rising or falling open interest, and top positions against top account counts. Charge the same delays, lot limits, execution costs and funding as FU-X131.

Frozen at d58091936. Only the declining open-interest reversal earned positive stress net in formation. That was 2.00 USDT across 15 closed trades with PF 1.0359. It lost 21.70 in later BTC/ETH and 21.07 in separate assets. All six failed the later BTC/ETH stress test. No promotion.

## FU-X145 · Independent public 24-hour observation

Run `python forward_cash_check.py` to reconstruct the diagnostic using decimal arithmetic. The original Dec 28 quote digest was recorded before the outcome in the FU-X129 progress note. The last entry was observed at 04:20:36 UTC. The exit proxy was the following day's 04:21 UTC minute open. The observation was captured after that minute closed. Funding receipts are included, with debits doubled and credits unchanged, and charges of 20 basis points per side. No order or future price was used at signal formation.

All twelve momentum observations lost with a mean of -2.2011%. Three out of five reversion signals gained with a mean of +0.2080%. The single funding signal gained 0.1375%. Flow and breakout made no prediction. The 18 active signals share the same 12 markets and time window. These are correlated paper observations, not independent trades or a portfolio return. The earlier Dec 22 check also had negative average momentum. Do not invert losing signals retroactively or promote a family from these small samples.

## FU-X146 · New Dec 29 comparison

The original 12 public observations are frozen in research/dec29_forward/watch.json. Eleven momentum signals are short and one is long. Separately score the opposite direction on the same instruments. Use the correct ask for long entry and bid for short entry and recompute every funding payment. A loss cannot simply be negated. Because the reversed basket is almost entirely long, require its stressed equal-weight mean to beat zero, the original momentum basket and unconditional long exposure. One window can only inform further research. It cannot grant trade credit or trigger a deployment.

Run `python prospective_control.py` for the earliest valid time. At or after 2026-12-30 04:24 UTC run `python prospective_control.py --output outcomes.json` to save the fresh public evidence. Use `python prospective_control.py --replay outcomes.json` for offline verification. The reader refuses premature results or a changed source digest.
