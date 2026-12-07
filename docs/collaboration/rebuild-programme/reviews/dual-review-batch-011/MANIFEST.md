# DUAL-REVIEW BATCH 011 — MANIFEST

Prepared 2026-12-06 for per-record dual review (Gemini gate + ChatGPT design-challenge).
Source: UNIVERSAL_TASKS.yaml, section surge_2026_12_05 (surge section 1).

- UNIVERSAL_TASKS.yaml sha256: `9355d16d2fb20c852b6cf2be8bf9ff39bb9f2a0342ea0310a3489d3428eee68d`
- UNIVERSAL_TASKS.yaml total `task_id:` lines: 2091
- NOTE — source file changed since batch 006 was staged (sha `b5edc5fd…`, 2088 `task_id:` lines): the FTA-001 family filing replaced TASK-FTA-001 in place and inserted TASK-FTA-001-M100 / TASK-DEP-FTA-001A / TASK-DEP-FTA-001B (+3 records). All line ranges in this manifest are against the current file.
- Extraction rule: verbatim block from the record's `- task_id:` line through the line before the next record at the same level (trailing lines are the next record's leading comment header, per the extraction rule). Source file NOT edited.
- Chunks: at most 9,500 characters each, split only on line boundaries. Each chunk set was verified to concatenate byte-identically to its .yaml block.

| task_id | YAML lines | bytes | sha256 | chunks |
|---|---|---|---|---|
| TASK-VOICE-E2E-003 | 91787–91923 | 8246 | `041aaecbf1f8b3f903368db701d4e313905950a5651142465022d9b9d0e99f8a` | 1 |
| TASK-VYR-046 | 92751–92879 | 8721 | `3b05fd4dcf3c1780f5cfa25172d02b09783c18f3dc3d0c900b829e4e265a5b3e` | 1 |
| TASK-VYR-052 | 92880–93009 | 8082 | `60470613650d71ffd737e55cdc498f1551217a66c9de6581710d86c84965a6ee` | 1 |
| TASK-VYR-086 | 93010–93134 | 7562 | `02d03d22a1a050607c56b7d7a1df157f8d4a7aac82f4a35be11fef90e010828d` | 1 |
| TASK-VYR-088 | 93135–93264 | 7657 | `27a591eab21a0cbb21bd26e1f2ae11446a0816c81778bafbb93beb116f03f403` | 1 |

## Why these 5 qualify as unreviewed

Per the dual-review coverage ledger (2026-12-06): the two surge sections (1,283 records) have NO per-record dual review; batch gates covered families/samples only. TASK-VOICE-E2E-003 closes the FRIDAY voice run in surge_2026_12_05 (file order, after TASK-VOI-049); the four TASK-VYR-* records open the VyralX run — the ledger's priority-1 continuation — in none of the hand-worked covered families (STA / FTA / VAL / B / IMPL / MEM; TASK-VYR-CFG-001 sits in its own vyr_cfg_recovery section, not the surge sections). A filename + content search of reviews/ found no gate or verdict file naming any of them: TASK-VOICE-E2E-003's only hits are its own surge source file and the surge manifests/logs; the four VYR records have zero hits anywhere in reviews/ outside the surge generation artefacts (verified explicitly for TASK-VYR-046/052/086/088). The ambiguous TASK-VYR-01A/01B were skipped ahead of them (batch-1c split-design contact) — see batch 007's skip log.

## Next in line (not taken — the 25-pick run for batches 007–011 ends at TASK-VYR-088)

TASK-VYR-089, TASK-VYR-090, TASK-VYR-091, TASK-VYR-092, TASK-VYR-093 — the VyralX run continues in surge_2026_12_05 file order (089–092 already verified with zero non-surge review hits this run; 093 not yet searched). They head the queue for batch 012. After the VYR run, the surge sections' ledger priority 1 is exhausted apart from the ambiguous skips logged in batch 007's manifest; the ledger's priority 2 is the batch_1c per-record pass (655 records).
