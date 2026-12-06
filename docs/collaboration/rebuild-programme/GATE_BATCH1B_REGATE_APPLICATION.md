# GATE RE-GATE APPLICATION — BATCH 1b FRIDAY & VOICE RECREATIONS (Gemini re-gate of the 5 REVISE records, 2 CERT splits, 2 closures, WF-006-R1 fresh design)

- **Re-gate reviewer:** Gemini lane 1 (conversation "MCP Server Connection Setup", https://gemini.google.com/app/42e60c40512c2f79)
- **Delivered:** 2026-12-04 (Job 3 of the sequential Gemini run; verbatim reply filed in `reviews/gemini1-strategy-earnings-regate-2026-12-04.md`)
- **Sources:** The 17 re-gated records as filed in UNIVERSAL_TASKS.yaml `batch_1b_friday_voice` after the 2026-12-04 revision application (GATE_BATCH1B_REVISION_APPLICATION.md) + GATE_BATCH1B.md + TASK-STANDARD-v1.md
- **Status:** REGATE_DELIVERED — applied to UNIVERSAL_TASKS.yaml `batch_1b_friday_voice` in this run; hub release in the same run (comment ID below).
- **Headline:** 3 of 17 RELEASED to READY_FOR_POOL (TASK-FRD-017-R1, TASK-VOI-004-R1, TASK-VOI-009-R1 — claimable). 6 closures CONFIRMED (TASK-FRD-CERT-B1B-01 + TASK-VOI-CERT-B1B-02 SUPERSEDED_BY_SPLIT; TASK-WEB-001 + TASK-VOI-003 CLOSE_SUPERSEDED; TASK-UI-LIVING-001/002 CLOSE_DEAD). 8 HELD with no status change (TASK-VOI-005-R1, TASK-WEB-002-R1, TASK-LAP-001-R1, TASK-WF-006-R1, TASK-FRD-CERT-B1B-01A/01B, TASK-VOI-CERT-B1B-02A/02B). Exactly 3 claimable records in batch_1b.

## LOAD-BEARING RULINGS (Gemini, verbatim substance)

- **TASK-FRD-017-R1** (flagged primary-miss fixture): APPROVED — pinning a deterministic primary-miss fixture directly from the record's own documented defect mechanics satisfies §3 without inventing external thresholds.
- **TASK-VOI-004-R1** (pending ladder implementation code path): NON-LOAD-BEARING for pool entry — PR #195 and merged SHA 1c051b2b are attached, so the exact code path is uniquely pinned (`git show --name-only 1c051b2b` at claim time); populate `affected_files_or_services` at claim time.
- **TASK-VOI-009-R1** (pending deployed config SHA): NON-LOAD-BEARING for pool entry — an execution-time deploy_proof observation on FRIDAY-Server, not a spec-time rule; capture the live deployed config SHA in deploy_proof at execution.
- **TASK-VOI-005-R1** (pending key-resolver path): LOAD-BEARING — no attached anchor PR/commit SHA, so the worker has no authoritative code target for the key-resolver behaviour. (Deployed SHA non-load-bearing; keeper/cooldown removal and STT renumbering accepted as correct.) HELD.
- **TASK-WEB-002-R1** (pending numeric performance threshold): LOAD-BEARING — retrieve and pin the approved threshold or drop the criterion entirely (do not invent one). HELD.
- **TASK-WF-006-R1** (fresh design): the 5-AC architecture is conceptually sound and avoids health-as-proof, but it stays REJECT (BLOCKED_SOURCE) until the full verbatim fresh record is submitted for Law 8 inspection and its evidence contract is populated. HELD.
- **Split children (01A/01B/02A/02B):** REJECT — held uninspected; Law 8 gate required on the full verbatim child records. 02A/02B are also below the 5-member BATCH_CERTIFY floor and need an explicit split-waiver + ≥ 2h sizing rationale. Gemini will clear them in one pass when the verbatim texts (and the VOI-005-R1 / WEB-002-R1 fixes) are sent.
- **TASK-FRD-CERT-B1B-01 closure condition:** track the decoupled owner-gate V1-AC-04 as an explicit owner-gate item so it is not orphaned on a closed parent (V1-AC-04 is filed as `decoupled_owner_gate` on TASK-VOI-CERT-B1B-02 and remains tracked there).

## PER-RECORD VERDICT TABLE (17 records) + WHAT WAS APPLIED

| # | Record | Gemini verdict | Pool / board state | Applied to UNIVERSAL_TASKS.yaml |
|---|---|---|---|---|
| 1 | TASK-FRD-017-R1 | CONFIRM | READY_POOL | design_status REVISION_REQUIRED → READY_FOR_POOL; claimable: true inserted; revision_application.status → CONFIRMED; confirmation_owed → confirmed pointer; regate_application block added |
| 2 | TASK-VOI-004-R1 | CONFIRM | READY_POOL | design_status REVISION_REQUIRED → READY_FOR_POOL; claimable: true inserted; revision_application.status PARTIAL → CONFIRMED; confirmation_owed → confirmed pointer; regate_application block added (claim-time ladder-path resolution recorded) |
| 3 | TASK-VOI-009-R1 | CONFIRM | READY_POOL | design_status REVISION_REQUIRED → READY_FOR_POOL; claimable: true inserted; revision_application.status PARTIAL → CONFIRMED; confirmation_owed → confirmed pointer; regate_application block added (execution-time config-SHA capture recorded) |
| 4 | TASK-FRD-CERT-B1B-01 | CONFIRM | SUPERSEDED_BY_SPLIT | design_status unchanged (already SUPERSEDED_BY_SPLIT); revision_application.status → CONFIRMED; confirmation_owed → confirmed pointer; regate_application block added incl. the V1-AC-04 tracking condition |
| 5 | TASK-VOI-CERT-B1B-02 | CONFIRM | SUPERSEDED_BY_SPLIT | design_status unchanged (already SUPERSEDED_BY_SPLIT); revision_application.status → CONFIRMED; confirmation_owed → confirmed pointer; regate_application block added (decoupled_owner_gate V1-AC-04 stays tracked on this record) |
| 6 | TASK-WEB-001 | CONFIRM | CLOSE_SUPERSEDED | design_status BLOCKED_SOURCE → CLOSE_SUPERSEDED (record_disposition was already CLOSE_SUPERSEDED; superseded_by TASK-WEB-002, re-proof in TASK-WEB-002-R1); regate_application block added; not claimable |
| 7 | TASK-VOI-003 | CONFIRM | CLOSE_SUPERSEDED | design_status BLOCKED_SOURCE → CLOSE_SUPERSEDED (record_disposition was already CLOSE_SUPERSEDED; superseded_by TASK-VOI-004, re-proof in TASK-VOI-004-R1); regate_application block added; not claimable |
| 8 | TASK-UI-LIVING-001 | CONFIRM | CLOSE_DEAD | design_status unchanged (already CLOSE_DEAD); regate_application block added; not claimable |
| 9 | TASK-UI-LIVING-002 | CONFIRM | CLOSE_DEAD | design_status unchanged (already CLOSE_DEAD); regate_application block added; not claimable |
| 10 | TASK-VOI-005-R1 | REJECT | Held (REVISE) | regate_application note only — design_status stays REVISION_REQUIRED, claimable unchanged (absent); defect: key-resolver code path (or anchor PR/commit SHA) still owed |
| 11 | TASK-WEB-002-R1 | REJECT | Held (REVISE) | regate_application note only — design_status stays REVISION_REQUIRED; defect: approved numeric performance threshold still owed (or drop the criterion) |
| 12 | TASK-LAP-001-R1 | REJECT | Held (BLOCKED_SOURCE) | regate_application note only — unchanged: laptop host remains closed/unavailable |
| 13 | TASK-WF-006-R1 | REJECT | Held (BLOCKED_SOURCE) | regate_application note only — design_status stays BLOCKED_SOURCE; full verbatim fresh record + populated evidence contract owed for Law 8 inspection |
| 14 | TASK-FRD-CERT-B1B-01A | REJECT | Held (uninspected) | regate_application note only — design_status stays REVISION_REQUIRED, claimable stays false; Law 8 verbatim gate owed |
| 15 | TASK-FRD-CERT-B1B-01B | REJECT | Held (uninspected) | regate_application note only — design_status stays REVISION_REQUIRED, claimable stays false; Law 8 verbatim gate owed |
| 16 | TASK-VOI-CERT-B1B-02A | REJECT | Held (uninspected) | regate_application note only — design_status stays REVISION_REQUIRED, claimable stays false; Law 8 verbatim gate + split-waiver (3 members, below the 5-member floor) owed |
| 17 | TASK-VOI-CERT-B1B-02B | REJECT | Held (uninspected) | regate_application note only — design_status stays REVISION_REQUIRED, claimable stays false; Law 8 verbatim gate + split-waiver (3 members, below the 5-member floor) owed |

## APPLICATION NOTES

- Applied to UNIVERSAL_TASKS.yaml section `batch_1b_friday_voice` in the same run (script: `apply_batch1b_regate.py`; pre-edit backup `UNIVERSAL_TASKS.yaml.pre-batch1b-regate-20261204-072722` + span baselines `baseline_hashes_batch1b_regate.json` recorded before the edit).
- Every one of the 17 re-gated records carries a `regate_application` block (applied_at / applied_from citing the re-gate source + conversation 42e60c40512c2f79 / verdict / ready_for_pool / note with the exact ruling or remaining defect).
- Section bookkeeping updated in the same run: `section_status` rewritten; section-level `regate_application_note` added; `batch_reconciliation.status` updated; the `sections_index` batch_1b entry's status line updated. legacy_records (30) / physical_records (36) unchanged — no records were added or removed.
- Nothing else in batch_1b was touched: the 19 CERT member records and all non-re-gated records are byte-identical (record-span diff is exactly the 17 target records + section header lines).

## VERIFICATION (all first-hand, 2026-12-04)

- `yaml.safe_load` on the whole UNIVERSAL_TASKS.yaml: **PASS**. Strict duplicate-key loader: **PASS** (both run in memory before the write, and re-run on the written file).
- Section span hashes (SHA-256) vs the pre-edit backup: **every section except `batch_1b_friday_voice` is byte-identical**; the file prefix differs by exactly **1 line** (the sections_index batch_1b status line). Sub-slice span cross-check (slice_hashes): all sub-slices + suffix byte-identical.
- Whole-file parsed diff vs the backup: **exactly 5 design_status changes** (TASK-FRD-017-R1, TASK-VOI-004-R1, TASK-VOI-009-R1: REVISION_REQUIRED → READY_FOR_POOL; TASK-WEB-001, TASK-VOI-003: BLOCKED_SOURCE → CLOSE_SUPERSEDED) and **exactly 3 claimable flips** (the released three, absent → true). Whole-file claimable=true count: 23 → 26.
- batch_1b parsed assertions: **all PASS** — exactly 3 claimable records in the section (the released three); released records carry revision_application.status CONFIRMED + confirmed pointer + regate verdict CONFIRMED; parents stay SUPERSEDED_BY_SPLIT with CONFIRMED revision_application; WEB-001/VOI-003 CLOSE_SUPERSEDED in both design_status and record_disposition; UI-LIVING-001/002 stay CLOSE_DEAD; all 8 held records keep their prior design_status and non-claimable state; all 17 records carry a regate_application block citing conversation 42e60c40512c2f79.

## HUB RELEASE

- Hub comment: **7404733206** on issue #3204 — https://github.com/surendra2304/FRIDAY-Universe/issues/3204#issuecomment-7404733206 (posted 2026-12-04 ~13:00 IST, read back byte-identical).
- Pre-post check: the newest hub comments were re-read first-hand immediately before posting (12 newest comments scanned in full, ids 7404234106–7404711657; guard through 2,459 comments) — no competing Batch 1b re-gate release existed, so the package was posted as drafted. The first post attempt returned a bridge transport error (IncompleteRead, rc 1) but the comment had in fact landed; this was proven by read-back (comment count 2459 → 2462 incl. two intervening worker posts; body byte-identical) and the post was NOT duplicated.
