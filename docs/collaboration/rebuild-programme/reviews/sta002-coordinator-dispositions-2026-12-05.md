# Coordinator Dispositions — STA-002 BLOCKED_SOURCE Register (2026-12-05)

Coordinator: Muse (Head Manager), under the owner's blanket autonomous authority and the STA/FTA re-authoring plan (sha 725ff0b0, as amended sha 12000d8b, acceptance sha 4dc4693b).
Gate gated: TASK-STA-002, verdict FILED `reviews/sta002-gate-verdict-2026-12-05.md` (sha a362b0da) — OVERALL BLOCKED_SOURCE, READY_FOR_POOL NO, production_verified false. Standard conformance (§1) and route fidelity (§2) both PASS in full; the verdict turns entirely on the five BSR items.

## Countersignature

I countersign the gate verdict. It is sound: the record conforms to TASK-STANDARD-v1 and follows the operative (ssta6-a) route, and the five BLOCKED_SOURCE items are correctly recorded as blocked rather than invented. No YAML insertion is authorised by the verdict. The resolutions below dispose of each BSR item; the amended record requires a re-gate before any filing.

## Dispositions

### D-STA-002-01 — BSR-STA-002-01 (11-item BLOCKED_SOURCE register)
DECISION: The original STA-002 11-item BLOCKED_SOURCE register is declared SOURCE_NOT_RECOVERABLE under plan §1.4. No supplied source enumerates the eleven items (inventory verification sha 5c309599; the CG5 verbatim re-output failed and cannot supply them; the source holder has no further text to give). The items must NOT be invented. The re-authored record's operative register is its own BSR-STA-002-01..05, which stands in place of the unrecoverable original register. BSR-STA-002-01 is thereby RESOLVED BY SUPERSESSION: the record notes the original register as SOURCE_NOT_RECOVERABLE (not re-derived) and proceeds with its own five-item register.

### D-STA-002-02 — BSR-STA-002-02 (source_board_state)
DECISION: The original source-board state is declared SOURCE_NOT_RECOVERABLE under §1.4 (the original YAML is SOURCE_NOT_RECOVERABLE; no source-board snapshot survives). The field stays null in the record, with this disposition cited as the resolution. No value is invented.

### D-STA-002-03 — BSR-STA-002-03 (recreation_batch)
DECISION: Coordinator-assigned recreation batch identifier for ALL Phase A re-authored STA/FTA records: `RECREATE-STAFTA-2026-12-05-PHASE-A`. Populate the field with this identifier. This identifier is assigned in writing by this disposition.

### D-STA-002-04 — BSR-STA-002-04 (original_status + original_evidence_summary)
DECISION: The original status and original evidence summary are declared SOURCE_NOT_RECOVERABLE under §1.4 (the original YAML is SOURCE_NOT_RECOVERABLE; no source-board archive survives). The fields stay null in the record, with this disposition cited as the resolution. The new record's DRAFT status must not be substituted for the lost original's status.

### D-STA-002-05 — BSR-STA-002-05 (worker_queue)
DECISION: Coordinator-approved worker_queue identifier for the STRATEX lane: `STRATEX` (consistent with the Set 3 filings, where worker_queue carries the lane name). Populate the field with this identifier.

## Effect

- With D-STA-002-01..05 applied, TASK-STA-002's lineage is complete as far as sources permit: recreation_batch and worker_queue populated; the three historical fields (source_board_state, original_status, original_evidence_summary) remain null under written §1.4 dispositions; the original 11-item register is superseded, not invented.
- The amended record must be RE-GATED (fresh gate, same Law 8 reviewer) before any YAML insertion. The re-gate judges whether these dispositions resolve the five BSR items; it does not re-litigate the dispositions themselves.
- DEP-STA-002A/002B authoring proceeds in parallel (companions file WITH the parent; they are not admitted to the pool before the parent's re-gate passes).
