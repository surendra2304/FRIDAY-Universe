# FU-X110 · Prospective public quote benchmark

The first capture after this specification is committed defines the baseline. Use the same six spot/perpetual markets, 2,500 simulated USDT spot sizing per 10,000 cash, quantities rounded down, and public 20-level quotes. No cherry-picking, substitution of failed markets, simulated reinvestment or rebalancing. Charge 10 bps per spot execution and 5 bps per futures execution. No account, orders or keys. This is a market measurement control, separate from both the rejected filter and RD-017.

Buy spot at the displayed ask VWAP and sell the perpetual at bid VWAP. At subsequent observations sell that original spot quantity into bids and buy back the perpetual at asks. Use actual published funding rate times settlement mark for each eight-hour boundary strictly after entry and through the new snapshot, crediting the short when positive. Reject unaligned, missing, extra or duplicate payments. If either book is unusable or a capture spans settlement, show unavailable for that market. Never substitute a stale mark. Exclude no losses.

Do not infer a tradable strategy from this experiment. Before drawing even a provisional performance conclusion require 56 elapsed days, all six markets, complete settlement coverage, and independent review of intermediate margin and execution risks. Point-in-time quotes do not prove fills, uninterrupted collateral adequacy, or the absence of intraperiod liquidation. No transition to trading is implemented.

## Replaying observations

Use `python carry_depth.py --capture start.json` once to create a baseline. Keep the original file. Use `python carry_forward.py start.json --capture mark01.json` to record a separate observation, with a new name each time. Use `python carry_forward.py start.json --replay mark01.json` to repeat the calculation offline. Files are never overwritten. Each later observation retrieves settled funding from the baseline anew. The single-page funding limit is 1,000 transfers per symbol. Missing coverage prevents a result rather than yielding an estimate.

The December 22 UTC baseline contained all six books. The first follow-up had excessive LTC receipt skew and no aggregate. The second had complete books about 80 seconds after the start. No payments were due. It measured a modeled immediate unwind loss of about 8.60 USDT per 10,000 of starting cash, with no demo orders. These observations test valuation and availability only. This command runs once and does not install a background service.

## FU-X180 · January 1 receipt audit

Run `python carry_progress.py` offline. Compare with research/jan01_forward/carry.json.
The six reference markets use the December 22 public books and the December 30 and
January 1 exit quotes. The separate pair of demo markets uses its December 28
entry and prior exit quote, then its January 1 exit quote. Keep the original
quantities. Each snapshot estimates a full unwind from the same starting book.
The prior mark is neither an executed exit nor a new entry.

Replay requires all six pinned files. It rejects any change in the funding
receipts already seen. It sweeps each of the four order book sides using decimal
quantities to verify cash, and checks stress with an extra nine basis points on
each fill and doubled adverse transfers. The table gives per-market averages in
simulated USDT. Compare within a row only. The two groups use different size
budgets, dates and venues. No actual account is connected.

| Group | Markets | Receipts each | Price change across legs | Funding | Fees | Prior net | Latest net | Stress net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference | 6 | 31 | −0.9900 | +3.9284 | 7.6406 | −6.1623 | −4.7021 | −14.4518 |
| Demo books | 2 | 13 | −0.2661 | +0.9540 | 3.7230 | −3.3472 | −3.0351 | −7.7673 |

Across both groups the latest marks contain 212 receipts including 58 new
ones. All eight estimates are negative. On the reference markets the change
from the previous quote decomposes into +0.9955 funding, +0.4552 price
movement and about 0.0095 lower fees. With only 10.11 elapsed days on the
reference group the 56-day observation is still open. No prospective mark
is counted as a settled trade or used to waive a risk limit.
