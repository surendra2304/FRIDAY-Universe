# sleeve_v43.py — Stratex v4.3 live-integration adapter (DISABLED).
#
# DISABLED BY DEFAULT. No order path exists in this module: no import of
# any execution / venue / daemon code, no function here can place, amend
# or cancel an order, and desired_weights() raises SleeveDisabledError
# while ENABLED is False. No daemon restart is performed or required by
# this file; the live daemon keeps running decl_0044 untouched.
#
# Provenance (verbatim research core below the adapter marker):
#   source: ~/workspace/stratex/vela/stratex_sleeve.py (644 lines)
#   sha256: 11491d0e2d8ceb9bae7c57304bfc91dfd3b512f27791d8b294e4e039c2d3f705
#   spec:   SPEC_V43 = 0.85 * v4.2 + 0.00313275168254836 * tqem exBTC leg
#           4h, BTC/ETH/SOL/BNB/XRP, rebalance 18 bars, top2/bottom2,
#           posdelay1. Walk-forward (lane EV, 9 folds): Sharpe 2.961,
#           +14.59% / DD -0.47%, 9/9 folds, IS Sharpe 2.84 / OOS 3.15.
#           (Recomputed from the research module in the recon test;
#           see tests/test_sleeve_v43.py. No profit figure is claimed
#           for live trading — STR-126 reconciliation 2026-12-12 20:33
#           UTC was DISCREPANCY and no profit figure is reportable.)
#   core update 2026-12-13 (v4.5 PR): the verbatim core is now the
#           current research file, which ADDS ONLY SPEC_V44 (lane FS,
#           REJECTED — regime gate, research only), SPEC_V45 (lane GJ,
#           ADOPTED — v4.3 with vol_target 0.175 + 70/30 weights,
#           live in strategies/sleeve_v45.py), the sleeve_returns
#           v4.4/v4.5 branches, and tqem_score /
#           regime_3state_rv_disp_exposure. No v4.3 line changed:
#           the v4.3 recon (T1 maxdiff 0.0) still proves it.
#
# What remains before ANY live enablement (all are gates, none is done
# by this file):
#   1. Venue feed: the daemon's Binance futures adapter returns only
#      open/high/low/close/volume. The v4.3 tqem leg needs kline
#      fields 7 (quote volume) and 10 (taker-buy quote volume);
#      normalize_frames() fails closed without them.
#      — GATE 1 PASSED 2026-12-13 (v43_gates_report.md): adapter patched
#        on the server, live-verified against demo-fapi klines.
#   2. Venue/short mapping proof: shorts = SELL on Binance Futures
#      USD-M demo perps — unproven for this sleeve (needs a small
#      demo short open+close reconciled to the ledger).
#      — GATE 2 PASSED 2026-12-13: WLDUSDT short open+close, ledger
#        reconciled exactly (venue net -0.013066).
#   3. STR-126 clean (reconciliation DISCREPANCY as of 2026-12-12).
#      — GATE 3 FORWARD FIX PROVEN 2026-12-13: order_id traceability
#        fixed and proven live (exact 4-figure match); historical
#        residual NOT closable from venue data (14/139 backfilled).
#   4. Heat policy for XS/trend legs (no per-trade stop in research;
#      check_heat() fails closed without a coordinator-set distance).
#      — GATE 4 DEFINED 2026-12-13 (risk_distances() in this module,
#        measured in v43_heat_fwd012.py): stop-less legs 2 x ATR(14) /
#        price, breakout leg live trailing-stop distance; heat max
#        0.47% over the 11,540-bar eval window, never above the 2% cap.
#   5. Registry entry (draft only — see config_entry_draft_sleeve_v43.py;
#      config_strategy.py was NOT edited) + daemon wiring + owner sign-off.
#      — GATE 5 MEASURED 2026-12-13 (v43_heat_fwd012.py, T10):
#        FWD-012 judged entry stops max 9.44%, trailing max 14.15%
#        over 227 entries; MAX_STOP_PCT = 0.15 covers both.
#        Registry entry + daemon wiring are prepared as a PR (not
#        merged, not enabled); owner sign-off still open.
#
# Risk (FWD-006 package): 0.1% per-trade risk on venue equity, 2%
# aggregate heat cap, 3% daily breaker, 5% MTM drawdown kill, max
# entry delay 1 bar, leverage pinned 3x. Close-exit semantics only:
# exits trigger when a CLOSE crosses the trailing stop; intrabar
# wicks do NOT exit. Demo treated as real money (owner order).
#
"""Stratex sleeve spec/module — OFFLINE ONLY. No deployment/orders/keys (lane G, 2026-12-11).
Sleeve: atrExp breakout BTC+ETH (Don55/EMA100/vol1.5/atrExp1.0-50, stop2ATR, trail3ATR)
       + vol-scaled trend BTC (EMA10/100 sign * (1-vol_pctile60/500)).
Weights: 50/50 default, 60/40 variant (lane F WF OOS heat10: 50/50 +15.33% DD-2.01%
Sharpe1.30 7/9; 60/40 +16.15% DD-2.21% Sharpe1.31 7/9). Heat cap 10% gross.
Close-exit semantics (validated model, do not change silently):
  - Signals evaluated on CLOSED 4h bar t. Entry fill assumed at close t.
  - LATENCY REQUIREMENT: live entry must complete within 1 bar of signal close
    (by close t+1). Lane F: delay1 Sharpe1.26, delay2 Sharpe0.97/6-9 folds — reject >1 bar.
  - Exit: stop ratchets on bar extreme; exit triggers only when CLOSE crosses stop
    (intrabar wick through stop does NOT exit); exit fill at that close, cost that bar.
    No take-profit. One position/symbol, no pyramiding, re-entry next signal only.
  - Trend leg: position known at close t, effective bar t+1 (shifted), continuous
    fractional size in [-1,1]*(1-vol_pctile); turnover cost on |delta|.
Risk: 5% sleeve DD kill (flatten+halt, manual reset), 3% daily breaker.
Shorts require perps demo venue mapping (coordinator gate).
SPEC-V2 CANDIDATE (lane H/I, behind flags, NOT default): breakout entry gate
range-width (Don55 hi-lo)/ATR14 <= 10 at signal close + sleeve vol-target
factor clip(0.30/ann_vol_BTC,0.25,1.0), ann_vol=std60(4h ret)*sqrt(2190),
factor from prior bar, turnover cost charged. Lane H WF: +12.78% DD-1.08%
Sharpe1.57 fold2 -0.17% vs base +15.33%/-2.01%/1.30. Enable via
sleeve_returns(...,spec='v2') or explicit width_max/vol_target args.
SPEC-V2.1 CANDIDATE (lane K/L, behind flag, NOT default): v2 + CMF14
agree-filter on breakout entries (sign(CMF14)==side at signal close).
Lane K WF: +13.03% DD-1.12% Sharpe1.60, 278 vs 286 trades; MC paired
P(term>v2)=81.8%, no DD cost. Enable via sleeve_returns(...,spec='v2.1').
SPEC-V2.2 STACK (lane K/L, EXPERIMENTAL flag only, NOT adopted): v2.1 +
OBV>EMA100 agree-filter. Lane K sleeve 1.62/+13.09/-1.10 266tr; lane L MC
pending in laneL_summary.md. Enable via spec='v2.2' for research only.
SPEC-V2.3 CANDIDATE (lane O, behind flag, NOT default, paper stays v2.1):
v2.1 breakout/voltgt unchanged; trend leg = BTC trend_pos traded on ETH
returns, scaled by clip(vol60_BTC/vol60_ETH,0.3,1.2) known at signal close
(pos_returns shifts 1 bar). Lane O WF: +14.41% DD-1.20% Sharpe1.75 8/9 vs
v2.1 +13.03/-1.12/1.60 7/9; MC paired P(term>v2.1)=82.9%. Enable spec='v2.3'.
SPEC-V2.4 CANDIDATE (lane P, behind flag, NOT default/paper): v2.3 + downside-
semivol60 voltgt target0.25 (lane P WF +15.21% DD-1.21% Sharpe1.82 8/9,
annvol1.74%~=v2.3; target0.30 form +16.43/-1.43/1.78 is +13% avg factor =
leverage, not adopted). Enable spec='v2.4'.
SPEC-V2.5 CANDIDATE (lane R discovery, behind flag, NOT default/paper):
v2.4 with Don45 breakout entry channel (width gate still Don55 range/ATR<=10,
all else unchanged). Lane R WF +16.02% DD-1.37% Sharpe1.88 9/9 vs v2.4
+15.21/-1.21/1.82 8/9; don15-50 plateau Sharpe1.84-1.91, IS/OOS 1.55/1.68,
costx3 1.45, delay+2 1.86, paired MC P(term>v2.4)=98.3% med+0.83pp.
Enable spec='v2.5'.
SPEC-V2.6 CANDIDATE (lane T, behind flag, NOT default/paper): v2.5 with
breakout trend-filter EMA150 (was EMA100). Lane T WF +16.40% DD-1.22%
Sharpe1.93 9/9 vs v2.5 +16.02/-1.37/1.88; ema125-200 plateau 1.90-1.93,
IS/OOS 1.53/1.79, costx3 1.67, delay+2 1.92, MC P(term>v2.5)=88.4%
med+0.36pp. Enable spec='v2.6'.
SPEC-V2.7 CANDIDATE (lane U, behind flag, NOT default/paper): v2.6 + breakeven
ratchet on breakout trades: once favorable extreme >= entry+2.0*ATR_entry,
stop floor = entry+0.25*ATR_entry (long; mirrored short), close-exit unchanged.
Lane U WF +16.66% DD-1.12% Sharpe1.98 9/9 vs v2.6 +16.40/-1.22/1.93, IS/OOS
1.52/1.79, trig1.75-2.25/off0-0.5 plateau, delay+2 1.96, paired MC
P(term>v2.6)=77.1% med+0.23pp P(DD shallower)=78.4%. Enable spec='v2.7'.
SPEC-V2.8 CANDIDATE (lane V2, behind flag, NOT default/paper): v2.7 + 3-bar
re-entry cooldown after breakout exit. Lane V2 WF +16.91% DD-1.12%
Sharpe2.01 9/9 vs v2.7 +16.66/-1.12/1.98, IS/OOS 1.54/1.84, cooldown1-5
plateau Sharpe1.99-2.01, costx3 1.74 vs 1.71, delay+2 2.00, paired MC
P(term>v2.7)=97.8% med+0.24pp P(DD shallower)=62.7%. Enable spec='v2.8'.
(vol_mult1.8 Sh2.06 documented only: MC term 51.7%, vol-reduction only.)
SPEC-V2.9 CANDIDATE (lane W, behind flag, NOT default/paper): v2.8 + breakout
entry volume z-score gate >=1.0 (20 prior bars). Lane W WF +17.32% DD-1.06%
Sharpe2.06 9/9 278tr vs v2.8 +16.91/-1.12/2.01, IS/OOS1.55/1.91, vol_z
0.75-2.0 plateau 2.02-2.06, costx3 1.80 vs1.74, delay+2 2.05, paired MC
P(term>v2.8)=98.8% med+0.39pp P(DD shallower)=72.7%. Enable spec='v2.9'.
SPEC-V3.0 CANDIDATE (lane Z, behind flag, NOT default/paper): 0.94*v2.9 +
0.0065*XS-momentum leg (BTC/ETH/SOL/BNB/XRP, lb84 4h, long top2/short bottom2
at +-0.5, rebalance 18 bars, position known at close, effective next bar,
turnover cost 0.07%). Lane Z WF +18.26% DD-0.98% Sharpe2.20 9/9 annvol1.70%
vs v2.9 +17.32/-1.06/2.06 annvol1.73; lb84-168 plateau 2.17-2.20, reb6-36
2.12-2.20, blend10-30 2.13-2.25, IS/OOS1.90/1.92, delay+2 2.17-2.19,
leg-costx3 2.13, paired MC P(term>v2.9)~89-90% med+1.0pp DD-shallower~72%.
Unscaled diversifier blends (MR/order-flow/volbreak) rejected: terminal MC ~0.
Requires dfs with all 5 symbols. Enable spec='v3.0'.
SPEC-V3.1 CANDIDATE (lane AA, behind flag, NOT default/paper): vol-matched
blend 0.9562*v3.0 + 0.004233*XS residual-momentum leg (5 sym, resid vs BTC
beta126, score=sum126 resid, top2/bottom2 reb18, cost0.07%). Lane AA WF
+18.60% DD-0.98% Sharpe2.28 9/9 annvol1.67 IS/OOS1.99/1.99 vs v3.0
+18.26/-0.98/2.20; lb84-168 plateau2.26-2.29, bwin84-252 2.26-2.28,
costx3 2.24 (lb84), paired MC vol-matched P(term>v3.0)=75.8/75.2%
med+0.35pp DD-shallower~75%. Constants IS-fitted. Enable spec='v3.1'.
SPEC-V3.2 CANDIDATE (lane AB, behind flag, NOT default/paper): vol-matched
blend 0.9933024430*v3.1 + 0.0027365666*XS low-correlation leg (5 sym, score=
-corr126(ret,BTC), top2/bottom2 reb18, cost0.07%). Lane AB WF +18.92%
DD-0.98% Sharpe2.32 9/9 annvol1.66 IS/OOS2.08/2.03 vs v3.1 +18.60/-0.98/
2.28; corr-win63-378 plateau Sh2.27-2.34 (b15), costx3 Sh2.33, delay2 2.34,
vol-matched MC P(term>v3.1)=85.4/85.8% med+0.33pp DD-shallower~65%.
Unscaled blend MC term ~0 (vol-cut) — vol-match mandatory. Enable 'v3.2'.
SPEC-V3.3 CANDIDATE (lane AD, behind flag, NOT default/paper): vol-matched
blend 0.9554200364*v3.2 + 0.0043689870*XS Donchian-position leg (5 sym,
score=(close-lb126 low)/(lb126 high-low), top2/bottom2 reb18, cost0.07%).
Lane AD WF +19.61% DD-0.84% Sharpe2.43 9/9 annvol1.64 IS/OOS2.16/2.11 vs
v3.2 +18.92/-0.98/2.32; lb42-504 plateau Sh2.34-2.43, top/reb 2.35-2.47,
costx3 2.38, delay2 2.49, inverse 2.11/MC0%, vol-matched MC
P(term>v3.2)=93.4/93.1% med+0.70pp DD-shallower~78%. Enable 'v3.3'.
SPEC-V3.4 INVALIDATED (lane AG-audit 2026-12-11): lane AF delay was
leg.shift(1) (returns shifted, unachievable); proper position-delay
willr126 vol-matched +19.42/-0.81/2.48 MC36.4% vs v3.3 — NOT adopted,
best remains v3.3. Flag retained only as honest position-delay form.
Original lane AF claim (VOID): vol-matched
SPEC-V3.5 CANDIDATE (lane AH, behind flag, NOT default/paper): 0.999477*v3.3+0.004582*XS up-minus-down-beta252 leg top2/bot2 reb18: WF +20.29/-0.90/2.48 9/9 vs v3.3 +19.61/-0.84/2.43; win126-504 plateau, costx3 MC81.6, posdelay1 MC88.8, vol-matched MC P(term>v3.3)=89.8/89.6 med+0.68pp. Enable 'v3.5'.\nblend 0.9877814422*v3.3 + 0.0045170129*XS Williams-%R leg (5 sym,
score=(close-lb126 high)/(lb126 high-low), top2/bottom2 reb18, cost0.07%,
leg delayed 1 extra bar). Lane AF WF +21.03% DD-0.80% Sharpe2.62 9/9
annvol1.63 IS/OOS2.32/2.24 vs v3.3 +19.61/-0.84/2.43; lb63-336 delay1
plateau Sh2.49-2.62, delay1-9 Sh2.55-2.62, top/reb 2.53-2.65, costx3
2.56, inverse 2.16/MC0%, vol-matched MC P(term>v3.3)=99.9/99.9%
med+1.41pp. Delay0 form MC62% — extra-bar lag is the ingredient
(first-bar-after-rebalance reversal). Enable 'v3.4'."""
import numpy as np, pandas as pd
WEIGHTS={"50/50":(0.5,0.5),"60/40":(0.6,0.4)}; HEAT=0.10; DD_KILL=0.05; DAILY=0.03
MAX_ENTRY_DELAY_BARS=1
SPEC_V2=dict(width_max=10.0,vol_target=0.30,vol_clip=(0.25,1.0))  # candidate, not default
SPEC_V21=dict(width_max=10.0,vol_target=0.30,vol_clip=(0.25,1.0),cmf_n=14)  # lane K/L candidate, not default
SPEC_V22=dict(width_max=10.0,vol_target=0.30,vol_clip=(0.25,1.0),cmf_n=14,obv_ema=100)  # experimental stack, NOT adopted
SPEC_V23=dict(width_max=10.0,vol_target=0.30,vol_clip=(0.25,1.0),cmf_n=14,trend_asset='ETHUSDT',volmatch_win=60,volmatch_clip=(0.3,1.2))  # lane O candidate, not default
SPEC_V24=dict(width_max=10.0,vol_target=0.25,vol_clip=(0.25,1.0),cmf_n=14,trend_asset='ETHUSDT',volmatch_win=60,volmatch_clip=(0.3,1.2),semivol_win=60)  # lane P candidate, not default
SPEC_V25=dict(width_max=10.0,vol_target=0.25,vol_clip=(0.25,1.0),cmf_n=14,trend_asset='ETHUSDT',volmatch_win=60,volmatch_clip=(0.3,1.2),semivol_win=60,don=45)  # lane R candidate, not default
SPEC_V26=dict(width_max=10.0,vol_target=0.25,vol_clip=(0.25,1.0),cmf_n=14,trend_asset='ETHUSDT',volmatch_win=60,volmatch_clip=(0.3,1.2),semivol_win=60,don=45,ema_n=150)  # lane T candidate, not default
SPEC_V28=dict(width_max=10.0,vol_target=0.25,vol_clip=(0.25,1.0),cmf_n=14,trend_asset='ETHUSDT',volmatch_win=60,volmatch_clip=(0.3,1.2),semivol_win=60,don=45,ema_n=150,breakeven_trig=2.0,breakeven_off=0.25,cooldown=3)  # lane V2 candidate, not default
SPEC_V29=dict(width_max=10.0,vol_target=0.25,vol_clip=(0.25,1.0),cmf_n=14,trend_asset='ETHUSDT',volmatch_win=60,volmatch_clip=(0.3,1.2),semivol_win=60,don=45,ema_n=150,breakeven_trig=2.0,breakeven_off=0.25,cooldown=3,vol_z=1.0)  # lane W candidate, not default
SPEC_V30=dict(xs_lb=84,xs_top=2,xs_reb=18,xs_weight=0.0065,sleeve_weight=0.94,xs_symbols=('BTCUSDT','ETHUSDT','SOLUSDT','BNBUSDT','XRPUSDT'))  # lane Z candidate, not default
SPEC_V31=dict(resid_lb=126,beta_win=126,top=2,reb=18,v30_weight=0.9562,resid_weight=0.004233,xs_symbols=SPEC_V30['xs_symbols'])  # lane AA candidate, not default
SPEC_V32=dict(corr_win=126,top=2,reb=18,v31_weight=0.9933024430,lowcorr_weight=0.0027365666,xs_symbols=SPEC_V30['xs_symbols'])  # lane AB candidate, not default
SPEC_V33=dict(don_lb=126,top=2,reb=18,v32_weight=0.9554200364,donpos_weight=0.0043689870,xs_symbols=SPEC_V30['xs_symbols'])  # lane AD candidate, not default
SPEC_V34=dict(willr_lb=126,top=2,reb=18,delay=1,v33_weight=0.9877814422,willr_weight=0.0045170129,xs_symbols=SPEC_V30['xs_symbols'])  # INVALIDATED lane AG-audit: weights fitted to return-shift artifact, NOT adopted
SPEC_V35=dict(udb_win=252,udb_min=60,top=2,reb=18,v33_weight=0.999477,udb_weight=0.004582,xs_symbols=SPEC_V30['xs_symbols'])  # lane AH candidate, not default (v3.4 invalidated, skipped)
SPEC_V36=dict(gate_win=84,gate_lo=0.75,gate_hi=1.25,scale=0.9688,base_weight=0.8525605754415951,leg_weights=dict(mom=0.005895365681245073,resid=0.004015105132288127,lowcorr=0.0026132031401798392,donpos=0.004366702019799,udb=0.004582),xs_symbols=('ETHUSDT','SOLUSDT','BNBUSDT','XRPUSDT'))  # lane AZ candidate, not default; in paper5 lane BT
SPEC_V37=dict(gate_win=84,gate_lo=0.5,gate_hi=1.5,scale=0.9339270702136752,base_weight=0.8525605754415951,leg_weights=dict(mom=0.005895365681245073,resid=0.004015105132288127,lowcorr=0.003919804710269759,donpos=0.004366702019799,udb=0.004582),xs_symbols=('ETHUSDT','SOLUSDT','BNBUSDT','XRPUSDT'))  # lane BA candidate: v3.6 gate widened 1.5/0.5 + lowcorr leg x1.5, vol-matched scale, not default; in paper5 lane BT
SPEC_V38=dict(gate_win=84,gate_lo=0.5,gate_hi=1.5,scale=0.9202067418746451,base_weight=0.8525605754415951,leg_weights=dict(mom=0.005895365681245073,resid=0.004015105132288127,lowcorr=0.005879707065404638,donpos=0.004366702019799,udb=0.004582),xs_symbols=('ETHUSDT','SOLUSDT','BNBUSDT','XRPUSDT'))  # lane BB candidate: v3.7 lowcorr leg x1.5 further (x2.25 vs v3.6), vol-matched scale, not default; in paper5 lane BT
SPEC_V39=dict(elder_win=42,elder_ema=13,top=2,reb=18,posdelay=1,v38_weight=1.0153754944622444,elder_weight=0.0013094675016408,xs_symbols=SPEC_V30['xs_symbols'])  # lane BF candidate: v3.8 + elder-bear XS leg (b05 vol-matched blend, posdelay1), not default; in paper5 lane BT
SPEC_V40=dict(leadlag_win=126,top=2,reb=18,v39_weight=0.85,leadlag_weight=0.004830119796198751,xs_symbols=('ETHUSDT','SOLUSDT','BNBUSDT','XRPUSDT'))  # lane BS candidate: v3.9 + BTC lead-lag asymmetry XS leg exBTC (b15 vol-matched blend), not default; in paper5 lane BT
SPEC_V41=dict(rankcorr_win=126,top=2,reb=18,v40_weight=0.85,rankcorr_weight=0.004227289932635154,xs_symbols=('ETHUSDT','SOLUSDT','BNBUSDT','XRPUSDT'))  # lane BT candidate: v4.0 + negative rank-corr-to-BTC XS leg exBTC (b15 vol-matched blend), not default; in paper5 lane BU
SPEC_V42=dict(overnight_win=252,elder_win=42,elder_ema=13,top=2,reb=18,posdelay=1,v41_weight=0.85,overnight_elder_weight=0.0041231569119432095,xs_symbols=SPEC_V30['xs_symbols'])  # lane EB candidate: v4.1 + overnight-momentum x elder-bear rank-average XS leg (5 sym, b15 vol-matched blend), not default; in paper5 lane EC
SPEC_V43=dict(tq_win=252,on_win=252,elder_win=42,elder_ema=13,mom_win=252,top=2,reb=18,posdelay=1,v42_weight=0.85,tqem_weight=0.00313275168254836,xs_symbols=('ETHUSDT','SOLUSDT','BNBUSDT','XRPUSDT'))  # lane EV candidate: v4.2 + tq_share252 x overnight252 x elder42 x mom252neg rank-average XS leg exBTC (b15 vol-matched blend), not default; paper5 next lane
SPEC_V44=dict(rv_win=21,trail_win=252,trail_min=100,v43_weight=1.0)  # lane FS REJECTED (not adopted): v4.3 x regime_3state_rv_disp sleeve-level gate (rv21 > trailing-252 median AND/OR tqem-dispersion > trailing-252 median; exposure 1.0 both / 0.5 exactly one / 0.0 neither, gate known at close t, applied t+1). Passes WF/MC/battery/heat (Sh 3.008, MC 97.0/98.0, battery 13/13 ex-cost) but FAILS gate-turnover cost: 1303 flips, mean|dg| 0.0578/bar, realistic cost drag 4.67pp (ret 8.76%->3.80%, Sh 3.008->1.330, MC 0.0/0.0). Flag retained for research only, NOT default, NOT deployed. Future regime work needs flip-rate control (hysteresis/min-hold) before any re-test.
SPEC_V45=dict(vol_target=0.175,weights=(0.7,0.3))  # lane GJ ADOPTED (2026-12-13): v4.3 with base-sleeve vol_target 0.175 (was 0.25) + sleeve weights 70/30 breakout/trend (was 50/50); XS legs/weights/reb unchanged. WF +13.66% DD-0.41% Sharpe 3.179 9/9 IS 3.11/OOS 3.28 vs v4.3 +14.59/-0.47/2.961 IS 2.84/OOS 3.15; MC 96.8/97.8 med +1.05/+1.09; screen reb6s/reb9s/cx3s all >=88; battery reb36s 90.4/93.0 reb54s 89.6/91.0 pd1s 94.2/96.2 fairs 94.8/96.8, inverse 0.0; neighbours vt 0.15-0.225 and weights 55-80 plateaus (vt0.20+w6040 combo also battery-passed, Sh 3.111). Ret falls -0.93pp (smaller sizing, annvol 0.77% vs 0.87%) — accepted per the v4.3 adoption precedent (ret fell at adoption for Sharpe/OOS gains); vol-matched MC governs. vt0.20 alone FAILED battery on fair (73.0/77.4); clip-lo is a no-op (med 0.00). In paper5 parallel log since lane GJ; NOT default (paper headline stays v4.3), NOT deployed.
SPEC_V27=dict(width_max=10.0,vol_target=0.25,vol_clip=(0.25,1.0),cmf_n=14,trend_asset='ETHUSDT',volmatch_win=60,volmatch_clip=(0.3,1.2),semivol_win=60,don=45,ema_n=150,breakeven_trig=2.0,breakeven_off=0.25)  # lane U candidate, not default
def ema(s,n): return s.ewm(span=n,adjust=False).mean()
def atr(df,n=14):
    tr=pd.concat([df.h-df.l,(df.h-df.c.shift()).abs(),(df.l-df.c.shift()).abs()],axis=1).max(axis=1)
    return tr.ewm(alpha=1/n,adjust=False).mean()
def range_width(df):  # Don55 range in ATRs, known at signal close (lane H)
    return (df.h.rolling(55).max()-df.l.rolling(55).min())/atr(df)
def cmf(df,n=14):
    mfm=((df.c-df.l)-(df.h-df.c))/(df.h-df.l).replace(0,np.nan)
    return (mfm*df.v).rolling(n).sum()/df.v.rolling(n).sum()
def obv(df): return (np.sign(df.c.diff()).fillna(0)*df.v).cumsum()
def breakout_trades(df,size=0.05,cost=0.0007,width_max=None,cmf_n=None,obv_ema=None,don=55,ema_n=100,breakeven_trig=None,breakeven_off=0.25,cooldown=0,vol_z=None):
    """Returns (bar_return_series, trade list dicts with entry/exit idx,side,ret_on_size)."""
    ph=df.h.rolling(don).max().shift(1).values; pl=df.l.rolling(don).min().shift(1).values
    vc=((df.v>1.5*df.v.rolling(20).mean())&(atr(df)>1.0*atr(df).rolling(50).mean())).values
    e=ema(df.c,ema_n).values; a=atr(df).values; width=range_width(df).values
    cmf_sign=np.sign(cmf(df,cmf_n).values) if cmf_n else None; vv=df.v.values
    vz=(vv-np.array([vv[max(0,i-20):i].mean() if i else np.nan for i in range(len(vv))]))/(np.array([vv[max(0,i-20):i].std() if i else np.nan for i in range(len(vv))])+1e-9) if vol_z is not None else None
    obv_sign=np.sign((obv(df)-ema(obv(df),obv_ema)).values) if obv_ema else None; h,l,c=df.h.values,df.l.values,df.c.values
    r=np.zeros(len(df)); trades=[]; cur=0; stop=np.nan; ext=np.nan; ei=None; ep=None; atr_e=np.nan; cool_until=-1
    for i in range(len(df)):
        if np.isnan(ph[i]) or np.isnan(a[i]): continue
        pc=c[i-1] if i>0 else c[i]
        if cur!=0:
            r[i]+=size*cur*(c[i]-pc)/pc
            if (cur>0 and c[i]<stop) or (cur<0 and c[i]>stop):  # close-exit only
                r[i]-=cost*size; trades.append(dict(entry_i=ei,exit_i=i,side=cur,
                    ret=cur*(c[i]/ep-1)-2*cost,bars=i-ei)); cur=0; cool_until=i+cooldown
            else:
                if cur>0: ext=max(ext,h[i]); stop=max(stop,ext-3*a[i])
                else: ext=min(ext,l[i]); stop=min(stop,ext+3*a[i])
                if breakeven_trig is not None and cur*(ext-ep)>=breakeven_trig*atr_e:
                    stop=max(stop,ep+breakeven_off*atr_e) if cur>0 else min(stop,ep-breakeven_off*atr_e)
            continue
        if i<=cool_until: continue
        sig=1 if (c[i]>ph[i] and vc[i] and c[i]>e[i]) else (-1 if (c[i]<pl[i] and vc[i] and c[i]<e[i]) else 0)
        if sig and (width_max is None or width[i]<=width_max) and \
           (cmf_sign is None or cmf_sign[i]==sig) and \
           (obv_sign is None or obv_sign[i]==sig) and (vz is None or vz[i]>=vol_z):
            cur=sig; ei=i; ep=c[i]; atr_e=a[i]; stop=c[i]-cur*2*a[i]; ext=h[i] if cur>0 else l[i]; r[i]-=cost*size
    return pd.Series(r,index=df.index),trades
def trend_pos(df):
    ret=df.c.pct_change(); vol=ret.rolling(60).std()
    pct=vol.rolling(500,min_periods=100).rank(pct=True)
    return np.sign(ema(df.c,10)-ema(df.c,100))*(1-pct).fillna(0.5)
def pos_returns(pos,df,size,cost=0.0007):
    p=pos.shift(1).fillna(0).clip(-1,1)*size
    return p*df.c.pct_change().fillna(0)-cost*p.diff().abs().fillna(p.abs())
def sleeve_returns(dfs,weights=(0.5,0.5),heat=HEAT,spec='v1'):
    if spec=='v2': return sleeve_returns_v2(dfs,weights,heat)
    if spec=='v2.1': return sleeve_returns_v2(dfs,weights,heat,cmf_n=SPEC_V21['cmf_n'])
    if spec=='v2.2': return sleeve_returns_v2(dfs,weights,heat,cmf_n=SPEC_V22['cmf_n'],obv_ema=SPEC_V22['obv_ema'])
    if spec=='v2.3': return sleeve_returns_v2(dfs,weights,heat,cmf_n=SPEC_V23['cmf_n'],trend_asset=SPEC_V23['trend_asset'])
    if spec=='v2.4': return sleeve_returns_v2(dfs,weights,heat,cmf_n=SPEC_V24['cmf_n'],trend_asset=SPEC_V24['trend_asset'],vol_target=SPEC_V24['vol_target'],semivol_win=SPEC_V24['semivol_win'])
    if spec=='v2.5': return sleeve_returns_v2(dfs,weights,heat,cmf_n=SPEC_V25['cmf_n'],trend_asset=SPEC_V25['trend_asset'],vol_target=SPEC_V25['vol_target'],semivol_win=SPEC_V25['semivol_win'],don=SPEC_V25['don'])
    if spec=='v2.6': return sleeve_returns_v2(dfs,weights,heat,cmf_n=SPEC_V26['cmf_n'],trend_asset=SPEC_V26['trend_asset'],vol_target=SPEC_V26['vol_target'],semivol_win=SPEC_V26['semivol_win'],don=SPEC_V26['don'],ema_n=SPEC_V26['ema_n'])
    if spec=='v2.7': return sleeve_returns_v2(dfs,weights,heat,cmf_n=SPEC_V27['cmf_n'],trend_asset=SPEC_V27['trend_asset'],vol_target=SPEC_V27['vol_target'],semivol_win=SPEC_V27['semivol_win'],don=SPEC_V27['don'],ema_n=SPEC_V27['ema_n'],breakeven_trig=SPEC_V27['breakeven_trig'],breakeven_off=SPEC_V27['breakeven_off'])
    if spec=='v2.8': return sleeve_returns_v2(dfs,weights,heat,cmf_n=SPEC_V28['cmf_n'],trend_asset=SPEC_V28['trend_asset'],vol_target=SPEC_V28['vol_target'],semivol_win=SPEC_V28['semivol_win'],don=SPEC_V28['don'],ema_n=SPEC_V28['ema_n'],breakeven_trig=SPEC_V28['breakeven_trig'],breakeven_off=SPEC_V28['breakeven_off'],cooldown=SPEC_V28['cooldown'])
    if spec=='v3.0':
        base,trades,tot,tu=sleeve_returns({s:dfs[s] for s in ('BTCUSDT','ETHUSDT')},weights,heat,spec='v2.9')
        leg=xs_momentum_leg(dfs)
        r=(SPEC_V30['sleeve_weight']*base+SPEC_V30['xs_weight']*leg.reindex(base.index).fillna(0))
        return r,trades,tot,tu
    if spec=='v3.1':
        base,trades,tot,tu=sleeve_returns(dfs,weights,heat,spec='v3.0')
        leg=xs_residual_leg(dfs)
        r=(SPEC_V31['v30_weight']*base+SPEC_V31['resid_weight']*leg.reindex(base.index).fillna(0))
        return r,trades,tot,tu
    if spec=='v3.2':
        base,trades,tot,tu=sleeve_returns(dfs,weights,heat,spec='v3.1')
        leg=xs_lowcorr_leg(dfs)
        r=(SPEC_V32['v31_weight']*base+SPEC_V32['lowcorr_weight']*leg.reindex(base.index).fillna(0))
        return r,trades,tot,tu
    if spec=='v3.3':
        base,trades,tot,tu=sleeve_returns(dfs,weights,heat,spec='v3.2')
        leg=xs_donpos_leg(dfs)
        r=(SPEC_V33['v32_weight']*base+SPEC_V33['donpos_weight']*leg.reindex(base.index).fillna(0))
        return r,trades,tot,tu
    if spec=='v3.4':
        base,trades,tot,tu=sleeve_returns(dfs,weights,heat,spec='v3.3')
        leg=xs_willr_leg(dfs)
        r=(SPEC_V34['v33_weight']*base+SPEC_V34['willr_weight']*leg.reindex(base.index).fillna(0))
        return r,trades,tot,tu
    if spec=='v3.5':
        base,trades,tot,tu=sleeve_returns(dfs,weights,heat,spec='v3.3')
        leg=xs_udb_leg(dfs)
        r=(SPEC_V35['v33_weight']*base+SPEC_V35['udb_weight']*leg.reindex(base.index).fillna(0))
        return r,trades,tot,tu
    if spec=='v3.6':
        base,trades,tot,tu=sleeve_returns({s:dfs[s] for s in ('BTCUSDT','ETHUSDT')},weights,heat,spec='v2.9')
        xs=xs_stack_v36(dfs)
        r=SPEC_V36['scale']*(SPEC_V36['base_weight']*base+xs.reindex(base.index).fillna(0))
        return r,trades,tot,tu
    if spec=='v3.7':
        base,trades,tot,tu=sleeve_returns({s:dfs[s] for s in ('BTCUSDT','ETHUSDT')},weights,heat,spec='v2.9')
        xs=xs_stack_v36(dfs,spec=SPEC_V37)
        r=SPEC_V37['scale']*(SPEC_V37['base_weight']*base+xs.reindex(base.index).fillna(0))
        return r,trades,tot,tu
    if spec=='v3.8':
        base,trades,tot,tu=sleeve_returns({s:dfs[s] for s in ('BTCUSDT','ETHUSDT')},weights,heat,spec='v2.9')
        xs=xs_stack_v36(dfs,spec=SPEC_V38)
        r=SPEC_V38['scale']*(SPEC_V38['base_weight']*base+xs.reindex(base.index).fillna(0))
        return r,trades,tot,tu
    if spec=='v3.9':
        base,trades,tot,tu=sleeve_returns(dfs,weights,heat,spec='v3.8')
        leg=xs_elder_bear_leg(dfs)
        r=(SPEC_V39['v38_weight']*base+SPEC_V39['elder_weight']*leg.reindex(base.index).fillna(0))
        return r,trades,tot,tu
    if spec=='v4.0':
        base,trades,tot,tu=sleeve_returns(dfs,weights,heat,spec='v3.9')
        leg=xs_leadlag_btc_leg(dfs)
        r=(SPEC_V40['v39_weight']*base+SPEC_V40['leadlag_weight']*leg.reindex(base.index).fillna(0))
        return r,trades,tot,tu
    if spec=='v4.1':
        base,trades,tot,tu=sleeve_returns(dfs,weights,heat,spec='v4.0')
        leg=xs_rankcorr_neg_leg(dfs)
        r=(SPEC_V41['v40_weight']*base+SPEC_V41['rankcorr_weight']*leg.reindex(base.index).fillna(0))
        return r,trades,tot,tu
    if spec=='v4.2':
        base,trades,tot,tu=sleeve_returns(dfs,weights,heat,spec='v4.1')
        leg=xs_overnight_elder_leg(dfs)
        r=(SPEC_V42['v41_weight']*base+SPEC_V42['overnight_elder_weight']*leg.reindex(base.index).fillna(0))
        return r,trades,tot,tu
    if spec=='v4.3':
        base,trades,tot,tu=sleeve_returns(dfs,weights,heat,spec='v4.2')
        leg=xs_tqem_leg(dfs)
        r=(SPEC_V43['v42_weight']*base+SPEC_V43['tqem_weight']*leg.reindex(base.index).fillna(0))
        return r,trades,tot,tu
    if spec=='v4.4':
        base,trades,tot,tu=sleeve_returns(dfs,weights,heat,spec='v4.3')
        g=regime_3state_rv_disp_exposure(dfs)
        r=base*g.shift(1).fillna(0.0).reindex(base.index).fillna(0)
        return r,trades,tot,tu
    if spec=='v4.5':
        # lane GJ adopted: v4.3 chain with base-sleeve vol_target 0.175 and
        # weights 70/30 (SPEC_V45); XS legs/weights/reb identical to v4.3.
        # Base is BTC/ETH-only v2.9 (same restriction as the v3.6/3.7/3.8
        # branches); chain composed stepwise to mirror those branches.
        base,trades,tot,tu=sleeve_returns_v2({s:dfs[s] for s in ('BTCUSDT','ETHUSDT')},weights=SPEC_V45['weights'],heat=heat,cmf_n=SPEC_V29['cmf_n'],trend_asset=SPEC_V29['trend_asset'],vol_target=SPEC_V45['vol_target'],semivol_win=SPEC_V29['semivol_win'],don=SPEC_V29['don'],ema_n=SPEC_V29['ema_n'],breakeven_trig=SPEC_V29['breakeven_trig'],breakeven_off=SPEC_V29['breakeven_off'],cooldown=SPEC_V29['cooldown'],vol_z=SPEC_V29['vol_z'])
        xs=xs_stack_v36(dfs,spec=SPEC_V38)
        v38=SPEC_V38['scale']*(SPEC_V38['base_weight']*base+xs.reindex(base.index).fillna(0))
        v39=SPEC_V39['v38_weight']*v38+SPEC_V39['elder_weight']*xs_elder_bear_leg(dfs).reindex(v38.index).fillna(0)
        v40=SPEC_V40['v39_weight']*v39+SPEC_V40['leadlag_weight']*xs_leadlag_btc_leg(dfs).reindex(v39.index).fillna(0)
        v41=SPEC_V41['v40_weight']*v40+SPEC_V41['rankcorr_weight']*xs_rankcorr_neg_leg(dfs).reindex(v40.index).fillna(0)
        v42=SPEC_V42['v41_weight']*v41+SPEC_V42['overnight_elder_weight']*xs_overnight_elder_leg(dfs).reindex(v41.index).fillna(0)
        r=(SPEC_V43['v42_weight']*v42+SPEC_V43['tqem_weight']*xs_tqem_leg(dfs).reindex(v42.index).fillna(0))
        return r,trades,tot,tu
    if spec=='v2.9': return sleeve_returns_v2(dfs,weights,heat,cmf_n=SPEC_V29['cmf_n'],trend_asset=SPEC_V29['trend_asset'],vol_target=SPEC_V29['vol_target'],semivol_win=SPEC_V29['semivol_win'],don=SPEC_V29['don'],ema_n=SPEC_V29['ema_n'],breakeven_trig=SPEC_V29['breakeven_trig'],breakeven_off=SPEC_V29['breakeven_off'],cooldown=SPEC_V29['cooldown'],vol_z=SPEC_V29['vol_z'])
    assert spec=='v1', spec
    wb,wt=weights; tot=None; all_trades=[]
    for s,df in dfs.items():
        r,tr=breakout_trades(df,size=0.5)  # unit breakout leg: BTC+ETH sum =1.0 gross max
        for t in tr: t['symbol']=s
        all_trades+=tr; tot=r if tot is None else tot.add(r,fill_value=0)
    tu=pos_returns(trend_pos(dfs['BTCUSDT']),dfs['BTCUSDT'],1.0)
    idx=tot.index.intersection(tu.index)
    return (wb*tot.loc[idx]+wt*tu.loc[idx])*heat,all_trades,tot.loc[idx],tu.loc[idx]

def vol_target_factor(df,target=0.30,clip=(0.25,1.0),semivol_win=None):
    """Sleeve sizing factor from PRIOR bar (shifted): clip(target/ann_vol).
    ann_vol = rolling60 std of 4h returns * sqrt(2190). Heat ceiling: clip hi<=1.
    semivol_win (lane P v2.4): downside semivol = std(clip(ret,upper=0),win)*sqrt(2*2190)."""
    ret=df.c.pct_change()
    ann=(ret.clip(upper=0).rolling(semivol_win).std()*np.sqrt(2*2190) if semivol_win
         else ret.rolling(60).std()*np.sqrt(2190))
    return (target/ann).clip(*clip).shift(1)
def sleeve_returns_v2(dfs,weights=(0.5,0.5),heat=HEAT,width_max=10.0,vol_target=0.30,
                      vol_clip=(0.25,1.0),cost=0.0007,cmf_n=None,obv_ema=None,trend_asset=None,semivol_win=None,don=55,ema_n=100,breakeven_trig=None,breakeven_off=0.25,cooldown=0,vol_z=None):
    """Spec-v2 candidate: width-gated breakout + vol-targeted sleeve returns.
    Turnover cost on factor changes: cost*heat*|dfactor| (lane H semantics)."""
    wb,wt=weights; tot=None; all_trades=[]
    for s,df in dfs.items():
        r,tr=breakout_trades(df,size=0.5,width_max=width_max,cmf_n=cmf_n,obv_ema=obv_ema,don=don,ema_n=ema_n,breakeven_trig=breakeven_trig,breakeven_off=breakeven_off,cooldown=cooldown,vol_z=vol_z)
        for t in tr: t['symbol']=s
        all_trades+=tr; tot=r if tot is None else tot.add(r,fill_value=0)
    if trend_asset:  # lane O v2.3: BTC trend signal on ETH, vol-matched scale
        bv=dfs['BTCUSDT'].c.pct_change().rolling(SPEC_V23['volmatch_win']).std()
        ev=dfs[trend_asset].c.pct_change().rolling(SPEC_V23['volmatch_win']).std()
        scale=(bv/ev).clip(*SPEC_V23['volmatch_clip'])
        tu=pos_returns(trend_pos(dfs['BTCUSDT'])*scale,dfs[trend_asset],1.0,cost=cost)
    else:
        tu=pos_returns(trend_pos(dfs['BTCUSDT']),dfs['BTCUSDT'],1.0)
    idx=tot.index.intersection(tu.index)
    base=(wb*tot.loc[idx]+wt*tu.loc[idx])*heat
    f=vol_target_factor(dfs['BTCUSDT'],vol_target,vol_clip,semivol_win=semivol_win).reindex(idx).fillna(1.0)
    r=base*f-cost*heat*f.diff().abs().fillna(0)
    return r,all_trades,tot.loc[idx],tu.loc[idx]


def xs_momentum_leg(dfs,lb=84,top=2,reb=18,cost=0.0007):
    """Cross-sectional momentum LS leg (lane Z v3.0): rank lb-bar returns of
    SPEC_V30 symbols at rebalance close, long top / short bottom at +-1/top,
    held reb bars, effective next bar, turnover cost on |delta| sum."""
    syms=list(SPEC_V30['xs_symbols'])
    closes=pd.DataFrame({s:dfs[s].c for s in syms})
    rets=closes.pct_change().fillna(0); score=closes.pct_change(lb)
    pos=pd.DataFrame(np.nan,index=closes.index,columns=syms)
    for i in range(reb,len(closes),reb):
        sc=score.iloc[i].dropna()
        if len(sc)<4: continue
        cur=pd.Series(0.0,index=syms); cur[sc.nlargest(top).index]=1.0/top
        cur[sc.nsmallest(top).index]=-1.0/top; pos.iloc[i]=cur.values
    p=pos.ffill().fillna(0).shift(1).fillna(0)
    return (p*rets).sum(axis=1)-cost*p.diff().abs().sum(axis=1).fillna(0)


def xs_overnight_elder_leg(dfs,reb=18,top=2,cost=0.0007):
    """Lane EB overnight x elder-bear XS leg: score = rank-average of
    overnight momentum (sum of close-to-open log returns, win252) and the
    elder-bear score (-mean42((low-EMA13(close))/close)), ranked over
    BTC/ETH/SOL/BNB/XRP, long top2/short bottom2, reb18, positions
    effective 2 bars after rebalance close (posdelay1: standard shift1 + 1
    extra; position-delay only, never return-shift). The two components are
    near-orthogonal (leg corr -0.066); the rank average is materially
    stronger than either alone (b15 MC 94.6/95.4 vs elder 78.2/81.8,
    overnight 69.0/61.2)."""
    syms=list(SPEC_V42['xs_symbols']); owin=SPEC_V42['overnight_win']
    ewin=SPEC_V42['elder_win']
    closes=pd.DataFrame({s:dfs[s].c for s in syms})
    opens=pd.DataFrame({s:dfs[s].o for s in syms})
    lows=pd.DataFrame({s:dfs[s].l for s in syms})
    rets=closes.pct_change().fillna(0)
    on_ret=np.log(opens / closes.shift())
    overnight=on_ret.rolling(owin).sum()
    elder=-((lows-closes.ewm(span=SPEC_V42['elder_ema'],adjust=False).mean()).div(closes, axis=0)).rolling(ewin).mean()
    score=(overnight.rank(axis=1, pct=True) + elder.rank(axis=1, pct=True)) / 2
    pos=pd.DataFrame(np.nan,index=closes.index,columns=syms)
    for i in range(reb,len(closes),reb):
        sc=score.iloc[i].dropna()
        if len(sc)<4: continue
        cur=pd.Series(0.0,index=syms); cur[sc.nlargest(top).index]=1.0/top
        cur[sc.nsmallest(top).index]=-1.0/top; pos.iloc[i]=cur.values
    p=pos.ffill().fillna(0).shift(1+SPEC_V42['posdelay']).fillna(0)
    return (p*rets).sum(axis=1)-cost*p.diff().abs().sum(axis=1).fillna(0)


def tqem_score(dfs):
    """Lane EV tqem score (shared by xs_tqem_leg and the v4.4 regime gate):
    rank-average of tq_share252, overnight252, elder42, mom252neg, components
    percentile-ranked over ALL FIVE symbols; returned frame is ALT syms only
    (exBTC). Requires 'tq'/'qv' columns."""
    syms5 = ['BTCUSDT'] + list(SPEC_V43['xs_symbols'])
    syms = list(SPEC_V43['xs_symbols'])
    closes=pd.DataFrame({s:dfs[s].c for s in syms5})
    opens=pd.DataFrame({s:dfs[s].o for s in syms5})
    lows=pd.DataFrame({s:dfs[s].l for s in syms5})
    qvs=pd.DataFrame({s:pd.to_numeric(dfs[s].qv) for s in syms5})
    tqs=pd.DataFrame({s:pd.to_numeric(dfs[s].tq) for s in syms5})
    tq=tqs.rolling(SPEC_V43['tq_win']).sum().div(qvs.rolling(SPEC_V43['tq_win']).sum(), axis=0)
    on_ret=np.log(opens / closes.shift())
    overnight=on_ret.rolling(SPEC_V43['on_win']).sum()
    elder=-((lows-closes.ewm(span=SPEC_V43['elder_ema'],adjust=False).mean()).div(closes, axis=0)).rolling(SPEC_V43['elder_win']).mean()
    momneg=-closes.pct_change(SPEC_V43['mom_win'])
    return ((tq.rank(axis=1, pct=True) + overnight.rank(axis=1, pct=True)
            + elder.rank(axis=1, pct=True) + momneg.rank(axis=1, pct=True)) / 4)[syms]


def regime_3state_rv_disp_exposure(dfs):
    """Lane FR/FS v4.4 regime exposure (EXACT FR definitions, no neighbours):
    rv21 = std21 of BTC log returns; rv_gate = rv21 > trailing-252 median
    (rolling 252, min_periods 100). disp = x-sec std of the raw tqem score
    across ALT syms; disp_gate = disp > trailing-252 median. Exposure =
    (rv_gate + disp_gate)/2 -> 1.0 both / 0.5 exactly one / 0.0 neither.
    Unshifted: known at close t, applied t+1 by the caller (shift(1))."""
    btc = dfs['BTCUSDT']
    lr = np.log(btc.c).diff()
    rv21 = lr.rolling(SPEC_V44['rv_win']).std()
    trail_med = lambda s: s.rolling(SPEC_V44['trail_win'],
                                    min_periods=SPEC_V44['trail_min']).quantile(0.5)
    rv_gate = (rv21 > trail_med(rv21))
    disp = tqem_score(dfs).std(axis=1)
    disp_gate = (disp > trail_med(disp))
    return (rv_gate.astype(float) + disp_gate.astype(float)) / 2


def xs_tqem_leg(dfs,reb=18,top=2,cost=0.0007):
    """Lane EV tqem XS leg: score = rank-average of taker-quote share win252,
    overnight momentum win252, elder-bear win42 and mom252neg. Components
    are percentile-ranked over ALL FIVE symbols (as in discovery/
    validation), then positions are taken over ALT syms only (exBTC),
    long top2/short bottom2, reb18, positions effective 2 bars after
    rebalance close (posdelay1: standard shift1 + 1 extra; position-delay
    only, never return-shift). Requires 'tq'/'qv' columns (cast to numeric;
    paper/test loaders keep them). exBTC is validation-selected (5-sym
    form MC 82.2/86.4, exBTC 97.8/97.2); no principled exclusion —
    recorded as a caveat in lane EV."""
    syms5 = ['BTCUSDT'] + list(SPEC_V43['xs_symbols'])
    syms = list(SPEC_V43['xs_symbols'])
    closes=pd.DataFrame({s:dfs[s].c for s in syms5})
    opens=pd.DataFrame({s:dfs[s].o for s in syms5})
    lows=pd.DataFrame({s:dfs[s].l for s in syms5})
    qvs=pd.DataFrame({s:pd.to_numeric(dfs[s].qv) for s in syms5})
    tqs=pd.DataFrame({s:pd.to_numeric(dfs[s].tq) for s in syms5})
    rets=closes[syms].pct_change().fillna(0)
    tq=tqs.rolling(SPEC_V43['tq_win']).sum().div(qvs.rolling(SPEC_V43['tq_win']).sum(), axis=0)
    on_ret=np.log(opens / closes.shift())
    overnight=on_ret.rolling(SPEC_V43['on_win']).sum()
    elder=-((lows-closes.ewm(span=SPEC_V43['elder_ema'],adjust=False).mean()).div(closes, axis=0)).rolling(SPEC_V43['elder_win']).mean()
    momneg=-closes.pct_change(SPEC_V43['mom_win'])
    score=((tq.rank(axis=1, pct=True) + overnight.rank(axis=1, pct=True)
            + elder.rank(axis=1, pct=True) + momneg.rank(axis=1, pct=True)) / 4)[syms]
    pos=pd.DataFrame(np.nan,index=closes.index,columns=syms)
    for i in range(reb,len(closes),reb):
        sc=score.iloc[i].dropna()
        if len(sc)<4: continue
        cur=pd.Series(0.0,index=syms); cur[sc.nlargest(top).index]=1.0/top
        cur[sc.nsmallest(top).index]=-1.0/top; pos.iloc[i]=cur.values
    p=pos.ffill().fillna(0).shift(1+SPEC_V43['posdelay']).fillna(0)
    return (p*rets).sum(axis=1)-cost*p.diff().abs().sum(axis=1).fillna(0)


def xs_residual_leg(dfs,lb=126,beta_win=126,top=2,reb=18,cost=0.0007):
    """XS residual-momentum LS leg (lane AA v3.1): score = lb-bar sum of
    returns residual to BTC (rolling beta_win beta), rank top/bottom."""
    syms=list(SPEC_V31['xs_symbols'])
    closes=pd.DataFrame({s:dfs[s].c for s in syms}); rets=closes.pct_change().fillna(0)
    beta=pd.DataFrame({s:rets[s].rolling(beta_win).cov(rets['BTCUSDT'])/rets['BTCUSDT'].rolling(beta_win).var() for s in syms})
    score=(rets-beta.mul(rets['BTCUSDT'],axis=0)).rolling(lb).sum()
    pos=pd.DataFrame(np.nan,index=closes.index,columns=syms)
    for i in range(reb,len(closes),reb):
        sc=score.iloc[i].dropna()
        if len(sc)<4: continue
        cur=pd.Series(0.0,index=syms); cur[sc.nlargest(top).index]=1.0/top
        cur[sc.nsmallest(top).index]=-1.0/top; pos.iloc[i]=cur.values
    p=pos.ffill().fillna(0).shift(1).fillna(0)
    return (p*rets).sum(axis=1)-cost*p.diff().abs().sum(axis=1).fillna(0)


def xs_lowcorr_leg(dfs,corr_win=126,top=2,reb=18,cost=0.0007):
    """XS low-correlation LS leg (lane AB v3.2): score=-corr_win(ret,BTC),
    rank top/bottom, held reb bars, effective next bar, turnover cost."""
    syms=list(SPEC_V32['xs_symbols'])
    closes=pd.DataFrame({s:dfs[s].c for s in syms}); rets=closes.pct_change().fillna(0)
    score=-pd.DataFrame({s:rets[s].rolling(corr_win).corr(rets['BTCUSDT']) for s in syms})
    pos=pd.DataFrame(np.nan,index=closes.index,columns=syms)
    for i in range(reb,len(closes),reb):
        sc=score.iloc[i].dropna()
        if len(sc)<4: continue
        cur=pd.Series(0.0,index=syms); cur[sc.nlargest(top).index]=1.0/top
        cur[sc.nsmallest(top).index]=-1.0/top; pos.iloc[i]=cur.values
    p=pos.ffill().fillna(0).shift(1).fillna(0)
    return (p*rets).sum(axis=1)-cost*p.diff().abs().sum(axis=1).fillna(0)


def xs_donpos_leg(dfs,don_lb=126,top=2,reb=18,cost=0.0007):
    """XS Donchian-position LS leg (lane AD v3.3): score = close position in
    don_lb range (high/low), rank top/bottom, held reb bars, next-bar."""
    syms=list(SPEC_V33['xs_symbols'])
    closes=pd.DataFrame({s:dfs[s].c for s in syms})
    highs=pd.DataFrame({s:dfs[s].h for s in syms}); lows=pd.DataFrame({s:dfs[s].l for s in syms})
    rets=closes.pct_change().fillna(0)
    score=(closes-lows.rolling(don_lb).min())/(highs.rolling(don_lb).max()-lows.rolling(don_lb).min())
    pos=pd.DataFrame(np.nan,index=closes.index,columns=syms)
    for i in range(reb,len(closes),reb):
        sc=score.iloc[i].dropna()
        if len(sc)<4: continue
        cur=pd.Series(0.0,index=syms); cur[sc.nlargest(top).index]=1.0/top
        cur[sc.nsmallest(top).index]=-1.0/top; pos.iloc[i]=cur.values
    p=pos.ffill().fillna(0).shift(1).fillna(0)
    return (p*rets).sum(axis=1)-cost*p.diff().abs().sum(axis=1).fillna(0)


def xs_willr_leg(dfs,willr_lb=126,top=2,reb=18,delay=1,cost=0.0007):
    """XS Williams-%R LS leg (v3.4 INVALIDATED lane AG-audit): score=(close-lb
    high)/(lb range), rank top/bottom, held reb bars, positions effective
    next bar + delay extra bars (position shift, never return shift)."""
    syms=list(SPEC_V34['xs_symbols'])
    closes=pd.DataFrame({s:dfs[s].c for s in syms})
    highs=pd.DataFrame({s:dfs[s].h for s in syms}); lows=pd.DataFrame({s:dfs[s].l for s in syms})
    rets=closes.pct_change().fillna(0)
    score=(closes-highs.rolling(willr_lb).max())/(highs.rolling(willr_lb).max()-lows.rolling(willr_lb).min())
    pos=pd.DataFrame(np.nan,index=closes.index,columns=syms)
    for i in range(reb,len(closes),reb):
        sc=score.iloc[i].dropna()
        if len(sc)<4: continue
        cur=pd.Series(0.0,index=syms); cur[sc.nlargest(top).index]=1.0/top
        cur[sc.nsmallest(top).index]=-1.0/top; pos.iloc[i]=cur.values
    p=pos.ffill().fillna(0).shift(1+delay).fillna(0)  # position delay (AG-audit fix)
    return (p*rets).sum(axis=1)-cost*p.diff().abs().sum(axis=1).fillna(0)


def xs_udb_leg(dfs,win=252,min_periods=60,top=2,reb=18,cost=0.0007):
    """XS up-minus-down beta LS leg (lane AH v3.5): score = beta vs BTC on
    BTC-up bars minus beta on BTC-down bars (rolling win, min_periods),
    rank top/bottom, held reb bars, positions effective next bar
    (position shift only, never return shift)."""
    syms=list(SPEC_V35['xs_symbols'])
    closes=pd.DataFrame({s:dfs[s].c for s in syms})
    rets=closes.pct_change().fillna(0)
    def cond_beta(mask):
        out={}
        for s in syms:
            x=rets['BTCUSDT'].where(mask); y=rets[s].where(mask)
            out[s]=y.rolling(win,min_periods=min_periods).cov(x)/x.rolling(win,min_periods=min_periods).var()
        return pd.DataFrame(out)
    score=cond_beta(rets['BTCUSDT']>0)-cond_beta(rets['BTCUSDT']<=0)
    pos=pd.DataFrame(np.nan,index=closes.index,columns=syms)
    for i in range(reb,len(closes),reb):
        sc=score.iloc[i].dropna()
        if len(sc)<4: continue
        cur=pd.Series(0.0,index=syms); cur[sc.nlargest(top).index]=1.0/top
        cur[sc.nsmallest(top).index]=-1.0/top; pos.iloc[i]=cur.values
    p=pos.ffill().fillna(0).shift(1).fillna(0)
    return (p*rets).sum(axis=1)-cost*p.diff().abs().sum(axis=1).fillna(0)


def xs_stack_v36(dfs,reb=18,top=2,cost=0.0007,spec=None):
    """Lane AZ v3.6 XS stack: all five v3.5 XS legs (mom84/resid126/lowcorr126/
    donpos126/udb252, scores vs BTC as before) ranked over ETH/SOL/BNB/XRP only
    (BTC excluded from ranking), weighted by SPEC_V36 leg_weights, scaled by
    BTC-mom84 gate (lag1: 1.25 if BTC 84-bar return>0 else 0.75).
    Positions effective next bar (position shift only, never return shift)."""
    spec=spec or SPEC_V36
    syms=list(spec['xs_symbols']); allsyms=['BTCUSDT']+syms
    closes=pd.DataFrame({s:dfs[s].c for s in allsyms})
    highs=pd.DataFrame({s:dfs[s].h for s in allsyms}); lows=pd.DataFrame({s:dfs[s].l for s in allsyms})
    rets=closes.pct_change().fillna(0); btc=rets['BTCUSDT']
    beta=pd.DataFrame({s:rets[s].rolling(126).cov(btc)/btc.rolling(126).var() for s in syms})
    def cond_beta(mask):
        out={}
        for s in syms:
            x=btc.where(mask); y=rets[s].where(mask)
            out[s]=y.rolling(252,min_periods=60).cov(x)/x.rolling(252,min_periods=60).var()
        return pd.DataFrame(out)
    scores={
      'mom':closes[syms].pct_change(84),
      'resid':(rets[syms]-beta.mul(btc,axis=0)).rolling(126).sum(),
      'lowcorr':-pd.DataFrame({s:rets[s].rolling(126).corr(btc) for s in syms}),
      'donpos':(closes[syms]-lows[syms].rolling(126).min())/(highs[syms].rolling(126).max()-lows[syms].rolling(126).min()),
      'udb':cond_beta(btc>0)-cond_beta(btc<=0)}
    total=pd.Series(0.0,index=closes.index)
    for k,score in scores.items():
        pos=pd.DataFrame(np.nan,index=closes.index,columns=syms)
        for i in range(reb,len(closes),reb):
            sc=score.iloc[i].dropna()
            if len(sc)<4: continue
            cur=pd.Series(0.0,index=syms); cur[sc.nlargest(top).index]=1.0/top
            cur[sc.nsmallest(top).index]=-1.0/top; pos.iloc[i]=cur.values
        p=pos.ffill().fillna(0).shift(1).fillna(0)
        leg=(p*rets[syms]).sum(axis=1)-cost*p.diff().abs().sum(axis=1).fillna(0)
        total=total+spec['leg_weights'][k]*leg
    gate=pd.Series(np.where((closes['BTCUSDT'].pct_change(spec['gate_win'])>0).shift(1).fillna(False),
                            spec['gate_hi'],spec['gate_lo']),index=closes.index)
    return gate*total

def xs_elder_bear_leg(dfs,reb=18,top=2,cost=0.0007):
    """Lane BF elder-bear XS leg: score=-mean42((low-EMA13(close))/close)
    ranked over BTC/ETH/SOL/BNB/XRP, long top2/short bottom2, reb18,
    positions effective 2 bars after rebalance close (posdelay1: standard
    shift1 + 1 extra; position-delay only, never return-shift)."""
    syms=list(SPEC_V39['xs_symbols'])
    closes=pd.DataFrame({s:dfs[s].c for s in syms}); lows=pd.DataFrame({s:dfs[s].l for s in syms})
    rets=closes.pct_change().fillna(0)
    score=-((lows-closes.ewm(span=SPEC_V39['elder_ema'],adjust=False).mean())/closes).rolling(SPEC_V39['elder_win']).mean()
    pos=pd.DataFrame(np.nan,index=closes.index,columns=syms)
    for i in range(reb,len(closes),reb):
        sc=score.iloc[i].dropna()
        if len(sc)<4: continue
        cur=pd.Series(0.0,index=syms); cur[sc.nlargest(top).index]=1.0/top
        cur[sc.nsmallest(top).index]=-1.0/top; pos.iloc[i]=cur.values
    p=pos.ffill().fillna(0).shift(1+SPEC_V39['posdelay']).fillna(0)
    return (p*rets).sum(axis=1)-cost*p.diff().abs().sum(axis=1).fillna(0)

def xs_leadlag_btc_leg(dfs,reb=18,top=2,cost=0.0007):
    """Lane BS BTC lead-lag asymmetry XS leg exBTC: score per alt =
    corr126(lr_alt, lr_BTC lag1) - corr126(lr_alt lag1, lr_BTC),
    ranked ETH/SOL/BNB/XRP (BTC score identically 0, excluded),
    long top2/short bottom2, reb18, positions effective 1 bar after
    rebalance close (standard shift1; position-delay only)."""
    syms=list(SPEC_V40['xs_symbols']); win=SPEC_V40['leadlag_win']
    closes=pd.DataFrame({s:dfs[s].c for s in ['BTCUSDT']+syms})
    lr=np.log(closes).diff().fillna(0); btc=lr['BTCUSDT']
    score=pd.DataFrame({s:lr[s].rolling(win).corr(btc.shift(1))-lr[s].shift(1).rolling(win).corr(btc) for s in syms})
    rets=closes[syms].pct_change().fillna(0)
    pos=pd.DataFrame(np.nan,index=closes.index,columns=syms)
    for i in range(reb,len(closes),reb):
        sc=score.iloc[i].dropna()
        if len(sc)<4: continue
        cur=pd.Series(0.0,index=syms); cur[sc.nlargest(top).index]=1.0/top
        cur[sc.nsmallest(top).index]=-1.0/top; pos.iloc[i]=cur.values
    p=pos.ffill().fillna(0).shift(1).fillna(0)
    return (p*rets).sum(axis=1)-cost*p.diff().abs().sum(axis=1).fillna(0)


def xs_rankcorr_neg_leg(dfs,reb=18,top=2,cost=0.0007):
    """Lane BT negative rank-correlation XS leg exBTC: score per alt =
    -corr126(rank126(lr_alt), rank126(lr_BTC)) with rolling pct-ranks,
    ranked ETH/SOL/BNB/XRP (BTC excluded: its rank-corr to itself is 1,
    score identically -1, a constant short slot), long top2/short
    bottom2, reb18, positions effective 1 bar after rebalance close
    (standard shift1; position-delay only)."""
    syms=list(SPEC_V41['xs_symbols']); win=SPEC_V41['rankcorr_win']
    closes=pd.DataFrame({s:dfs[s].c for s in ['BTCUSDT']+syms})
    lr=np.log(closes).diff().fillna(0)
    rk=lr.rolling(win).rank(pct=True)
    score=pd.DataFrame({s:-rk[s].rolling(win).corr(rk['BTCUSDT']) for s in syms})
    rets=closes[syms].pct_change().fillna(0)
    pos=pd.DataFrame(np.nan,index=closes.index,columns=syms)
    for i in range(reb,len(closes),reb):
        sc=score.iloc[i].dropna()
        if len(sc)<4: continue
        cur=pd.Series(0.0,index=syms)
        cur[sc.nlargest(top).index]=1.0/top
        cur[sc.nsmallest(top).index]=-1.0/top
        pos.iloc[i]=cur.values
    p=pos.ffill().fillna(0).shift(1).fillna(0)
    return (p*rets).sum(axis=1)-cost*p.diff().abs().sum(axis=1).fillna(0)

# ============================ ADAPTER LAYER ===============================
# Everything above this marker is a VERBATIM copy of the research module
# ~/workspace/stratex/vela/stratex_sleeve.py (sha256 recorded in the
# header banner). Nothing above was edited: the return path below calls
# the copied sleeve_returns(..., spec='v4.3') untouched, so the recon
# test can prove bit-exact equality against the research module.
#
# What this layer adds (no order path, no venue calls, no keys):
#   * normalize_frames() — daemon candle dicts / DataFrames -> research
#     frames (o/h/l/c/v/qv/tq, DatetimeIndex, common index). The v4.3
#     tqem leg NEEDS Binance kline fields 7 (quote volume, qv) and 10
#     (taker-buy quote volume, tq); the daemon's Binance futures
#     adapter currently returns only open/high/low/close/volume, so a
#     live feed MUST be extended first — missing flow columns raise
#     MissingFeedColumnsError, they are NEVER synthesised.
#   * positions_v43() — per-symbol effective positions (fraction of
#     SLEEVE equity) for every bar, by decomposing the v4.3 blend tree
#     into the same legs the return path sums. Breakout positions come
#     from a state-machine mirror of breakout_trades() (validated
#     return-identical in the test); XS legs from a generic rebalance
#     loop identical to the leg functions'.
#   * desired_weights() — target weights for the NEXT bar (positions
#     effective during bar t+1, from signals known at close t), via a
#     one-dummy-bar extension. GATED by ENABLED=False (fail-closed).
#   * Risk hooks (pure functions): FWD-006 package, per-trade sizing,
#     heat-cap check, daily breaker, MTM DD kill, entry-delay check.
#   * breakout_state_at_close() — live stop/entry state for close-only
#     exits (read-only diagnostics, no orders).
# ========================================================================

# --- Identity / gating ---------------------------------------------------
STRATEGY_KEY = "sleeve_v43"
SPEC_NAME = "v4.3 (SPEC_V43)"
TIMEFRAME = "4h"
SYMBOLS_V43 = ("BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT")
BASE_SYMBOLS = ("BTCUSDT", "ETHUSDT")
ALTS = list(SPEC_V43["xs_symbols"])  # ETH/SOL/BNB/XRP (exBTC)
WARMUP_BARS = 500          # max research lookback (trend vol pctile 500)
MIN_BARS = 500             # live path refuses shorter history (fail-closed)
COST = 0.0007              # research turnover cost, per side fraction

# DISABLED BY DEFAULT. No order path exists in this module at all: there
# is no import of any execution/venue/daemon code and no function here
# can place, amend or cancel an order. Enablement requires a separate
# coordinator step (registry entry + daemon wiring + owner sign-off);
# flipping this flag alone must never be treated as enablement.
ENABLED = False
ORDER_PATH_ENABLED = False

# FWD-006 decided sizing package (TASK-STR-FWD-006, coordinator-set):
# 0.1% per-trade risk on VENUE equity, 2% aggregate heat cap per
# strategy, 3% daily breaker (pause, not kill), 5% mark-to-market
# drawdown kill on venue equity evaluated on the scan cadence,
# leverage pinned at 3x, max entry delay 1 bar.
RISK = {
    "risk_per_trade_pct": 0.001,
    "max_heat_pct": 0.02,
    "daily_breaker_pct": 0.03,
    "dd_kill_pct": 0.05,
    "max_entry_delay_bars": 1,
    "leverage_max": 3.0,
}


class SleeveDisabledError(RuntimeError):
    """sleeve_v43 is DISABLED: desired_weights() refuses to answer."""


class MissingFeedColumnsError(ValueError):
    """Required OHLCV/flow columns are absent from the daemon feed."""


class InsufficientHistoryError(ValueError):
    """Fewer than MIN_BARS closed 4h bars supplied for a symbol."""


# --- Frame normalisation -------------------------------------------------
# Daemon format (multi_venue_engine.get_candles -> venue adapter dicts):
#   {"timestamp": <epoch s or ms>, "open","high","low","close","volume",
#    "quote_volume"?, "taker_buy_quote_volume"?}
# Research format (stratex_sleeve / Binance klines):
#   DataFrame indexed by UTC datetime, columns o/h/l/c/v/qv/tq (+tb).
_DAEMON_TO_RESEARCH = {
    "open": "o", "high": "h", "low": "l", "close": "c", "volume": "v",
    "quote_volume": "qv", "quotevolume": "qv",
    "taker_buy_quote_volume": "tq", "takerbuyquotevolume": "tq",
    "taker_buy_base_volume": "tb", "takerbuybasevolume": "tb",
    "quote_asset_volume": "qv", "taker_buy_quote_asset_volume": "tq",
}
_RESEARCH_COLS = ("o", "h", "l", "c", "v", "qv", "tq")


def _to_datetime_index(df):
    """Return df indexed by UTC datetimes (from index or t/timestamp col)."""
    if isinstance(df.index, pd.DatetimeIndex):
        out = df.copy()
        if out.index.tz is None:
            out.index = out.index.tz_localize("UTC")
        else:
            out.index = out.index.tz_convert("UTC")
        return out
    for col in ("t", "timestamp", "time", "open_time"):
        if col in df.columns:
            vals = pd.to_numeric(df[col], errors="coerce")
            unit = "ms" if float(vals.max()) > 1e12 else "s"
            idx = pd.to_datetime(vals, unit=unit, utc=True)
            out = df.drop(columns=[col]).copy()
            out.index = idx
            return out
    raise MissingFeedColumnsError(
        "no datetime index and no t/timestamp/time column in frame")


def _normalise_one_frame(frame, symbol):
    """One symbol's candles -> DataFrame[o,h,l,c,v,qv,tq] (qv/tq if present)."""
    if isinstance(frame, (list, tuple)):
        if not frame:
            raise MissingFeedColumnsError(f"{symbol}: empty candle list")
        if isinstance(frame[0], dict):
            df = pd.DataFrame(list(frame))
        else:  # raw Binance kline arrays: [t,o,h,l,c,v,ct,qv,n,tb,tq,x]
            df = pd.DataFrame(list(frame), columns=[
                "t", "o", "h", "l", "c", "v", "ct", "qv", "n", "tb", "tq",
                "x"][:len(frame[0])])
    elif isinstance(frame, pd.DataFrame):
        df = frame.copy()
    else:
        raise TypeError(f"{symbol}: unsupported frame type {type(frame)}")
    df = df.rename(columns={c: _DAEMON_TO_RESEARCH.get(
        str(c).lower(), str(c).lower()) for c in df.columns})
    df = _to_datetime_index(df)
    for col in ("o", "h", "l", "c", "v", "qv", "tq", "tb"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.sort_index()
    df = df[~df.index.duplicated(keep="first")]
    return df


def normalize_frames(frames, require_flow=True):
    """Normalise daemon/research frames to the research layout.

    Input: {symbol: DataFrame | list[dict] | list[kline arrays]}.
    Output: {symbol: DataFrame} with columns o/h/l/c/v (+qv/tq when
    present), UTC DatetimeIndex, all symbols on their COMMON index
    (intersection — no forward-fill, no invented bars).
    Raises MissingFeedColumnsError if a symbol is absent, o/h/l/c/v is
    absent, or (require_flow) qv/tq is absent. Flow columns are NEVER
    synthesised: the tqem leg's taker-quote-share score cannot be
    computed from base volume or taker-base volume.
    """
    if not isinstance(frames, dict):
        raise TypeError("frames must be a dict {symbol: frame}")
    missing = [s for s in SYMBOLS_V43 if s not in frames]
    if missing:
        raise MissingFeedColumnsError(
            f"missing symbols for v4.3: {missing} (need {list(SYMBOLS_V43)})")
    norm = {}
    for s in SYMBOLS_V43:
        df = _normalise_one_frame(frames[s], s)
        for col in ("o", "h", "l", "c", "v"):
            if col not in df.columns:
                raise MissingFeedColumnsError(
                    f"{s}: missing OHLCV column '{col}'")
        if require_flow:
            for col in ("qv", "tq"):
                if col not in df.columns:
                    raise MissingFeedColumnsError(
                        f"{s}: missing flow column '{col}' — the v4.3 tqem "
                        "leg needs Binance kline field 7 (quote asset "
                        "volume, qv) and field 10 (taker-buy quote asset "
                        "volume, tq). Extend the venue adapter's "
                        "get_historical_data to surface them; do not "
                        "substitute volume/taker-base volume.")
        norm[s] = df
    common = norm[SYMBOLS_V43[0]].index
    for s in SYMBOLS_V43[1:]:
        common = common.intersection(norm[s].index)
    common = common.sort_values()
    out = {}
    for s in SYMBOLS_V43:
        cols = [c for c in _RESEARCH_COLS if c in norm[s].columns]
        if "tb" in norm[s].columns:
            cols = cols + ["tb"]
        out[s] = norm[s].loc[common, cols].copy()
    return out


def _extend_frames(frames):
    """Append one all-NaN dummy bar (last close + 4h) per symbol.

    Indicators are causal, so history rows are untouched (the test
    proves positions(frames_ext)[:-1] == positions(frames) exactly).
    The dummy row's positions ARE the positions effective during the
    next bar: entries/rebalances signalled at the last real close are
    already shifted into it, exits signalled at the last close are
    already out of it. NaN prices mean no return accrues on it.
    """
    out = {}
    for s, df in frames.items():
        nxt = df.index[-1] + pd.Timedelta(hours=4)
        dummy = pd.DataFrame(
            np.nan, index=pd.DatetimeIndex([nxt]), columns=df.columns)
        out[s] = pd.concat([df, dummy])
    return out


# --- Research return path (verbatim) -------------------------------------
def sleeve_returns_v43(frames):
    """v4.3 sleeve return series via the VERBATIM research path.

    Returns (returns, trades, tot, tu) exactly as
    research sleeve_returns(frames, spec='v4.3'). The recon test asserts
    maxdiff 0.0 against the research module on the same data.
    """
    norm = normalize_frames(frames, require_flow=True)
    return sleeve_returns(norm, spec="v4.3")


# --- Breakout state machine (mirror of breakout_trades) ------------------
# v2.9 breakout parameters, read from the same SPEC_V29 dict the return
# path uses (don45/EMA150/CMF14/width<=10/vol-z>=1.0/breakeven/cooldown3).
_BREAKOUT_KWARGS_V29 = dict(
    width_max=SPEC_V29["width_max"], cmf_n=SPEC_V29["cmf_n"],
    don=SPEC_V29["don"], ema_n=SPEC_V29["ema_n"],
    breakeven_trig=SPEC_V29["breakeven_trig"],
    breakeven_off=SPEC_V29["breakeven_off"],
    cooldown=SPEC_V29["cooldown"], vol_z=SPEC_V29["vol_z"])


def _replay_breakout(df, size=0.5, cost=0.0007, width_max=None, cmf_n=None,
                     obv_ema=None, don=55, ema_n=100, breakeven_trig=None,
                     breakeven_off=0.25, cooldown=0, vol_z=None):
    """Breakout leg replayed bar-by-bar, identical to breakout_trades().

    Returns (ret_series, trades, pos_during, stops_during, final_state).
    pos_during[i] is the position HELD during bar i (set at close i-1):
    an entry signalled at close i first accrues on bar i+1; an exit
    triggered by close i accrues through bar i. final_state is the
    live state after the last closed bar (side/entry/stop/extreme).
    The loop body below is breakout_trades() with recording lines
    added; no control-flow line was changed (the test proves the
    returned ret_series and trades match breakout_trades() exactly).
    """
    ph = df.h.rolling(don).max().shift(1).values
    pl = df.l.rolling(don).min().shift(1).values
    vc = ((df.v > 1.5 * df.v.rolling(20).mean())
          & (atr(df) > 1.0 * atr(df).rolling(50).mean())).values
    e = ema(df.c, ema_n).values
    a = atr(df).values
    width = range_width(df).values
    cmf_sign = np.sign(cmf(df, cmf_n).values) if cmf_n else None
    vv = df.v.values
    vz = (vv - np.array([vv[max(0, i - 20):i].mean() if i else np.nan
                         for i in range(len(vv))])) / (
        np.array([vv[max(0, i - 20):i].std() if i else np.nan
                  for i in range(len(vv))]) + 1e-9) \
        if vol_z is not None else None
    obv_sign = np.sign((obv(df) - ema(obv(df), obv_ema)).values) \
        if obv_ema else None
    h, l, c = df.h.values, df.l.values, df.c.values
    r = np.zeros(len(df))
    trades = []
    pos_during = np.zeros(len(df))
    stops_during = np.full(len(df), np.nan)
    cur = 0
    stop = np.nan
    ext = np.nan
    ei = None
    ep = None
    atr_e = np.nan
    cool_until = -1
    for i in range(len(df)):
        pos_during[i] = cur * size
        stops_during[i] = stop
        if np.isnan(ph[i]) or np.isnan(a[i]):
            continue
        pc = c[i - 1] if i > 0 else c[i]
        if cur != 0:
            r[i] += size * cur * (c[i] - pc) / pc
            if (cur > 0 and c[i] < stop) or (cur < 0 and c[i] > stop):
                r[i] -= cost * size
                trades.append(dict(entry_i=ei, exit_i=i, side=cur,
                                   ret=cur * (c[i] / ep - 1) - 2 * cost,
                                   bars=i - ei))
                cur = 0
                cool_until = i + cooldown
            else:
                if cur > 0:
                    ext = max(ext, h[i])
                    stop = max(stop, ext - 3 * a[i])
                else:
                    ext = min(ext, l[i])
                    stop = min(stop, ext + 3 * a[i])
                if breakeven_trig is not None \
                        and cur * (ext - ep) >= breakeven_trig * atr_e:
                    stop = max(stop, ep + breakeven_off * atr_e) \
                        if cur > 0 else min(stop, ep - breakeven_off * atr_e)
            continue
        if i <= cool_until:
            continue
        sig = 1 if (c[i] > ph[i] and vc[i] and c[i] > e[i]) else (
            -1 if (c[i] < pl[i] and vc[i] and c[i] < e[i]) else 0)
        if sig and (width_max is None or width[i] <= width_max) and \
           (cmf_sign is None or cmf_sign[i] == sig) and \
           (obv_sign is None or obv_sign[i] == sig) and \
           (vz is None or vz[i] >= vol_z):
            cur = sig
            ei = i
            ep = c[i]
            atr_e = a[i]
            stop = c[i] - cur * 2 * a[i]
            ext = h[i] if cur > 0 else l[i]
            r[i] -= cost * size
    # When flat, entry/stop/extreme describe the last CLOSED trade and
    # must not be read as live state: report them as None. cool_until
    # (re-entry cooldown after an exit) stays meaningful while flat.
    flat = (cur == 0)
    final_state = dict(side=int(cur), entry_price=(None if flat or ep is None
                                                   else float(ep)),
                       entry_atr=(None if flat or atr_e is None
                                  or np.isnan(atr_e) else float(atr_e)),
                       stop=(None if flat or stop is None
                             or np.isnan(stop) else float(stop)),
                       extreme=(None if flat or ext is None
                                or np.isnan(ext) else float(ext)),
                       entry_i=(None if flat else ei),
                       cool_until=int(cool_until))
    return (pd.Series(r, index=df.index), trades, pos_during,
            stops_during, final_state)


def breakout_state_at_close(frames, symbol):
    """Live breakout state after the last CLOSED bar (read-only).

    Returns dict(side, entry_price, entry_atr, stop, extreme, entry_i,
    cool_until). side is +1 long / -1 short / 0 flat. The stop is the
    research trailing stop (3xATR from the extreme, breakeven floor):
    exits trigger ONLY when a CLOSE crosses it — an intrabar wick
    through the stop does NOT exit. No orders are placed here.
    """
    norm = normalize_frames(frames, require_flow=True)
    if symbol not in norm:
        raise MissingFeedColumnsError(f"unknown symbol {symbol}")
    _, _, _, _, final = _replay_breakout(
        norm[symbol], size=0.5, **_BREAKOUT_KWARGS_V29)
    return final


# --- Position decomposition ----------------------------------------------
def _breakout_positions(frames):
    """Breakout leg: per-symbol position-during-bar (size units, BTC/ETH)."""
    idx = frames["BTCUSDT"].index
    cols = {}
    for s in BASE_SYMBOLS:
        _, _, pos, _, _ = _replay_breakout(
            frames[s], size=0.5, **_BREAKOUT_KWARGS_V29)
        cols[s] = pd.Series(pos, index=idx)
    return pd.DataFrame(cols, index=idx)


def _trend_positions(frames):
    """Trend leg: BTC trend signal traded on ETH, vol-matched, shifted.

    Mirrors sleeve_returns_v2(trend_asset='ETHUSDT'): scale =
    clip(vol60_BTC/vol60_ETH, 0.3, 1.2), position = trend_pos*scale
    shifted 1 bar, clipped to [-1, 1] (pos_returns clips after shift).
    """
    btc = frames["BTCUSDT"]
    eth = frames["ETHUSDT"]
    bv = btc.c.pct_change().rolling(SPEC_V23["volmatch_win"]).std()
    ev = eth.c.pct_change().rolling(SPEC_V23["volmatch_win"]).std()
    scale = (bv / ev).clip(*SPEC_V23["volmatch_clip"])
    p = (trend_pos(btc) * scale).shift(1).fillna(0).clip(-1, 1)
    return pd.DataFrame({"ETHUSDT": p}, index=frames["BTCUSDT"].index)


def _base29_positions(frames, vol_target=None, weights=None):
    """v2.9 base sleeve positions (fraction of sleeve equity, per bar).

    base = (wb*breakout + wt*trend) * HEAT * vol_target_factor,
    factor from the PRIOR bar (vol_target_factor is already shifted)
    with NaN filled 1.0, exactly as sleeve_returns_v2() computes it.
    Defaults are the v4.3 base (vol_target from SPEC_V29, 50/50);
    v4.5 passes vol_target=0.175, weights=(0.7, 0.3) (SPEC_V45).
    Returns (positions DataFrame over all 5 symbols, factor Series).
    """
    if vol_target is None:
        vol_target = SPEC_V29["vol_target"]
    if weights is None:
        weights = (0.5, 0.5)
    idx = frames["BTCUSDT"].index
    f = vol_target_factor(
        frames["BTCUSDT"], vol_target, SPEC_V29["vol_clip"],
        semivol_win=SPEC_V29["semivol_win"]).reindex(idx).fillna(1.0)
    br = _breakout_positions(frames)
    tr = _trend_positions(frames)
    wb, wt = weights
    base = pd.DataFrame(0.0, index=idx, columns=list(SYMBOLS_V43))
    base = base.add(wb * br, fill_value=0).add(wt * tr, fill_value=0)
    return base.mul(HEAT * f, axis=0), f


def _xs_positions(score, syms, top=2, reb=18, delay=1):
    """Cross-sectional leg positions from a score frame (generic loop).

    Identical to the rebalance loop inside every xs_*_leg() function:
    at bars reb, 2*reb, ... rank the score, long top / short bottom at
    +-1/top, hold until the next rebalance; positions effective `delay`
    bars after the rebalance close (shift(1) standard, shift(2) for
    posdelay1 legs — position-delay only, never return-shift).
    """
    syms = list(syms)
    pos = pd.DataFrame(np.nan, index=score.index, columns=syms)
    for i in range(reb, len(score), reb):
        sc = score.iloc[i].dropna()
        if len(sc) < 4:
            continue
        cur = pd.Series(0.0, index=syms)
        cur[sc.nlargest(top).index] = 1.0 / top
        cur[sc.nsmallest(top).index] = -1.0 / top
        pos.iloc[i] = cur.values
    return pos.ffill().fillna(0).shift(delay).fillna(0)


# Score builders — each mirrors its research leg's score computation
# exactly (same expressions, same windows, same ranking universe).
def _closes(frames, syms):
    return pd.DataFrame({s: frames[s].c for s in syms})


def _score_mom(frames, syms):
    return _closes(frames, syms).pct_change(SPEC_V30["xs_lb"])


def _closes_with_btc(frames, syms):
    """Closes over syms plus BTCUSDT (BTC is the reference for the
    beta/corr legs even when positions are exBTC, as in xs_stack_v36)."""
    allsyms = ["BTCUSDT"] + [s for s in syms if s != "BTCUSDT"]
    return pd.DataFrame({s: frames[s].c for s in allsyms})


def _score_resid(frames, syms):
    closes = _closes_with_btc(frames, syms)
    rets = closes.pct_change().fillna(0)
    beta = pd.DataFrame({s: rets[s].rolling(SPEC_V31["beta_win"]).cov(
        rets["BTCUSDT"]) / rets["BTCUSDT"].rolling(
            SPEC_V31["beta_win"]).var() for s in syms})
    return (rets[list(syms)] - beta.mul(rets["BTCUSDT"], axis=0)).rolling(
        SPEC_V31["resid_lb"]).sum()


def _score_lowcorr(frames, syms):
    closes = _closes_with_btc(frames, syms)
    rets = closes.pct_change().fillna(0)
    return -pd.DataFrame({s: rets[s].rolling(SPEC_V32["corr_win"]).corr(
        rets["BTCUSDT"]) for s in syms})


def _score_donpos(frames, syms):
    closes = _closes(frames, syms)
    highs = pd.DataFrame({s: frames[s].h for s in syms})
    lows = pd.DataFrame({s: frames[s].l for s in syms})
    lb = SPEC_V33["don_lb"]
    return ((closes - lows.rolling(lb).min())
            / (highs.rolling(lb).max() - lows.rolling(lb).min()))


def _score_udb(frames, syms):
    closes = _closes_with_btc(frames, syms)
    rets = closes.pct_change().fillna(0)
    btc = rets["BTCUSDT"]
    win = SPEC_V35["udb_win"]
    minp = SPEC_V35["udb_min"]

    def cond_beta(mask):
        out = {}
        for s in syms:
            x = btc.where(mask)
            y = rets[s].where(mask)
            out[s] = y.rolling(win, min_periods=minp).cov(x) / x.rolling(
                win, min_periods=minp).var()
        return pd.DataFrame(out)

    return cond_beta(btc > 0) - cond_beta(btc <= 0)


def _score_elder(frames, syms):
    closes = _closes(frames, syms)
    lows = pd.DataFrame({s: frames[s].l for s in syms})
    return -((lows - closes.ewm(span=SPEC_V39["elder_ema"],
                                 adjust=False).mean()) / closes).rolling(
        SPEC_V39["elder_win"]).mean()


def _score_leadlag(frames, syms):
    closes = _closes(frames, ["BTCUSDT"] + list(syms))
    lr = np.log(closes).diff().fillna(0)
    btc = lr["BTCUSDT"]
    win = SPEC_V40["leadlag_win"]
    return pd.DataFrame({s: lr[s].rolling(win).corr(btc.shift(1))
                         - lr[s].shift(1).rolling(win).corr(btc)
                         for s in syms})


def _score_rankcorr(frames, syms):
    closes = _closes(frames, ["BTCUSDT"] + list(syms))
    lr = np.log(closes).diff().fillna(0)
    win = SPEC_V41["rankcorr_win"]
    rk = lr.rolling(win).rank(pct=True)
    return pd.DataFrame({s: -rk[s].rolling(win).corr(rk["BTCUSDT"])
                         for s in syms})


def _overnight(frames, syms5):
    closes = _closes(frames, syms5)
    opens = pd.DataFrame({s: frames[s].o for s in syms5})
    on_ret = np.log(opens / closes.shift())
    return on_ret.rolling(SPEC_V42["overnight_win"]).sum()


def _elder_component(frames, syms5):
    closes = _closes(frames, syms5)
    lows = pd.DataFrame({s: frames[s].l for s in syms5})
    return -((lows - closes.ewm(span=SPEC_V42["elder_ema"],
                                 adjust=False).mean()).div(
        closes, axis=0)).rolling(SPEC_V42["elder_win"]).mean()


def _score_overnight_elder(frames, syms):
    syms5 = list(SPEC_V42["xs_symbols"])
    on = _overnight(frames, syms5)
    el = _elder_component(frames, syms5)
    return (on.rank(axis=1, pct=True) + el.rank(axis=1, pct=True)) / 2


def _score_tqem(frames, syms):
    """TQEM score: rank-average of taker-share / overnight / elder /
    mom252neg, ranked over ALL FIVE symbols, positions over ALT only."""
    syms5 = ["BTCUSDT"] + list(SPEC_V43["xs_symbols"])
    closes = _closes(frames, syms5)
    opens = pd.DataFrame({s: frames[s].o for s in syms5})
    lows = pd.DataFrame({s: frames[s].l for s in syms5})
    qvs = pd.DataFrame({s: pd.to_numeric(frames[s].qv) for s in syms5})
    tqs = pd.DataFrame({s: pd.to_numeric(frames[s].tq) for s in syms5})
    tq = tqs.rolling(SPEC_V43["tq_win"]).sum().div(
        qvs.rolling(SPEC_V43["tq_win"]).sum(), axis=0)
    on_ret = np.log(opens / closes.shift())
    overnight = on_ret.rolling(SPEC_V43["on_win"]).sum()
    elder = -((lows - closes.ewm(span=SPEC_V43["elder_ema"],
                                  adjust=False).mean()).div(
        closes, axis=0)).rolling(SPEC_V43["elder_win"]).mean()
    momneg = -closes.pct_change(SPEC_V43["mom_win"])
    score = ((tq.rank(axis=1, pct=True) + overnight.rank(axis=1, pct=True)
              + elder.rank(axis=1, pct=True)
              + momneg.rank(axis=1, pct=True)) / 4)[list(syms)]
    return score


def _stack_positions(frames, spec):
    """v3.6/3.7/3.8 XS stack positions (exBTC legs + BTC-mom gate).

    Mirrors xs_stack_v36(): five legs (mom/resid/lowcorr/donpos/udb)
    ranked over ALT syms only, weighted by spec['leg_weights'],
    gated by the lagged BTC mom84 sign (gate_hi 1.25 / gate_lo 0.75
    from the spec). The gate multiplies the STACK only, not the base.
    """
    syms = list(spec["xs_symbols"])
    scores = {
        "mom": _score_mom(frames, syms),
        "resid": _score_resid(frames, syms),
        "lowcorr": _score_lowcorr(frames, syms),
        "donpos": _score_donpos(frames, syms),
        "udb": _score_udb(frames, syms),
    }
    idx = frames["BTCUSDT"].index
    total = pd.DataFrame(0.0, index=idx, columns=syms)
    for k, score in scores.items():
        p = _xs_positions(score, syms, top=2, reb=18, delay=1)
        total = total.add(spec["leg_weights"][k] * p, fill_value=0)
    closes = _closes(frames, ["BTCUSDT"])
    gate = pd.Series(np.where(
        (closes["BTCUSDT"].pct_change(spec["gate_win"]) > 0).shift(1)
        .fillna(False), spec["gate_hi"], spec["gate_lo"]), index=idx)
    return total.mul(gate, axis=0)


def positions_v43(frames, vol_target=None, weights=None):
    """Per-symbol v4.3 positions (fraction of SLEEVE equity) per bar.

    Mirrors the sleeve_returns() v4.3 blend tree exactly, with
    position DataFrames in place of return series and the same SPEC
    constants (v3.4/willr skipped — INVALIDATED, v3.5 builds on v3.3;
    v3.6/3.7/3.8 rebuild from the v2.9 base + XS stack, they do NOT
    build on v3.5). Row t is the position effective DURING bar t.
    Defaults are the v4.3 base (SPEC_V29 vol_target, 50/50); v4.5
    passes vol_target=0.175, weights=(0.7, 0.3) (SPEC_V45).
    """
    if vol_target is None:
        vol_target = SPEC_V29["vol_target"]
    if weights is None:
        weights = (0.5, 0.5)
    norm = normalize_frames(frames, require_flow=True)
    for s in SYMBOLS_V43:
        if len(norm[s]) < MIN_BARS:
            raise InsufficientHistoryError(
                f"{s}: {len(norm[s])} bars < MIN_BARS {MIN_BARS} "
                "(live path needs full warmup; fetch more 4h history)")
    idx = norm["BTCUSDT"].index
    syms5 = list(SPEC_V30["xs_symbols"])
    alts = list(SPEC_V43["xs_symbols"])
    base29, _f = _base29_positions(norm, vol_target=vol_target,
                                   weights=weights)

    def leg(score_fn, syms, delay):
        return _xs_positions(score_fn(norm, syms), syms, top=2, reb=18,
                             delay=delay)

    mom = leg(_score_mom, syms5, 1)
    resid = leg(_score_resid, syms5, 1)
    lowcorr = leg(_score_lowcorr, syms5, 1)
    donpos = leg(_score_donpos, syms5, 1)
    udb = leg(_score_udb, syms5, 1)
    elder = leg(_score_elder, syms5, 1 + SPEC_V39["posdelay"])
    leadlag = leg(_score_leadlag, alts, 1)
    rankcorr = leg(_score_rankcorr, alts, 1)
    overnight_elder = leg(_score_overnight_elder, syms5,
                          1 + SPEC_V42["posdelay"])
    tqem = leg(_score_tqem, alts, 1 + SPEC_V43["posdelay"])

    def blend(a, ca, b, cb):
        return a.mul(ca).add(b.mul(cb), fill_value=0)

    v30 = blend(base29, SPEC_V30["sleeve_weight"], mom,
                SPEC_V30["xs_weight"])
    v31 = blend(v30, SPEC_V31["v30_weight"], resid,
                SPEC_V31["resid_weight"])
    v32 = blend(v31, SPEC_V32["v31_weight"], lowcorr,
                SPEC_V32["lowcorr_weight"])
    v33 = blend(v32, SPEC_V33["v32_weight"], donpos,
                SPEC_V33["donpos_weight"])
    v35 = blend(v33, SPEC_V35["v33_weight"], udb,
                SPEC_V35["udb_weight"])
    v36 = _stack_positions(norm, SPEC_V36).mul(1.0)
    v36 = blend(base29, SPEC_V36["base_weight"], v36, 1.0).mul(
        SPEC_V36["scale"])
    v37 = blend(base29, SPEC_V37["base_weight"],
                _stack_positions(norm, SPEC_V37), 1.0).mul(
        SPEC_V37["scale"])
    v38 = blend(base29, SPEC_V38["base_weight"],
                _stack_positions(norm, SPEC_V38), 1.0).mul(
        SPEC_V38["scale"])
    v39 = blend(v38, SPEC_V39["v38_weight"], elder,
                SPEC_V39["elder_weight"])
    v40 = blend(v39, SPEC_V40["v39_weight"], leadlag,
                SPEC_V40["leadlag_weight"])
    v41 = blend(v40, SPEC_V41["v40_weight"], rankcorr,
                SPEC_V41["rankcorr_weight"])
    v42 = blend(v41, SPEC_V42["v41_weight"], overnight_elder,
                SPEC_V42["overnight_elder_weight"])
    v43 = blend(v42, SPEC_V43["v42_weight"], tqem,
                SPEC_V43["tqem_weight"])
    return v43.reindex(columns=list(SYMBOLS_V43)).fillna(0.0)


def desired_weights(frames, vol_target=None, weights=None, enabled=None):
    """Target weights for the NEXT bar (fractions of sleeve equity).

    Computed from all CLOSED 4h bars through the last bar in `frames`
    (the caller must drop the still-forming bar first). The returned
    weights are the positions to hold DURING the next bar: entries /
    rebalances signalled at the last close are already in, exits
    signalled at the last close are already out, and every leg's
    position delay (1 bar, or 2 for posdelay1 legs) is honoured.
    FAILS CLOSED while ENABLED is False. This function never trades:
    it returns numbers; the daemon (not this module) owns execution,
    risk checks and the order path — none of which is wired here.
    `enabled` defaults to this module's ENABLED; the v4.5 module
    passes its own ENABLED=True through (and its wiring additionally
    requires ORDER_PATH_ENABLED). vol_target/weights default to the
    v4.3 base; v4.5 passes 0.175 / (0.7, 0.3).
    """
    if enabled is None:
        enabled = ENABLED
    if not enabled:
        raise SleeveDisabledError(
            "sleeve_v43 is DISABLED by default (ENABLED=False). No live "
            "orders may be derived from it until the coordinator wires "
            "the registry + daemon + risk gates and the owner signs off. "
            "See the module header: venue/short mapping proof, STR-126 "
            "clean, feed qv/tq columns, owner sign-off.")
    norm = normalize_frames(frames, require_flow=True)
    pos = positions_v43(_extend_frames(norm), vol_target=vol_target,
                        weights=weights)
    last = pos.iloc[-1]
    return {s: float(last[s]) for s in SYMBOLS_V43}


# --- Risk-limit hooks (pure functions; the daemon must call them) --------
# Wiring notes (FWD-006 package; see module header):
#  * Per-trade risk 0.1% of VENUE equity: size_for_risk() converts a
#    stop distance into a base-asset quantity. The daemon must size
#    EVERY new entry through it (or an equivalent) and never trade a
#    fixed quantity.
#  * Aggregate heat 2%: check_heat()/apply_heat_cap() sum |weight| x
#    stop-distance over the sleeve's open positions. Breakout-leg stop
#    distances come from breakout_state_at_close() (2xATR entry stop,
#    then the 3xATR trailing stop). XS/trend legs carry NO per-trade
#    stop in the research model — their heat contribution needs a
#    coordinator-set risk distance (gate 4, DEFINED 2026-12-13 in
#    risk_distances() below: 2 x ATR(14)/price for stop-less legs,
#    live trailing-stop distance for the breakout leg). check_heat()
#    itself still FAILS CLOSED on any nonzero weight without a
#    supplied stop distance — callers must pass risk_distances()
#    (or use check_heat_v43()). Do not paper over this with a zero.
#  * Daily breaker 3%: daily_breaker_tripped() on the venue equity
#    series pauses NEW entries for the rest of the day (it never
#    force-closes; exits still run).
#  * DD kill 5% MTM: dd_kill_tripped() on the venue equity series
#    flattens the sleeve and halts it until a MANUAL reset.
#  * Close-exit semantics: exits trigger ONLY when a CLOSE crosses
#    the trailing stop (breakout_state_at_close()['stop']); intrabar
#    wicks do NOT exit. Max entry delay is 1 bar from the signal
#    close (check_entry_delay()); a fill later than that is a REJECT,
#    not a late entry.
#  * Shorts: Binance Futures USD-M demo perps (SELL opens a short).
#    The short mapping for THIS sleeve is UNPROVEN — it needs a
#    venue proof (small demo short open + close, reconciled to the
#    ledger) before any short may be enabled. Long-only operation
#    until then is a coordinator decision, not this module's.
def risk_package():
    """The FWD-006 risk package this sleeve must run under (copy)."""
    return dict(RISK)


def size_for_risk(venue_equity, entry_price, stop_price,
                  risk_pct=0.001):
    """Base-asset qty so a stop-out loses at most risk_pct*equity.

    qty = risk_pct*equity / |entry-stop|; 0.0 when the stop is invalid
    (zero/negative distance) — never size without a valid stop.
    """
    if venue_equity is None or venue_equity <= 0:
        raise ValueError("venue_equity must be positive")
    if entry_price is None or entry_price <= 0:
        raise ValueError("entry_price must be positive")
    if stop_price is None or stop_price <= 0:
        raise ValueError("stop_price must be positive")
    dist = abs(float(entry_price) - float(stop_price))
    if dist <= 0:
        return 0.0
    return (risk_pct * float(venue_equity)) / dist


def check_heat(weights, stop_distances):
    """Aggregate heat = sum |weight| * stop-distance (fractions).

    weights: {symbol: sleeve-equity fraction}; stop_distances:
    {symbol: fractional stop distance, e.g. |entry-stop|/entry}.
    Returns dict(heat, ok, scale). ok is False when heat > 2%.
    scale = min(1, 0.02/heat) is the uniform shrink that restores
    the cap. Raises ValueError if a nonzero weight has no stop
    distance (fail-closed: XS/trend legs need a coordinator-set
    risk distance — see wiring notes above).
    """
    heat = 0.0
    for s, w in weights.items():
        if w is None or float(w) == 0.0:
            continue
        if s not in stop_distances or stop_distances[s] is None:
            raise ValueError(
                f"heat check: no stop distance for nonzero weight {s} "
                "(XS/trend legs need a coordinator-set risk distance)")
        heat += abs(float(w)) * abs(float(stop_distances[s]))
    cap = RISK["max_heat_pct"]
    scale = 1.0 if heat <= cap else cap / heat
    return {"heat": float(heat), "ok": bool(heat <= cap),
            "scale": float(scale), "cap": float(cap)}


def apply_heat_cap(weights, stop_distances):
    """weights scaled uniformly so check_heat() passes (or unchanged)."""
    res = check_heat(weights, stop_distances)
    if res["scale"] >= 1.0:
        return {s: float(w) for s, w in weights.items()}
    return {s: float(w) * res["scale"] for s, w in weights.items()}


def daily_breaker_tripped(equity):
    """True when today's venue-equity loss vs yesterday's close >= 3%.

    equity: Series of venue-equity marks indexed by timestamp. Needs
    at least two daily closes; returns False when undecidable.
    """
    if equity is None or len(equity) < 2:
        return False
    daily = equity.resample("D").last().dropna()
    if len(daily) < 2:
        return False
    prev_close = float(daily.iloc[-2])
    last = float(daily.iloc[-1])
    if prev_close <= 0:
        return False
    return (last / prev_close - 1.0) <= -RISK["daily_breaker_pct"]


def dd_kill_tripped(equity):
    """True when mark-to-market drawdown from the peak >= 5%."""
    if equity is None or len(equity) == 0:
        return False
    eq = pd.Series(equity).astype(float).dropna()
    if len(eq) == 0 or float(eq.max()) <= 0:
        return False
    peak = eq.cummax()
    dd = (eq / peak - 1.0).min()
    return bool(dd <= -RISK["dd_kill_pct"])


# FWD-012 stop-cap override for this sleeve, MEASURED 2026-12-13
# (v43_heat_fwd012.py, full 4h history, eval window 2021-09-05+):
# 227 breakout entry bars (BTC/ETH): judged entry stop 2 x ATR(14)
# median 3.25%, p95 5.92%, p99 8.65%, max 9.44% — 59.0% of entries
# above the 0.03 engine-global cap, so the global cap would silently
# reject most judged entries (the sleeve_shock failure mode). The
# 3 x ATR trailing distance maxes at 14.15%. 0.15 covers both maxima
# (1.59x the entry max, 1.06x the trailing max) and is a sanity bound
# only: under FWD-006 a wider stop shrinks the position, it does not
# add risk. Registry entry must declare this exact value.
MAX_STOP_PCT = 0.15


# --- Heat policy for the stop-less legs (gate 4, DEFINED 2026-12-13) --
# The research model gives the breakout leg a real stop (2 x ATR entry,
# 3 x ATR trailing) but the trend leg and every XS leg carry NO
# per-trade stop. Coordinator-set policy (measured in
# v43_heat_fwd012.py on the full 4h history, eval 2021-09-05+):
#
#   * A stop-less leg's risk distance is 2 x ATR(14) / price at the
#     current bar — the same volatility geometry as the breakout
#     entry stop, deterministic from live candles, no lookahead.
#   * The breakout leg's distance is its LIVE trailing-stop distance
#     |close - stop| / close while a breakout trade is open, else
#     2 x ATR(14) / close (the entry-stop geometry a new entry would
#     carry).
#   * A symbol's distance is the |weight|-blend of its legs' distances.
#
# Calibration (measured, not assumed): per-XS-leg maximum adverse
# excursion over each 18-bar holding window, pooled p50 2.3-2.7%,
# p95 13-15%, p99 25-31% — the 2 x ATR distance (eval median 3.75%,
# p95 8.38%) sits between the typical and tail excursion, i.e. it
# prices the usual adverse move while the 5% sleeve DD kill and the
# 3% daily breaker cover the tail. Heat under this policy over the
# 11,540-bar eval window: median 0.086%, p95 0.18%, p99 0.25%, max
# 0.47% — never above the 2% cap, scale factor always 1.0. Even at
# the most conservative constant distance (pooled p99 MAE, 0.3056),
# worst-case heat is max gross |weight| 6.63% x 0.3056 = 2.03%, i.e.
# the cap only ever binds at the single max-weight bar. The policy
# is therefore non-binding on research weights and binds only if
# the sleeve is ever levered/scaled up — exactly what a cap is for.
def leg_positions_v43(frames, vol_target=None, weights=None):
    """Per-leg v4.3 positions (fraction of SLEEVE equity) per bar.

    Decomposes positions_v43() into its legs: breakout, trend, the
    five v3.6/3.7/3.8 stack legs (mom/resid/lowcorr/donpos/udb,
    alt-ranked, BTC-mom84 gated per SPEC_V38), elder, leadlag,
    rankcorr, overnight_elder, tqem — each already multiplied by its
    final blend coefficient, so sum(legs) == positions_v43() (the
    test proves maxdiff < 1e-12). Row t is the position effective
    DURING bar t. Used by risk_distances() for the heat blend.
    Defaults are the v4.3 base (SPEC_V29 vol_target, 50/50); v4.5
    passes vol_target=0.175, weights=(0.7, 0.3) (SPEC_V45) — only
    the breakout/trend split and the vol-target factor change, the
    XS blend coefficients after the base are identical.
    """
    if vol_target is None:
        vol_target = SPEC_V29["vol_target"]
    if weights is None:
        weights = (0.5, 0.5)
    norm = normalize_frames(frames, require_flow=True)
    idx = norm["BTCUSDT"].index
    base29, _f = _base29_positions(norm, vol_target=vol_target,
                                   weights=weights)
    br = _breakout_positions(norm)
    tr = _trend_positions(norm)
    f = vol_target_factor(
        norm["BTCUSDT"], vol_target, SPEC_V29["vol_clip"],
        semivol_win=SPEC_V29["semivol_win"]).reindex(idx).fillna(1.0)
    br_pos = pd.DataFrame(0.0, index=idx, columns=list(SYMBOLS_V43))
    tr_pos = pd.DataFrame(0.0, index=idx, columns=list(SYMBOLS_V43))
    for s in BASE_SYMBOLS:
        br_pos[s] = weights[0] * br[s] * HEAT * f
    tr_pos["ETHUSDT"] = weights[1] * tr["ETHUSDT"] * HEAT * f

    def leg(score_fn, syms, delay):
        return _xs_positions(score_fn(norm, syms), syms, top=2, reb=18,
                             delay=delay)

    stack = {}
    for k, score_fn in (("mom", _score_mom), ("resid", _score_resid),
                        ("lowcorr", _score_lowcorr),
                        ("donpos", _score_donpos),
                        ("udb", _score_udb)):
        stack[k] = _xs_positions(score_fn(norm, ALTS), ALTS, top=2,
                                 reb=18, delay=1)
    gate = pd.Series(np.where(
        (norm["BTCUSDT"].c.pct_change(SPEC_V38["gate_win"]) > 0).shift(1)
        .fillna(False), SPEC_V38["gate_hi"], SPEC_V38["gate_lo"]),
        index=idx)
    c_base = (0.85 ** 4) * SPEC_V39["v38_weight"] * SPEC_V38["scale"] \
        * SPEC_V38["base_weight"]
    out = {
        "breakout": c_base * br_pos,
        "trend": c_base * tr_pos,
    }
    for k in ("mom", "resid", "lowcorr", "donpos", "udb"):
        out[k] = (0.85 ** 4) * SPEC_V39["v38_weight"] * SPEC_V38["scale"] \
            * SPEC_V38["leg_weights"][k] * stack[k].mul(gate, axis=0)
    out["elder"] = (0.85 ** 4) * SPEC_V39["elder_weight"] * leg(
        _score_elder, list(SPEC_V30["xs_symbols"]), 2)
    out["leadlag"] = (0.85 ** 3) * SPEC_V40["leadlag_weight"] * leg(
        _score_leadlag, ALTS, 1)
    out["rankcorr"] = (0.85 ** 2) * SPEC_V41["rankcorr_weight"] * leg(
        _score_rankcorr, ALTS, 1)
    out["overnight_elder"] = 0.85 * SPEC_V42["overnight_elder_weight"] \
        * leg(_score_overnight_elder, list(SPEC_V30["xs_symbols"]), 2)
    out["tqem"] = SPEC_V43["tqem_weight"] * leg(_score_tqem, ALTS, 2)
    return {k: v.reindex(columns=list(SYMBOLS_V43)).fillna(0.0)
            for k, v in out.items()}


def risk_distances(frames, vol_target=None, weights=None):
    """Per-symbol risk distance (fraction of price) at the last CLOSED bar.

    The heat-policy distances (see the gate-4 comment above): the
    breakout leg uses its live trailing-stop distance while a trade
    is open, else 2 x ATR(14)/close; every other leg uses
    2 x ATR(14)/close. A symbol's distance is the |weight|-blend of
    its legs' distances at the last bar. All values are finite and
    positive whenever the symbol has any weight; a symbol with no
    weight still gets its 2 x ATR distance (harmless — check_heat
    skips zero weights). Distances are from the last CLOSED bar:
    the dummy extension used for next-bar weights has no prices.
    vol_target/weights default to the v4.3 base; v4.5 passes
    0.175 / (0.7, 0.3) so the leg blend matches its positions.
    """
    norm = normalize_frames(frames, require_flow=True)
    legs = leg_positions_v43(norm, vol_target=vol_target, weights=weights)
    last_close = {s: float(norm[s].c.iloc[-1]) for s in SYMBOLS_V43}
    atr2 = {s: float(2 * atr(norm[s]).iloc[-1] / last_close[s])
            for s in SYMBOLS_V43}
    out = {}
    for s in SYMBOLS_V43:
        if s in BASE_SYMBOLS:
            state = breakout_state_at_close(norm, s)
            if state["side"] != 0 and state["stop"]:
                d_br = abs(last_close[s] - float(state["stop"])) \
                    / last_close[s]
            else:
                d_br = atr2[s]
        else:
            d_br = atr2[s]
        num, den = 0.0, 0.0
        for name, p in legs.items():
            w = abs(float(p[s].iloc[-1])) if s in p.columns else 0.0
            if w == 0.0:
                continue
            d = d_br if name == "breakout" else atr2[s]
            num += w * d
            den += w
        out[s] = float(num / den) if den else float(atr2[s])
    return out


def check_heat_v43(frames, weights=None, vol_target=None,
                   base_weights=None):
    """Heat check for the v4.3 sleeve under the gate-4 policy.

    weights defaults to the desired next-bar weights (positions on
    dummy-extended frames, last row). Distances come from
    risk_distances() at the last closed bar. Returns the check_heat()
    dict (heat, ok, scale, cap). Measured on the full history:
    heat never exceeded 0.47% over the 11,540-bar eval window.
    vol_target/base_weights default to the v4.3 base; v4.5 passes
    0.175 / (0.7, 0.3) (SPEC_V45) so the check matches its positions.
    """
    if weights is None:
        norm = normalize_frames(frames, require_flow=True)
        pos = positions_v43(_extend_frames(norm), vol_target=vol_target,
                            weights=base_weights)
        weights = {s: float(pos.iloc[-1][s]) for s in SYMBOLS_V43}
    return check_heat(weights, risk_distances(
        frames, vol_target=vol_target, weights=base_weights))


def check_entry_delay(signal_bar_index, current_bar_index):
    """True when the fill bar is at most 1 bar after the signal bar.

    signal_bar_index / current_bar_index are integer 4h-bar positions
    (or timestamps 4h apart). A delay > 1 bar REJECTS the entry —
    the research edge does not survive it (delay2 Sharpe collapses).
    """
    if hasattr(signal_bar_index, "to_pydatetime") or hasattr(
            signal_bar_index, "timestamp"):
        delay = (pd.Timestamp(current_bar_index)
                 - pd.Timestamp(signal_bar_index)) / pd.Timedelta(hours=4)
    else:
        delay = float(current_bar_index) - float(signal_bar_index)
    return bool(delay <= RISK["max_entry_delay_bars"])


__all__ = [
    "STRATEGY_KEY", "SPEC_NAME", "TIMEFRAME", "SYMBOLS_V43",
    "WARMUP_BARS", "MIN_BARS", "ENABLED", "ORDER_PATH_ENABLED", "RISK",
    "SleeveDisabledError", "MissingFeedColumnsError",
    "InsufficientHistoryError",
    "normalize_frames", "sleeve_returns_v43", "breakout_state_at_close",
    "positions_v43", "desired_weights",
    "risk_package", "size_for_risk", "check_heat", "apply_heat_cap",
    "daily_breaker_tripped", "dd_kill_tripped", "check_entry_delay",
    "MAX_STOP_PCT", "leg_positions_v43", "risk_distances",
    "check_heat_v43",
    # verbatim research core (re-exported for the recon test):
    "SPEC_V43", "sleeve_returns",
]
