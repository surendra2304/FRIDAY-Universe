# FTA-003 insertion — itemised byte breakdown (coordinator addendum to the PARTIALLY VERIFIED verdict)
Computed 2026-12-06 from an actual diff of the live UNIVERSAL_TASKS.yaml against .pre-fta003-filing-2026-12-06.bak.

## Method and totals

Diff method: line-level diff (Python difflib.SequenceMatcher) of the backup against the live file, byte counts measured on the raw bytes of each added line (UTF-8, newline included). The diff contains exactly TWO insertion regions and no deletions or modifications anywhere else in the file.

- Backup: 10,873,886 bytes, sha256 78096ecd13094971ec2b3806bd22932b52dda40ebfbff9305b9bb80beb2e27d1
- Live file: 10,946,644 bytes, sha256 d042edddd8758f1ce39da242b37d79c055c7946b894be42d672ec3e67799a5d5
- Total growth: 10,946,644 − 10,873,886 = **72,758 bytes** ✓ (matches the filer's figure)

| Region | Location in live file | Lines | Bytes |
|---|---|---|---|
| 1. sections_index entry | lines 98–102 | 5 | 544 |
| 2. New section block `sta_fta_phase_a_fta003` | lines 182281–183734 | 1,454 | 72,214 |
| **Total added** | | **1,459** | **72,758** |

## The two record spans (as the filer measured them — reproduced exactly)

Each span runs from the first line of the record's comment preamble through the last line before the next record's preamble (TASK-FTA-003) or the end of the section block (TASK-DEP-FTA-003A).

| Span | Byte offset in live file | Bytes | sha256 |
|---|---|---|---|
| TASK-FTA-003 | 10,875,728 | 42,940 | f85a6469590658fcf1d81f4a7a673ea6f289e2918874e20c6af92ee4e3174f03 |
| TASK-DEP-FTA-003A | 10,918,668 | 27,976 | 80ca0879a841e390c292e5e2f79733028ff13268efc2db00e4e2e97035e8b01a |
| **Spans total** | | **70,916** | |

Both sizes and both sha256 prefixes (f85a6469, 80ca0879) reproduce the filer's reported values exactly.

## The non-span remainder: 72,758 − 70,916 = 1,842 bytes, itemised in full

### (a) Section header block — 19 lines, 1,298 bytes
These are the lines of the new section block that precede the first record's preamble (live-file lines 182281–182299):

| # | Bytes | Line (long lines truncated for display) |
|---|---|---|
| 1 | 26 | `  sta_fta_phase_a_fta003:` |
| 2 | 261 | `    section_status: 'DRAFT — 2 records filed 2026-12-06 (TASK-FTA-003 + TASK-DEP-FTA-003A; bundled DRAFT filing PERMITTED by the …` |
| 3 | 20 | `    filing_note: \|-` |
| 4 | 79 | `      Filed 2026-12-06 by the coordinator (single filer). Sources: the amended` |
| 5 | 76 | `      record reviews/fta003-record-amended-2026-12-06.md (sha b485b4b2) and` |
| 6 | 80 | `      reviews/dep-fta-003a-record-authored-2026-12-05.md (sha ba9992b4) — new` |
| 7 | 72 | `      work re-authored 2026-12-05/06 from the Dec-4 design sources; the` |
| 8 | 76 | `      original YAML is SOURCE_NOT_RECOVERABLE and fidelity to the originals` |
| 9 | 22 | `      is not claimed.` |
| 10 | 41 | `      Gate: bundled pair gate 2026-12-06` |
| 11 | 73 | `      (reviews/surge-batch-gate-fta-pair-2026-12-06.md) — TASK-FTA-003` |
| 12 | 60 | `      (amended) BLOCKED_SOURCE-CONFIRMED; TASK-DEP-FTA-003A` |
| 13 | 79 | `      BLOCKED_SOURCE-CONFIRMED; PAIR-CONSISTENCY: CONSISTENT — bundled DRAFT` |
| 14 | 74 | `      filing PERMITTED, as DRAFT only (claimable false); NOT approval for` |
| 15 | 35 | `      execution or pool admission.` |
| 16 | 74 | `      Filing actions applied: none — the two record bodies are inserted` |
| 17 | 78 | `      unchanged. Lifecycle fields remain false, all five evidence keys remain` |
| 18 | 59 | `      EVIDENCE-PENDING, production_verified remains false.` |
| 19 | 13 | `    records:` |
| | **1,298** | |

The bulk of this block is the `filing_note` literal block (lines 3–18): a 16-line provenance/gate note, not a minimal header — this is what the verifier's estimate (a minimal header + index entry ≈ a few hundred bytes) did not anticipate.

### (b) sections_index entry — 5 lines, 544 bytes
Inserted in the file's sections index (live-file lines 98–102):

| # | Bytes | Line (long lines truncated for display) |
|---|---|---|
| 1 | 34 | `- section: sta_fta_phase_a_fta003` |
| 2 | 237 | `  scope: 'STA/FTA Phase A — FTA-003 halt-liveness proof pair: TASK-FTA-003 (amended; operative route sfta1-a A1 → B → A2 PID…` |
| 3 | 231 | `  status: 'DRAFT — 2 filed 2026-12-06 (bundled pair gate 2026-12-06: TASK-FTA-003 + TASK-DEP-FTA-003A both BLOCKED_SOURCE-CONFIR…` |
| 4 | 20 | `  legacy_records: 2` |
| 5 | 22 | `  physical_records: 2` |
| | **544** | |

The entry is not minimal either: its `scope` and `status` fields are long single-line strings (237 and 231 bytes).

### Reconciliation

- Section header block: 1,298
- sections_index entry: 544
- **Non-span total: 1,298 + 544 = 1,842** ✓ — exactly the difference the verifier flagged.
- Spans 70,916 + non-span 1,842 = **72,758** = total file growth ✓.

Corroborating counts from the same read: whole-file `task_id:` line count 2,086 (backup) → 2,088 (live), exactly +2; `- task_id: TASK-FTA-003` definition lines = 1; `- task_id: TASK-DEP-FTA-003A` definition lines = 1.

Conclusion: the 1,842 bytes are fully accounted for by inserted text outside the two measured spans — the new section's header block (dominated by its 16-line filing_note) and the sections_index entry (dominated by its long scope/status strings). No unexplained growth remains.
