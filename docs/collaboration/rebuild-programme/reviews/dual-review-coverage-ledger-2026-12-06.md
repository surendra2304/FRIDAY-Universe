# DUAL-REVIEW COVERAGE LEDGER — UNIVERSAL_TASKS.yaml (measured 2026-12-06 ~01:35 IST, overnight programme)

Corpus: UNIVERSAL_TASKS.yaml — 2,088 `task_id:` lines total (grep count), 15 sections. Per-section definition-line counts measured by section body:

| Section | Records | ChatGPT side | Gemini side | Dual-review status |
|---|---|---|---|---|
| batch_1a_stratex | 18 | Design audit applied in full (section_status) | Gate + re-gate + delta review (section_status) | DUAL — documented |
| batch_1b_friday_voice | 37 | BATCH1B_DESIGNS + repartition design | GATE_BATCH1B + regate + repartition gate | DUAL — documented |
| batch_1c_onwards_weak_rest | 655 | Batch 1c / Sets 1–5 / certify designs | Set gates + certify gate (per-SET, not per-record) | MIXED — set-level gates only |
| batch_2_false_16 | 22 | Re-probe decision packs | Re-probe desk review + pin-recovery gate | DUAL — documented (specs) |
| ver_ttl_suite | 48 | VER-TTL pack records | ver-ttl gate | DUAL — documented |
| vyr_cfg_recovery | 1 | Probe design | Gate + adjudication | DUAL — documented |
| batch_3_verified_rest | * | — | — | NOT ESTABLISHED |
| batch_4_deployed | * | — | — | NOT ESTABLISHED |
| batch_5_merged | * | — | — | NOT ESTABLISHED |
| batch_6_open | * | — | — | NOT ESTABLISHED |
| set_3_stratex | 10 | Round-4 corrected set | Confirmation gate verdict (57185eb4) | DUAL — documented |
| sta_fta_phase_a | 5 | sfta design feeds | Per-record batch gates | DUAL — documented |
| sta_fta_phase_a_fta003 | 2 | sfta design feeds | Pair gate CONFIRMED | DUAL — documented |
| surge_2026_12_05 | 507 | — (coordinator-authored from design sources) | Batch gates covered families/samples only | **GAP — no per-record dual review** |
| all_tasks_surge_2026_12_05 | 776 | — | Batch gates covered families/samples only | **GAP — no per-record dual review** |

\* batch_3–6 records use a different in-file layout; their per-section definition counts did not register with the section-body counter (whole-file total still 2,088). Their dual-review coverage is not established either way — treat as UNVERIFIED, not as reviewed.

## Honest totals
- Documented dual-reviewed: ~143 records (1a, 1b, false-16 specs, ver_ttl, vyr_cfg, set_3, sta/fta) + the hand-worked surge families gated per-record on 2026-12-05/06 (STA/FTA/VAL/B/IMPL/MEM families — verdict files in reviews/).
- Set-level only: 655 (batch_1c).
- Clear gap: **1,283 surge records** (507 + 776) — machine-validated (YAML parse, field checks) but NOT reviewed per-record by Gemini or ChatGPT.
- Unverified: batch_3–6 sections.

## What closes the gap (lane work, in priority order)
1. Scoreboard families inside the surge sections first (STR/STA/FTA/VAL stragglers, FRIDAY voice, VyralX records): per-record Gemini gate + ChatGPT design-challenge, verdicts filed per family batch.
2. batch_1c per-record pass (655) — set gates upgraded to per-record verdicts.
3. Remaining surge families by agent (FRD/VOI/INF/MEM/FUT/INT/FRG/SEN/COR/CTX/REL/EARN).
4. batch_3–6 coverage established from the board records.

Method note: counts above are from the file on disk tonight, not from any claim. "Documented" means a gate/design file naming the records exists in reviews/ or the section_status records both reviews.
