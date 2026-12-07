# DUAL-REVIEW BATCH 005 — MANIFEST

Prepared 2026-12-06 for per-record dual review (Gemini gate + ChatGPT design-challenge).
Source: UNIVERSAL_TASKS.yaml, section all_tasks_surge_2026_12_05 (surge section 2).

- UNIVERSAL_TASKS.yaml sha256: `b5edc5fdc96e9b1deda8af1bdf032b9e270370420d592210774ae63426a6a113`
- UNIVERSAL_TASKS.yaml total `task_id:` lines: 2088
- Extraction rule: verbatim block from the record's `- task_id:` line through the line before the next record at the same level (trailing lines are the next record's leading comment header, per the extraction rule). Source file NOT edited.
- Chunks: at most 9,500 characters each, split only on line boundaries. Each chunk set was verified to concatenate byte-identically to its .yaml block.

| task_id | YAML lines | bytes | sha256 | chunks |
|---|---|---|---|---|
| TASK-STR-116 | 179450–179558 | 6067 | `bde4dd2d20d025b2bdfbd77c44dbc796b9f88f19fe6be860e4d69b25d2d7850e` | 1 |
| TASK-STR-117 | 179559–179667 | 6063 | `892e3ffb4bb0b1070a3b59905715e9882fd3e60cec18f35a325fc4ffbe55dac7` | 1 |
| TASK-STR-118 | 179668–179778 | 6477 | `76e468bdb238e4d1856dc0e4ef2f1d3ea55a5a99f13f5b10b95e9ae57fe3d63b` | 1 |
| TASK-STR-119 | 179779–179889 | 6682 | `861d6d7f506f97a39acc6a45c12786970756cc7a35cb81318146cdf9d59dcd65` | 1 |
| TASK-STR-120 | 179890–179999 | 6367 | `bf99c6e218a9ec858d86e746c500a76b12bc03beb82b6de32b6730f4f3703439` | 1 |

## Why these 5 qualify as unreviewed

Per the dual-review coverage ledger (2026-12-06): the two surge sections (1,283 records) have NO per-record dual review; batch gates covered families/samples only. The only surge families gated per-record are the hand-worked STA / FTA / VAL / B / IMPL / MEM families. These are plain STR-family records in all_tasks_surge_2026_12_05, in none of the covered families, each self-marked "DRAFT — NOT READY — pending coordinator batch gate". A filename + content search of reviews/ found no gate or verdict file naming any of them (the only content hits are their own surge source files, task-str-*-record-surge-2026-12-05.md — the authored records themselves, not reviews). Picks continue batch 001 in file order (batch 001 took TASK-STR-069/074/078/098/099); the full skip log is in batch 002's manifest.
