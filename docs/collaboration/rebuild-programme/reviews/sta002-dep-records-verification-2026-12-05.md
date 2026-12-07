# STA-002 DEP RECORDS + AMENDED RECORD — FIRST-HAND VERIFICATION
## Coordinator-driver run, 2026-12-05 ~17:52 IST

PICK: the three fresh STA/FTA Phase A filings that landed 17:40–17:43 IST
(DEP-STA-002A/002B authored records + amended STA-002 record). No other run
had verified them: the queue file's last entry (~17:44 IST, fleet probe 11)
and the daily log do not cover them; keeper sweep 49 (~17:37 IST) predates
the filings. No other run was advancing them — CG6's authoring task
(browser-task 38369c2d) is COMPLETE; the STA-002 re-gate rides the main
chat (G1) and was not touched.

## Files verified (all in hidden_files/rebuild-programme/reviews/)

| Record | File | Bytes | Lines | sha256 |
|---|---|---|---|---|
| TASK-DEP-STA-002A | dep-sta-002a-record-authored-2026-12-05.md | 19,929 | 468 | 2f4dd7fc939394dae8d19483eb57ed8ca2fe8835bd292d01e9cb90f85db746fc |
| TASK-DEP-STA-002B | dep-sta-002b-record-authored-2026-12-05.md | 22,578 | 536 | 442d793fd52b2286507439bafc3cb0636d88c3845cc25a84ae81a11c2e4e4ed8 |
| TASK-STA-002 (amended) | sta002-record-amended-2026-12-05.md | 28,853 | 610 | d55c49feffeec0d9f2581eb133f075b56913dbf6cd7bd8cd69dbacdd9a85a682 |

Both DEP shas match the CG6 handoff exactly (2f4dd7fc / 442d793f prefixes).
Sizes match the handoff byte counts exactly (19,929 / 22,578).

## Programmatic checks (python yaml.safe_load on the YAML body after the
## leading comment header; all four files incl. the original STA-002 record)

- YAML parses clean for all three records.
- DEP-STA-002A: 3 ACs (DEP-STA-002A-AC-01..03), every AC has all 8 schema
  fields; live_proof_route has exactly the 13 TASK-STANDARD-v1 keys;
  production_verified: false; implemented/tested/merged/deployed all false;
  evidence all five keys EVIDENCE-PENDING; THRESHOLD_UNVERIFIED absent.
- DEP-STA-002B: 4 ACs (DEP-STA-002B-AC-01..04), every AC all 8 fields;
  13-key live_proof_route; status: DRAFT; claimable: false;
  production_verified: false; evidence all EVIDENCE-PENDING;
  THRESHOLD_UNVERIFIED absent.
- STA-002 amended: 5 ACs (STA-002-AC-01..05), every AC all 8 fields;
  13-key live_proof_route; production_verified: false; evidence all
  EVIDENCE-PENDING; THRESHOLD_UNVERIFIED absent.

## Coordinator dispositions D-STA-002-01..05 — applied in all three records

- D-01: operative register is the five-item BSR-STA-002-01..05 in the
  amended record's header; the original 11-item register is declared
  SOURCE_NOT_RECOVERABLE and is NOT reconstructed (the two "11-item"
  mentions in the amended file are the D-01/BSR-01 explanations in the
  header comment, not a register). DEP records carry no register.
- D-02: source_board_state: null in all three YAML bodies.
- D-03: recreation_batch: RECREATE-STAFTA-2026-12-05-PHASE-A in all three.
- D-04: original_status: null and original_evidence_summary: null in all
  three.
- D-05: worker_queue: STRATEX in all three.

## Amended vs original STA-002 (YAML-body diff, 47 diff lines)

The ONLY substantive changes are the two disposition applications:
recreation_batch null → RECREATE-STAFTA-2026-12-05-PHASE-A and
worker_queue null → STRATEX. The remaining diff lines are line-wrap
reflows of two unchanged sentences (AC-03 failure_condition,
AC-05 then). No AC, route, sizing (6h/M), claim, scope or evidence
wording changed. The amended record's header states
"DRAFT — AMENDED AWAITING RE-GATE" and "This author amendment is not an
independent gate verdict."

## Source shas cited in the records (read first-hand)

- TASK-STANDARD-v1 sha 7f72ca10… — present in all three records; matches
  the filed §1 inventory.
- Filing-condition checklist sha 38da0132… — present in all three; matches.
- §1 inventory sha 5c309599… — present in both DEP records; matches.
- DEP-STA-002B sizing: 4h/M used with the 3h (ssta3-a) vs 4h (inventory
  §1.5) discrepancy documented explicitly in the header and in
  sizing_rationale; the inventory governs, per the coordinator's
  instruction in the dispositions entry. No silent overwrite.
- DEP-STA-002A sizing: 4h/M, inventory §1.5 + checklist §1 agree.
- dependency_status in both DEP records: files WITH TASK-STA-002 in the
  same filing step, never independently — matches the G1 gate verdict's
  DEP-companion confirmation.

## Variance noted (not a blocker, gate reviewer decides)

- DEP-STA-002A's YAML body carries NO `status:` key (DRAFT / READY: NO
  live only in its comment header) — the same pattern as the original
  STA-002 record. DEP-STA-002B's body DOES carry `status: DRAFT` and
  `claimable: false`. The two DEP records differ in shape on this one
  point; nothing is mis-stated, but the re-gate should note which shape
  the filer must carry into YAML.

## Determination

All three records are VERIFIED as filed: complete, internally consistent,
dispositions applied exactly, no invented register or value, no YAML
insertion claimed. They are DRAFT records awaiting gates — the amended
STA-002 record awaits its fresh Law 8 re-gate (G1, main chat); the DEP
records await their gates as companions. No YAML was edited by this run;
production_verified stays false for all three; production-verified count
unchanged at 6.

## Not done here

- STA-002 re-gate (main chat feeds G1) — not touched.
- FALSE-16 hub posting (rides WATCH658, in flight) — not touched.
- Fleet probe 12 (due ~18:14 IST on the ~30-min cadence after probe 11
  at ~17:44 IST) — not due; not run.
- Bugcrowd #203581 draft send (approval-blocked, deadline 2026-12-07
  10:51 IST) — not sent.
- No owner message (no material event: count 6 unchanged, no sale,
  no logout).
