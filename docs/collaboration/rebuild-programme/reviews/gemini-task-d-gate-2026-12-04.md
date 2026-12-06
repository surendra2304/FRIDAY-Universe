# Gemini 2 — TASK D (Bollinger+RSI) gate, 2026-12-04 (filed 2026-12-04; verbatim in Gemini conversation 6eed60c5376d9ad4)
§2 shared-exit ablation READY (entry filter is the sole independent variable). §4 VAL boundary + research_only contract READY. §5 sizing 7h READY.
§1 REVISE — ADOPTED: the 3-of-5 regime coding DOES fix the cross-review's 40–60 bug (boundary case [38,41,39,44,36] passes for a long — 38/39/36 <40, count 3 — intended); add the float guard verbatim: RSI values evaluated with tolerance ε = 10^-6; exact boundaries (40.000000 / 60.000000) evaluate strictly false against the strict inequalities.
§3 REVISE — ADOPTED: pin the intrabar collision rule — Tier 1 (protective stop) governs unconditionally over all other exit tiers upon intrabar touch; a same-bar stop + opposite-band touch resolves to the stop fill (consistent with TASK B's "stop beats same-bar channel exit").
With both applied at filing, TASK D is READY to file.
