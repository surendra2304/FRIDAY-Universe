SPEC CHUNK 1
Functional Specification
scripts/build_work_board_manifest.py
Option C — WORK_BOARD.yaml Hybrid Migration

Specification status: Implementation-ready
Target: FRIDAY Universe WORK_BOARD.yaml migration
Baseline: 1,620 records
Storage architecture: Indexed manifest + canonical YAML shards + separately retrievable evidence
Manifest schema: work-board-index, version 2

1. Purpose and responsibilities

scripts/build_work_board_manifest.py is the deterministic build and verification tool responsible for transforming the preserved legacy WORK_BOARD.yaml into the Option C indexed, sharded representation.

It must perform five core functions:

Read and validate the exact preserved legacy board.
Generate a deterministic per-record index at board/indexes/records.jsonl.
Generate canonical record shards under board/shards/.
Generate a compact root manifest under board/staging/WORK_BOARD.manifest.yaml.
Verify that the generated representation is semantically identical to the original legacy board.

The tool must never modify the original source board.
It must never discard, summarize, shorten or silently omit a record or field.

Important architectural distinction:

The legacy board is the immutable input.
Shards contain the canonical complete records.
The index identifies every record and its assigned shard.
The manifest identifies and verifies the index and all shards.
The root WORK_BOARD.yaml becomes a copy of the verified manifest only during the separately authorized production cutover.
The builder does not perform the production cutover and does not activate BOARD_STORAGE_MODE=sharded.

2. Fixed implementation constants

The following limits are mandatory.

Constant | Exact value
Expected baseline records | 1,620
Manifest maximum | 262,144 bytes
Shard maximum | 524,288 bytes
Initial target records per ordinal range | 180
Initial ordinal ranges | 9
Initial expected shards | 9
Record hash | SHA-256
Index format | UTF-8 JSONL
Record hash serialization | Canonical YAML v1
Manifest format | work-board-index
Manifest schema version | 2
Board storage modes | legacy, sharded

Use binary byte measurements, not decimal MB or approximate file sizes.
The manifest and shard limits are hard upper bounds, not warnings.
The builder must reject an oversized artifact before publishing it.

3. Inputs and outputs
3.1 Required input

The builder requires a byte-for-byte preserved legacy board.

Recommended input:

/tmp/WORK_BOARD.pre-migration.yaml

The source must be the exact file recovered from the preservation branch/tag, not an edited or reserialized copy.

The following provenance inputs are mandatory:

Full source Git commit SHA.
Preservation branch name.
Preservation tag name.
Repository root.
Source board path within the repository.

The builder must verify that the preservation branch and tag both resolve to the supplied source commit.

It must also verify:

SHA256(input_file_bytes) == SHA256(git_show(source_commit, WORK_BOARD.yaml))

A mismatch is a fatal error.
This prevents accidentally generating a manifest from a newer, older or manually modified board while claiming it represents the preserved baseline.

3.2 Exact output paths

Default output locations:

Artifact | Exact path
Staging manifest | board/staging/WORK_BOARD.manifest.yaml
Shard directory | board/shards/
Record index | board/indexes/records.jsonl
Final production root manifest | WORK_BOARD.yaml

The builder generates the first three artifacts.
It does not replace the production root WORK_BOARD.yaml. That replacement is a separate cutover operation after successful shadow verification.
The final production root manifest must be byte-identical to the verified staging manifest.

3.3 Shard filenames

Normal initial layout:

board/shards/
├── shard-0001.yaml
├── shard-0002.yaml
├── shard-0003.yaml
├── shard-0004.yaml
├── shard-0005.yaml
├── shard-0006.yaml
├── shard-0007.yaml
├── shard-0008.yaml
└── shard-0009.yaml

If an initial 180-record range requires further splitting, additional sequential shard files are generated using the same filename pattern.
Shard numbering follows final ordinal order, not original range number.
Every manifest shard path must point to an existing committed file.

3.4 Expected source record structure

The builder must support the current legacy board's record collection through a configurable collection path.

Default:

records

This means the default source YAML contains:

YAML
records:
  - ...
  - ...

The --records-path flag allows a different existing collection location without changing the implementation.
A root-level sequence can be selected explicitly using an empty collection path.
Every item in the collection must be a mapping representing one complete record.
The ID extractor operates on that mapping. It must identify exactly one immutable ID field consistently across all records.

Automatic detection uses these candidate field names:

record_id
id
task_id

If exactly one candidate is present and non-empty across all records, it is selected.
If zero or multiple candidates qualify, the builder must stop and require --id-field.
It must never guess between multiple possible IDs.

4. Root manifest schema — exact field set

The root manifest is a YAML mapping with exactly these nine top-level fields:

YAML
format: work-board-index
schema_version: 2

generation: 1
source_commit: "<full-source-commit-sha>"
source_legacy_sha256: "<original-board-sha256>"

total_records: 1620
record_order: original_legacy_order

record_index:
  path: board/indexes/records.jsonl
  bytes: 0
  sha256: "<index-sha256>"

shards: []

The example contains placeholder values. The builder must generate the actual values.
No additional top-level manifest fields are permitted in schema version 2.

The fields have the following mandatory meanings:

Field | Type | Requirement
format | String | Exactly work-board-index
schema_version | Integer | Exactly 2
generation | Positive integer | Monotonically managed build generation
source_commit | String | Full verified source commit SHA
source_legacy_sha256 | String | SHA-256 of exact original file bytes
total_records | Integer | Exactly 1620 for this baseline
record_order | String | Exactly original_legacy_order
record_index | Mapping | Exactly path, bytes, sha256
shards | Sequence | Complete ordered shard inventory

The record_index mapping also has an exact field set:

path
bytes
sha256

Each entry in shards has exactly these six fields:

YAML
id: shard-0001
path: board/shards/shard-0001.yaml
first_ordinal: 1
last_ordinal: 180
records: 180
bytes: 0
sha256: "<sha256>"

Correction: each shard entry has seven fields; the complete set is:

id
path
first_ordinal
last_ordinal
records
bytes
sha256

The builder must reject unrecognized or missing fields when verifying a schema-version-2 manifest.
All shard entries must appear in increasing ordinal order.
Manifest size is measured as the exact UTF-8 serialized file size, including its final newline.


SPEC CHUNK 2
5. Canonical record serialization — record_sha256

This section defines the hashing algorithm. It is mandatory because shadow verification depends on independently obtaining identical hashes for all 1,620 records.

5.1 Canonicalization decision

Use Canonical YAML v1, not raw source YAML bytes and not canonical JSON.
This explicitly resolves the serialization choice left open by the execution plan.
The earlier execution-plan example mentioned canonical UTF-8 JSON. This specification supersedes that example: both legacy and sharded readers must use the Canonical YAML v1 algorithm below.
A record's hash must not change merely because its original YAML used different indentation, mapping-key order, blank lines or line endings.

5.2 Canonical YAML v1 rules

Every record must be converted into canonical YAML bytes using these exact rules.

Property | Required rule
Encoding | UTF-8
BOM | Forbidden
Unicode normalization | None
Line endings | LF (\n) only
Final newline | Exactly one
Mapping-key order | Lexicographical Unicode code-point order
Nested mapping order | Same recursive sorting
Sequence order | Preserve original order
Indentation | Two spaces
Collection style | Block style
Line wrapping | Disabled for canonical record serialization
YAML document marker | None
Explicit document terminator | None
Trailing spaces | None
Comments | Not included in semantic record hash
Aliases | Expanded into their semantic values
Unknown/custom YAML tags | Rejected

The serializer must preserve:

Scalar types.
Empty mappings.
Empty sequences.
Null values.
Boolean values.
Integer values.
Finite floating-point values.
String values.
Nested structures.

Mapping keys must be strings. If any mapping contains a non-string key, fail rather than converting it implicitly.
Duplicate mapping keys in source YAML must also cause a fatal parse error. They must never be silently overwritten by the YAML loader.
Recursive aliases or cyclic YAML structures must be rejected.

5.3 Serializer implementation contract

Pin the serialization dependency to:

PyYAML==6.0.2

Use a safe YAML loader and safe dumper.

Before serialization:

Recursively validate mapping keys.
Sort mapping keys by Unicode code-point order.
Preserve sequence order.
Reject unsupported YAML objects and non-finite floats.
Reject recursive structures.

Use the equivalent dumper configuration:

Python
yaml.safe_dump(
    canonical_record,
    sort_keys=True,
    allow_unicode=True,
    default_flow_style=False,
    indent=2,
    width=1000000,
    explicit_start=False,
    explicit_end=False,
    line_break="\n",
)

The implementation must normalize the returned string to exactly one terminating LF before UTF-8 encoding.

The final operation is:

Python
canonical_bytes = canonical_yaml.encode("utf-8")

record_sha256 = hashlib.sha256(
    canonical_bytes
).hexdigest()

record_bytes = len(canonical_bytes)

The resulting hash is exactly 64 lowercase hexadecimal characters.

Important: record_bytes means the length of the canonical YAML representation of the individual record. It does not mean the record's original byte length in the legacy board or its approximate contribution to a shard.

5.4 Hash identity rules

The following inputs must produce the same hash:

Same record with different original mapping-key order.
Same record with different original indentation.
Same record with LF versus CRLF source line endings.
Same record with different YAML comments.
Same record with equivalent YAML block formatting.

The following changes must produce a different hash:

Different record ID.
Different field value.
Added or missing field.
Changed scalar type.
Changed sequence order.
Changed nested value.
Changed null, empty string or empty collection.

Do not normalize case, trim record values or rewrite dates during canonicalization.
The hash verifies logical record equivalence, not merely visual similarity.

5.5 Source parsing requirements

The source board must be parsed using the same scalar interpretation as the repository's existing collaboration validator.
The builder must use a duplicate-key-rejecting safe loader compatible with the existing validator's SafeLoader semantics.
The loader must accept exactly one YAML document.
It must not silently:

Ignore trailing YAML documents.
Replace duplicate keys.
Drop unknown record fields.
Convert an invalid record into an empty mapping.
Skip an unparseable record.

Any such condition fails the build.

6. board/indexes/records.jsonl schema

The index is the authoritative mapping between record IDs, ordinals and shard locations.
It is not a substitute for storing complete records in the canonical shards.

6.1 Exact entry schema

The file contains exactly 1,620 JSON objects, one object per line.
Every object has exactly these five fields:

JSON
{
  "ordinal": 1,
  "record_id": "RECORD-001",
  "shard_id": "shard-0001",
  "record_sha256": "<64-character-lowercase-sha256>",
  "record_bytes": 1234
}

The five-field order is mandatory:

ordinal
record_id
shard_id
record_sha256
record_bytes

No extra fields are permitted in index schema version 2.

6.2 Field definitions

Field | Type | Rules
ordinal | Integer | One-based original legacy position, 1–1,620
record_id | String | Original non-empty immutable ID
shard_id | String | Exact assigned shard ID
record_sha256 | String | Canonical YAML v1 SHA-256
record_bytes | Integer | Canonical serialized record byte count

record_id must preserve the original ID exactly, including case and punctuation.
ordinal must be unique and continuous.
shard_id must match exactly one entry in the root manifest.
record_sha256 must be lowercase hexadecimal SHA-256.
record_bytes must be a positive integer.
Booleans must not be accepted as integers for any numeric index field.

6.3 JSONL serialization rules

The complete index must use:

UTF-8 without BOM.
One JSON object per line.
Compact JSON separators: , and :.
ensure_ascii=False.
No indentation.
No trailing spaces.
LF line endings.
Exactly one final newline.
No blank lines.
No comments.
No duplicate keys.
Object keys must appear in the exact five-field order specified above.
Records must appear in increasing original ordinal order.

The SHA-256 in the manifest's record_index.sha256 is calculated over the complete raw JSONL file bytes, including every LF and the final newline.
It is not calculated over a parsed or reserialized version of the index.

6.4 Index integrity conditions

The builder must establish:

index_line_count = 1620
unique_ordinal_count = 1620
unique_record_id_count = 1620
minimum_ordinal = 1
maximum_ordinal = 1620

Additionally:

sorted(index.ordinals) == [1, 2, ..., 1620]

Every index record must resolve to exactly one canonical record in exactly one shard.
The builder must reject an index if even one record is missing, duplicated or mapped to an unknown shard.


SPEC CHUNK 3
7. Shard generation and ordinal-boundary algorithm
7.1 Initial ordinal partition

The builder must partition the legacy board's original ordered record sequence into nine initial ranges.
Each range contains exactly 180 ordinals.

Initial range | First ordinal | Last ordinal | Records
1 | 1 | 180 | 180
2 | 181 | 360 | 180
3 | 361 | 540 | 180
4 | 541 | 720 | 180
5 | 721 | 900 | 180
6 | 901 | 1080 | 180
7 | 1081 | 1260 | 180
8 | 1261 | 1440 | 180
9 | 1441 | 1620 | 180

These ranges establish the initial partitioning boundaries.
They are not a guarantee that each final shard will contain exactly 180 records.

7.2 Actual shard-size calculation

The maximum permitted final shard size is:

524288 bytes

The measurement includes the complete serialized shard file:

Shard envelope.
Shard metadata.
All record contents.
YAML indentation and separators.
All necessary newlines.
Final newline.

It does not include the external index or manifest.
The builder must serialize candidate shards and measure actual UTF-8 byte lengths. It must not estimate shard size by multiplying average record size.

7.3 Greedy splitting algorithm

Within each initial 180-record ordinal range:

Start an empty candidate shard.
Take the next record in original ordinal order.
Append the record to the candidate's record sequence.
Serialize the complete candidate shard.
Measure its actual byte length.
If the size is ≤524,288 bytes, retain the candidate.
If the size exceeds 524,288 bytes, remove the latest record from the candidate, finalize the preceding shard, and start a new shard with the latest record.
Continue until the initial ordinal range is exhausted.
Finalize the last shard in that range.
Start the next initial ordinal range independently.
Never merge leftover records from one initial range into another.

This maintains the original nine range boundaries while permitting additional shards when necessary.

Example

Suppose ordinals 1–180 serialize to 571,000 bytes.
The builder might produce:

shard-0001.yaml
  ordinals 1–142
  142 records
  498000 bytes

shard-0002.yaml
  ordinals 143–180
  38 records
  79000 bytes

The measurements are illustrative.
The actual split must be determined by serialized bytes.
The next initial range begins at ordinal 181, irrespective of how many shards were required for the first range.

7.4 Final shard naming

After all nine initial ranges have been processed, assign final sequential shard identifiers in original record order.

Use:

shard-0001
shard-0002
shard-0003
...

Files use:

board/shards/shard-NNNN.yaml

The first final shard is always shard-0001, regardless of how many internal splits occurred.
The index and manifest must use these final identifiers.
Do not derive shard IDs from original range numbers when an additional split has occurred.

7.5 Single-record oversize handling

A single record must not be split across multiple shard files.
If its complete serialized shard representation, including the shard envelope, exceeds 524,288 bytes, the builder must abort.

Required behaviour:

Identify the record ID.
Report its original ordinal.
Report its canonical record byte count.
Report its minimum single-record shard byte count.
Explain that the record exceeds the hard shard budget.
Exit with the designated oversized-record error.
Leave previously published outputs untouched.

The builder must not:

Truncate the record.
Remove large fields.
Summarize evidence.
Split the YAML mapping.
Skip the record.
Create an oversized shard and issue only a warning.

Bulky evidence must be handled through the separately reviewed evidence-archival procedure. The builder itself must preserve every source record value unchanged.
After evidence archival has been implemented and verified, the builder must operate on a representation whose original evidence remains independently recoverable. The source-board provenance and canonical logical-record comparison must still be maintained.

7.6 Shard file structure

Each generated shard is one YAML document with exactly these six root fields, in this order:

YAML
format: work-board-shard
schema_version: 2
shard_id: shard-0001
first_ordinal: 1
last_ordinal: 180
records:
  - record_id: RECORD-001
    ...

The records sequence contains the complete original record mappings in their original ordinal order.
The displayed record ID is illustrative. The actual source mapping is preserved without renaming its ID field.

The shard metadata must satisfy:

last_ordinal - first_ordinal + 1 == records

Here, records in the equation means the number of items in the YAML sequence.

For every shard:

len(records_sequence) == manifest_entry.records

The actual serialized file bytes must be hashed directly:

Python
shard_sha256 = hashlib.sha256(
    shard_file_bytes
).hexdigest()

Unlike record_sha256, shard_sha256 covers the entire physical shard file, including metadata and whitespace.
The builder must preserve record data semantically. Mapping keys within records use the canonical sorting rules in Section 5.

8. Generation counter and source-commit binding
8.1 Purpose of generation

generation identifies successive accepted representations of the board.
It must be a positive integer.

Initial migration generation:

generation: 1

A generation changes when a new source commit is used to produce a new manifest.
Rerunning the same build against the same source must not increment it.

8.2 Initial generation

If no existing staging manifest is present:

generation = 1

The first successful manifest build uses generation 1.

8.3 Existing staging manifest behaviour

If a valid previous staging manifest exists, compare its provenance.

Case A — Same source commit and same source checksum

new.source_commit == old.source_commit
new.source_legacy_sha256 == old.source_legacy_sha256

Result:

new.generation = old.generation

This is an idempotent rebuild.

Case B — Different source commit

If the new source commit is different and the new source file has been verified against that commit:

new.generation = old.generation + 1

This applies even if the board blob happens to be unchanged, because the generation records a new source-commit binding.

Case C — Same commit but different source checksum

This is an invalid provenance state.
Abort. Do not increment the generation.

Case D — Existing manifest is malformed or cannot be verified

Abort. Do not assume generation 1 and overwrite it.
A damaged previous generation must be investigated before a replacement is published.

8.4 Explicit generation override

The CLI may accept:

--generation N

However, the supplied value must equal the generation calculated by the rules above.
The builder must reject arbitrary jumps, backwards generation changes and attempts to increment the same source repeatedly.
There is no silent generation reset.

8.5 Source-commit requirements

source_commit must contain the full Git commit object ID.
Abbreviated commit SHAs are prohibited.

The builder must establish all of the following:

git merge-base --is-ancestor BASE_BRANCH_COMMIT SOURCE_COMMIT is not required; the exact preservation references are the binding authority.

Instead, verify:

git rev-parse <preservation-branch> == source_commit

git rev-parse <preservation-tag>^{} == source_commit

The input source file must also match:

git show source_commit:WORK_BOARD.yaml

byte-for-byte.

The branch/tag names are supplied through CLI flags; the builder does not invent or create them.

The builder must verify:

The commit exists.
The branch exists.
The tag exists.
Both references resolve to the exact source commit.
The source board blob exists at the expected repository path.
The input file matches the committed blob exactly.
The source checksum equals source_legacy_sha256.

Any mismatch is fatal.
The manifest must record the full source commit and exact legacy-board SHA-256.


SPEC CHUNK 4
9. Verification mode — --verify
9.1 Purpose

Verification mode independently checks whether an existing manifest, index and shard collection represent the supplied legacy source without loss or alteration.
It is read-only.
When --verify is supplied, the builder must not generate or replace:

The staging manifest.
The shard files.
The record index.
The production root board.

It must not repair, regenerate or silently correct an invalid artifact.

9.2 Verification inputs

Verification requires:

Original legacy source file.
Full source commit.
Preservation branch.
Preservation tag.
Existing staging manifest.
Existing record index.
Complete shard directory.

Default paths:

Source: /tmp/WORK_BOARD.pre-migration.yaml
Manifest: board/staging/WORK_BOARD.manifest.yaml
Index: board/indexes/records.jsonl
Shards: board/shards/

Paths can be overridden through the corresponding CLI flags.

9.3 Verification sequence

The script must execute checks in this exact order.

Phase 1 — Provenance

Verify Git commit.
Verify preservation branch.
Verify preservation tag.
Verify exact source file bytes against the source commit.
Verify source SHA-256.

Phase 2 — Legacy source

Parse exactly one YAML document.
Validate record collection.
Extract all record IDs.
Calculate canonical YAML v1 record hashes.
Establish original ordinals.
Confirm exactly 1,620 records.
Reject duplicate or missing record IDs.

Phase 3 — Manifest

Parse manifest.
Check exact top-level field set.
Check format and schema_version.
Check generation validity.
Check source commit and source checksum.
Check total_records.
Check record_order.
Check manifest byte size.
Check index metadata.
Check every shard entry.

Phase 4 — Index

Verify index raw byte checksum.
Verify index raw byte size.
Parse every JSONL line.
Validate exact index field set and types.
Validate exactly 1,620 entries.
Validate continuous ordinals.
Validate globally unique record IDs.
Validate assigned shard IDs.
Validate source-to-index ID equality.
Validate index-to-source canonical record hashes.

Phase 5 — Shards

Verify every referenced shard exists.
Verify actual shard byte size.
Verify actual shard SHA-256.
Verify shard format and schema version.
Verify exact shard root field set.
Verify shard ID and ordinal metadata.
Verify record sequence count.
Verify record ordering.
Verify shard limits.
Verify no duplicated or missing shard records.

Phase 6 — Per-record equivalence

For each ordinal from 1 through 1,620:

Retrieve the legacy record.
Retrieve the assigned sharded record.
Confirm record IDs match.
Canonicalize both using Canonical YAML v1.
Calculate both SHA-256 hashes.
Compare hashes.
Compare canonical byte lengths.
Compare the index entry's hash and record_bytes.

All 1,620 records must pass.

9.4 Exact count and identity equations

The verification must establish:

legacy_count = 1620
manifest.total_records = 1620
index_entry_count = 1620
sum(shard.records) = 1620
sharded_actual_record_count = 1620

Then:

legacy_unique_ids = 1620
index_unique_ids = 1620
sharded_unique_ids = 1620

And:

legacy_ordered_ids == index_ordered_ids == sharded_ordered_ids

Finally:

legacy_ID_set == index_ID_set == sharded_ID_set

Any deviation causes verification failure.

9.5 Exact per-record hash acceptance

The decisive comparison is:

SHA256(CanonicalYAMLv1(legacy_record)) == SHA256(CanonicalYAMLv1(sharded_record))

For all records:

matched_hashes = 1620
mismatched_hashes = 0
missing_hashes = 0
unexpected_hashes = 0

The index must independently agree:

index.record_sha256 == legacy_record_sha256 == sharded_record_sha256

And:

index.record_bytes == len(CanonicalYAMLv1(legacy_record))

This is not a sampling exercise. All 1,620 records must be compared.

9.6 Size verification

The verifier must enforce:

manifest_bytes <= 262144
every_shard_bytes <= 524288

The verifier must also measure the actual serialized bridge operation separately from file validation.
The builder is responsible for manifest, index, shard and record integrity. It must not claim that the external bridge transport has passed merely because the files validate.
A normal bridge-operation limit of 1 MiB raw remains a separate bridge acceptance test.

9.7 Verification report

On successful verification, write the report to standard output as one JSON object.

Exact schema:

JSON
{
  "status": "PASS",
  "mode": "verify",
  "source_commit": "<full-sha>",
  "source_legacy_sha256": "<sha256>",
  "generation": 1,
  "legacy_records": 1620,
  "manifest_records": 1620,
  "index_records": 1620,
  "sharded_records": 1620,
  "matched_record_hashes": 1620,
  "mismatched_record_hashes": 0,
  "missing_records": 0,
  "duplicate_records": 0,
  "unresolved_shards": 0,
  "failed_shard_checksums": 0,
  "manifest_bytes": 0,
  "index_bytes": 0,
  "shard_count": 9,
  "oversized_shards": 0
}

Values such as sizes, generation and shard count must reflect actual files.
The report must not be generated with illustrative placeholder measurements.
The coordinator should retain the report as migration evidence.

10. Exact exit codes and failure output

The builder must use the following fixed exit codes.

Exit code | Meaning
0 | Build or verification successful
2 | Invalid CLI arguments or incompatible flag combination
3 | Git provenance or source-commit binding failure
4 | Legacy YAML parse, record structure, count or record-ID failure
5 | Manifest validation or manifest-size failure
6 | Index structure, index checksum or index-size failure
7 | Missing, invalid, oversized or checksum-failing shard
8 | Canonical per-record hash mismatch or record-equivalence failure
9 | Individual record exceeds the permitted shard budget
10 | Output staging, filesystem or publication failure
11 | Invalid generation or generation-transition failure
12 | Dependency or serialization-version failure
1 | Unexpected internal error

10.1 Failure-output format

Failures must produce exactly one structured JSON object on standard error.

Required fields:

JSON
{
  "status": "FAIL",
  "exit_code": 8,
  "error": "RECORD_HASH_MISMATCH",
  "phase": "record_verification",
  "message": "Canonical record hashes do not match.",
  "record_id": "RECORD-001",
  "ordinal": 1
}

The exact field order is:

status
exit_code
error
phase
message
Optional contextual fields.

Optional contextual fields may include:

record_id
ordinal
shard_id
path
expected
actual
source_commit

The script must use stable error identifiers and deterministic messages.
Do not print Python stack traces for expected validation failures.
Unexpected internal errors use exit code 1; diagnostic details can be written to a separate debug log.

10.2 Multiple verification failures

The verifier must not stop after discovering the first record hash mismatch.
It should complete safe independent comparisons and report all detected record mismatches in a deterministic order, sorted by ordinal.
The terminal exit code remains 8 when record-equivalence errors are present.
Structural failures that make subsequent comparison impossible must terminate that phase immediately with their own designated exit code.
The human-readable summary must include the number of failures and the first failing record or artifact.
A failed check must never be converted into a successful partial verification report.


SPEC CHUNK 5
11. Idempotence and failure atomicity
11.1 Idempotence requirement

For identical inputs and configuration, the builder must produce byte-identical outputs.

Identical inputs means:

Same source file bytes.
Same source commit.
Same preservation branch and tag targets.
Same record collection path.
Same ID extraction field.
Same generation.
Same serialization dependency versions.
Same shard-size configuration.

Running the builder twice under these conditions must produce identical:

WORK_BOARD.manifest.yaml
records.jsonl
all shard files
all SHA-256 values

No timestamps, random identifiers, machine-specific paths or temporary directory names may appear inside the generated artifacts.
A repeated build must not increment generation.

11.2 Temporary build directory

Never generate directly into the currently published staging artifacts.
Create a unique temporary build directory under:

board/staging/.build-<unique-id>/

Its internal structure must be:

.build-<unique-id>/
├── WORK_BOARD.manifest.yaml
├── indexes/
│   └── records.jsonl
└── shards/
    ├── shard-0001.yaml
    ├── shard-0002.yaml
    └── ...

The builder must:

Create the temporary directory.
Generate the complete index.
Generate every shard.
Generate the manifest.
Check all size limits.
Verify every checksum.
Perform an internal full record-equivalence check.
Confirm exactly 1,620 records.
Confirm the complete candidate structure is valid.

Only after all these operations succeed may publication begin.

11.3 Publication procedure

Use an exclusive filesystem lock:

board/staging/.build.lock

Only one builder process may publish artifacts at a time.

Before publication:

Preserve the existing published manifest, index and shards in a rollback directory.
Record their original paths and checksums.
Record which files existed before the build.
Prepare the candidate artifacts completely.

Then promote the candidate in this order:

Shard files.
Record index.
Root staging manifest last.

The manifest is replaced last because it is the authoritative pointer to the generated data.
Use same-filesystem atomic file replacement (os.replace) for individual artifacts.
All three output groups must be verified again after publication.
The final Git commit must contain the mutually consistent manifest, index and shard set.
A partially published working tree must never be merged or treated as an accepted staging generation.

11.4 Failure behaviour

If generation fails before publication:

Delete only the temporary uncommitted candidate.
Leave existing published artifacts untouched.
Preserve the failure report.
Return the designated exit code.

If publication fails:

Restore the complete previous published artifact set from the rollback directory.
Verify its original checksums.
Leave the candidate unpublished.
Return exit code 10.
If automatic restoration cannot be confirmed, stop and report an explicit recovery-required failure.
Do not silently continue with a mixed generation.
A previous good staging manifest must never be replaced by an incomplete candidate.

11.5 Recovery journal

Before the first publication operation, write:

board/staging/.publish-journal.json

It must record:

Previous generation.
Candidate generation.
Previous manifest checksum.
Candidate manifest checksum.
Previous index checksum.
Candidate index checksum.
Previous shard inventory.
Candidate shard inventory.
Publication state.

Publication states:

PREPARED
PUBLISHING
VERIFYING
COMMITTED
ROLLBACK_REQUIRED
ROLLED_BACK

The journal must be updated as publication progresses.
A subsequent build must detect an unfinished journal and refuse normal execution until recovery is completed.
Provide a recovery operation that restores the previous published files and verifies their checksums.
The recovery operation must not overwrite the original legacy source.

11.6 Existing and obsolete shard files

Do not silently delete old shard artifacts when a new generation produces fewer or differently partitioned shards.
Any obsolete generated files must be moved into a recoverable archive location:

archive/board-shard-generations/
    generation-<N>/

The current manifest must reference only its active shard generation.
All historical generated artifacts remain recoverable through Git history and the archive.

12. Complete CLI specification
12.1 Executable

Exact script:

scripts/build_work_board_manifest.py

Invocation:

Bash
python scripts/build_work_board_manifest.py

12.2 Required flags

Flag | Type | Description
--source | Path | Exact preserved legacy YAML file
--source-commit | String | Full Git source commit SHA
--preservation-branch | String | Exact preservation branch
--preservation-tag | String | Exact preservation tag

These flags are mandatory for both build and verification modes.

12.3 Path flags and defaults

Flag | Default
--repo-root | .
--legacy-board-path | WORK_BOARD.yaml
--records-path | records
--id-field | auto
--manifest-output | board/staging/WORK_BOARD.manifest.yaml
--shards-output-dir | board/shards/
--index-output | board/indexes/records.jsonl

--records-path uses a dot-separated path through nested YAML mappings.

For example:

data.records

An empty value selects a root-level YAML sequence.
--id-field auto implements the automatic detection rules in Section 3. If automatic detection is ambiguous, the user must provide the exact field.

12.4 Numeric flags and defaults

Flag | Default | Hard constraint
--expected-records | 1620 | Exactly 1,620 for this migration
--target-records | 180 | Initial ordinal range size
--max-shard-bytes | 524288 | Cannot exceed 512 KiB
--max-manifest-bytes | 262144 | Cannot exceed 256 KiB
--generation | Automatic | Must follow generation rules

The builder may permit stricter limits for testing, but it must not permit larger limits than those specified here.

12.5 Execution-mode flags

Flag | Behaviour
--verify | Read-only verification of existing output
--recover | Recover an interrupted publication using the recovery journal
--help | Print complete CLI documentation

--verify and --recover are mutually exclusive.
--recover must not build or publish a new generation.
No --force option is permitted.
The builder must never expose a flag that bypasses hash, size, provenance or record-count verification.

13. Exact build invocation

The normal initial build command is:

Bash
python scripts/build_work_board_manifest.py \
  --source /tmp/WORK_BOARD.pre-migration.yaml \
  --source-commit "$BASE" \
  --preservation-branch "$BACKUP_BRANCH" \
  --preservation-tag "$BACKUP_TAG" \
  --repo-root . \
  --legacy-board-path WORK_BOARD.yaml \
  --records-path records \
  --id-field auto \
  --manifest-output board/staging/WORK_BOARD.manifest.yaml \
  --shards-output-dir board/shards \
  --index-output board/indexes/records.jsonl \
  --expected-records 1620 \
  --target-records 180 \
  --max-shard-bytes 524288 \
  --max-manifest-bytes 262144

After a successful build, execute verification independently:

Bash
python scripts/build_work_board_manifest.py \
  --verify \
  --source /tmp/WORK_BOARD.pre-migration.yaml \
  --source-commit "$BASE" \
  --preservation-branch "$BACKUP_BRANCH" \
  --preservation-tag "$BACKUP_TAG" \
  --repo-root . \
  --legacy-board-path WORK_BOARD.yaml \
  --records-path records \
  --id-field auto \
  --manifest-output board/staging/WORK_BOARD.manifest.yaml \
  --shards-output-dir board/shards \
  --index-output board/indexes/records.jsonl

The second command must not modify any generated file.

Expected successful result:

Exit code: 0
Legacy records: 1620
Manifest records: 1620
Index records: 1620
Sharded records: 1620
Canonical hash matches: 1620
Canonical hash failures: 0
Missing records: 0
Duplicate records: 0
Unresolved shards: 0
Manifest size: <= 262144 bytes
Every shard size: <= 524288 bytes
Verification: PASS

Actual file sizes and shard counts must be reported rather than assumed.

14. Implementation acceptance checklist

An engineer's implementation is complete only when every condition below passes.

Builder functionality
Correctly reads the preserved legacy source.
Verifies source commit, branch and tag.
Verifies original source bytes against Git.
Parses exactly one YAML document.
Rejects duplicate mapping keys.
Extracts exactly 1,620 unique record IDs.
Assigns continuous ordinals 1–1,620.
Implements Canonical YAML v1.
Generates exact five-field JSONL records.
Generates nine initial 180-record ordinal ranges.
Splits oversized ranges only at record boundaries.
Rejects an individually oversized record.
Generates complete deterministic shards.
Generates the exact nine-field manifest.
Enforces the 256 KiB manifest limit.
Enforces the 512 KiB shard limit.
Implements the generation counter.
Produces byte-identical outputs on an identical rebuild.

Verification functionality
Validates manifest schema.
Validates the exact index schema.
Validates index checksums.
Validates shard checksums.
Validates shard boundaries.
Validates complete record counts.
Validates original record ordering.
Compares every record hash.
Reports exactly 1,620/1,620 matches on success.
Uses the specified exit codes.
Emits structured JSON failure output.
Does not modify artifacts in verification mode.

Failure safety
Builds in a temporary directory.
Does not modify good outputs during candidate generation.
Uses publication locking.
Replaces the manifest last.
Retains previous published artifacts for rollback.
Detects interrupted publication.
Supports recovery through the journal.
Never deletes or overwrites the original preservation baseline.

15. Final implementation contract

The responsibilities of this script are deliberately narrow.
build_work_board_manifest.py must produce a deterministic, independently verifiable representation of the original 1,620-record board.

Its fundamental invariants are:

SOURCE = immutable Git-bound legacy board
RECORD HASH = SHA256(CanonicalYAMLv1(record))
INDEX = exactly 1620 ordered JSONL records
SHARDS = every canonical record exactly once
INITIAL PARTITION = nine consecutive ranges of 180 ordinals
SHARD LIMIT = 524288 bytes
MANIFEST LIMIT = 262144 bytes
GENERATION = stable for identical source, +1 for a new source commit
VERIFICATION = 1620/1620 canonical hash matches
PUBLICATION = complete candidate first, manifest replacement last

The script must never make the production cutover decision. It produces and verifies the migration artifacts so that the coordinator can review and authorize the separate cutover PR.

Final acceptance criterion: An engineer implementing this specification must be able to produce the manifest, index and shards; rerun the build without changing their contents; verify all 1,620 records against the original legacy source; and recover the previous good staging generation if publication fails.
The preservation baseline remains authoritative until the coordinator accepts the verification report and authorizes the production cutover.

[End of SPEC CHUNK 5 — specification complete]
