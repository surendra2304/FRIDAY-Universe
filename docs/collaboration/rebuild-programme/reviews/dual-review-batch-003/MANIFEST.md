# DUAL-REVIEW BATCH 003 — MANIFEST

Prepared 2026-12-06 for per-record dual review (Gemini gate + ChatGPT design-challenge).
Source: UNIVERSAL_TASKS.yaml, section all_tasks_surge_2026_12_05 (surge section 2).

- UNIVERSAL_TASKS.yaml sha256: `b5edc5fdc96e9b1deda8af1bdf032b9e270370420d592210774ae63426a6a113`
- UNIVERSAL_TASKS.yaml total `task_id:` lines: 2088
- Extraction rule: verbatim block from the record's `- task_id:` line through the line before the next record at the same level (trailing lines are the next record's leading comment header, per the extraction rule). Source file NOT edited.
- Chunks: at most 9,500 characters each, split only on line boundaries. Each chunk set was verified to concatenate byte-identically to its .yaml block.

| task_id | YAML lines | bytes | sha256 | chunks |
|---|---|---|---|---|
| TASK-STR-105 | 178364–178472 | 6060 | `423f6bf8164515d09ad6c204ca9cd844b5b754d5d4c8cfac160206c619de779c` | 1 |
| TASK-STR-106 | 178473–178581 | 6092 | `ca0bbda749c9b5e6b0fc1b6d826b9d493fcfe1605fcb629fc2d09023c543de6e` | 1 |
| TASK-STR-108 | 178582–178690 | 6205 | `237123b6ba2669e969ffcee363146f1ac14413068c35788a3935dfd15c311f05` | 1 |
| TASK-STR-109 | 178691–178798 | 5992 | `92209d1caf2d17ec7112fc1b082912cec155c9a5a72444acaf29902b25107a5a` | 1 |
| TASK-STR-110 | 178799–178907 | 6188 | `a129686eff1043fa889a82221e419ea0aca1c64f25655d77d99c2c6b02e46dcd` | 1 |

## Why these 5 qualify as unreviewed

Per the dual-review coverage ledger (2026-12-06): the two surge sections (1,283 records) have NO per-record dual review; batch gates covered families/samples only. The only surge families gated per-record are the hand-worked STA / FTA / VAL / B / IMPL / MEM families. These are plain STR-family records in all_tasks_surge_2026_12_05, in none of the covered families, each self-marked "DRAFT — NOT READY — pending coordinator batch gate". A filename + content search of reviews/ found no gate or verdict file naming any of them (the only content hits are their own surge source files, task-str-*-record-surge-2026-12-05.md — the authored records themselves, not reviews). Picks continue batch 001 in file order (batch 001 took TASK-STR-069/074/078/098/099); the full skip log is in batch 002's manifest.
