VALIDATOR CHUNK 1
Functional Specification
scripts/validate_collaboration.py
Option C Sharded Storage Support

Specification status: Implementation-ready
Baseline: 1,620 records
Manifest schema: work-board-index, schema version 2
Default production mode: legacy
New supported mode: sharded

1. Purpose and scope

scripts/validate_collaboration.py must be extended to validate WORK_BOARD.yaml in two storage modes:

legacy
sharded

The extension must preserve the current behaviour in legacy mode and add a complete, independently auditable validation path for the sharded representation defined by the Option C execution plan and the manifest-builder specification.

The validator is not responsible for:

Building the manifest.
Generating shard files.
Moving evidence.
Performing the production cutover.
Activating the bridge mode.

It is responsible for proving that a sharded board is structurally complete, cryptographically consistent with its manifest and index, and compliant with the existing collaboration rules.

The validator must be read-only in both modes.

1.1 Reference definitions

The sharded representation is defined by:

Root manifest: WORK_BOARD.yaml after cutover, or board/staging/WORK_BOARD.manifest.yaml during staging
Record index: board/indexes/records.jsonl
Shards: board/shards/shard-NNNN.yaml
Evidence: board/evidence/<record-id>/...
Canonical record serialization: Canonical YAML v1
Record hash: SHA-256 of Canonical YAML v1

1.2 Current baseline

The current accepted board contains 1,620 records.
The latest base64 transfer payload is approximately 4,193,984 characters against a ceiling of approximately 4,193,996 characters.
That leaves approximately 12 characters of headroom.

The validator must not make the situation worse by requiring the whole board to be loaded into a single transfer payload in sharded mode.

2. Mode selection and defaults
2.1 Environment variables

The validator must read two environment variables.

Variable | Purpose
BOARD_STORAGE_MODE | Selects legacy or sharded validation
BOARD_MANIFEST_PATH | Selects the sharded-mode manifest file

2.2 BOARD_STORAGE_MODE

Accepted values:

legacy
sharded

Default behaviour:

If BOARD_STORAGE_MODE is absent or empty, the validator must behave exactly as legacy.

If BOARD_STORAGE_MODE is set to legacy, it must behave exactly as legacy.

If BOARD_STORAGE_MODE is set to sharded, it must perform the complete sharded validation defined in Sections 5–8.

Invalid values:

SHARDED
Legacy
prod
anything else

must be rejected as a configuration error. The validator must never silently treat an invalid mode as legacy or sharded.
Mode comparison is case-sensitive.

The production default remains legacy until the coordinator authorizes the cutover. No script or deployment change in the validator PR may change the default to sharded.

2.3 BOARD_MANIFEST_PATH

Purpose:

BOARD_MANIFEST_PATH selects the root manifest used when BOARD_STORAGE_MODE=sharded.

Default:

WORK_BOARD.yaml

Staging override:

board/staging/WORK_BOARD.manifest.yaml

At cutover, the production manifest becomes WORK_BOARD.yaml. Until then, staging validation uses the board/staging path.

Path safety requirements:

The manifest path must be relative to the repository root.
It must not contain .. path traversal.
It must not resolve to a path outside the repository.
It must not be a symlink to a file outside the repository.
It must point to a regular file.
A missing or unreadable manifest must produce a manifest error, not a fallback to legacy mode.

BOARD_MANIFEST_PATH is ignored in legacy mode.
It must not change legacy behaviour.

2.4 Invalid-mode behaviour

If the validator receives an unsupported BOARD_STORAGE_MODE value, it must:

Emit one structured failure line on standard error.
Name the invalid value.
List the accepted values.
Exit with the configuration error code.
Perform no validation.
Never fall back to legacy validation.
Never fall back to sharded validation.

A missing value must be interpreted as legacy, not as an error and not as an implicit sharded-mode selection.

3. CI configuration and mode pinning

CI must explicitly pin each mode. It must never rely on a default or an implicit environment state.

3.1 Legacy validation job

Environment:

BOARD_STORAGE_MODE=legacy

Manifest path:

Not required

Expected behaviour:

Read WORK_BOARD.yaml.
Apply all existing collaboration checks.
Return the same results as the current validator.

3.2 Sharded validation job

Environment:

BOARD_STORAGE_MODE=sharded
BOARD_MANIFEST_PATH=board/staging/WORK_BOARD.manifest.yaml

After cutover, the production job changes to:

BOARD_MANIFEST_PATH=WORK_BOARD.yaml

Expected behaviour:

Perform the complete sharded validation defined in Sections 5–8.
Return success only if every structural, integrity, evidence and collaboration check passes.

3.3 CI job requirements

Both jobs are mandatory.
A pass in legacy mode cannot substitute for a pass in sharded mode.
A pass in sharded mode cannot substitute for a pass in legacy mode.
CI must run both jobs on every PR that changes:

scripts/validate_collaboration.py
WORK_BOARD.yaml
board/staging/WORK_BOARD.manifest.yaml
board/indexes/records.jsonl
any file under board/shards/
any file under board/evidence/

The validator must not interpret a missing BOARD_STORAGE_MODE as an implicit sharded-mode selection.
A sharded-mode job must fail explicitly if BOARD_MANIFEST_PATH is not set or the specified file does not exist.


VALIDATOR CHUNK 2
4. Fixed constants and validation order
4.1 Fixed limits

The validator must use exactly these values.

Constant | Exact value
Baseline records | 1,620
Manifest maximum bytes | 262,144
Shard maximum bytes | 524,288
Initial ordinal range | 180 records
Initial shard ranges | 9
Record hash | SHA-256 of Canonical YAML v1
Index format | UTF-8 JSONL
Manifest format | work-board-index
Manifest schema version | 2
Normal bridge operation raw limit | 1 MiB (1,048,576 bytes)

These limits are hard requirements.
An oversized manifest or shard is a validation failure, not a warning.

4.2 Validation order

Sharded validation must run in this exact order:

Manifest first.
Index second.
Shards third.
Record identity and canonical hashes fourth.
Evidence fifth.
Collaboration rules last.

The order matters: the validator must not apply collaboration rules to a board whose manifest, index or shard integrity has not been established.
Collaboration checks require the record set to be structurally valid first.

5. Sharded-mode check list — execution order
Stage 1 — Root manifest existence and parse

The validator must resolve BOARD_MANIFEST_PATH relative to the repository root.
It must reject:

A missing manifest file.
A directory instead of a file.
A path containing .. traversal.
A symlink resolving outside the repository.
An unreadable file.
A manifest larger than 262,144 bytes.

For a manifest exceeding the limit, emit MANIFEST_SIZE_EXCEEDED and stop.

The validator must then:

Parse exactly one YAML document.
Reject duplicate mapping keys.
Reject multiple YAML documents.
Reject a non-mapping root.
Reject unsupported YAML tags.
Reject recursive aliases.

The root manifest must be a YAML mapping with exactly these nine fields:

format
schema_version
generation
source_commit
source_legacy_sha256
total_records
record_order
record_index
shards

Stage 2 — Root manifest schema and provenance

The validator must enforce:

format must be exactly work-board-index.
schema_version must be an integer exactly equal to 2.
generation must be a positive integer.
source_commit must be a full Git object ID.
source_legacy_sha256 must be 64 lowercase hexadecimal characters.
total_records must be an integer exactly equal to 1,620.
record_order must be exactly original_legacy_order.
record_index must be a mapping with exactly these three fields: path, bytes, sha256.
record_index.path must be exactly board/indexes/records.jsonl.
record_index.bytes must be a non-negative integer.
record_index.sha256 must be 64 lowercase hexadecimal characters.
shards must be a non-empty sequence.
Each shard entry must contain exactly these seven fields: id, path, first_ordinal, last_ordinal, records, bytes, sha256.
Shard IDs must be unique.
Shard paths must be unique.
Shard paths must be repository-relative.
Shard paths must not contain .. traversal.
Shard paths must not resolve outside the repository.
Shard records must equal last_ordinal - first_ordinal + 1.
Shard first_ordinal values must be strictly increasing.
Shard ranges must not overlap.
Shard byte values must be non-negative integers.
Shard sha256 values must be 64 lowercase hexadecimal characters.

Unknown manifest fields must be rejected.
Missing manifest fields must be rejected.
A manifest schema version other than 2 must be rejected with MANIFEST_VERSION_UNSUPPORTED.

The manifest must also satisfy:

manifest_bytes <= 262144

Stage 3 — Record index validation

The validator must resolve board/indexes/records.jsonl relative to the repository root.
It must verify:

The file exists.
The file is a regular file.
The file is readable.
The raw file checksum matches manifest.record_index.sha256.
The raw file byte count matches manifest.record_index.bytes.

Then parse the index as UTF-8 JSONL.

Each line must be a valid JSON object.
Each object must contain exactly these five fields, in this order:

ordinal
record_id
shard_id
record_sha256
record_bytes

The validator must reject:

A missing index file.
An empty index file.
A non-UTF-8 index file.
A UTF-8 BOM.
A blank line.
A line that is not valid JSON.
A duplicate JSON key within a line.
An object with missing fields.
An object with extra fields.
An object with fields in the wrong order.
A non-integer ordinal.
A non-string record_id.
A non-string shard_id.
A record_sha256 that is not 64 lowercase hexadecimal characters.
A record_bytes that is not a positive integer.
A Boolean value used as an integer.

The file must end with exactly one LF and contain no blank lines or trailing spaces.

Then enforce:

index_entry_count == 1620

index_entry_count == manifest.total_records

sorted(index.ordinals) == [1, 2, ..., 1620]

Every index record_id must be unique.
Every index shard_id must match exactly one shard entry in the manifest.
Every index record_sha256 must be a valid lowercase SHA-256 string.
Every index record_bytes must be a positive integer.

If the index contains fewer or more than 1,620 entries, emit INDEX_COUNT_MISMATCH.
If the index is missing an entry for any ordinal, emit INDEX_ENTRY_MISSING.
If the index contains a duplicate record_id, emit DUPLICATE_RECORD_ID.

The index is version 2.
It supports one index path.
It does not support index partitions in this version.
The index must also fit within the normal bridge operation raw limit of 1 MiB.


VALIDATOR CHUNK 3
Stage 4 — Global record identity and ordinal continuity

The validator must establish:

index_count = 1620
manifest.total_records = 1620
unique_index_record_ids = 1620
minimum_ordinal = 1
maximum_ordinal = 1620

It must also establish:

legacy_ID_set is not available in sharded mode, so the index itself is the authoritative identity set for this check.

Every record_id must appear exactly once in the index.
Every ordinal from 1 through 1,620 must appear exactly once.
There must be no gaps.
There must be no duplicates.
There must be no reordering.
There must be no unknown shard assignment.

If any record is missing, emit INDEX_ENTRY_MISSING.
If any record is duplicated, emit DUPLICATE_RECORD_ID.
If any ordinal range has a gap, emit ORDINAL_GAP.
If any ordinal range overlaps, emit ORDINAL_OVERLAP.

Stage 5 — Per-shard validation and record integrity

For each shard entry in manifest order, the validator must:

Resolve the shard path relative to the repository root.
Reject .. traversal.
Reject symlinks resolving outside the repository.
Confirm the file exists.
Confirm it is a regular file.
Confirm it is readable.
Measure its actual raw byte count.
Compare the measured bytes with the manifest entry bytes.
Calculate SHA-256 over the entire physical file bytes.
Compare the calculated hash with the manifest entry sha256.
Enforce shard_bytes <= 524288.
Parse exactly one YAML document.
Reject duplicate mapping keys.
Reject multiple YAML documents.
Reject a non-mapping root.
Reject unsupported YAML tags.
Reject recursive aliases.

Each shard file must have exactly these six root fields, in this order:

format
schema_version
shard_id
first_ordinal
last_ordinal
records

The validator must enforce:

format must be exactly work-board-shard.
schema_version must be an integer exactly equal to 2.
shard_id must equal the manifest entry id.
first_ordinal must equal the manifest entry first_ordinal.
last_ordinal must equal the manifest entry last_ordinal.
records must be a sequence.
len(records) must equal the manifest entry records.
last_ordinal - first_ordinal + 1 must equal len(records).

For every record:

record_id must match between the index and the shard.
record_sha256 must equal SHA256(CanonicalYAMLv1(shard_record)).
record_bytes must equal len(CanonicalYAMLv1(shard_record)).

The ordered records in all shards must preserve the original legacy ordering.
Range continuity must hold:

shard N+1 first_ordinal = shard N last_ordinal + 1, from ordinal 1 through ordinal 1,620.

The validator must process one shard at a time.
It must not load all shards into memory simultaneously.
It must release each shard's complete record contents before loading the next shard, retaining only IDs, ordinals, shard assignments, hashes and required relationship metadata.

6. Record-to-shard integrity and canonical hash

This section is the central integrity proof.
It must establish that every record in the index is present exactly once in exactly one shard, and that its canonical hash matches.

For every record, the validator must establish:

index.record_id == shard.record_id
index.record_sha256 == SHA256(CanonicalYAMLv1(shard_record))
index.record_bytes == len(CanonicalYAMLv1(shard_record))

It must also establish:

index_record_count = 1620
sharded_actual_record_count = 1620
sum(shard.records) = 1620
unique_index_ids = 1620
unique_sharded_ids = 1620
ordered_index_ids == ordered_sharded_ids

A record may appear in exactly one shard.
A record may not appear in zero shards.
A record may not appear in multiple shards.
A record may not be present in the index but absent from its assigned shard.
A record may not be present in a shard but absent from the index.

The validator must compare all 1,620 records.
It must not sample records.
It must not stop after the first hash mismatch.
It must collect all hash mismatches deterministically, in ordinal order, and report them all.
A single hash mismatch is a validation failure.

Canonical YAML v1 is the same algorithm defined in the manifest-builder specification.
The validator must use the identical canonicalization implementation, including:

UTF-8 encoding.
LF line endings only.
Exactly one final newline.
Lexicographical Unicode code-point key order.
Two-space block indentation.
No line wrapping.
No document markers.
No trailing spaces.
No BOM.
No comments in the hashed representation.
Aliases expanded.
Unknown tags rejected.
Non-string keys rejected.
Duplicate keys rejected.

7. Evidence validation in sharded mode

Evidence validation must run after record integrity is established.
Existing collaboration evidence rules continue to apply unchanged.
The sharded validator adds explicit evidence-file integrity checks.

For each record, the validator must validate its evidence_refs list.
Each evidence reference must contain exactly these five fields:

path
type
sha256
bytes
description

The validator must enforce:

path must be a repository-relative path.
path must not contain .. traversal.
path must not resolve outside the repository.
path must not be an external URL.
type must be a non-empty string.
sha256 must be 64 lowercase hexadecimal characters.
bytes must be a non-negative integer.
description must be a string.

For each evidence reference, the validator must:

Confirm the referenced file exists.
Confirm it is a regular file.
Confirm it is readable.
Measure its actual byte count.
Compare the measured bytes with the reference bytes.
Calculate SHA-256 over the file bytes.
Compare the calculated hash with the reference sha256.

The validator must report evidence failures independently for each owning record_id.
A missing evidence file must produce EVIDENCE_FILE_MISSING.
An incorrect evidence checksum must produce EVIDENCE_CHECKSUM_MISMATCH.
An incorrect evidence byte count must produce EVIDENCE_SIZE_MISMATCH.

The validator must not replace missing evidence with empty values or treat an inaccessible file as optional.
Evidence is part of the record's integrity proof.
A record with missing evidence cannot pass validation.

Evidence files must be validated one at a time using bounded streaming.
The validator must not load all evidence files into memory simultaneously.

8. Existing collaboration rules applied unchanged

The same logical validation rules apply to all 1,620 records, regardless of storage mode.
The validator must continue to enforce:


VALIDATOR CHUNK 4
Permitted states

draft
in-progress
waiting
review
blocked
ready
done
cancelled
failed

The permitted state list is illustrative. The validator must use the existing permitted-state set defined by the current collaboration rules. It must not add, remove or rename a state.

State transitions

The validator must enforce the existing allowed state-transition rules.
A state change that is invalid in legacy mode must also be invalid in sharded mode.
A state change that is valid in legacy mode must also be valid in sharded mode.

Owners

Each record must have a valid owner when the existing rules require one.
The owner must belong to the existing permitted-owner set.
An invalid owner must fail validation in both modes.
A missing owner, where required, must fail validation in both modes.

Evidence keys

Existing evidence keys must continue to be validated.
The validator must enforce the existing required and permitted evidence-key rules.
It must not accept a new evidence key in sharded mode that would be rejected in legacy mode.
It must not reject an existing evidence key in sharded mode that would be accepted in legacy mode.

Required fields

Each record must contain all fields required by the existing collaboration rules.
A missing required field must fail validation in both modes.

Field types

Each record field must have the type required by the existing collaboration rules.
A field with the wrong type must fail validation in both modes.

Cross-field requirements

Existing cross-field requirements must continue to apply.
A record that violates a cross-field rule in legacy mode must also violate it in sharded mode.

Task and record relationships

Existing record-to-record relationship rules must continue to apply.
A relationship that is invalid in legacy mode must also be invalid in sharded mode.
A relationship that is valid in legacy mode must also be valid in sharded mode.

Uniqueness

Existing uniqueness rules must continue to apply.
A duplicate that is invalid in legacy mode must also be invalid in sharded mode.

Business checks

Existing business checks must continue to apply.
The validator must not introduce new business checks in sharded mode.
The validator must not relax existing business checks in sharded mode.

The validator must report collaboration-rule violations independently of structural problems.
A record that fails a collaboration rule must be reported as a collaboration-rule failure, not as a structural failure.
Conversely, a record that passes all collaboration rules but fails a structural check must be reported as a structural failure.
Sharded mode must not make existing rules stricter or weaker.
A sharded board cannot pass validation merely because its manifest and index are internally consistent if its records violate existing collaboration rules.

9. Legacy-mode guarantee — byte-for-byte identical behaviour

Legacy mode is the rollback implementation.
It must remain byte-for-byte identical to the current validator's behaviour.

9.1 Legacy behaviour preserved

In legacy mode, the validator must:

Read WORK_BOARD.yaml using the existing legacy parser.
Apply the existing schema checks.
Apply the existing collaboration rules.
Apply the existing state, owner and evidence-key checks.
Apply the existing relationship checks.
Apply the existing business checks.
Return the same validation results for the same board.
Return the same exit codes for the same failures.
Return the same error messages for the same failures.
Return the same output format for the same results.

9.2 What must not change in legacy mode

The migration must not:

Change the legacy YAML parser.
Change the legacy record ordering.
Change the legacy record structure.
Change the legacy validation order.
Change the legacy error codes.
Change the legacy error messages.
Change the legacy output format.
Change the legacy exit codes.
Make legacy validation stricter.
Make legacy validation weaker.
Require a manifest in legacy mode.
Require an index in legacy mode.
Require shard files in legacy mode.
Require evidence references in legacy mode.
Require BOARD_MANIFEST_PATH in legacy mode.

9.3 Legacy-mode isolation

Legacy mode must not read:

board/staging/WORK_BOARD.manifest.yaml
board/indexes/records.jsonl
any file under board/shards/
any file under board/evidence/

A corrupt or missing sharded artifact must not change a legacy-mode result.
The validator must prove this with the isolation test in Section 13.

9.4 Rollback command

To roll back to legacy validation, run:

Bash
BOARD_STORAGE_MODE=legacy python scripts/validate_collaboration.py

No other configuration change is required.
The legacy reader and legacy validation functions must remain in the codebase.
They must not be deleted or replaced by sharded-mode code.

10. What the validator must NEVER do in sharded mode

The validator must never reconstruct the entire board into one large YAML payload.
It must never concatenate every shard into one YAML string.
It must never create a temporary monolithic board file as an intermediate artifact.
It must never base64-encode the complete board.
It must never load all shard records into one global record list.
It must never send the entire board through the bridge.
It must never load all evidence files simultaneously.
It must never return the full board as one validation response.
It must never silently skip an oversized record or shard.
It must never silently truncate any record, shard or evidence file.
It must never fall back to legacy mode when sharded mode was explicitly requested.
It must never treat a missing shard, index entry or evidence file as optional.
It must never use the legacy monolithic reader to validate a sharded board.

Instead, the validator must:

Load the compact manifest.
Load the index as lightweight lookup metadata.
Process one shard at a time.
Release each shard's complete record contents before loading the next shard.
Stream-hash evidence files with bounded buffers.
Retain only IDs, ordinals, shard assignments, hashes and required relationship metadata.
Never retain the complete contents of all 1,620 records simultaneously.

The validator must respect the storage limits at all times:

Manifest: ≤ 262,144 bytes
Shard: ≤ 524,288 bytes
Normal bridge operation: ≤ 1 MiB raw

The reason is the migration's purpose: the latest accepted board has approximately 12 base64 characters of headroom against a ceiling of approximately 4,193,996 characters.
A validator that loads the whole board into one payload would recreate the exact problem the migration exists to solve.

11. Failure output format

Sharded-mode failures must be reported as JSON Lines on standard error.
Each failed check must produce exactly one JSON object on one line.
Each line must name:

mode
file
rule
message

And, where applicable:

record_id
shard_id
ordinal

The file must be a repository-relative path.
The output must use compact JSON, one object per line, with no indentation.
The output must be UTF-8.
Each line must end with LF.
No stack traces may be printed for expected validation failures.

11.1 Failure-line examples

JSON
{"mode":"sharded","file":"board/shards/shard-0001.yaml","rule":"SHARD_CHECKSUM_MISMATCH","message":"Actual SHA-256 does not match the manifest entry.","shard_id":"shard-0001"}

JSON
{"mode":"sharded","file":"board/shards/shard-0001.yaml","rule":"RECORD_HASH_MISMATCH","message":"Canonical YAML v1 record hash does not match the index.","record_id":"RECORD-001","ordinal":1,"shard_id":"shard-0001"}

JSON
{"mode":"sharded","file":"board/evidence/RECORD-001/execution-log.md","rule":"EVIDENCE_FILE_MISSING","message":"Referenced evidence file does not exist.","record_id":"RECORD-001"}

The rule identifiers are stable.
They must not be constructed dynamically from error text.
The message must be deterministic.
The same failure must always produce the same rule and message.

Rule identifiers

The validator must use these stable rule identifiers.

Rule | Meaning
INVALID_STORAGE_MODE | BOARD_STORAGE_MODE is not legacy or sharded
MANIFEST_FILE_MISSING | Manifest file does not exist
MANIFEST_PARSE_FAILED | Manifest YAML cannot be parsed
MANIFEST_SCHEMA_INVALID | Manifest field set or field type is invalid
MANIFEST_VERSION_UNSUPPORTED | Manifest schema version is not 2
MANIFEST_SIZE_EXCEEDED | Manifest exceeds 262,144 bytes
MANIFEST_RECORD_COUNT_INVALID | total_records is not 1,620
INDEX_FILE_MISSING | Index file does not exist
INDEX_PARSE_FAILED | Index JSONL cannot be parsed
INDEX_SCHEMA_INVALID | Index field set or field type is invalid
INDEX_COUNT_MISMATCH | Index count does not equal manifest.total_records
INDEX_ENTRY_MISSING | Index is missing an entry for an ordinal
INDEX_CHECKSUM_MISMATCH | Index raw checksum does not match manifest
DUPLICATE_RECORD_ID | Same record_id appears more than once
SHARD_FILE_MISSING | Manifest references a shard that does not exist
SHARD_PARSE_FAILED | Shard YAML cannot be parsed
SHARD_SCHEMA_INVALID | Shard field set or field type is invalid
SHARD_SIZE_EXCEEDED | Shard exceeds 524,288 bytes
SHARD_CHECKSUM_MISMATCH | Shard SHA-256 does not match manifest
SHARD_RANGE_OVERLAP | Two shard ranges overlap
ORDINAL_GAP | Ordinal sequence has a gap
ORDINAL_OVERLAP | Ordinal sequence has an overlap
RECORD_HASH_MISMATCH | Canonical record hash does not match index
RECORD_NOT_IN_SHARD | Index record is absent from its assigned shard
RECORD_NOT_IN_INDEX | Shard record is absent from the index
EVIDENCE_FILE_MISSING | Referenced evidence file does not exist
EVIDENCE_CHECKSUM_MISMATCH | Evidence SHA-256 does not match reference
EVIDENCE_SIZE_MISMATCH | Evidence byte count does not match reference
COLLABORATION_RULE_FAILED | Existing collaboration rule violated

11.2 Error-output rules

A failed check must never be reported as a success.
A successful validation must not produce an empty error object.
A successful validation must not produce a success line alongside an error.
The human-readable success line must not appear when any check has failed.
The validator must collect all failures within a stage before moving to the next stage, where possible.
It must not stop after the first failure within a stage, except where the failure makes further checks in that stage impossible.
For example, a missing shard file prevents record checks for that shard, but must not prevent checks for other shards.


VALIDATOR CHUNK 5
12. Exit codes

The validator must use the following fixed exit codes for sharded mode.

Exit code | Meaning
0 | All checks passed
1 | Unexpected internal error
2 | Invalid configuration or mode selection
3 | Manifest parsing, schema, provenance or size failure
4 | Index parsing, schema, checksum or size failure
5 | Shard path, existence, schema, size, checksum or boundary failure
6 | Record count, uniqueness, assignment, ordinal or hash failure
7 | Evidence reference, file, size or checksum failure
8 | Existing collaboration-rule failure

Legacy mode must preserve its pre-migration exit codes exactly.
The sharded-mode exit codes above apply only when BOARD_STORAGE_MODE=sharded.

12.1 Exit-code precedence

Where multiple failures occur in different stages, the first failed stage determines the primary exit code.
The final summary must include the earliest failing stage and the first failing record or artifact identifier.
Where multiple failures occur within the same stage, the validator must report all of them deterministically, in ordinal order where applicable.
The exit code must reflect the stage of the first failure, not the last failure.

12.2 Success output

On success, the validator must write one compact JSON object to standard output.

JSON
{"status":"PASS","mode":"sharded","manifest":"board/staging/WORK_BOARD.manifest.yaml","records":1620,"index_records":1620,"shard_records":1620,"matched_record_hashes":1620,"missing_records":0,"duplicate_records":0,"failed_checks":0}

The success output must not claim that all 1,620 hashes matched unless every record was actually checked.
The success output must reflect the actual manifest path used.
The success output must reflect the actual record counts measured.

13. CI test matrix — both modes × the 10 failure cases

The CI test matrix must prove that each failure is detected in sharded mode and does not affect legacy mode.
Each case must be executed in both modes.
The legacy result must be PASS with exit code 0 in every case, because the legacy board is untouched by the sharded-mode fixture mutation.

13.1 Fixture isolation rule

The fixture starts from a valid 1,620-record legacy board and a valid sharded representation.
Only the artifact under test is mutated, and where required, dependent checksums are recomputed so that the failure under test is isolated.
The legacy board remains untouched, so sharded mode must reject the corrupted artifact while legacy mode passes it.
This proves the sharded validation is isolated and that legacy mode remains an independent rollback path.

Case 8 has two variants, so the full matrix uses 21 executions: 10 legacy executions and 11 sharded executions.

13.2 The 10 failure cases

Case 1 — Missing shard

Fixture: Delete board/shards/shard-0001.yaml from the sharded fixture. Do not modify the manifest.
Expected failure line:
JSON
{"mode":"sharded","file":"board/shards/shard-0001.yaml","rule":"SHARD_FILE_MISSING","message":"Manifest references a shard file that does not exist.","shard_id":"shard-0001"}
Exit code: 5
Legacy result: PASS / 0

Case 2 — Incorrect shard checksum

Fixture: Modify one byte in board/shards/shard-0001.yaml without updating the manifest checksum.
Expected failure line:
JSON
{"mode":"sharded","file":"board/shards/shard-0001.yaml","rule":"SHARD_CHECKSUM_MISMATCH","message":"Actual SHA-256 does not match the manifest entry.","shard_id":"shard-0001"}
Exit code: 5
Legacy result: PASS / 0

Case 3 — Duplicate record ID

Fixture: Duplicate one record_id in board/indexes/records.jsonl and recompute the index checksum in the manifest so that only the duplicate is under test.
Expected failure line:
JSON
{"mode":"sharded","file":"board/indexes/records.jsonl","rule":"DUPLICATE_RECORD_ID","message":"The same record ID occurs more than once in the global index.","record_id":"RECORD-001"}
Exit code: 6
Legacy result: PASS / 0

Case 4 — Missing index entry

Fixture: Remove one entry from board/indexes/records.jsonl and recompute the index checksum in the manifest so that only the missing entry is under test.
Expected failure line:
JSON
{"mode":"sharded","file":"board/indexes/records.jsonl","rule":"INDEX_COUNT_MISMATCH","message":"Index contains fewer entries than manifest.total_records."}
Exit code: 4
Legacy result: PASS / 0

Case 5 — Overlapping ordinal ranges

Fixture: Change shard-0002 first_ordinal in the manifest to overlap shard-0001, and recompute the manifest so that only the overlap is under test.
Expected failure line:
JSON
{"mode":"sharded","file":"board/staging/WORK_BOARD.manifest.yaml","rule":"SHARD_RANGE_OVERLAP","message":"Two or more shard ordinal ranges overlap.","shard_id":"shard-0002"}
Exit code: 5
Legacy result: PASS / 0

Case 6 — Oversized shard

Fixture: Add records to board/shards/shard-0001.yaml until its actual byte size is 524,289 bytes, and update the manifest bytes and checksum so that only the size limit is under test.
Expected failure line:
JSON
{"mode":"sharded","file":"board/shards/shard-0001.yaml","rule":"SHARD_SIZE_EXCEEDED","message":"Shard exceeds the maximum allowed size of 524288 bytes.","shard_id":"shard-0001"}
Exit code: 5
Legacy result: PASS / 0

Case 7 — Oversized manifest

Fixture: Add a large comment or extra field to board/staging/WORK_BOARD.manifest.yaml until its actual byte size is 262,145 bytes.
Expected failure line:
JSON
{"mode":"sharded","file":"board/staging/WORK_BOARD.manifest.yaml","rule":"MANIFEST_SIZE_EXCEEDED","message":"Manifest exceeds the maximum allowed size of 262144 bytes."}
Exit code: 3
Legacy result: PASS / 0

Case 8 — Evidence integrity failure

Variant A — Missing evidence file

Fixture: Delete board/evidence/RECORD-001/execution-log.md from the sharded fixture.
Expected failure line:
JSON
{"mode":"sharded","file":"board/evidence/RECORD-001/execution-log.md","rule":"EVIDENCE_FILE_MISSING","message":"Referenced evidence file does not exist.","record_id":"RECORD-001"}
Exit code: 7
Legacy result: PASS / 0

Variant B — Incorrect evidence checksum

Fixture: Modify one byte in board/evidence/RECORD-001/execution-log.md without updating its evidence reference checksum.
Expected failure line:
JSON
{"mode":"sharded","file":"board/evidence/RECORD-001/execution-log.md","rule":"EVIDENCE_CHECKSUM_MISMATCH","message":"Actual SHA-256 does not match the evidence reference.","record_id":"RECORD-001"}
Exit code: 7
Legacy result: PASS / 0

Case 9 — Unsupported manifest schema

Fixture: Change schema_version in board/staging/WORK_BOARD.manifest.yaml from 2 to 3.
Expected failure line:
JSON
{"mode":"sharded","file":"board/staging/WORK_BOARD.manifest.yaml","rule":"MANIFEST_VERSION_UNSUPPORTED","message":"Only manifest schema version 2 is supported."}
Exit code: 3
Legacy result: PASS / 0

Case 10 — Record-count mismatch

Fixture: Change total_records in board/staging/WORK_BOARD.manifest.yaml from 1620 to 1619.
Expected failure line:
JSON
{"mode":"sharded","file":"board/staging/WORK_BOARD.manifest.yaml","rule":"MANIFEST_RECORD_COUNT_INVALID","message":"Baseline total_records must equal 1620; received 1619."}
Exit code: 3
Legacy result: PASS / 0

13.3 Combined matrix

Case | Sharded result | Sharded exit | Legacy result | Legacy exit
1 Missing shard | SHARD_FILE_MISSING | 5 | PASS | 0
2 Incorrect shard checksum | SHARD_CHECKSUM_MISMATCH | 5 | PASS | 0
3 Duplicate record ID | DUPLICATE_RECORD_ID | 6 | PASS | 0
4 Missing index entry | INDEX_COUNT_MISMATCH | 4 | PASS | 0
5 Overlapping ordinal ranges | SHARD_RANGE_OVERLAP | 5 | PASS | 0
6 Oversized shard | SHARD_SIZE_EXCEEDED | 5 | PASS | 0
7 Oversized manifest | MANIFEST_SIZE_EXCEEDED | 3 | PASS | 0
8A Missing evidence file | EVIDENCE_FILE_MISSING | 7 | PASS | 0
8B Incorrect evidence checksum | EVIDENCE_CHECKSUM_MISMATCH | 7 | PASS | 0
9 Unsupported manifest schema | MANIFEST_VERSION_UNSUPPORTED | 3 | PASS | 0
10 Record-count mismatch | MANIFEST_RECORD_COUNT_INVALID | 3 | PASS | 0

13.4 Additional passing tests

The CI matrix must also include passing tests for:

A valid 1,620-record legacy board.
A valid sharded board with nine 180-record ranges.
A valid sharded board with additional shard splits produced by the byte-based algorithm.
Valid external evidence references.
Historical record retrieval.
All existing permitted states.
All existing permitted owners.
All existing permitted evidence keys.
Valid cross-record references.
An identical invalid collaboration record, run in both modes, failing equivalently in both.
A corrupt or missing sharded artifact with legacy mode selected, proving legacy isolation.
A staging manifest override using BOARD_MANIFEST_PATH=board/staging/WORK_BOARD.manifest.yaml.
A production root manifest using BOARD_MANIFEST_PATH=WORK_BOARD.yaml after cutover.

13.5 Collaboration regression test

The CI matrix must include one fixture per collaboration-rule category:

Invalid state.
Missing owner.
Invalid owner.
Missing required evidence.
Invalid evidence key.
Invalid relationship.

Each fixture must be run in both modes.
Each fixture must fail in both modes.
The failure rule and exit code must be identical in both modes.


VALIDATOR CHUNK 6
14. Before and after cutover

Before cutover:

Production BOARD_STORAGE_MODE is legacy.
Production BOARD_MANIFEST_PATH is not required.
Staging validation uses BOARD_MANIFEST_PATH=board/staging/WORK_BOARD.manifest.yaml.
The legacy board remains authoritative.
The sharded representation is validated but not yet active.

After cutover:

Production BOARD_STORAGE_MODE is sharded.
Production BOARD_MANIFEST_PATH is WORK_BOARD.yaml.
The root WORK_BOARD.yaml is the verified manifest.
The legacy board remains recoverable from the preservation tag.
The legacy validator remains available for rollback.

The validator PR must not change the production default.
The cutover PR changes the production configuration.
The validator must support both configurations without code changes.

Schema evolution

Only manifest schema version 2 is supported.
A future schema version must be added explicitly, with a new validator version.
Unknown schema versions must be rejected.
Unknown manifest fields must be rejected.
Unknown shard fields must be rejected.
Unknown index fields must be rejected.
Unknown evidence reference fields must be rejected.

15. Implementation acceptance checklist

An engineer's implementation is complete only when every condition below passes.

Mode selection
BOARD_STORAGE_MODE=legacy selects legacy validation.
BOARD_STORAGE_MODE=sharded selects sharded validation.
An absent BOARD_STORAGE_MODE selects legacy validation.
An empty BOARD_STORAGE_MODE selects legacy validation.
An invalid BOARD_STORAGE_MODE is a configuration error.
Mode comparison is case-sensitive.
BOARD_MANIFEST_PATH selects the sharded manifest.
BOARD_MANIFEST_PATH is ignored in legacy mode.
A missing manifest in sharded mode is a manifest error, not a legacy fallback.

Manifest validation
The validator rejects a missing manifest.
The validator rejects an oversized manifest.
The validator rejects an unsupported schema version.
The validator rejects unknown manifest fields.
The validator rejects a missing manifest field.
The validator rejects an incorrect total_records value.
The validator rejects an incorrect record_order value.
The validator rejects an incorrect format value.
The validator rejects an incorrect source_commit format.
The validator rejects an incorrect source_legacy_sha256 format.
The validator rejects overlapping shard ranges.
The validator rejects a shard entry with the wrong field set.

Index validation
The validator rejects a missing index.
The validator rejects an index with the wrong count.
The validator rejects an index with a duplicate record_id.
The validator rejects an index with a missing ordinal.
The validator rejects an index with a gap in ordinals.
The validator rejects an index with the wrong field set.
The validator rejects an index with fields in the wrong order.
The validator rejects an index whose checksum does not match the manifest.
The validator rejects an index whose byte count does not match the manifest.

Shard validation
The validator rejects a missing shard.
The validator rejects an oversized shard.
The validator rejects a shard with the wrong checksum.
The validator rejects a shard with the wrong schema version.
The validator rejects a shard with the wrong field set.
The validator rejects a shard with the wrong record count.
The validator rejects a shard with the wrong ordinal range.
The validator rejects a shard with records in the wrong order.

Evidence validation
The validator rejects a missing evidence file.
The validator rejects an evidence file with the wrong checksum.
The validator rejects an evidence file with the wrong byte count.
The validator rejects an evidence reference with the wrong field set.
The validator rejects an evidence reference with a path outside the repository.

Collaboration validation
The validator applies the same state rules in both modes.
The validator applies the same owner rules in both modes.
The validator applies the same evidence-key rules in both modes.
The validator applies the same relationship rules in both modes.
The validator applies the same business rules in both modes.
An invalid collaboration record fails in both modes.
A valid collaboration record passes in both modes.

Legacy compatibility
Legacy mode produces byte-for-byte identical output for the same board.
Legacy mode preserves its pre-migration exit codes.
Legacy mode does not read sharded artifacts.
A corrupt sharded artifact does not change a legacy result.
The legacy reader remains in the codebase.

CI and release
Both CI jobs run on every relevant PR.
Both CI jobs are mandatory.
The 10 failure cases pass in sharded mode and pass in legacy mode.
The collaboration regression fixtures fail identically in both modes.
Production remains on legacy mode until cutover is authorized.

16. Implementation directive

The engineer must implement the validator changes in this order:

Preserve the existing legacy validator and its baseline regression tests.
Add BOARD_STORAGE_MODE selection with legacy as the default.
Add BOARD_MANIFEST_PATH resolution with repository-relative path safety.
Add strict manifest schema version 2 validation.
Add board/indexes/records.jsonl validation.
Add bounded one-shard-at-a-time loading.
Add shared Canonical YAML v1 hashing.
Add evidence-file validation.
Connect sharded records to the existing collaboration validation functions.
Add structured JSON Lines error output and fixed exit codes.
Add the dual-mode CI test matrix.
Keep production on legacy mode until the coordinator authorizes the cutover.

Final acceptance criterion:

The new validator must prove that a structurally valid sharded board contains exactly 1,620 uniquely identified, correctly assigned records; that every shard, index entry and evidence reference passes its integrity checks; and that all existing collaboration rules are applied without alteration.
The legacy implementation must remain byte-for-byte compatible with its previous behaviour and independently usable for rollback.
The validator must never reconstruct the entire board into one large YAML payload or recreate the transport problem that Option C was designed to eliminate.
The validator must validate the complete logical board while loading only the bounded storage units needed to do so.

[End of VALIDATOR CHUNK 6 — specification complete]
