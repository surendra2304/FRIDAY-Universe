# DUAL-REVIEW BATCH 002 — MANIFEST

Prepared 2026-12-06 for per-record dual review (Gemini gate + ChatGPT design-challenge).
Source: UNIVERSAL_TASKS.yaml, section all_tasks_surge_2026_12_05 (surge section 2).

- UNIVERSAL_TASKS.yaml sha256: `b5edc5fdc96e9b1deda8af1bdf032b9e270370420d592210774ae63426a6a113`
- UNIVERSAL_TASKS.yaml total `task_id:` lines: 2088
- Extraction rule: verbatim block from the record's `- task_id:` line through the line before the next record at the same level (trailing lines are the next record's leading comment header, per the extraction rule). Source file NOT edited.
- Chunks: at most 9,500 characters each, split only on line boundaries. Each chunk set was verified to concatenate byte-identically to its .yaml block.

| task_id | YAML lines | bytes | sha256 | chunks |
|---|---|---|---|---|
| TASK-STR-100 | 177814–177923 | 5867 | `bcf20708e858c37d7facb037fe5aacfa890e12b94cc2b0a4a9bf4956195c5651` | 1 |
| TASK-STR-101 | 177924–178033 | 6110 | `375e4d65e3d5c0737fe6287a37879f73f5c3cd23eb422f0ca0363b6961c23951` | 1 |
| TASK-STR-102 | 178034–178142 | 6239 | `b185732146f434f2d9a2caae7ac24c54289a94eaa7d6920e9cd9debc981d1788` | 1 |
| TASK-STR-103 | 178143–178252 | 6606 | `b2367470d12c9be0c0e02d88cbf1e95aa9ff587fa73cadecf0cc8236b07034bc` | 1 |
| TASK-STR-104 | 178253–178363 | 6422 | `d9530ec4bf3f94f7b4b1aff09b58aba5aba09f23e748cbfa878519ed4e4a178b` | 1 |

## Why these 5 qualify as unreviewed

Per the dual-review coverage ledger (2026-12-06): the two surge sections (1,283 records) have NO per-record dual review; batch gates covered families/samples only. The only surge families gated per-record are the hand-worked STA / FTA / VAL / B / IMPL / MEM families. These are plain STR-family records in all_tasks_surge_2026_12_05, in none of the covered families, each self-marked "DRAFT — NOT READY — pending coordinator batch gate". A filename + content search of reviews/ found no gate or verdict file naming any of them (the only content hits are their own surge source files, task-str-*-record-surge-2026-12-05.md — the authored records themselves, not reviews). Picks continue batch 001 in file order (batch 001 took TASK-STR-069/074/078/098/099); the full skip log is in batch 002's manifest.

## Skip log (both surge sections, file order; continues batch 001's log)

Skipped as already covered: STRATEX-VAL-001/002/003 (dual-gated), TASK-A-STRATEX-CENTRAL-RISK-001 (TASK-A, dual-closed), TASK-B-STRATEX-TURTLE-DONCHIAN + TASK-B0-STRATEX-DONCHIAN-PIPELINE-SMOKE-001 (B family), TASK-FTA-001/002 (dual-closed), TASK-VAL-001/002 (batch-gate VAL-001/002, dual-closed) — all in surge_2026_12_05; TASK-STRAT-IMPL-DONCHIAN-001 / TASK-STRAT-IMPL-ICHIMOKU-001 / TASK-STRAT-IMPL-ORB-001 (IMPL gates) — in all_tasks_surge_2026_12_05, after the batch-006 picks.
Skipped as ambiguous (batch 001 precedent): TASK-C-STRATEX-DOUBLE-VWAP and TASK-D-STRATEX-BOLLINGER-RSI (C/D family prefixes), TASK-IG-STR-01/02/03/04/05/07/09/11/12 (IG family — Instagram-wave records), TASK-P0-STRATEX-DEPLOY (P0 prefix).
Skipped as family-token false positives (not STR/STA/FTA/VAL family): TASK-FRI-APPROVAL-004 ("VAL" in APPROVAL), TASK-INF-EVALUATION-002 ("VAL" in EVALUATION), TASK-MEM-RETRIEVAL-002 ("VAL" in RETRIEVAL; MEM family is ledger-covered in any case).
No STA-family records exist in either surge section (batch 001 finding, re-verified). TASK-STR-107 and TASK-STR-121 do not exist in either surge section (numbering gaps in the board-derived sequence).
