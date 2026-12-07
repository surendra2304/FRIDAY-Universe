# DUAL-REVIEW BATCH 013 — MANIFEST

Prepared 2026-12-06 for per-record dual review (Gemini gate + ChatGPT design-challenge).
Source: UNIVERSAL_TASKS.yaml, section surge_2026_12_05 (surge section 1).

- UNIVERSAL_TASKS.yaml sha256: `9355d16d2fb20c852b6cf2be8bf9ff39bb9f2a0342ea0310a3489d3428eee68d`
- UNIVERSAL_TASKS.yaml total `task_id:` lines: 2091
- Extraction rule: verbatim block from the record's `- task_id:` line through the line before the next record at the same level (trailing lines are the next record's leading comment header, per the extraction rule). Source file NOT edited. The rule was re-verified before use: it reproduces all five batch-011 blocks byte-identically (line ranges, byte counts and sha256 all match batch 011's manifest).
- Chunks: at most 9,500 characters each, split only on line boundaries. Each chunk set was verified to concatenate byte-identically to its .yaml block.

| task_id | YAML lines | bytes | sha256 | chunks |
|---|---|---|---|---|
| TASK-VYR-094 | 93900–94027 | 7538 | `c11cab9fd8fae81553622af0cddb1fc8e8c8e8a015b2eca91fff3bed6a40e5c2` | 1 |
| TASK-VYR-095 | 94028–94157 | 7411 | `5997d6371e88e775bc56a33a1a3f9d73875d78e884936d3b51546b813a0cb9b6` | 1 |
| TASK-VYR-096 | 94158–94287 | 7389 | `f41c53fadf532305ef50a4eab0d89dee4d56bf34d261acf679a0339a89c51f6b` | 1 |
| TASK-VYR-097 | 94288–94417 | 7509 | `af09cb9a890af21f64df7a2de5f0efa15fb3e699c8e044c74b4f99bc78ebecfa` | 1 |
| TASK-VYR-098 | 94418–94547 | 7426 | `858a302d789a7d5f012bf0c051ff55f685b24d91c69ce0b785342d1107020e7e` | 1 |

## Why these 5 qualify as unreviewed

Per the dual-review coverage ledger (2026-12-06): the two surge sections (1,283 records) have NO per-record dual review; batch gates covered families/samples only, and none of the hand-worked covered families (STA / FTA / VAL / B / IMPL / MEM) includes these records. A filename + content search of reviews/ found no gate or verdict file naming any of the five: every hit sits inside the surge generation artefacts (their own `task-vyr-*-record-surge-2026-12-05.md` source files, passing cross-references in sibling surge source files, MANIFEST-surge7-2026-12-05.md, VALIDATOR_MANIFEST.md, and the surge/alltasks insertion logs).

## Next in line (not taken — this batch ends at TASK-VYR-098)

TASK-VYR-099 → TASK-VYR-103 (batch 014), continuing the VyralX run in surge_2026_12_05 file order. The full skip log for the batches 012–016 run is in batch 016's manifest.
