# DUAL-REVIEW BATCH 016 — MANIFEST

Prepared 2026-12-06 for per-record dual review (Gemini gate + ChatGPT design-challenge).
Source: UNIVERSAL_TASKS.yaml, section surge_2026_12_05 (surge section 1).

- UNIVERSAL_TASKS.yaml sha256: `9355d16d2fb20c852b6cf2be8bf9ff39bb9f2a0342ea0310a3489d3428eee68d`
- UNIVERSAL_TASKS.yaml total `task_id:` lines: 2091
- Extraction rule: verbatim block from the record's `- task_id:` line through the line before the next record at the same level (trailing lines are the next record's leading comment header, per the extraction rule). Source file NOT edited. The rule was re-verified before use: it reproduces all five batch-011 blocks byte-identically (line ranges, byte counts and sha256 all match batch 011's manifest).
- Chunks: at most 9,500 characters each, split only on line boundaries. Each chunk set was verified to concatenate byte-identically to its .yaml block.

| task_id | YAML lines | bytes | sha256 | chunks |
|---|---|---|---|---|
| TASK-VYR-110 | 95805–95932 | 7692 | `1acad3ae7196d256c55eb6b82ea81acca91118b12cd9f53cfab6152639b8c74a` | 1 |
| TASK-VYR-111 | 95933–96057 | 7310 | `34187170964790f5abf5c5f09741a7bb1fdc06df42aebe4cc843aa3f9cd0b5a7` | 1 |
| TASK-VYR-112 | 96058–96184 | 7510 | `39acc9a549769e620bbb8413b07763194163b670453920f98734db1af6fd44ca` | 1 |
| TASK-WEB-004-FIX-01 | 96185–96313 | 7426 | `a2ed357d7782dfcb1775e8381af96cc34c739ce119264917206e4784906cda9e` | 1 |
| TASK-WEB-004-FIX-02 | 96314–96437 | 7227 | `c374552fa677a82ae9a0d128fba9cec76378faee7b0b9d636542b083f973b444` | 1 |

## Why these 5 qualify as unreviewed

TASK-VYR-110/111/112 close the VyralX run in surge_2026_12_05 (TASK-VYR-112 is the last VYR-numbered record in the section's file order). The two TASK-WEB-004-FIX records follow immediately in file order, per this run's brief (VyralX run first, then onward in file order). Per the dual-review coverage ledger (2026-12-06): the two surge sections (1,283 records) have NO per-record dual review; batch gates covered families/samples only, and none of the hand-worked covered families (STA / FTA / VAL / B / IMPL / MEM) includes any of these records. A filename + content search of reviews/ found no gate or verdict file naming any of the five: every hit sits inside the surge generation artefacts (their own `task-*-record-surge-2026-12-05.md` source files, passing cross-references in sibling surge source files, MANIFEST-surge7-2026-12-05.md, VALIDATOR_MANIFEST.md, and the surge/alltasks insertion logs).

Note on the WEB picks: TASK-WEB-004-FIX-01/02 are distinct surge_2026_12_05 records. They are NOT the parent TASK-WEB-004 in all_tasks_surge_2026_12_05, which batch 007's skip log deferred as ledger priority 3 — that deferral stands for the parent record and does not cover these two.

## Skip log (batches 012–016 run; surge_2026_12_05, file order)

Skipped as already covered:
- VYR-NEXT-001, VYR-NEXT-002, VYR-NEXT-003, VYR-NEXT-004 (lines 96727–97332, immediately after TASK-WEB-007): the hand-worked NEXT4 family — VYR-NEXT-001/002 are named directly in chatgpt-next4-records-2026-12-04.md (ChatGPT records) and gemini-next4-gate-2026-12-04.md (Gemini gate), and all four records cross-reference each other in their surge source files. Dual-side coverage exists; not clean unreviewed picks. They were passed over when fixing this run's file-order continuation past TASK-WEB-007 (not reached — the 25-pick run ends at TASK-WEB-004-FIX-02).

Numbering gaps verified this run:
- TASK-VYR-107 does not exist in either surge section (sequence jumps TASK-VYR-106 → TASK-VYR-108).

No other candidates in the batches 012–016 span were skipped: every VYR record from TASK-VYR-089 through TASK-VYR-112 and the two following WEB records had zero non-surge review hits.

## Next in line (not taken — the 25-pick run for batches 012–016 ends at TASK-WEB-004-FIX-02)

TASK-WEB-004-FOLLOWUP-01 (line 96438) and TASK-WEB-007 (line 96558) — both searched this run, hits only in surge generation artefacts — head the queue for batch 017, followed by TASK-CTX-013 (line 97333) onward in file order (VYR-NEXT-001…004 sit between WEB-007 and CTX-013 in the file but are skipped as covered, per the skip log above). After the surge sections' ledger priority 1 is exhausted, the ledger's priority 2 is the batch_1c per-record pass (655 records).
