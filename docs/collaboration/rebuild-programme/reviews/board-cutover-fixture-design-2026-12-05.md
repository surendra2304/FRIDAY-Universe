# Option C — Cutover Fixture Design (BOARD_EXPECTED_RECORDS = 1620)
Source: ChatGPT 5 ("Design validation tasks" conv 6b1268f7), delivered 2026-12-05 ~03:47 IST. HONEST LIMITATION (stated in the design itself): ChatGPT could NOT inspect the five filed Option C artifacts — the design is semantic, NOT a fully fileable implementation contract. The exact record/field schema, complete manifest field list, serialization/hash procedure, validator invocation and fixture location are unresolved, handed off as 14 numbered gaps CFG-01..CFG-14 plus HOUSE_DECISION items. No new record counts or fields were invented; BOARD_EXPECTED_RECORDS stays fixed at 1,620. Next step: supply the filed spec texts to the lane so CFG-01..CFG-14 can be closed (manifest-builder spec + validator-changes spec first), and confirm the HOUSE_DECISION items at execution. The Option C package remains: design + execution plan + manifest-builder spec + validator-changes spec + operator runbook + builder spec; migration itself NOT yet executed.
---

## CUTOVER FIXTURE 1 — Definition and baseline snapshot

Source-fidelity boundary: The five filed Option C artifacts are not available in the source material ChatGPT can currently inspect. This design therefore does not claim their exact field names, commands or file paths. Where a detail must come from a filed spec, it is named as a gap (section 7) or a HOUSE_DECISION instead of being invented.

1. Exact fixture definition
BOARD_EXPECTED_RECORDS is the fixed cutover baseline constant:
BOARD_EXPECTED_RECORDS = 1620
The cutover fixture is a paired, frozen artifact:
1. Baseline board snapshot: a read-only capture of the canonical board at one selected source revision.
2. Baseline manifest: the manifest produced for, and cryptographically bound to, that exact snapshot.
The snapshot and manifest form one fixture identity. Neither is independently replaceable while retaining the fixture identity. The fixture serves the validator-changes spec's cutover-baseline check. It is not the live board, a continually refreshed board export, or a day-to-day copy of the board.

1.1 Position in the cutover flow. The fixture belongs at the baseline-validation stage:
1. Establish the approved source board revision.
2. Produce the read-only snapshot from that revision.
3. Build the manifest for that snapshot.
4. Freeze and approve the fixture.
5. Make the fixture available to the validator.
6. Run the cutover-baseline check against the fixture.
7. Permit cutover to proceed only if that check passes.
8. Continue the remaining cutover steps under the filed Option C execution plan and runbook.
The exact package directory, filename, validator argument or configuration key used to locate the fixture is not recoverable from the available source text. Those exact identifiers must come from the manifest-builder and validator-changes specs.

1.2 Baseline identity. The fixture must have an immutable identity tying together: the snapshot bytes; the manifest bytes; the board source; the board source revision/commit; the record count; the fixture version/identity. The source revision is an execution-time choice unless the filed specs already fix it. Therefore: HOUSE_DECISION — BASELINE_SOURCE_COMMIT: the coordinator must select and record the approved board source commit before producing the snapshot.

2. Baseline board snapshot contents
2.1 Record scope. The baseline represents the board records counted by the canonical board/manifest process at the selected revision — 1,620 records. The fixture must preserve a frozen view of those records. It must not be created by sampling records. The exact rules defining which board objects count as one record — including how the builder treats sharded board sources — are not available in the retrieved Option C source material. Accordingly, the design cannot assert that the snapshot is "every YAML item", "every task ID", or "every active record".
2.2 Record fields. The exact field allowlist for each snapshot record is also unavailable. The snapshot must use the record-field selection already defined by the filed manifest-builder and sharded-mode board-builder specs. The missing exact field list is a blocking specification gap, not an invitation to substitute a convenient field set. Required source ownership for this gap:
- Manifest-builder spec: exact snapshot record shape and fields included in the manifest's record representation.
- Sharded-mode board-builder spec: canonical record enumeration and inclusion rules when the board is sharded.
- Validator-changes spec: which snapshot fields the cutover-baseline validator actually consumes or checks.
2.3 Read-only production procedure. The capture must not mutate the live board. The safe procedure is:
1. Identify the canonical board source and approved source revision.
2. Read the board at that exact revision; do not read a moving working tree and then describe it as a frozen snapshot.
3. Use the filed builder's existing deterministic snapshot-generation procedure.
4. Preserve the complete builder-defined record set and record fields.
5. Derive the count from the produced snapshot using the builder's defined counting logic.
6. Require the derived count to equal 1,620 before a candidate can be approved as the cutover fixture.
7. Generate the manifest from those exact snapshot bytes.
8. Compute the snapshot hash using the canonical serialization and hashing method defined by the manifest-builder spec.
9. Freeze the snapshot and matching manifest together.
This procedure is read-only with respect to the live board. It does not update board records, rewrite the board, or write to the live board. Gap: the exact read command, source file/shard enumeration, serialization/canonicalization method and hash algorithm are unavailable in the retrieved source material.
2.4 Freeze rule. After approval, the baseline is immutable. The cutover-baseline check must compare against the approved fixture's frozen snapshot and manifest, not a fresh read of the live board. A changed snapshot or manifest is a new fixture revision and requires the formal re-baselining procedure.

## CUTOVER FIXTURE 2 — Manifest and count-validation contract

3. Manifest carried by the fixture. The manifest must bind the frozen snapshot to its provenance and its identity. The following is a semantic inventory, not a claim that these are the exact YAML key names in the absent manifest-builder spec.
- Fixture identity — Identifies this specific baseline fixture — Manifest-builder spec; exact key unavailable.
- Fixture version — Distinguishes this immutable fixture revision from a later baseline — Manifest-builder spec; exact key unavailable.
- Board source — Identifies the canonical board source used for capture — Manifest-builder spec; exact key unavailable.
- Board source commit — Identifies the precise board revision captured — Manifest-builder spec; exact key unavailable.
- Snapshot hash — Hash of the exact frozen snapshot bytes under the prescribed serialization — Manifest-builder spec; exact key and algorithm unavailable.
- Record count — Count derived from the snapshot, required to equal 1,620 for this cutover baseline — Manifest-builder/validator specs; exact manifest key unavailable.
- Snapshot identity/reference — Identifies the snapshot paired with the manifest — Manifest-builder spec; exact key unavailable.
3.1 Manifest field completeness. The table above does not assert that these are all manifest fields. The filed manifest-builder spec may define additional required fields. The exact manifest schema must be copied from that spec, covering: every required field and nested field; exact field names and types; required versus optional/null rules; source of each field; snapshot hash calculation and encoding; record-count derivation; fixture identity/version rules; manifest validation and rejection rules. No new field should be introduced just to make this design appear complete.
3.2 Hash binding and consistency. At minimum, the fixture's acceptance process must establish these relationships:
1. The manifest identifies the exact board source revision.
2. The snapshot corresponds to that source revision.
3. The snapshot hash is computed from the exact snapshot used by the validator.
4. The manifest's record count is derived from that snapshot, not typed independently.
5. The fixture identity/version identifies the snapshot and manifest as a pair.
6. The validator checks the frozen fixture rather than obtaining a fresh, moving snapshot from the live board.
The exact key-level assertions and serialization rules must match the manifest-builder and validator-changes specs.

4. Cutover-baseline check: exact pass/fail rules. Two count rules apply in different contexts. They must not be merged into one condition.
4.1 Fixed exact-count rule — cutover only. At cutover, the validator checks the count derived from the approved frozen baseline fixture:
total_records == BOARD_EXPECTED_RECORDS
total_records == 1620
PASS only when: the validator has located the approved fixture; the snapshot/manifest identity and hash checks required by the filed specs pass; the record count is successfully derived from the frozen snapshot; total_records == 1620.
FAIL when: the count is less than 1,620; the count is greater than 1,620; the count cannot be derived; the fixture is missing, mismatched or invalid; the manifest does not bind to the snapshot as required by its schema. Equality is mandatory. A count of 1,621 does not pass because the value is above the baseline. A count of 1,619 does not pass because it is below the baseline. A failed cutover-baseline check blocks cutover. The migration must not proceed, and no partial cutover is permitted.
4.2 Day-to-day rule — normal operation. The ordinary board validator uses the lower-bound rule:
total_records >= BOARD_EXPECTED_RECORDS
total_records >= 1620
PASS when total_records is at least 1,620. FAIL when total_records is below 1,620. This daily rule is not the cutover-baseline rule. A normal board containing more than 1,620 records passes day-to-day validation but would fail the cutover-baseline check.
4.3 Strict separation of the two rules:
- Cutover baseline | total_records == 1620 | 1,619: FAIL | 1,620: PASS | 1,621: FAIL
- Day-to-day validation | total_records >= 1620 | 1,619: FAIL | 1,620: PASS | 1,621: PASS
The fixed equality check must run only in the cutover-baseline context. It must not replace or accidentally apply to day-to-day validation. Gap: the exact validator mode/flag or invocation that distinguishes cutover from day-to-day validation must come from the validator-changes spec.

## CUTOVER FIXTURE 3 — Failure handling, lifecycle and specification gaps

5. Failure handling and re-baselining.
5.1 Operator procedure on failure. When the cutover-baseline check fails:
1. Stop cutover. Do not continue with any partial migration or cutover action.
2. Preserve the failed validator result, snapshot, manifest, hashes and count output.
3. Compare the failed result against the frozen baseline fixture.
4. Investigate the delta: determine whether the mismatch comes from the snapshot, manifest, count derivation or the live board.
5. Do not edit the snapshot or manifest by hand.
6. Do not change BOARD_EXPECTED_RECORDS to make the fixture pass.
7. Do not weaken the exact equality rule to >=.
8. Do not overwrite or delete the previous approved fixture.
9. Resolve the cause under the filed migration procedure.
10. If re-baselining is justified and approved, produce a new fixture through the same read-only capture procedure.
A failure is not permission to normalize the fixture to the current board. The operator must establish the cause before any re-baseline.
5.2 Re-baselining. The fixed cutover baseline is not automatically refreshed when the live board changes. A new baseline must not be created merely because: the current board count differs from 1,620; the cutover check fails; a record was added, removed or moved; a snapshot/manifest mismatch is inconvenient; an operator wants to avoid investigating a delta; the existing fixture is difficult to validate. A re-baseline may be considered only where the programme has explicitly authorized a new baseline and the qualifying conditions are met. HOUSE_DECISION — Re-baseline authorization: the precise approving authority and qualifying reasons for a new baseline must be confirmed from the migration execution plan and operator runbook. HOUSE_DECISION — Re-baseline count: the supplied requirement fixes BOARD_EXPECTED_RECORDS at 1,620. No new expected count is approved by this design. If an authorized programme decision changes the count, that change must be recorded as a new decision, not silently applied.

6. Fixture lifecycle. The lifecycle below separates the required controls from the items that cannot be verified against the available source material.
- Production — Read-only baseline capture and manifest generation — Must use the filed manifest-builder procedure. Exact producer role is a gap.
- Validation — Verify the snapshot, manifest, identity, hash and record count — Validator-changes spec defines the validation contract. Exact entrypoint and fixture lookup are a gap.
- Approval — Approve the frozen fixture before it is eligible for cutover — Exact approver and approval artifact are a gap.
- Storage — Retain snapshot and manifest together as one immutable fixture — Exact directory/path and storage convention are a gap.
- Versioning — New baseline means new fixture identity/version; retain previous fixture — Exact version field and versioning syntax are a gap.
- Cutover use — Validator locates and checks the approved fixture — Exact lookup mechanism and configuration key are a gap.
- Failure — Retain evidence, investigate delta, stop cutover — Operator runbook must supply exact incident/handoff steps.
- Re-baseline — Capture and approve a new fixture through the prescribed procedure — Migration plan/runbook must supply authorization and approval rules.
6.1 Production and approval boundary. Required: the fixture must be generated from the selected board source revision and must not be manually edited after freezing. The actual assignment of producer and approver cannot be stated as a fact from the source material currently available:
- HOUSE_DECISION — FIXTURE_PRODUCER: name the accountable role that runs the manifest-builder and preserves its unmodified outputs.
- HOUSE_DECISION — FIXTURE_APPROVER: name the independent role authorized to approve the snapshot/manifest pair for cutover.
- HOUSE_DECISION — FIXTURE_STORAGE: confirm the exact repository directory or artifact location prescribed by the package.
- HOUSE_DECISION — FIXTURE_VERSIONING: confirm the exact version/identity convention from the manifest-builder schema.
The producer must not be allowed to silently approve its own altered fixture if the filed review process requires independent approval.
6.2 Validator lookup. At cutover, the validator must consume the frozen, approved fixture — not regenerate it from the live board. The validator's fixture lookup must resolve to the exact approved snapshot/manifest pair, and its validation must use that pair. The precise lookup mechanism is a source gap: Does the validator receive a manifest path, a fixture directory, a fixture identity, a version selector, or a configuration key? How is the approved version selected? How does the validator reject an ambiguous or duplicate fixture? Where does the validator obtain the expected snapshot hash? These details belong in the validator-changes spec and the manifest-builder spec. No path, command-line flag, environment key or file name is supplied here.

7. Specification gaps — exact handoff. The following are not safe to fill from the information available. They must be resolved against the filed specs.
- CFG-01 — Exact board source path(s), including sharded source enumeration — Sharded-mode board-builder spec.
- CFG-02 — Exact record inclusion rules that define the 1,620-record set — Sharded-mode board-builder spec and manifest-builder spec.
- CFG-03 — Exact record fields included in the baseline snapshot — Manifest-builder spec.
- CFG-04 — Exact snapshot serialization/canonicalization and SHA-256 input rule — Manifest-builder spec.
- CFG-05 — Complete manifest schema: all fields, types, required/optional rules and nested structures — Manifest-builder spec.
- CFG-06 — Exact manifest keys for fixture identity/version, board source/commit, snapshot hash and record count — Manifest-builder spec.
- CFG-07 — Exact source revision/commit selected for the baseline — Execution-time HOUSE_DECISION, recorded under the migration execution plan.
- CFG-08 — Exact fixture path/storage location and version retention convention — Migration execution plan and operator runbook.
- CFG-09 — Exact cutover-baseline validator invocation and fixture lookup mechanism — Validator-changes spec.
- CFG-10 — Exact failure codes/messages and validator output structure for count/hash/manifest failures — Validator-changes spec.
- CFG-11 — Exact operator response, evidence retention and escalation procedure after failure — Operator runbook.
- CFG-12 — Approval authority and qualifying reasons for re-baselining — Migration execution plan and operator runbook.
- CFG-13 — Exact producer/approver roles and required approval evidence — Operator runbook.
- CFG-14 — Sharded snapshot consistency rule when multiple board shards are read — Sharded-mode board-builder spec.

8. Final fixture contract. The parts established by the supplied requirement are:
BOARD_EXPECTED_RECORDS = 1620
FIXTURE = frozen baseline board snapshot + matching manifest
CUTOVER-BASELINE CHECK: total_records == 1620 (equality only, at cutover)
DAY-TO-DAY CHECK: total_records >= 1620
Disposition: the count behavior, the fixture's paired snapshot/manifest nature, the frozen-baseline requirement, and the failure handling are established; the design is not yet a fully fileable implementation contract because the exact snapshot record/field schema, complete manifest field list, serialization/hash procedure and validator invocation are unresolved (CFG-01–CFG-14 above).
