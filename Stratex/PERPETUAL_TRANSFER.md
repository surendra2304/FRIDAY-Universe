# FU-X196 · Hedging one perpetual against another

Use both original FU-X160 symbol groups separately. Match Binance USD-M
public historical candles with Bybit's public demo USDT linear perpetual
candles for the same underlying, January 2024 through November 2026.
Require every four-hour trade and mark bar and exactly one settlement
per eight hours. Record calendar failures before calculating returns.
No symbol replacement. Require at least six complete markets per panel.
This historical test cannot prove simultaneous execution on demo venues.

Each panel begins with 2,500 USDT of synthetic collateral at each venue.
No cash transfers between venues. At UTC midnight use 14 days of completed
funding ending four hours earlier. Short the venue with the higher
cumulative rate and buy the same quantity on the other. Project the
difference for 28 days and add the current premium of the short contract
relative to the long at the last allowed close, capped at ±30 bp. Require
the most recent seven-day differential in that direction to be positive
and the combined projection above 60 bp. Select the highest score then
alphabetical order, one new pair per day. Cap at four concurrent pairs
and 125 per leg with common lot and minimum notional checks. Reserve 500
per position per venue. No paired leg if either would fail. Compare a
matched opposite trade on the same reservation calendar.

Enter at midnight and separately 4 hours later. Hold 28 days, reserving
through the exit bar, never using future exit data to admit entries.
Charge 10 bp per leg per execution and the actual recorded funding rates
on both legs valued at mark open. Stress with 15 bp per leg and increase
debits by 25% without increasing credits. Include payments after the
opening instant through the outgoing open. Force both legs out next open
if either leg loses 50 USDT at a bar close. Fail on a venue reserve breach,
daily loss at least 3% or total drawdown at least 5%. Bound equity with
both venues' adverse and favorable bar extremes. Such bounds are conservative
and cannot prove actual intrabar losses. Reconcile closed cash independently.
Require each stress and base run to beat zero and its opposite and have
100 closes, PF at least 1.2, positive calendar-year P&L, gains after
removing the two largest winners and after omitting any one market.
No orders, accounts, live keys, deployments or promotions.

## Findings

All eighteen Bybit demo histories had 6,390 four-hour observations on
each price series and 3,195 funding events each. The same Binance
archive as FU-X160 provides the other side. At the first delay the
results in simulated USDT were

| Group | Cost | Closes | Net funding | Fees and slippage | Total net | Drawdown |
|---|---|---:|---:|---:|---:|---:|
| Development | Base | 30 | +11.19 | 14.67 | −2.79 | 4.32% |
| Development | Stress | 30 | +1.48 | 22.01 | −19.84 | 4.32% |
| Replication | Base | 41 | +12.80 | 20.17 | −6.38 | 4.64% |
| Replication | Stress | 41 | −1.31 | 30.26 | −30.58 | 4.64% |

The remaining contribution is the difference in leg price changes. All
eight primary cases lost after modeled charges. All failed the sample
threshold. The opposite side lost more. Never pool controls, delays or
groups. Both venues use archived marks at the opening instant to value
the funding rate, which is an approximation. All risk bounds use the
wider of mark and traded extremes. The margin check uses an illustrative
1% maintenance buffer. Current market filters are historical proxies.
The study assumes immediate fills at the modeled costs and excludes
transfers between venues. It cannot certify liquidation or execution.

Use the frozen prior folder and public demo market data folder to run

```sh
python perpetual_transfer.py prior demo trades.jsonl > result.json
cmp result.json perpetual_results.json
```

The 568 ledger records include the paired control and repeated scenarios.
Use python perpetual_source.py fresh to request public demo data again.
Instrument metadata may change. Compare the manifest before replaying.
