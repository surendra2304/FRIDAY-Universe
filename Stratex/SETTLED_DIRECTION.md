# FU-X201 · Pause losing directions on evidence available at the time

Can a decision to stop taking a losing side improve the ordinary
continuation strategy without relying on hindsight? This is a research
test on known histories. No trading interface or deployment.

Use FU-X197 unfiltered reservations including long and short positions
on each of the four FU-X198 groups separately and on the FU-X200
earlier eight-contract history. Recreate each reservation independently
as a shadow observation. These observations are never pooled as an
investable account. Use the intermediate FU-X198 execution assumption
including actual funding with negative payments doubled. Keep tracking
shadow outcomes even while a direction is suspended.

Skip the first 180 days in every scored portfolio. At each midnight
decision take the last 30 completed observations of the proposed side
within the preceding 180 days. Use only exits on bars that ended by
20:00 UTC the previous day, even when execution is delayed until 04:00.
Order simultaneous exits by entry time. Require all 30, positive total
net after dropping the largest winner and profit factor of at least
1.2. Suppress the entry otherwise. No substitutions. Compare against
ungated and short-only controls on the identical calendar. Rebuild
cash, fees, open risk and annual returns separately in each portfolio.
Freeze admission across cost variants within each clock. No changes
to the sizing, exits or portfolio limits.

Show accepted long and short counts, missed and avoided net, and the
number of rejected signals that lacked a sufficient sample. Compare
both clocks at base, intermediate and severe costs. Require at least
100 closes, PF at least 1.2, positive net every year, positive net
without the two best trades and after dropping any symbol, drawdown
under 5%, worst day under 3%, no halt and a larger net than both
controls in every case. Compare against flat cash as well. The first
year has a shorter scoring window. Historical results alone do not
authorize entry.
