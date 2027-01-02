# FU-X195 · Can two entry patterns cover the actual cost of exits?

A pair of successful demo closes is insufficient evidence. Before scoring,
lock the inside-bar and 90-bar momentum / EMA200 masks from the repository.
Test a third rule requiring the inside breakout to agree with both the
90-bar return sign and the EMA side. Use the daemon's 599 completed bars
for signal generation. Compare the opposite direction on the same slots.
Do not filter using later information about fills, volatility or payments.

Use the three FU-X189 historical demo panels and a new cross-market panel.
From current demo USDT perpetuals trading since before July 2026, take the
last 24 alphabetically outside both prior directional panels and the
FU-X190 and FU-X192 hedge markets. Retain missing records including any
unsuitable or illiquid symbols, without substitution. Use all complete
markets with the same four-hour trade, mark and eight-hour funding
coverage required by FU-X189. Require at least 16 complete markets on
transfer. Use the same 56-day period as the recent panel. The market
selection uses surviving listings. Dates overlap earlier research.

Allow one reservation per four-hour close and six open reservations,
including the time exit. Select the largest absolute signal-bar body
divided by ATR, then alphabetically. As in FU-X189 wait one or two full
bars, plus a separate six-bar delay sensitivity using day-old signals.
Use 2 ATR stop and 4 ATR target, 8-bar time limit, 125 USDT notional
and 5 USDT cap including the larger modeled costs. Price entries on
trade opens, stops and targets on mark crossings and time exits at
traded opens. Test 20 bp each way with adverse funding and again with
80 bp all-in at exit, retaining 20 bp at entry. The latter is a stress
scenario beyond the observed matched cost sample, never a hard bound.

Require positive halves, positive net after removing the top two gains
and any single market, 100 closes per panel, PF at least 1.2, maximum
drawdown below 5%, daily loss below 3%, and superior net to the paired
reverse under both costs at all delays and in every panel. All results
are simulated. No selection for orders or production deployment.
