# DUAL-REVIEW BATCH 015 — MANIFEST

Prepared 2026-12-06 for per-record dual review (Gemini gate + ChatGPT design-challenge).
Source: UNIVERSAL_TASKS.yaml, section surge_2026_12_05 (surge section 1).

- UNIVERSAL_TASKS.yaml sha256: `9355d16d2fb20c852b6cf2be8bf9ff39bb9f2a0342ea0310a3489d3428eee68d`
- UNIVERSAL_TASKS.yaml total `task_id:` lines: 2091
- Extraction rule: verbatim block from the record's `- task_id:` line through the line before the next record at the same level (trailing lines are the next record's leading comment header, per the extraction rule). Source file NOT edited. The rule was re-verified before use: it reproduces all five batch-011 blocks byte-identically (line ranges, byte counts and sha256 all match batch 011's manifest).
- Chunks: at most 9,500 characters each, split only on line boundaries. Each chunk set was verified to concatenate byte-identically to its .yaml block.

| task_id | YAML lines | bytes | sha256 | chunks |
|---|---|---|---|---|
| TASK-VYR-104 | 95173–95297 | 7221 | `a0f1abfffe476038f94ee0d3fddd58288c67b41832af3517327c982fc261ffa4` | 1 |
| TASK-VYR-105 | 95298–95422 | 7291 | `a15c7bad260ebaf0a64a3693f81124e769d9610a6f190254059ee48a0780431a` | 1 |
| TASK-VYR-106 | 95423–95547 | 7150 | `157d38aadacfaa223670a12e21ab2d66468c1ae96526e1fc2369a18673605792` | 1 |
| TASK-VYR-108 | 95548–95676 | 8024 | `b5f3d1ab99a0b5cc4e387ce61290d4bd677459a07b417e37e6d94cae33eea4cb` | 1 |
| TASK-VYR-109 | 95677–95804 | 7673 | `263904626326e046aa1ace6cff0b4503c573332baae4ceea80c5d003053730c1` | 1 |

## Why these 5 qualify as unreviewed

Per the dual-review coverage ledger (2026-12-06): the two surge sections (1,283 records) have NO per-record dual review; batch gates covered families/samples only, and none of the hand-worked covered families (STA / FTA / VAL / B / IMPL / MEM) includes these records. A filename + content search of reviews/ found no gate or verdict file naming any of the five: every hit sits inside the surge generation artefacts (their own `task-vyr-*-record-surge-2026-12-05.md` source files, passing cross-references in sibling surge source files, MANIFEST-surge7-2026-12-05.md, VALIDATOR_MANIFEST.md, and the surge/alltasks insertion logs).

## Numbering gap

TASK-VYR-107 does not exist in either surge section (verified this run: the record sequence in surge_2026_12_05 jumps TASK-VYR-106 → TASK-VYR-108) — a board-derived numbering gap, not a skip.

## Next in line (not taken — this batch ends at TASK-VYR-109)

TASK-VYR-110, TASK-VYR-111, TASK-VYR-112, then onward in file order (batch 016). The full skip log for the batches 012–016 run is in batch 016's manifest.
