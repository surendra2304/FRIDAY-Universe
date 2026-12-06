# DUAL-REVIEW BATCH 014 — MANIFEST

Prepared 2026-12-06 for per-record dual review (Gemini gate + ChatGPT design-challenge).
Source: UNIVERSAL_TASKS.yaml, section surge_2026_12_05 (surge section 1).

- UNIVERSAL_TASKS.yaml sha256: `9355d16d2fb20c852b6cf2be8bf9ff39bb9f2a0342ea0310a3489d3428eee68d`
- UNIVERSAL_TASKS.yaml total `task_id:` lines: 2091
- Extraction rule: verbatim block from the record's `- task_id:` line through the line before the next record at the same level (trailing lines are the next record's leading comment header, per the extraction rule). Source file NOT edited. The rule was re-verified before use: it reproduces all five batch-011 blocks byte-identically (line ranges, byte counts and sha256 all match batch 011's manifest).
- Chunks: at most 9,500 characters each, split only on line boundaries. Each chunk set was verified to concatenate byte-identically to its .yaml block.

| task_id | YAML lines | bytes | sha256 | chunks |
|---|---|---|---|---|
| TASK-VYR-099 | 94548–94672 | 7171 | `48fa5765f286294331b3a3a39474efaf235bba1c57fcdd3bc24a29ba78d01317` | 1 |
| TASK-VYR-100 | 94673–94797 | 7140 | `1d0dac7959ddc936b97ac174300b2fdc9852a751661bb74bb3ad0d288de53a4c` | 1 |
| TASK-VYR-101 | 94798–94922 | 7165 | `2107fdc5bccfed8275e19e20d8d6e2a6e873f7353acc765922304ae173764ee6` | 1 |
| TASK-VYR-102 | 94923–95047 | 7170 | `1854af961457620a285f9cb3a0e27869078ca2133c8e1f17f218aec1199d65b6` | 1 |
| TASK-VYR-103 | 95048–95172 | 7512 | `fa18be20eb34c6a3977b199a8e1ee02bc3c2e3e012799b22d877812319cb5a0c` | 1 |

## Why these 5 qualify as unreviewed

Per the dual-review coverage ledger (2026-12-06): the two surge sections (1,283 records) have NO per-record dual review; batch gates covered families/samples only, and none of the hand-worked covered families (STA / FTA / VAL / B / IMPL / MEM) includes these records. A filename + content search of reviews/ found no gate or verdict file naming any of the five: every hit sits inside the surge generation artefacts (their own `task-vyr-*-record-surge-2026-12-05.md` source files, passing cross-references in sibling surge source files, MANIFEST-surge7-2026-12-05.md, VALIDATOR_MANIFEST.md, and the surge/alltasks insertion logs).

## Next in line (not taken — this batch ends at TASK-VYR-103)

TASK-VYR-104 → TASK-VYR-109 (batch 015; TASK-VYR-107 does not exist — see batch 015's manifest), continuing the VyralX run in surge_2026_12_05 file order. The full skip log for the batches 012–016 run is in batch 016's manifest.
