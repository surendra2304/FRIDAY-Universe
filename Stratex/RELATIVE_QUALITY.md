# FU-X182 · Long BTC versus five lagging perpetual contracts

## Design frozen before evaluation

Test whether a diversified hedge and low turnover improve the weak individual
spread results. Each Monday at 00:00 UTC rank by the 12-week simple return
from the open 91 days ago to the open seven days ago. Ignore the latest week.
Buy BTC and short an equal-notional basket of the five weakest other contracts.
Break exact ties by symbol. For controls short the five strongest against BTC
and reverse all six signs of the original basket. Skip all arms for a week if
either basket fails its lot rules or the boundary rank is tied. No re-ranking.
This is research. No signal can place an order.

Use the same FU-X171 inputs. One panel has 41 peers, the other 24 different
peers. Include the same BTC hedge on both. These are previously observed
histories on the same dates. Recent contract limits are proxies. No claim
of independent periods, current demo eligibility or unobserved performance.

Each simulated account starts with 5,000 USDT. At the first 04:00 UTC open
after selection buy up to 150 USDT of BTC. Round that down to whole lots
before setting each short's size to one fifth of the actual BTC notional.
Round down the shorts. Require every lot and a total imbalance at most 5 USDT.
Close after six days and remain flat for a day. Stress the execution by
delaying all opens and time exits by four hours. Book every funding settlement
strictly after entry through exit. Use 10 bp per fill, then 20 bp and
doubled funding debits with and without delay. No compounding or netting
of costs across weeks. An adverse basket range below or equal to −15 USDT
including unwind costs triggers closure at the next open, including gaps.
Test daily and overall risk at each four-hour adverse range versus prior UTC
day close at the boundary open before funding, and the running high including
same-bar favorable extremes. A 3% daily or 5% overall loss blocks further
entries and exits the open basket on the following open.

Count each six-leg round trip once. For each panel require all three cases
to pass with at least 100 closed baskets, profit factor at least 1.2, positive
net in every entry year, no risk halt, positive net after deleting the two
best weeks or every week involving any one peer. Beat both controls at the
same observations. Halted control books cannot establish comparable results.
Disclose dependence on the common BTC leg. Keep all failures.
