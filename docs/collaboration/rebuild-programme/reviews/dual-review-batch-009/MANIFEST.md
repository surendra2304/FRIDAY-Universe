# DUAL-REVIEW BATCH 009 — MANIFEST

Prepared 2026-12-06 for per-record dual review (Gemini gate + ChatGPT design-challenge).
Source: UNIVERSAL_TASKS.yaml, section surge_2026_12_05 (surge section 1).

- UNIVERSAL_TASKS.yaml sha256: `9355d16d2fb20c852b6cf2be8bf9ff39bb9f2a0342ea0310a3489d3428eee68d`
- UNIVERSAL_TASKS.yaml total `task_id:` lines: 2091
- NOTE — source file changed since batch 006 was staged (sha `b5edc5fd…`, 2088 `task_id:` lines): the FTA-001 family filing replaced TASK-FTA-001 in place and inserted TASK-FTA-001-M100 / TASK-DEP-FTA-001A / TASK-DEP-FTA-001B (+3 records). All line ranges in this manifest are against the current file.
- Extraction rule: verbatim block from the record's `- task_id:` line through the line before the next record at the same level (trailing lines are the next record's leading comment header, per the extraction rule). Source file NOT edited.
- Chunks: at most 9,500 characters each, split only on line boundaries. Each chunk set was verified to concatenate byte-identically to its .yaml block.

| task_id | YAML lines | bytes | sha256 | chunks |
|---|---|---|---|---|
| TASK-VOI-024 | 90514–90642 | 7364 | `71b55d21dec549695d5317da250e53921253f951a203d36e4b94d834cff2e5d5` | 1 |
| TASK-VOI-027 | 90643–90771 | 8105 | `616e94cfc96f58d665cec35257136252361978574efcf6073d5ed9b7f58dac6f` | 1 |
| TASK-VOI-029 | 90772–90898 | 8049 | `25ea97889ff4d881f7fcca50b6ee904c8b9b1d4fe9365e8ab4426f4e3cfd0718` | 1 |
| TASK-VOI-030 | 90899–91026 | 8006 | `448e6cb6e2760b130366a84e0ca60466cfa1db125b5d83f5db4af1d26c501466` | 1 |
| TASK-VOI-031 | 91027–91151 | 7597 | `1e710098ed819fd18a00eadf37539f4c3b003c87928a69a58929ebf31d3c3de3` | 1 |

## Why these 5 qualify as unreviewed

Per the dual-review coverage ledger (2026-12-06): the two surge sections (1,283 records) have NO per-record dual review; batch gates covered families/samples only. These are plain VOI-family (FRIDAY voice) records in surge_2026_12_05 — the ledger's priority-1 continuation after the STR run — in none of the hand-worked covered families (STA / FTA / VAL / B / IMPL / MEM), each self-marked "DRAFT — NOT READY — pending coordinator batch gate". Picks continue batch 008 in file order. A filename + content search of reviews/ found no gate or verdict file naming any of them: the only hits are their own surge source files and the surge validator/insertion manifests and logs. (TASK-VOI-027 is the board's voice-acceptance task; programme references to running its probes are execution backlog, not a design review of this surge record.) The full skip log for the 007–011 run is in batch 007's manifest.
