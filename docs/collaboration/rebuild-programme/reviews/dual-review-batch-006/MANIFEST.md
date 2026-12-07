# DUAL-REVIEW BATCH 006 — MANIFEST

Prepared 2026-12-06 for per-record dual review (Gemini gate + ChatGPT design-challenge).
Source: UNIVERSAL_TASKS.yaml, section all_tasks_surge_2026_12_05 (surge section 2).

- UNIVERSAL_TASKS.yaml sha256: `b5edc5fdc96e9b1deda8af1bdf032b9e270370420d592210774ae63426a6a113`
- UNIVERSAL_TASKS.yaml total `task_id:` lines: 2088
- Extraction rule: verbatim block from the record's `- task_id:` line through the line before the next record at the same level (trailing lines are the next record's leading comment header, per the extraction rule). Source file NOT edited.
- Chunks: at most 9,500 characters each, split only on line boundaries. Each chunk set was verified to concatenate byte-identically to its .yaml block.

| task_id | YAML lines | bytes | sha256 | chunks |
|---|---|---|---|---|
| TASK-STR-122 | 180000–180109 | 6114 | `d82f02d8f0abd5404c62d9b92e4d10b4563ee5e3b6be4522a667ccf71f3b35f7` | 1 |
| TASK-STR-123 | 180110–180220 | 6391 | `609c4e41b1279912929b71ec7d41c07ea72e61ca0843b4348095ee976f2e6eb6` | 1 |
| TASK-STR-124 | 180221–180330 | 6272 | `9e0aeb1a6684b896c57a5859c8f71df532433569c022d3a68dddb87f132becff` | 1 |
| TASK-STR-125 | 180331–180441 | 6224 | `1f895d8d54eafdb88f99fa1c0773d412c26a52494d288a85334391fc208b043e` | 1 |
| TASK-STR-FWD-010 | 180442–180538 | 5756 | `a4f40d96473bb152af673d4e84b33bac54e6a2b1ab99ea4360f4ea262ac12607` | 1 |

## Why these 5 qualify as unreviewed

Per the dual-review coverage ledger (2026-12-06): the two surge sections (1,283 records) have NO per-record dual review; batch gates covered families/samples only. The only surge families gated per-record are the hand-worked STA / FTA / VAL / B / IMPL / MEM families. These are plain STR-family records in all_tasks_surge_2026_12_05, in none of the covered families, each self-marked "DRAFT — NOT READY — pending coordinator batch gate". A filename + content search of reviews/ found no gate or verdict file naming any of them (the only content hits are their own surge source files, task-str-*-record-surge-2026-12-05.md — the authored records themselves, not reviews). Picks continue batch 001 in file order (batch 001 took TASK-STR-069/074/078/098/099); the full skip log is in batch 002's manifest.

## Next in line (not taken — the 25-pick run for batches 002–006 ends at TASK-STR-FWD-010)

TASK-STR-FWD-011, TASK-STR-FWD-014, TASK-STR-JUDGING-REVISIT — plain STR-family records immediately after TASK-STR-FWD-010 in file order, also unreviewed; they head the queue for batch 007. After the STR run, the ledger's priority 1 continues with FRIDAY voice / VyralX records inside the surge sections.
