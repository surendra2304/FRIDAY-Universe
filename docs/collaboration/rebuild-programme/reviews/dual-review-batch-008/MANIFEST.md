# DUAL-REVIEW BATCH 008 — MANIFEST

Prepared 2026-12-06 for per-record dual review (Gemini gate + ChatGPT design-challenge).
Source: UNIVERSAL_TASKS.yaml, section surge_2026_12_05 (surge section 1).

- UNIVERSAL_TASKS.yaml sha256: `9355d16d2fb20c852b6cf2be8bf9ff39bb9f2a0342ea0310a3489d3428eee68d`
- UNIVERSAL_TASKS.yaml total `task_id:` lines: 2091
- NOTE — source file changed since batch 006 was staged (sha `b5edc5fd…`, 2088 `task_id:` lines): the FTA-001 family filing replaced TASK-FTA-001 in place and inserted TASK-FTA-001-M100 / TASK-DEP-FTA-001A / TASK-DEP-FTA-001B (+3 records). All line ranges in this manifest are against the current file.
- Extraction rule: verbatim block from the record's `- task_id:` line through the line before the next record at the same level (trailing lines are the next record's leading comment header, per the extraction rule). Source file NOT edited.
- Chunks: at most 9,500 characters each, split only on line boundaries. Each chunk set was verified to concatenate byte-identically to its .yaml block.

| task_id | YAML lines | bytes | sha256 | chunks |
|---|---|---|---|---|
| TASK-VOI-018 | 89866–89994 | 7476 | `5ebff1967f0b79a1b6694aedf66c3a03b7b27f3efa4504c63f0e0dbaffd92a6b` | 1 |
| TASK-VOI-020 | 89995–90124 | 7393 | `5ebf9798d69694f51bdc374df297a49be05b6e318b6aabd31fa675379bca642b` | 1 |
| TASK-VOI-021 | 90125–90254 | 7212 | `1845102eaa4d5695b532b0c6fab864796d582cf8f5186624386d37508dc7d7cb` | 1 |
| TASK-VOI-022 | 90255–90383 | 7367 | `03fd2a965b0fbde405e52af296208c9f323a7dabd2707eafb80761c6e08ba271` | 1 |
| TASK-VOI-023 | 90384–90513 | 7345 | `1edd5e4c368ec72851a8d602a6fa54304ade0c8783a0a4056ec542f06d4fc573` | 1 |

## Why these 5 qualify as unreviewed

Per the dual-review coverage ledger (2026-12-06): the two surge sections (1,283 records) have NO per-record dual review; batch gates covered families/samples only. These are plain VOI-family (FRIDAY voice) records in surge_2026_12_05 — the ledger's priority-1 continuation after the STR run — in none of the hand-worked covered families (STA / FTA / VAL / B / IMPL / MEM), each self-marked "DRAFT — NOT READY — pending coordinator batch gate". Picks continue batch 007 in file order (TASK-VOI-016/017). A filename + content search of reviews/ found no gate or verdict file naming any of them: the only hits are their own surge source files, the surge validator/insertion manifests and logs, and cross-references inside neighbouring VOI records' source files (TASK-VOI-018 is referenced in TASK-VOI-020's source file; TASK-VOI-017 in TASK-VOI-023's) — passing references, not reviews. The full skip log for the 007–011 run is in batch 007's manifest.
