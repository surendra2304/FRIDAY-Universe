# FU-X88 — funding risk sensitivity

Run `python reserve_replay.py ARCHIVE_ROOT` with the pinned inputs described in MONTHLY_REPLAY.md. The baseline six continuous runs reproduce FU-X87. Hold the rule and the 0.25% equity risk budget fixed. Add 21 basis points of entry notional to sizing risk, representing seven days at one basis point per eight-hour settlement. This assumption is neither a forecast nor a maximum. Actual funding is charged once. Double only adverse payments in the funding stress case. Execution stress triples slippage and spread.

The column excluding funding removes the signed settlement amount from each realized loss with trade size and budget held fixed. It isolates the contribution to the threshold breach without resimulating the equity path. These are repeated tests on the same history. The reserve reduces but does not eliminate ETH overruns. Reject promotion. There is no forward evidence.

|Asset|Execution|Reserve bp|Debit multiplier|Trades|Overruns|Excluding funding|Net return %|Max drawdown %|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|BTCUSDT|taker|0|1|20|11|0|0.014|2.559|
|BTCUSDT|stress|0|1|20|11|0|-0.216|2.532|
|ETHUSDT|taker|0|1|26|11|0|3.216|1.559|
|ETHUSDT|stress|0|1|26|11|0|2.863|1.562|
|SOLUSDT|taker|0|1|20|13|0|-1.366|2.717|
|SOLUSDT|stress|0|1|20|13|0|-1.492|2.729|
|BTCUSDT|taker|0|2|20|11|0|-0.191|2.641|
|BTCUSDT|stress|0|2|20|11|0|-0.411|2.609|
|ETHUSDT|taker|0|2|26|12|0|2.966|1.575|
|ETHUSDT|stress|0|2|26|12|0|2.623|1.577|
|SOLUSDT|taker|0|2|20|13|0|-1.558|2.852|
|SOLUSDT|stress|0|2|20|13|0|-1.679|2.898|
|BTCUSDT|taker|21|1|20|2|0|0.016|2.455|
|BTCUSDT|stress|21|1|20|2|0|-0.205|2.434|
|ETHUSDT|taker|21|1|26|4|0|3.096|1.519|
|ETHUSDT|stress|21|1|26|4|0|2.760|1.523|
|SOLUSDT|taker|21|1|20|7|0|-1.363|2.655|
|SOLUSDT|stress|21|1|20|7|0|-1.484|2.670|
|BTCUSDT|taker|21|2|20|5|0|-0.181|2.533|
|BTCUSDT|stress|21|2|20|5|0|-0.392|2.507|
|ETHUSDT|taker|21|2|26|5|0|2.854|1.535|
|ETHUSDT|stress|21|2|26|5|0|2.526|1.538|
|SOLUSDT|taker|21|2|20|8|0|-1.551|2.797|
|SOLUSDT|stress|21|2|20|8|0|-1.668|2.843|
