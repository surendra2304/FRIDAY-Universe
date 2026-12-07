# DUAL-REVIEW BATCH 007 — MANIFEST

Prepared 2026-12-06 for per-record dual review (Gemini gate + ChatGPT design-challenge).
Source: UNIVERSAL_TASKS.yaml — TASK-STR-FWD-011/014 and TASK-STR-JUDGING-REVISIT from section all_tasks_surge_2026_12_05 (surge section 2); TASK-VOI-016/017 from section surge_2026_12_05 (surge section 1).

- UNIVERSAL_TASKS.yaml sha256: `9355d16d2fb20c852b6cf2be8bf9ff39bb9f2a0342ea0310a3489d3428eee68d`
- UNIVERSAL_TASKS.yaml total `task_id:` lines: 2091
- NOTE — source file changed since batch 006 was staged (sha `b5edc5fd…`, 2088 `task_id:` lines): the FTA-001 family filing replaced TASK-FTA-001 in place and inserted TASK-FTA-001-M100 / TASK-DEP-FTA-001A / TASK-DEP-FTA-001B (+3 records). All line ranges in this and the following manifests (007–011) are against the current file.
- Extraction rule: verbatim block from the record's `- task_id:` line through the line before the next record at the same level (trailing lines are the next record's leading comment header, per the extraction rule). Source file NOT edited.
- Chunks: at most 9,500 characters each, split only on line boundaries. Each chunk set was verified to concatenate byte-identically to its .yaml block.

| task_id | YAML lines | bytes | sha256 | chunks |
|---|---|---|---|---|
| TASK-STR-FWD-011 | 181119–181217 | 7187 | `bf36866887d55c129a34dc14b6e085116b1dbac71ffb23c657d658a71f2461e7` | 1 |
| TASK-STR-FWD-014 | 181218–181317 | 7729 | `eb146a291291e4decf39881f83c6110284d884c505af70a3296d27c8c9b85acb` | 1 |
| TASK-STR-JUDGING-REVISIT | 181318–181458 | 7294 | `051cf00d34aefa11265baa9827e8d677e95556852a628fb7832f1b04c855d579` | 1 |
| TASK-VOI-016 | 89605–89736 | 8239 | `cc3d8bdb954c004c1927d12f4a8e3c76bc2dc5ca41993bb0aa77688b6139b5af` | 1 |
| TASK-VOI-017 | 89737–89865 | 7609 | `d2d80a283dbc796fca3bd909bc275cf270f8ae9040da7b85ecd14847385ff58f` | 1 |

## Why these 5 qualify as unreviewed

Per the dual-review coverage ledger (2026-12-06): the two surge sections (1,283 records) have NO per-record dual review; batch gates covered families/samples only. The only surge families gated per-record are the hand-worked STA / FTA / VAL / B / IMPL / MEM families. The three STR records are the head of the queue named in batch 006's manifest (immediately after TASK-STR-FWD-010 in file order, closing the STR run in surge section 2); the ledger's priority 1 then continues with FRIDAY voice records inside the surge sections, and TASK-VOI-016/017 are the first clean voice picks in file order (see the skip log for the voice candidates passed over). A filename + content search of reviews/ found no gate or verdict file naming any of the five: the only hits are their own surge source files (task-*-record-surge-2026-12-05.md) and the surge generation/insertion logs. TASK-STR-JUDGING-REVISIT is additionally cross-referenced inside TASK-P11-18's surge source file — a passing reference, not a review (batch 001 precedent: TASK-STR-074).

## Skip log (batches 007–011 run; both surge sections, file order)

Skipped as already covered:
- TASK-STRAT-IMPL-DONCHIAN-001, TASK-STRAT-IMPL-ICHIMOKU-001, TASK-STRAT-IMPL-ORB-001 (IMPL gates) — all_tasks_surge_2026_12_05, immediately after TASK-STR-JUDGING-REVISIT.
- TASK-FTA-003 + TASK-DEP-FTA-003A (pair gate CONFIRMED) and TASK-FTA-001 (amended, gate-confirmed), TASK-FTA-001-M100, TASK-DEP-FTA-001A, TASK-DEP-FTA-001B (FTA family dual-closed) — all_tasks_surge_2026_12_05 / sta_fta_phase_a_fta003.

Skipped as ambiguous (design-side contact, no per-record dual verdict on the surge record):
- TASK-VOICE-DISPATCH-001 and TASK-VOICE-ROOM-001 (all_tasks_surge_2026_12_05): named in batch1b-repartition-design-extracts-2026-12-05.md, next-repartition-batch-specification-v3-2026-12-05.md and specv3-regate-gap-recovery-2026-12-05.md — the re-partition spec v3 is HELD/BLOCKED_SOURCE with re-gates owed; the surge records' own review state is unsettled until that programme resolves.
- TASK-FRI-VOICE-RECALL-002 and TASK-FRI-VOICE-SESSION-001 (surge_2026_12_05): substantive design treatment in chatgpt-top3-upgrade-designs-2026-12-04.md (two of the five FRIDAY P0 TOP3 design items, with sizing and acceptance notes) — ChatGPT-side design coverage only, no Gemini per-record gate; they sit in the TOP3 in-place-revision track (the same design doc also treats TASK-FRI-DELEGATION-003 / TASK-FRI-APPROVAL-004 / TASK-FRI-SPOKEN-RESULT-005).
- TASK-COR-VOICE-AGENT-LIVE-01 (surge_2026_12_05): COR family prefix; voice only by title (Cortex business voice agent) — family assignment under the ledger's priority-1 "FRIDAY voice" heading is ambiguous.
- TASK-VYR-01A and TASK-VYR-01B (surge_2026_12_05): named in chatgpt-batch1c-split-designs-2026-12-04.md and batch1c-split-proof-routes-2026-12-05.md (batch-1c split designs + pin recovery; both records remain WILL-FAIL) — design-side hand-work, not a clean unreviewed pick.

Deferred (not ledger priority-1 families this run):
- TASK-UI-FONTS-001, TASK-WEB-004 (all_tasks_surge_2026_12_05, file-adjacent to the section-2 voice records) — ledger priority 3.
- TASK-FRD-* records in surge_2026_12_05 (FRD-019/020/022/043/063/064/066/068, FRD-OOM-001, …) — FRIDAY-agent family, ledger priority 3 ("remaining surge families by agent"); not voice-specific records.

Numbering gaps verified in the surge sections: TASK-STR-FWD-012/013, TASK-VOI-019/025/026/028/032–044 and TASK-VYR-047–051/053–085/087 do not exist in either surge section (board-derived numbering gaps).
