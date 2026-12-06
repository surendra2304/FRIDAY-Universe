# DUAL-REVIEW BATCH 010 — MANIFEST

Prepared 2026-12-06 for per-record dual review (Gemini gate + ChatGPT design-challenge).
Source: UNIVERSAL_TASKS.yaml, section surge_2026_12_05 (surge section 1).

- UNIVERSAL_TASKS.yaml sha256: `9355d16d2fb20c852b6cf2be8bf9ff39bb9f2a0342ea0310a3489d3428eee68d`
- UNIVERSAL_TASKS.yaml total `task_id:` lines: 2091
- NOTE — source file changed since batch 006 was staged (sha `b5edc5fd…`, 2088 `task_id:` lines): the FTA-001 family filing replaced TASK-FTA-001 in place and inserted TASK-FTA-001-M100 / TASK-DEP-FTA-001A / TASK-DEP-FTA-001B (+3 records). All line ranges in this manifest are against the current file.
- Extraction rule: verbatim block from the record's `- task_id:` line through the line before the next record at the same level (trailing lines are the next record's leading comment header, per the extraction rule). Source file NOT edited.
- Chunks: at most 9,500 characters each, split only on line boundaries. Each chunk set was verified to concatenate byte-identically to its .yaml block.

| task_id | YAML lines | bytes | sha256 | chunks |
|---|---|---|---|---|
| TASK-VOI-045 | 91152–91279 | 7931 | `4aac6a92ae85cb413d55727731805c45b9c4ddb6efd46b218e7349dc10ec29d7` | 1 |
| TASK-VOI-046 | 91280–91408 | 8000 | `1521512cab1dddf62eb58ef9c7ec13adbf2399131ea814a89a0af8e913b8fe83` | 1 |
| TASK-VOI-047 | 91409–91536 | 7652 | `b138849bd78e30aa24cafd2da0f74721e1f1540baa7d80173dcc8e6ce9819a4b` | 1 |
| TASK-VOI-048 | 91537–91661 | 7560 | `09dc22c160c3a9ca80439c76bbbcce0a33babeccdb24c9f17f5cd29545f961c11d89cb2af56897d1450a8ecd6d` | 1 |
| TASK-VOI-049 | 91662–91786 | 7639 | `faf98b1249c9f17f5cd29545f961c11d89cb2af56897d1450a8ecd6dc0e0cd7d` | 1 |

## Why these 5 qualify as unreviewed

Per the dual-review coverage ledger (2026-12-06): the two surge sections (1,283 records) have NO per-record dual review; batch gates covered families/samples only. These are plain VOI-family (FRIDAY voice) records in surge_2026_12_05 — the ledger's priority-1 continuation after the STR run — in none of the hand-worked covered families (STA / FTA / VAL / B / IMPL / MEM), each self-marked "DRAFT — NOT READY — pending coordinator batch gate". Picks continue batch 009 in file order (TASK-VOI-032–044 do not exist in either surge section — board-derived numbering gap). A filename + content search of reviews/ found no gate or verdict file naming any of them: the only hits are their own surge source files and the surge validator/insertion manifests and logs. The full skip log for the 007–011 run is in batch 007's manifest.
