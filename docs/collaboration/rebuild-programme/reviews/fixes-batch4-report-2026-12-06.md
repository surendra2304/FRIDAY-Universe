# Fixes batch 4 — report (2026-12-06)

Targeted fixes on `UNIVERSAL_TASKS.yaml` from Gemini's corrected pattern-v2 re-gate REVISE
verdicts (sets 3–10 + systemic findings, filed `reviews/dual-review-gemini-runs18/20/21/22-2026-12-06.md`),
Gemini corrected set 9 (`runs23`), and ChatGPT's fix-2 re-gate REVISE verdicts
(`reviews/dual-review-chatgpt-runs-1249`). Edits made by line span-splice only (script
`/tmp/apply_fixes4.py`, per-replacement assertions against the parsed record values); no
whole-file YAML dump. Every defect was verified against the real record before editing.

## Hashes

- Before SHA-256: `232dc5e60deb81e62c8aa5f7df72bd6be54d4fac577c6ac97a6858e5a4f8922d` (pre-flight matched the brief exactly)
- After SHA-256: `30ad4ce579d7a4eb04ea61085a26e4688fdc5d7d321d2fdae496ed7365ff0cbd`
- Backup: `UNIVERSAL_TASKS.yaml.pre-fixes4-2026-12-06.bak` (byte copy of the before-state, hash-verified equal to the before SHA)

## Item 1 — reconciliation misclassification (file-wide audit + fix)

Audit method: every record whose `next_action_reconciliation` contains 'predates the merge' or
'stale against' (33 candidates) had its quoted verbatim note checked. Exactly **8** notes record
the merge themselves (begin with 'Merged' / 'Route merged', case-insensitive, with or without a
PR number) and were misclassified. All 8 rewritten: the note is a post-merge note agreeing with
board status MERGED; genuine outstanding content preserved per record; outstanding = the
TASK-STANDARD-v1 re-proof.

| Record | PR | Preserved content |
|---|---|---|
| TASK-FRG-036 | 2220 | Leg B FAILED post-merge, continues as TASK-FRG-039 (see item 2) |
| TASK-FRG-045 | 2562 | — (note records merge + M13 VERIFIED + CI 21/21) |
| TASK-P11-17 | 2544 | Follow-up named in the note: re-run the reconciliation on the next forward window |
| TASK-P11-18 | 2546 | Owed deploy of main to Stratex-Server + trial-rate probe once the 60s poll is live |
| TASK-P12-09 | 2568 | Historical 'production-verified YES (26th)' claim expressly NOT inherited under TASK-STANDARD-v1 |
| TASK-P13-03 | 2576 | TP7's queue claim (queue-2 TASK-P13-09 per BE 11:18 section A) |
| TASK-P13-14 | 2585 | + item 6 BLOCKED_SOURCE binding sentence |
| TASK-P14-01 | 2598 | Run 7 reconciliation filed |

The other 25 candidates were checked and left: their notes genuinely predate the merge
(claimed / assigned / in-review / available-pool notes against a MERGED board state), so the
stale classification is truthful for them. One borderline non-hit is recorded for transparency:
TASK-P9-06's note ('Leg-2 merged and production-verified YES (25th)…; Telegram receipt + HTTP 409
legs stay OPEN as TASK-P13-02') does not begin with 'Merged' and records a *partial* leg merge
with legs expressly left open, so it falls outside the defined pattern and was NOT rewritten.

## Item 2 — TASK-FRG-036 disposition/scope

**Path taken: AC-02 scoped against the post-handoff state in the reconciliation; disposition NOT
changed.** Why: the record's own evidence (board verbatim watch262 correction + the verbatim
note) supports that FRG-039 covers the *Leg B verification leg* ('Leg B verification FAILED and
continues as new TASK-FRG-039'; FRG-039's own title: '/v1/task/execute route — Leg B next
attempt (follow-up FRG-036)'). But the route implementation leg (AC-01, merged via PR #2220)
belongs to this record and is not superseded — closing the whole record CLOSE_SUPERSEDED would
falsely supersede the merged route work. The reconciliation now states: AC-02's Leg B re-proof
is discharged through TASK-FRG-039 and remains outstanding through it until FRG-039 files its
Leg B outcome; the record is not closed as superseded.

## Item 3 — TASK-FRG-041

Verified: AC-02 carried the code deploy-proof form; PR #2373 merged no code (batch-3-verified:
merge `3600331bc` merged only `docs/collaboration/TASK-FRG-041-EVIDENCE.md`). Note this reverses
batch 3's no-edit position, on the strength of the corrected-brief verdict (runs20), which
addressed the point directly.
- (a) AC-02 description + measurable_assertion → the pattern-v2 evidence form (identical to the
  form pattern-v2 itself writes; given/when/then/failure_condition left as the family template,
  exactly as `apply_pattern_v2.py` does).
- (b) AC-01 measurable_assertion: the hardcoded 'row counts before (1 and 1) and after (2 and 2)'
  replaced with a +1-row-increment-per-ledger requirement, expressly distinguishing the
  historical cycle-2 counts (the original run's values) from live re-proof increments. The
  historical statement stays in original_claim/canonical_claim/AC-01 description, where it is
  history, not a re-proof target.

## Item 4 — TASK-FRG-043

Verified: AC-02 said 'both legs (private + universal) deliver' while AC-04's assertion says
'UNIVERSAL leg 403 by design' — a real contradiction (Gemini runs21 defect 1).
- (a) AC-02 description rewritten: 'the private leg delivers and the universal leg returns 403
  by design', matching AC-04 and the FRG-042 fabric semantics.
- (b) AC-03 (standing-clearance governance rule) removed from the AC list; its content moved
  into `next_action_reconciliation` as an expressly-labelled operational constraint. ACs
  renumbered 6 → 5 (deploy proof AC-04→AC-03, evidence filing AC-05→AC-04, verdict AC-06→AC-05);
  the renumbering is spelled out in the batch-4 redesign_note sentence because the batch-3 note
  in this record references the deploy proof as 'AC-04'.

## Item 5 — TASK-P0-STRATEX-DEPLOY

Verified: AC-02 carried the evidence-filing form while the record's claim is a live production
deploy. AC-02 description + measurable_assertion + then rewritten to the live-target form: the
deploy proof must verify PR #3344's deployed state on Stratex-Server (6 files present with blob
SHAs exact against PR #3344, `strategy_ensemble_book_4023` in STRATEX_STRATEGY_ALLOWLIST, daemon
running the deployed code); /health 200 alone does not satisfy it, and neither does PR #3411's
evidence filing on main.

## Item 6 — TASK-P13-14 conditional-claim binding

**Path taken: BLOCKED_SOURCE marking (no branch evidence in the record).** The record's own
board block/evidence lines record PR #2585's merge (9604e7de; VERIFIED TP7 x2, CI 15/15) and
that the PR carried the evidence doc plus a WORK_BOARD hunk, but nowhere state which branch of
the conditional governed (latest trial verified vs load-gate evidence filed). The binding is
marked BLOCKED_SOURCE in the rewritten reconciliation (item 1) rather than invented.

## Item 7 — TASK-P19-07 — LITERAL SPLIT REFUSED (premise false); classification applied

The brief's premise — AC-02 is 'one AC carrying both deploy proof and evidence filing' — does
not hold in the real record: AC-02 already carries deploy proof only, and evidence-filing
completeness is already a separate AC-03. A literal split would duplicate AC-03. What Gemini's
verdict (runs19) actually requires is that AC-02 be *classified* under pattern-v2 (CODE vs
evidence class for PR #2705). PR #2705's own verbatim files list is docs-only (WORK_BOARD +
TASK-P19-07-EVIDENCE.md) and the route implementation itself merged under TASK-FRG-036's
PR #2220, so AC-02 was re-classed to the evidence deploy-proof form (description +
measurable_assertion). The refusal and the reasoning are recorded in the record's redesign_note.
(Gemini's side note on route overlap with FRG-036 was not actioned — outside this item's scope.)

## Item 8 — TASK-STR-109 / TASK-STR-110 register entries

Premise correction: neither record's reconciliation records a 'contradiction with
STR-078/STR-100/STR-105' — those IDs do not appear in either record (STR-109 mentions STR-105 /
STR-108 only as series lineage in its evidence summary). What each reconciliation *does*
document is the record's own MERGED-vs-verbatim-next_action contradiction, and per the batch-3
finding that is what was missing from the register. An explicit contradiction entry mirroring
each record's own documented gap was appended to each `blocked_source_register` (8 → 9 entries):
STR-109 (board MERGED PR 2258 vs note 'PR #2258 in review; paired verdict owed'), STR-110
(board MERGED PR 2265 vs a note that does not record the merge and evidence lines that do not
reconcile it). Both entries mark the reconciling evidence BLOCKED_SOURCE.

## Item 9 — deploy-class audit (file-wide)

Method: all 623 records carrying a deploy-proof AC were classified by AC form (601 evidence,
21 code, 1 custom — FRG-043's record-specific form, left as designed in batch 3) and by what
the record's own PR merged, determined from its `board_record_verbatim` files list **and**
evidence lines (files list alone is not sufficient — several board entries list only the board
file while their evidence lines attribute a code diff to the PR). Heuristic scan flagged 18;
first-hand review resolved them as:

**Fixed — code form on an evidence-only PR (evidence-on-code direction: 0; code-on-evidence: 10):**

| Record | PR | Basis |
|---|---|---|
| TASK-FRG-041 | 2373 | Evidence filing only (also item 3) |
| TASK-P19-07 | 2705 | Docs-only verbatim files; route rode PR #2220 (also item 7) |
| TASK-P14-09 | 2648 | Sentinel approval-path live-proof run; files docs-only, no code attributed |
| TASK-P15-05 | 2617 | Fill-ledger reconciliation run (evidence filing) |
| TASK-P15-09 | 2616 | Escalation live-log verification run (evidence filing) |
| TASK-P15-10 | 2670 | Judging-leg live run (evidence filing) |
| TASK-P15-17 | 2636 | Fill-ledger reconciliation run (evidence filing) |
| TASK-P15-22 | 2644 | Trial-counter live verification run (evidence filing) |
| TASK-P16-02 | 2656 | Fill-ledger reconciliation run (evidence filing) |
| TASK-P16-08 | 2654 | Sentinel approval-path live-proof run (evidence filing) |

Each fix changes only the deploy AC's description + measurable_assertion to the canonical
evidence form (the pattern-v2 method). Note: P14-09, P15-05, P15-09, P15-10, P15-17, P15-22,
P16-02, P16-08 are pilot records previously dual-approved with the code-form AC — the changed
AC needs a re-gate before those records count as approved again.

**Determined NOT mismatches (heuristic false positives, left):**
- TASK-CTX-014 — evidence form is correct: the files entry 'Cortex/' is the live-check target
  area, not a changed file (pattern-v2's own basis); the audit's sole evidence-on-code flag.
- TASK-FRG-038 — code form correct: PR #2295 carried a Forge-subtree diff (verbatim evidence +
  batch-3 verification), despite the docs-only board files list.
- TASK-FRG-045 — code form correct: PR #2562 merged the conftest code fix (batch-3 verified,
  35 files); Gemini's runs21 passing checks accepted AC-02's structure.
- TASK-P16-07 — code form correct: PR #2674's evidence lines record a +561/-1 fix push
  restoring Forge test files.

**Indeterminate (left unchanged, per the no-guessing rule):**
- TASK-P10-03 — PR #2597's contents not stated in the record (gate resolved by a live proof;
  board files list carries only WORK_BOARD).
- TASK-P13-10 — PR #2643's contents not stated in the record (see also item 11).
- TASK-P14-08 — PR #2610 is called a 'work PR' with CI 19/19, but its contents are not stated;
  code cannot be ruled in or out from the record.

Counts: deploy-AC records audited 623; clear mismatches fixed 10 (all code-on-evidence);
evidence-on-code clear mismatches 0; false positives resolved 4; indeterminate 3.

## Item 10 — identifier-only 'Quantities bound' clauses

Method: all 546 'Quantities bound from the acceptance line:' clauses (937 bound phrases) were
extracted and classified phrase by phrase. A clause was stripped only when **every** phrase it
binds is an identifier with no measurable content (series/run labels, task IDs, PR references,
spec references). **11 clauses stripped**, all from AC-01 measurable_assertions:

TASK-P20-06 ('run 12. Demo only'), TASK-P20-14 ('STR-123 follow-up run 2'), TASK-P20-16
('run 13. Demo only'), TASK-P21-02 ('run 14. Demo only'), TASK-P22-06 ('run 15 (sequel of
run 14). Demo only'), TASK-P22-16 ('run 16 (sequel of run 15). Demo only'), TASK-P22-20
('run 18 (sequel of run 17)'), TASK-P22-22 ('run 19 (sequel of run 18)'), TASK-P22-187
('FRG-039 fix leg'), TASK-P22-273 ('and the merge timeline (PR #3079 merged ~15:20 IST)'),
TASK-WEB-004 (spec header + TASK-IG-WEB-01/02/03 references only).

Left deliberately: identifier phrases embedded in clauses that also bind real quantities
(e.g. the 82 'P22-XXX)' sequel fragments riding on behavioural phrases, and the '8002' port
references in Memora clauses that also bind 'One live cycle' and 'controls 401/403/403') —
those clauses do not bind *only* identifiers, and phrase-level surgery on the splitter's
fragments was judged more destructive than the defect.

## Item 11 — TASK-P13-10 disjunction binding

**Path taken: BLOCKED_SOURCE marking.** Verified first-hand: the claim and AC-01 retain the
disjunction verbatim; the record's board block/evidence lines record PR #2643's merge
(0fc869dc; M19 VERIFIED) but do not name the shipped tool or the self-upgrade slice. The one
adjacent hint — the evidence line's P11-11 finding 'no unowned tool' — is pool-drafting context
and does not name PR #2643's deliverable, so no branch was bound. The reconciliation now marks
the branch binding BLOCKED_SOURCE with the reasoning stated.

## Item 12 — six records (ChatGPT fix-2 re-gate, runs-1249)

Verified first-hand for all six (TASK-VYR-110, TASK-VYR-111, TASK-VYR-112, TASK-WEB-004-FIX-01,
TASK-WEB-004-FIX-02, TASK-WEB-004-FOLLOWUP-01): each register's final entry already states
board_record_verbatim is absent, a full-record scan found no PR reference and no non-PR landing
vehicle, PR BLOCKED_SOURCE — while the reconciliation still read '…populated from verbatim /
landing vehicle documented…', contradicting the register. (The `board_record_verbatim` key is
entirely absent from these records, not merely null.) All six reconciliations rewritten to match
the corrected register exactly: verbatim field absent, the full-record scan is the source of the
finding, no PR or landing vehicle recorded, PR BLOCKED_SOURCE, outstanding = the
TASK-STANDARD-v1 re-proof. None of the six already matched its register, so all six were edited.
These records had **no `redesign_note` key**; the batch-4 sentence was inserted as a new
`redesign_note` field immediately after `next_action_reconciliation` in each.

## Validation (all run against the edited file, vs the backup)

- Parses clean under `yaml.safe_load` **and** under a strict duplicate-key loader. ✔
- Record walk unchanged: recursive occurrence walk 2,088 records before and after; record-line
  count (`- task_id:`) 2,087 before and after; raw line count 210,196 both. (On the brief's
  stated post-conditions: '2,091 task_id lines' matches `grep -c 'task_id:'` = 2,091, unchanged;
  '2,085 records' matches no measure reproducible here — the walk count is 2,088 and the
  `- task_id:` line count is 2,087, both identical before/after, which is the invariant that
  matters. No record was added, removed, or reordered.) ✔
- `board_record_verbatim` byte-identical (parsed comparison) for **all** records. ✔
- Parsed diff vs backup touches **only** the 40 intended records and only the intended fields:
  item-1 eight + FRG-041 + FRG-043 + P0-STRATEX-DEPLOY + P19-07 + STR-109/110 (register +
  note) + the eight item-9 pilot records + the eleven item-10 records + P13-10 + the six
  item-12 records (reconciliation + newly inserted redesign_note). FRG-043's AC list is the
  only length change among AC lists (6 → 5, intended); STR-109/110 registers 8 → 9 (intended). ✔
- Every edited record carries a 'Fixes batch 4 (2026-12-06)' sentence in its redesign_note
  naming the verdict it answers. ✔

## Notes for the re-gate

- All 40 changed records need a fresh dual re-gate against briefs regenerated from the current
  file (SHA `30ad4ce5…`) before any of them counts as approved; in particular the eight item-9
  pilot records were previously dual-approved with the code-form deploy AC.
- Indeterminate deploy classes (P10-03, P13-10, P14-08) can only be resolved from the PRs
  themselves, which are outside these records.
