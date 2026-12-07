# DUAL-REVIEW BATCH 012 — MANIFEST

Prepared 2026-12-06 for per-record dual review (Gemini gate + ChatGPT design-challenge).
Source: UNIVERSAL_TASKS.yaml, section surge_2026_12_05 (surge section 1).

- UNIVERSAL_TASKS.yaml sha256: `9355d16d2fb20c852b6cf2be8bf9ff39bb9f2a0342ea0310a3489d3428eee68d`
- UNIVERSAL_TASKS.yaml total `task_id:` lines: 2091
- Extraction rule: verbatim block from the record's `- task_id:` line through the line before the next record at the same level (trailing lines are the next record's leading comment header, per the extraction rule). Source file NOT edited. The rule was re-verified before use: it reproduces all five batch-011 blocks byte-identically (line ranges, byte counts and sha256 all match batch 011's manifest).
- Chunks: at most 9,500 characters each, split only on line boundaries. Each chunk set was verified to concatenate byte-identically to its .yaml block.

| task_id | YAML lines | bytes | sha256 | chunks |
|---|---|---|---|---|
| TASK-VYR-089 | 93265–93392 | 7735 | `d7cc0e4b0eb868fc82c3164f3a01b8989f7b49e9fd32593d1c874ab6f946ce00` | 1 |
| TASK-VYR-090 | 93393–93517 | 7308 | `34088b1f5f401988a987192b22c78cd21e59d6d135e945223f493a19f6d3c6b8` | 1 |
| TASK-VYR-091 | 93518–93644 | 7513 | `b773b785bd474cb7031d80852fa5bfc3b94194670a838dafb130174ebb98ece9` | 1 |
| TASK-VYR-092 | 93645–93772 | 7646 | `687e563b034f8d6829b51c4e32070093112c9b7633c2ba89f728a1ca34c0b43c` | 1 |
| TASK-VYR-093 | 93773–93899 | 7261 | `b179c3549d40cfe0a8e0eb63d088693eef2bbeb909cc18e36dbff81080f2681d` | 1 |

## Why these 5 qualify as unreviewed

Named as the head of the queue in batch 011's manifest ("Next in line"). Per the dual-review coverage ledger (2026-12-06): the two surge sections (1,283 records) have NO per-record dual review; batch gates covered families/samples only, and none of the hand-worked covered families (STA / FTA / VAL / B / IMPL / MEM) includes these records. A filename + content search of reviews/ found no gate or verdict file naming any of the five: every hit sits inside the surge generation artefacts (their own `task-vyr-*-record-surge-2026-12-05.md` source files, passing cross-references in sibling surge source files, MANIFEST-surge7-2026-12-05.md, VALIDATOR_MANIFEST.md, and the surge/alltasks insertion logs). TASK-VYR-093 — left unsearched by batch 011 — was searched this run with the same result.

## Next in line (not taken — this batch ends at TASK-VYR-093)

TASK-VYR-094 → TASK-VYR-098 (batch 013), continuing the VyralX run in surge_2026_12_05 file order. The full skip log for the batches 012–016 run is in batch 016's manifest.
