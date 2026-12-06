# DUAL-REVIEW BATCH 004 — MANIFEST

Prepared 2026-12-06 for per-record dual review (Gemini gate + ChatGPT design-challenge).
Source: UNIVERSAL_TASKS.yaml, section all_tasks_surge_2026_12_05 (surge section 2).

- UNIVERSAL_TASKS.yaml sha256: `b5edc5fdc96e9b1deda8af1bdf032b9e270370420d592210774ae63426a6a113`
- UNIVERSAL_TASKS.yaml total `task_id:` lines: 2088
- Extraction rule: verbatim block from the record's `- task_id:` line through the line before the next record at the same level (trailing lines are the next record's leading comment header, per the extraction rule). Source file NOT edited.
- Chunks: at most 9,500 characters each, split only on line boundaries. Each chunk set was verified to concatenate byte-identically to its .yaml block.

| task_id | YAML lines | bytes | sha256 | chunks |
|---|---|---|---|---|
| TASK-STR-111 | 178908–179015 | 5839 | `1628243a23ce8bbb8d43db877d99337e77c67954c32c6575d36c31e660e28f31` | 1 |
| TASK-STR-112 | 179016–179123 | 5834 | `71b0cb15921c2d171d8213170017d78a099283a2592d05ccc9a2fdebd7f425b4` | 1 |
| TASK-STR-113 | 179124–179231 | 5966 | `4f9c048dc359a10373939fc82ea0920081d7853820203732b05ddc788a5447af` | 1 |
| TASK-STR-114 | 179232–179340 | 6202 | `f928f425d5c3e10b4f76abb6df6264d49d68be49c9f38bdf326b69b398c96e86` | 1 |
| TASK-STR-115 | 179341–179449 | 6532 | `eb5ce948a1063a4f4a597ee2dbf9190bdde421e21f59578da4cc53b2713a6248` | 1 |

## Why these 5 qualify as unreviewed

Per the dual-review coverage ledger (2026-12-06): the two surge sections (1,283 records) have NO per-record dual review; batch gates covered families/samples only. The only surge families gated per-record are the hand-worked STA / FTA / VAL / B / IMPL / MEM families. These are plain STR-family records in all_tasks_surge_2026_12_05, in none of the covered families, each self-marked "DRAFT — NOT READY — pending coordinator batch gate". A filename + content search of reviews/ found no gate or verdict file naming any of them (the only content hits are their own surge source files, task-str-*-record-surge-2026-12-05.md — the authored records themselves, not reviews). Picks continue batch 001 in file order (batch 001 took TASK-STR-069/074/078/098/099); the full skip log is in batch 002's manifest.
