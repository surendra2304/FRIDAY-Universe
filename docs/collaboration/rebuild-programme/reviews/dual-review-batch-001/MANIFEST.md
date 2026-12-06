# DUAL-REVIEW BATCH 001 — MANIFEST

Prepared 2026-12-06 for per-record dual review (Gemini gate + ChatGPT design-challenge).
Source: UNIVERSAL_TASKS.yaml, section all_tasks_surge_2026_12_05 (surge section 2).

- UNIVERSAL_TASKS.yaml sha256: `b5edc5fdc96e9b1deda8af1bdf032b9e270370420d592210774ae63426a6a113`
- UNIVERSAL_TASKS.yaml total `task_id:` lines: 2088
- Extraction rule: verbatim block from the record's `- task_id:` line through the line before the next record at the same level (trailing lines are the next record's leading comment header, per the extraction rule). Source file NOT edited.
- Chunks: at most 9,500 characters each, split only on line boundaries.

| task_id | YAML lines | bytes | sha256 | chunks |
|---|---|---|---|---|
| TASK-STR-069 | 177260–177367 | 6066 | `036bc3024191cfc7a2a3979daa41346d3c07db71d743af671f9b758ed38efe6b` | 1 |
| TASK-STR-074 | 177368–177484 | 8024 | `b7412eee118480bab1f776ed376eb395abc23fe9e2730e27c4adb37f3e772898` | 1 |
| TASK-STR-078 | 177485–177591 | 6072 | `36c0628ddb5358e16e32c9668460687b4589362ce4d52d7cef3dcfc4b792cebf` | 1 |
| TASK-STR-098 | 177592–177702 | 6263 | `f0983b0896398b1650bcba13402dbf3cf1d369112582bbde25b13cbcfb857ed5` | 1 |
| TASK-STR-099 | 177703–177813 | 6754 | `2d596c1ef36064599e3547670f65a4b355ad44ba5a0a56b595ef2e03eefcdc1a` | 1 |

## Why these 5 qualify as unreviewed

Per the dual-review coverage ledger (2026-12-06): the two surge sections (1,283 records) have NO per-record dual review; batch gates covered families/samples only. The only surge families gated per-record are the hand-worked STA / FTA / VAL / B / IMPL / MEM families. TASK-STR-069/074/078/098/099 are plain STR-family records in all_tasks_surge_2026_12_05, in none of the covered families, each self-marked "DRAFT — NOT READY — pending coordinator batch gate". A filename + content search of reviews/ found no gate/verdict file naming any of them (the single content hit is a passing cross-reference to TASK-STR-074 in a Set 3 design detail, not a review).

Skipped as already covered (in file order before/among candidates): STRATEX-VAL-001/002/003 (dual-gated), TASK-A-STRATEX-CENTRAL-RISK-001 (TASK-A, dual-closed), TASK-B-STRATEX-TURTLE-DONCHIAN + TASK-B0 (B family), TASK-FTA-001/002 (dual-closed), TASK-VAL-001/002 (batch-gate VAL-001/002, dual-closed), TASK-STRAT-IMPL-DONCHIAN/ICHIMOKU/ORB-001 (IMPL gates), TASK-FTA-003 + TASK-DEP-FTA-003A (pair gate CONFIRMED).
Skipped as ambiguous (not taken, per instructions): TASK-C-STRATEX-DOUBLE-VWAP and TASK-D-STRATEX-BOLLINGER-RSI (C/D family prefixes, not STR/STA/FTA/VAL), TASK-IG-STR-01..12 (IG family — Instagram-wave records, separate family), TASK-P0-STRATEX-DEPLOY (P0 prefix). No STA-family records exist in either surge section.
