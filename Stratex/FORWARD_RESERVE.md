# FU-X193 · Are the prospective funding projections executable?

Use the 30 original symbols and six additional FU-X192 names. Take one
public demo snapshot per symbol on January 1, 2027. Preserve failures.
This is a diagnostic of projected costs and receipts on the test venues,
separate from the historical price simulations. No authenticated API calls.

At the last midnight use the FU-X190 capped and reserved rate forecast
on demo payments from 30 days plus four hours before midnight through
the four-hour embargo. Require all scheduled payments, positive stressed
week and a forecast over 66 basis points. Compare each projection against
its own immediate stress round trip at actual displayed depth. Require
matching spot and perpetual lots at most 75 USDT per leg, compatible
timestamps, a basis gap within 1%, top 20 depth, taker fees of 10 and
5 basis points respectively and 9 additional basis points per side per
fill. Rank by projected excess after those costs, then symbol. Keep at
most eight positive excess observations. One 5,000 USDT hypothetical
budget with 550 reserved per hedge. Do not backdate execution to midnight.

Value this frozen list at the first scheduled seven-day follow-up.
The projection is for 60 days, so compare seven-day receipts against
7/60 of the projected funding, separate from total exit cash. Include
every intervening actual demo settlement, double negative payments in
stress, and charge all costs on both sides. Withhold the aggregate on
any invalid selected quote or missing transfer. No substitutions, no
annualization, no claims of trading profit, risk path or qualification.

## Opening evidence

The 36 public demo quote pairs were usable on January 1. Of nine rate
candidates, seven exceeded immediate modeled round-trip costs under stress.
In descending projected excess they are SOL, UNI, LINK, AVAX, AAVE, ETH
and TRX against USDT. Combined spot notional was 512.01 hypothetical USDT.
An immediate reversal at those books would have cost 2.48 after fees or
4.32 under the stress assumption. No position was opened on the exchange.
The 60-day estimates are neither quotes for a future fill nor realized returns.

The opening SHA-256 is pinned in forward_reserve.py. The valuation window
opens January 8, 2027 at 19:57:18.199 UTC and permits a start within 30
minutes. Reject a selected pair if its quotes are separated by more than
seven days and one hour. Preserve missing or invalid results. The follow-up
is a single observation of a fixed basket, without active rebalancing.
A missed observation cannot be recreated retrospectively.

```sh
python forward_reserve.py research/jan01_forward/reserve.json
python forward_reserve.py research/jan01_forward/reserve.json --follow later.json
python forward_reserve.py research/jan01_forward/reserve.json --verify later.json
```

The second invocation alone requests the new public quote and settlement
evidence. Verify the later record separately. Do not attach credentials.
