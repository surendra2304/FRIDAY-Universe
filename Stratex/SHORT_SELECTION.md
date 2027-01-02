# FU-X198 · Does choosing the weakest market add anything beyond market drift?

Post-selection research prompted by FU-X197. Freeze the exact original
unfiltered reservation calendar including skipped longs. Retain only
short entries, with no replacements, and recompute cash and risk from
scratch. Require byte-matched entry fields against the unfiltered
base-case shorts on each existing panel. Test the six different markets
from FU-X192 separately, including December 2026. Those markets have
been used for hedges, and their directional results are untested here.

Use the 28-day and seven-day returns and 14-day average range, 1.5-range
stop, twice-as-distant target and seven-day time limit from FU-X197. On
each short date compare every nonidentity cyclic relabeling of the
alphabetical market list. A single fixed relabeling over a whole path
ensures distinct concurrent symbols. Replace the range and lot sizing
with that control symbol's own history using the same risk caps. Reject
failed sizing without substitution. Require at least 95% coverage for
every control and disclose missed offers. This tests choosing a symbol
conditional on the chosen dates. Calendar timing itself can still
contribute to profit.

Test both existing delays separately, charging the FU-X197 base and
severe costs and one new intermediate case. The latter charges 20 bp
for entry, stop and timed exit, 80 bp for a target and double negative
funding. The stress assumptions remain binding. Do not optimize rates.
Require 100 closes, PF at least 1.2, positive annual net, no risk stop,
drawdown below 5%, daily loss below 3%, positive profit after separately
dropping two winners or one market, and net above at least 90% of
controls. Disqualify if any required control halted. Require all panels
and execution paths. No promotion or account access.
