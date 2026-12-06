# FWD-021 LINE-RANGE RETRIEVAL — 2026-12-05 ~13:50 IST (coordinator-driver)

## Verdict
RETRIEVED. The exact volatility-sizing (AC-02) and drawdown-brake (AC-03)
subsection line ranges for TASK-STR-FWD-021 were read first-hand from the
deployed `config_strategy.py` on Stratex-Server (bridge run_shell server 4,
read-only, 5 stages, all isError=false). This closes correction (2) of the
G1 round-4 re-gate verdict (reviews/set3-round4-regate-verdict-2026-12-05.md,
sha 57185eb4). FWD-021 stays REVISE until the TASK-STR-126 dependency gate is
met — this retrieval does not pass the record on its own.

## Source file (verified)
- PATH: `/opt/friday_universe/Stratex/config_strategy.py`
- sha256: `54cdf4301f0950f349614d789f27bab9ca72c4b5800b3a394f58d96eaa05d3a9`
  — EXACT MATCH to the deployed sha filed in FWD021-AC-01/AC-02/AC-03.
- Lines: 4808. Overlay rows with `"execution_mode": "overlay"`: 21
  (lines 2325–2785), matching the filed grep count.

## The subsection (both ACs)
The FWD-021 subsection is ONE contiguous block, delimited by comment banners:
- Opening banner: line 2308 (`# ---...`), banner text line 2309
  (`# TASK-STR-FWD-021 (2026-11-18): RD-014 vol-target overlay lane.`)
- First row key: line 2320 (`"overlay_ema10_50_vt15_none_1d": {`)
- Last row closing brace: line 2802 (`},`)
- Next banner (FWD-022) starts line 2803–2804.
- **Block range: lines 2308–2802.**

HONEST FINDING: no separate standalone volatility-sizing-only or
drawdown-brake-only subsection exists in this file. Both configurations live
only in the per-row `"overlay"` dicts plus the per-row `entry_conditions`
prose inside this single block. `sigma_42` has ZERO non-prose occurrences in
the file. Both ACs therefore cite the SAME block range 2308–2802; do NOT
invent separate ranges for them.

## AC-02 — volatility-sizing (paste-ready citation)
Volatility-sizing subsection: `config_strategy.py` lines 2308–2802
(TASK-STR-FWD-021 RD-014 vol-target overlay lane block, banner line 2309),
deployed sha256
`54cdf4301f0950f349614d789f27bab9ca72c4b5800b3a394f58d96eaa05d3a9`
(4808 lines). Sizing values: the 21 per-row `"overlay"` dicts — lines 2326,
2349, 2372, 2395, 2418, 2441, 2464, 2487, 2510, 2533, 2556, 2579, 2602, 2625,
2648, 2671, 2694, 2717, 2740, 2763, 2786 — `vol_target` 0.15 (6 rows), 0.3
(6 rows), 0.6 (9 rows); `overlay_capital_pct` 0.005 on all 21 rows. Sizing
rule: the 21 `entry_conditions` lines 2328–2788 (first 2328, last 2788,
count 21): target weight `w = signal x min(1, vol_target / sigma_42)`,
fixed at each bar close and held over the next bar.

## AC-03 — drawdown brake (paste-ready citation)
Drawdown-brake subsection: the SAME FWD-021 block, `config_strategy.py`
lines 2308–2802, deployed sha256
`54cdf4301f0950f349614d789f27bab9ca72c4b5800b3a394f58d96eaa05d3a9`.
Brake values: the same 21 `"overlay"` dicts — `brake` `"half_10"` on 6 rows
(lines 2441, 2487, 2533, 2579, 2671, 2763), `"none"` on 15 rows. Brake
rule: the same 21 `entry_conditions` lines 2328–2788 — weight scaled by the
drawdown-brake multiplier `m` from the configuration's own unbraked (shadow)
per-symbol equity drawdown.
Numeric definition of `half_10` is NOT in `config_strategy.py`; it is in
`overlay_service.py:73` — `"half_10": (0.10, 0.5)` — sha256
`243f522c83ae76e44af51e3b0966f8927a79f341ebdda057996e26c35b74725f`, and in
`rigorous_backtest/rd14/family14.py:36` — same tuple — sha256
`9daacebb7757d8ae56b575d9d2123c80318017f733cba6069ae5dd3ea32bb828`
(i.e. at 10% shadow drawdown the multiplier is 0.5). The banner comment at
lines 2309–2319 states the brake is integral to the judged object and the
rows execute via the daemon's overlay manager
(`execution_mode "overlay"`; core `overlay_service.py`, ported
line-faithfully from `rigorous_backtest/rd14/family14.py`).

## Method note (for later runs)
Stage 1 of this retrieval returned a bridge-truncated TAIL only: one broad
`grep -n -i` over the whole 4808-line file produced ~30KB and the bridge kept
only the tail, losing the locate/sha sections. Stages 2–5 used small,
counted outputs (locate + sha + counts + bounded sed windows + capped
greps) and all returned complete. Rule reinforced: never run a whole-file
keyword grep on this file through the bridge in one call.

## What this does NOT do
- Does not file the citations into the FWD-021 record — the filer applies
  the two paste-ready citations above into FWD021-AC-02 / FWD021-AC-03 at
  the next re-gate filing (replacing each TO_BE_CITED placeholder).
- Does not satisfy the STR-126 dependency gate; FWD-021 remains REVISE
  until STR-126 is merged, deployed and passing reconciliation.
- No P&L quoted; no .env read; no live probe run.

## Evidence
- Run dir: `hidden_files/coordinator-driver-20261205-1348/`
  (fwd021_stage1..5.py + fwd021_stage1..5_raw.json; stage 1 raw is a
  bridge-truncated tail — superseded by stages 2–5, which are complete).
- Comet inbox checked ~13:52 IST (Gmail, cometbrowser001@gmail.com):
  newest mail Linktree promo Dec 5 11:00 IST (routine). No Beacons PayPal
  reply newer than Dec 3 11:55 IST; no sale mail; no Bugcrowd inbound newer
  than Dec 4 10:51 IST. Sales still zero. Bugcrowd draft
  (1a2430a5fa17f6d4) still unsent, approval-blocked (deadline
  2026-12-07 10:51 IST).
