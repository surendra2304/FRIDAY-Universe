# FU-X177 · first three completed public observations

The December 31 snapshot was fixed in advance. Its 12 equally weighted paper returns
use the recorded quote, the first complete minute at the 24-hour boundary, 20 bp
per side and funding with adverse transfers doubled. Receipts and all outcomes
are in the adjacent dec31_forward directory.

| Observation (UTC) | Momentum | Opposite momentum | Long only |
|---|---:|---:|---:|
| Dec 29 | +1.2220% | −2.0625% | −3.3430% |
| Dec 30 | −7.0008% | +6.1188% | +6.1188% |
| Dec 31 | +1.3242% | −2.1641% | −3.3358% |

December 31 had ten longs and two shorts for the opposite rule. Of 66 ways
to place two shorts, 14 equalled or beat that choice. Relative improvement over
long only persisted when removing any single symbol, but the portfolio still
lost money. The sole positive opposite day held every asset long. These three
days provide too little independent evidence to select either rule. The
observations can overlap and do not form a continuously traded equity curve.
No order was submitted and no strategy qualified.

From Stratex, verify the raw receipts and the next decision without a network.

    python prospective_control.py --window dec31 --replay research/dec31_forward/control.json
    python matched_control.py --window dec31 research/dec31_forward/control.json
    python prospective_control.py --window jan01

The January 1 observation is pinned before outcomes, with scoring blocked until
2027-01-02 08:16 UTC. Preserve all twelve outcomes, even after losses.

## FU-X185 · Finite observation window

Use the original FU-X173 public demo archive. From Stratex the first command
validates existing evidence offline and prints the next deadline. The second
waits locally and polls only the public market feeds at the stated times.
Use one process per output directory.

    python dated_public_observer.py archive173 output
    python dated_public_observer.py archive173 output --run

There are six four-hour checkpoints, starting January 1, 2027 at 12:02 UTC
and ending January 2 at 08:02. For each the public demo collector skips the
forming bar, checks the full original seal and all prior archived candles,
then appends one new file with an exclusive atomic link. A late start can
observe only the current closed bar window. Missing checkpoints stay missing.
A restart validates the stored records and leaves prior evidence in place.
The program stops on a validation error and backs off on request failures.
Receipt collection starts January 2 at 08:17 UTC, one minute after the
directional control becomes eligible. It requires the raw result and matched
comparison to replay before saving control.json. The program will not begin
new observations after 10:00 UTC that day.

    python prospective_control.py --window jan01 --replay output/control.json
    python matched_control.py --window jan01 output/control.json

The process depends on an available runtime. It installs no system service,
does not access private accounts, cannot submit orders, and leaves the
February scoring gate in force. Verify actual files before reporting any
future observation. A running process alone proves no outcome.
