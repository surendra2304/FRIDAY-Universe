SHARDED-MODE BOARD BUILDER SPEC
Day-to-Day Coordinator Board Updates After Option C Cutover

Specification status: Implementation-ready
Canonical storage: Git-managed YAML shards
Root entrypoint: WORK_BOARD.yaml
Record index: board/indexes/records.jsonl
Evidence storage: board/evidence/
Storage mode: BOARD_STORAGE_MODE=sharded

1. Purpose and architectural decision

This specification defines how a coordinator board update is built after the Option C cutover.

After cutover, WORK_BOARD.yaml is no longer a record collection. It is a small versioned manifest that points to the record index and the canonical shards.

A board update must therefore change:

One or more canonical records in their assigned shards.
The affected index entries in board/indexes/records.jsonl.
The root manifest WORK_BOARD.yaml.
The append-only write journal in board/operations/write-journal.jsonl.

1.1 What this specification is not

This specification is not the migration builder.
scripts/build_work_board_manifest.py remains the migration-time generator.
It must not be used for day-to-day board updates after cutover.

This specification is not the validator.
scripts/validate_collaboration.py remains the validation authority.
It must be run in sharded mode for every board PR.

This specification is not the bridge.
It does not define bridge retrieval, pagination or caching.

1.2 Governing principle

After cutover, coordinators update records, not rebuild boards.

A status flip changes one canonical record in one shard.
A claim changes the relevant ownership field in the same record.
A queue top-up appends new records to the next ordinal window.
The index and root manifest are regenerated from the resulting canonical data.
The write journal records the change.

1.3 The builder reads the current accepted Git tree, applies only the requested changes, regenerates the affected shard, index and manifest, and publishes them atomically.

2. Migration baseline and day-to-day record count

2.1 The migration baseline is 1,620 records.

The nine initial shard ranges are:

Shard | Original ordinals | Records
shard-0001 | 1–180 | 180
shard-0002 | 181–360 | 180
shard-0003 | 361–540 | 180
shard-0004 | 541–720 | 180
shard-0005 | 721–900 | 180
shard-0006 | 901–1080 | 180
shard-0007 | 1081–1260 | 180
shard-0008 | 1261–1440 | 180
shard-0009 | 1441–1620 | 180

2.2 Day-to-day validation must require at least 1,620 records, not exactly 1,620 records.

The total record count is taken from WORK_BOARD.yaml total_records.

A legitimate queue top-up may increase the total to 1,621, 1,622 and beyond.

The validator's fixed 1,620-record check is therefore a cutover-baseline check, not a permanent day-to-day rule.

2.3 The day-to-day rule is:

manifest.total_records >= 1620
manifest.total_records == index_entry_count
manifest.total_records == sum(shard.records)

3. Repository layout after cutover

repository/
│
├── WORK_BOARD.yaml
│
├── board/
│   ├── indexes/
│   │   └── records.jsonl
│   │
│   ├── shards/
│   │   ├── shard-0001.yaml
│   │   └── ...
│   │
│   ├── evidence/
│   │   └── <record-id>/
│   │       └── ...
│   │
│   ├── updates/
│   │   └── <change-id>.yaml
│   │
│   └── operations/
│       └── write-journal.jsonl
│
├── board/staging/
│   └── evidence/
│       └── <change-id>/
│
└── scripts/
    ├── build_work_board_manifest.py
    ├── build_sharded_board_update.py
    └── validate_collaboration.py

4. How a coordinator expresses a board change

4.1 A board change is a transaction, not a replacement board.

The coordinator writes a transaction file:

board/updates/<change-id>.yaml

The transaction file is committed together with the generated artifacts in the same board PR.

The transaction file is the human-readable record of intent.
The generated shard, index, manifest and journal files are the machine-verified result.

4.2 Transaction schema — the complete change record

The transaction root has exactly five fields: format, schema_version, change_id, base_commit, requested_by, reason, changes.


Correction: the transaction root has exactly seven fields. The complete set is:

format
schema_version
change_id
base_commit
requested_by
reason
changes

Field | Type | Requirement
format | String | Exactly work-board-update
schema_version | Integer | Exactly 1
change_id | String | Unique, immutable, never reused
base_commit | String | Full 40-character source commit SHA for SHA-1 repositories
requested_by | String | Existing coordinator identity
reason | String | Non-empty human-readable reason
changes | Sequence | One or more operations

Example:

format: work-board-update
schema_version: 1
change_id: CHG-001
base_commit: "<full-main-commit-sha>"
requested_by: coordinator
reason: "Update TASK-001 status"
changes:
  - op: set_fields
    record_id: TASK-001
    fields:
      status: IN_PROGRESS
      owner: sentinel-agent

4.3 Operation types

Exactly one operation type per operation object.

Operation | Purpose
set_fields | Change existing fields of an existing record
append_to_list | Append entries to an existing list field
add_evidence | Stage, copy, hash and attach an evidence reference
add_record | Create one complete new record at the end

No delete operation exists anywhere in this specification.

4.4 set_fields

Changes named fields of an existing record.

Example:

- op: set_fields
  record_id: TASK-001
  fields:
    status: IN_PROGRESS
    owner: sentinel-agent

Rules:

The record ID is immutable.
List fields cannot be overwritten through set_fields; use append_to_list.
The entire record cannot be replaced.
The record_id field cannot be changed.
The ordinal cannot be changed.
The shard assignment cannot be changed.
The record_sha256 and record_bytes fields cannot be changed directly; they are regenerated by the builder.

4.5 append_to_list

Appends entries to an existing list-valued field.

Example:

- op: append_to_list
  record_id: TASK-001
  field: decision_history
  values:
    - "Claimed by sentinel-agent"

This is used for append-only history, claims and operational notes where the original field is list-valued.

Existing entries are unchanged.
The builder appends the new entries in the order given.

4.6 add_evidence

Stages an evidence file, copies it to its permanent location, and attaches a checksummed reference.

Example:

- op: add_evidence
  record_id: TASK-001
  source_path: board/staging/evidence/CHG-001/execution-log.md
  destination_path: board/evidence/TASK-001/execution-log.md
  type: execution_log
  description: "Execution log for TASK-001"

The resulting evidence reference has exactly five fields:

path: board/evidence/TASK-001/execution-log.md
type: execution_log
sha256: "<actual-sha256>"
bytes: 18432
description: "Execution log for TASK-001"

The builder copies the source file byte-for-byte, calculates its actual SHA-256 and byte count, and writes the reference from the measured values.

Coordinator-supplied checksum or byte values cannot override the actual measurements.

Duplicate destination paths are rejected.

The original evidence content is never embedded in the shard.

4.7 add_record

Creates one complete new record at the end of the board.

Example:

- op: add_record
  record:
    record_id: TASK-1621
    status: QUEUED
    owner: unassigned
    title: "Example queued task"

The record must be complete, with all fields required by the existing collaboration rules.

The record_id must not already exist.
The ordinal is assigned by the builder, not by the coordinator.

4.8 Transaction constraints

The change_id must never be reused.
The base_commit must exactly match the current accepted main commit.
A transaction must contain at least one operation.
Operations on the same record are applied in the order declared.
No duplicate set_fields operation for one record in one transaction.
No duplicate add_record operation for one record ID in one transaction.
A record cannot be created and then modified again in the same transaction; include its final values in the add_record operation.
Nothing in a transaction may remove a record, a field, an evidence reference, or a historical list entry.
Every resulting record must pass the existing collaboration validator.


5. Shard assignment — stable ranges, new ordinal windows

5.1 Existing shard assignments are stable.

The nine migration ranges never redistribute because of a status change, a claim, or an evidence addition.

A record stays in the shard that contains its ordinal.

5.2 New ordinal windows

New queue records extend the board after ordinal 1,620.

Window | Ordinals | Maximum records
10 | 1621–1800 | 180
11 | 1801–1980 | 180
12 | 1981–2160 | 180

Each window has a maximum target of 180 records, matching the migration ranges.

5.3 New shard files

New shards receive monotonically increasing IDs, starting at:

board/shards/shard-0010.yaml

Existing shard filenames are never renumbered.

5.4 Byte-based splitting

If a new ordinal window would exceed 524,288 bytes, the builder splits it between complete records only.

The resulting shards keep sequential IDs and contiguous ordinal ranges.

5.5 Oversize rule

An update that would push an existing shard over 524,288 bytes must abort without publishing.

No silent moves, renames, renumbering, repartitioning or evidence drops are permitted.

A shard rebalance requires a separately approved maintenance PR.

6. Manifest regeneration

6.1 The root manifest keeps exactly the same nine top-level fields and schema version 2.

format
schema_version
generation
source_commit
source_legacy_sha256
total_records
record_order
record_index
shards

Example:

format: work-board-index
schema_version: 2
generation: <current-generation>
source_commit: "<accepted-main-commit-sha>"
source_legacy_sha256: "<original-legacy-sha256>"
total_records: <current-total>
record_order: original_legacy_order
record_index:
  path: board/indexes/records.jsonl
  bytes: <index-bytes>
  sha256: "<index-sha256>"
shards:
  - id: shard-0001
    path: board/shards/shard-0001.yaml
    first_ordinal: 1
    last_ordinal: 180
    records: 180
    bytes: <shard-bytes>
    sha256: "<shard-sha256>"

6.2 The generation counter increments exactly once per successful transaction.

new_generation = previous_generation + 1

A rerun of the same transaction against the same base commit must produce byte-identical outputs.

A no-op transaction must fail.

The source_commit now identifies the exact accepted Git base commit the update was built from, not the eventual commit.

This avoids a circular requirement to include the hash of a commit inside a file committed by that same commit.

6.3 The source_legacy_sha256 field stays fixed at the preserved original legacy board's SHA-256.

The preservation branch and tag continue to identify the original immutable migration baseline. They are not updated by day-to-day transactions.

The migration builder's original preservation binding remains the authoritative record of the original 1,620-record board.

6.4 Manifest regeneration rules

The manifest is regenerated from the resulting canonical data.
It is never hand-edited.
The generation increments by exactly one per accepted transaction.
The total_records value is updated when records are added.
The index checksum and byte count are updated.
The affected shard entries are updated.

7. Index regeneration

7.1 The index keeps exactly five fields per entry, in this order:

ordinal
record_id
shard_id
record_sha256
record_bytes

The index remains deterministic UTF-8 JSONL.

7.2 The index generator must preserve every unchanged JSONL line byte-for-byte wherever possible. The coordinator must not reformat the index.

Changed records receive a new canonical hash and an updated index entry.

Unchanged records keep their ordinal, record ID, shard assignment, hash and byte count.

7.3 New records take ordinal current_total_records + 1.

The first queue top-up record takes ordinal 1,621.
The total_records value becomes 1,621.

New records are appended to the next ordinal window.
They are never inserted into an old range.

7.4 The index size limit is 1,048,576 bytes.

Do not compress it into an opaque payload, remove fields or partition it without a separately approved design change.


8. Write journal — append-only, one entry per changed record

8.1 Each journal entry has exactly seven fields:

change_id
base_commit
generation
record_id
shard_id
before_sha256
after_sha256

Example:

{"change_id":"CHG-001","base_commit":"<full-base-commit-sha>","generation":2,"record_id":"TASK-001","shard_id":"shard-0001","before_sha256":"<previous-record-hash>","after_sha256":"<new-record-hash>"}

For a new record, before_sha256 is null.

For an existing record, before_sha256 must contain its previous canonical hash.

The journal must contain one entry per changed record, even when one transaction changes multiple fields of the same record.

No timestamps or random identifiers are permitted in journal entries.
The Git commit provides the authoritative timestamp.

8.2 The journal is append-only.

Entries are appended as part of the same atomic PR.
Existing entries are never rewritten.

8.3 The journal is not the canonical record source.

It is the audit trail that makes a change recoverable and reviewable.
The canonical record always lives in its shard.

9. Builder tool — scripts/build_sharded_board_update.py

9.1 The builder is scripts/build_sharded_board_update.py.

It reuses the migration builder's Canonical YAML v1 serializer, record-ID validation, deterministic JSONL serializer, shard serialization, manifest schema-v2 serialization, SHA-256 functions and size checks.

One shared implementation must be used, not two competing serializers.

Mode flags:

--plan: Read-only preview.
--apply: Build and atomically publish candidate files into the working tree.
--verify: Read-only verification of the resulting artifacts against the transaction and base commit.

Exactly one mode is required.
No --force flag is permitted.

9.2 CLI flags

Flag | Type | Description
--change | Path | Transaction file to apply
--base-commit | String | Full accepted main commit SHA
--repo-root | Path | Repository root (default .)

The builder uses the canonical paths WORK_BOARD.yaml, board/indexes/records.jsonl, board/shards, board/operations/write-journal.jsonl, board/evidence and board/staging/evidence.

9.3 Plan command

BASE="$(git rev-parse origin/main)"

python scripts/build_sharded_board_update.py \
  --plan \
  --change board/updates/CHG-001.yaml \
  --base-commit "$BASE" \
  --repo-root .

Expected output:

Change: CHG-001
Base commit: <full-sha>
Current generation: 1
Proposed generation: 2
Records changed: 1
Affected shards: shard-0001
Manifest after: <= 262144 bytes
Shard after: <= 524288 bytes

9.4 Apply command

python scripts/build_sharded_board_update.py \
  --apply \
  --change board/updates/CHG-001.yaml \
  --base-commit "$BASE" \
  --repo-root .

The builder must generate all outputs under a temporary directory, verify the candidate, then publish them atomically.

Publish order:

New evidence files.
Modified and new shard files.
board/indexes/records.jsonl.
board/operations/write-journal.jsonl.
WORK_BOARD.yaml last.

The manifest is the root pointer. It must never advertise a candidate generation until its index and shards are published and verified.

9.5 Verify command

python scripts/build_sharded_board_update.py \
  --verify \
  --change board/updates/CHG-001.yaml \
  --base-commit "$BASE" \
  --repo-root .

Expected output:

Change: CHG-001
Changed records: 1
Affected shards: 1
Record hash comparison: PASS
Index verification: PASS
Manifest verification: PASS
Journal verification: PASS
Verification: PASS

10. Files changed per PR type

10.1 A status flip or claim changes:

board/updates/<change-id>.yaml
board/shards/<assigned-shard>.yaml
board/indexes/records.jsonl
WORK_BOARD.yaml
board/operations/write-journal.jsonl

No other shard may change.
Unrelated shards must remain byte-identical.

10.2 A queue top-up changes:

board/updates/<change-id>.yaml
board/shards/<new-shard>.yaml
board/indexes/records.jsonl
WORK_BOARD.yaml
board/operations/write-journal.jsonl

Existing shard ranges are untouched.

10.3 An evidence addition changes:

board/updates/<change-id>.yaml
board/evidence/<record-id>/<filename>
board/shards/<assigned-shard>.yaml
board/indexes/records.jsonl
WORK_BOARD.yaml
board/operations/write-journal.jsonl

10.4 File-change table

Change type | Transaction | Evidence | Shard | Index | Manifest | Journal
Status flip | Yes | No | Assigned shard only | Yes | Yes | Yes
Claim | Yes | No | Assigned shard only | Yes | Yes | Yes
Queue top-up | Yes | No | New shard only | Yes | Yes | Yes
Evidence addition | Yes | Yes | Assigned shard only | Yes | Yes | Yes


11. Byte budgets per board PR

11.1 The migration's original whole-board base64 ceiling no longer applies to the entire logical board, but every storage unit keeps its own hard limit.

Limit | Exact value
Manifest | <= 262144 bytes
Shard | <= 524288 bytes
Index | <= 1048576 bytes
Normal bridge operation | <= 1048576 bytes
Individual evidence response | <= 1048576 bytes
Transaction file | <= 65536 bytes
Record mutations per transaction | <= 180
New records per ordinary queue-top-up PR | <= 180

The transaction and index limits are additional day-to-day operational controls introduced by this specification.

11.2 Every board PR must satisfy:

manifest_after <= 262144

every_shard_after <= 524288

index_after <= 1048576

normal_operation_after <= 1048576

There is no requirement that the aggregate GitHub PR diff be less than the original base64 transport ceiling.

11.3 Evidence files larger than 1 MiB are permitted in Git, but the bridge must retrieve them in bounded chunks.

get_evidence(record_id, evidence_id, offset, limit)

No single response may exceed 1 MiB raw.

The full-file checksum must still be verified.

Do not reject valuable historical evidence merely because it cannot be retrieved in one bridge response.

11.4 Every board PR must generate a size report:

board/staging/updates/<change-id>-size-report.json

The report must contain:

change_id
base_commit
result_generation
changed_record_count
changed_shard_ids
changed_shard_sizes
root_manifest_bytes
index_bytes
normal_operation_bytes
transaction_bytes

12. Validator in sharded mode for a board PR

12.1 Production-mode validation uses:

BOARD_STORAGE_MODE=sharded
BOARD_MANIFEST_PATH=WORK_BOARD.yaml
BOARD_MIN_RECORDS=1620

Command:

BOARD_STORAGE_MODE=sharded \
BOARD_MANIFEST_PATH=WORK_BOARD.yaml \
BOARD_MIN_RECORDS=1620 \
python scripts/validate_collaboration.py

Expected:

Exit code: 0
Records: >= 1620
Duplicate IDs: 0
Missing records: 0
Invalid references: 0

BOARD_MIN_RECORDS is the day-to-day minimum.
BOARD_EXPECTED_RECORDS, when supplied, requires an exact match and is used only for the migration cutover fixture.

This explicitly supersedes the migration-only exact-count restriction in the earlier validator specification.

12.2 Required CI checks

All of the following must be green:

Sharded Collaboration Validator
Sharded Manifest/Index/Shard Integrity
Sharded Update Transaction Verification
Canonical Record Hash Verification
Evidence Integrity
Append-only Journal Verification
Existing Collaboration Rules
Monorepo Structure and Safety CI
Python Import and Syntax Checks
Required FRIDAY Universe CI

The legacy regression test must also remain green, using the preserved legacy fixture.

The legacy regression test proves rollback compatibility. It does not prove sharded-update correctness.

However, CI must not run the normal legacy reader against the post-cutover manifest as though it were a legacy record collection.

12.3 Transaction verification command in CI

python scripts/build_sharded_board_update.py \
  --verify \
  --change "board/updates/${CHANGE_ID}.yaml" \
  --base-commit "$PR_BASE_SHA" \
  --repo-root .

The command uses the actual GitHub PR base SHA.

A stale base is a failed check, even if all files parse.


13. Concurrency — one active generated board-update PR at a time

13.1 Only one generated board-update PR may be active at a time.

A second board-update request must wait until the first merges.

13.2 CI must enforce freshness:

transaction.base_commit == pull_request.base.sha

manifest.source_commit == transaction.base_commit

13.3 Race scenario

PR-1 and PR-2 are both built from COMMIT-A.
PR-1 merges first, producing COMMIT-B.
PR-2 is now stale and must be rebuilt from COMMIT-B.

13.4 Never manually resolve a conflict in a generated manifest or index file.

Rebuild the transaction from the new base commit.

13.5 Concurrency control in CI:

concurrency:
  group: sharded-board-writer-${{ github.repository }}
  cancel-in-progress: false

This is a CI concurrency group, not a lock on GitHub merges.
The stale-base check in Section 13.2 remains mandatory.

14. Failure modes unique to sharded mode

Failure mode | Detection | Required response
Stale manifest | manifest.source_commit != transaction.base_commit | Reject the PR; rebuild against the latest main commit
Shard hash mismatch | Shard SHA-256 does not match the manifest entry | Stop; do not repair the hash manually
Record hash mismatch | Canonical record hash does not match the index entry | Reject the PR; investigate the changed record
Missing index entry | Index count != manifest.total_records | Reject the PR; regenerate the index
Duplicate record ID | Same record_id appears more than once | Reject the PR; remove the duplicate
Manifest too large | manifest_bytes > 262144 | Reject the PR; investigate the metadata or index design
Shard too large | shard_bytes > 524288 | Abort the transaction; a separately reviewed rebalance is required
Index too large | index_bytes > 1048576 | Stop queue expansion; redesign the index
Missing evidence | Referenced evidence file does not exist | Reject the PR; restore the correct original file
Evidence checksum mismatch | Evidence SHA-256 does not match its reference | Reject the PR; never replace the reference with the wrong checksum
Duplicate change ID | change_id already exists in board/updates/ | Reject the PR; use a new change ID
Two PRs from the same base | Second PR built from a stale base commit | Reject the stale PR; rebuild from the new main commit
Incorrect generation | result_generation != previous_generation + 1 | Reject the PR; rebuild with the correct generation
Partial output publication | Temporary files remain after a failed build | Roll back the temporary publication and rebuild
Collaboration rule failure | Existing state, owner or evidence-key rule fails | Reject the PR; correct the requested data

14.1 Stale source recovery

Fetch the latest main commit.
Rebuild the transaction from the new base.
Re-run --plan, --apply and --verify.
Re-run sharded validation.

14.2 Shard or record hash mismatch recovery

Do not edit the manifest or index by hand.
Identify the affected record and shard.
Rebuild from the transaction and the current base commit.
If the mismatch persists, stop and investigate the canonical serialization.

14.3 Two-PR race recovery

The second transaction must be semantically reapplied to current canonical records, not merely replayed against stale file contents.

If the first transaction changed the same record, obtain a new logical decision before applying the second transaction.

15. Worked example — one status flip end to end

Illustrative values are used for the record ID, state and commit hashes. The engineer must substitute the actual repository values.

The change: TASK-042 moves from QUEUED to IN_PROGRESS and is claimed by sentinel-agent.

15.1 Current state

TASK-042 is ordinal 42 in shard-0001.

Shard record:

record_id: TASK-042
status: QUEUED
owner: unassigned
title: "Example task"

Manifest:

generation: 1
source_commit: "<previous-source-commit>"
total_records: 1620

Index entry:

{"ordinal":42,"record_id":"TASK-042","shard_id":"shard-0001","record_sha256":"<old-record-sha256>","record_bytes":812}


15.2 Transaction

File: board/updates/CHG-STATUS-001.yaml

format: work-board-update
schema_version: 1
change_id: CHG-STATUS-001
base_commit: "<BASE>"
requested_by: coordinator
reason: "Update TASK-042 status"
changes:
  - op: set_fields
    record_id: TASK-042
    fields:
      status: IN_PROGRESS
      owner: sentinel-agent

15.3 Plan

BASE="$(git rev-parse origin/main)"

python scripts/build_sharded_board_update.py \
  --plan \
  --change board/updates/CHG-STATUS-001.yaml \
  --base-commit "$BASE" \
  --repo-root .

Expected output:

Change: CHG-STATUS-001
Base commit: <BASE>
Current generation: 1
Proposed generation: 2
Records changed: 1
Affected shards: shard-0001
Manifest after: <= 262144 bytes
Shard after: <= 524288 bytes

15.4 Apply

python scripts/build_sharded_board_update.py \
  --apply \
  --change board/updates/CHG-STATUS-001.yaml \
  --base-commit "$BASE" \
  --repo-root .

The builder reads the record, changes only its status and owner, and regenerates the affected integrity artifacts.

15.5 Verify

python scripts/build_sharded_board_update.py \
  --verify \
  --change board/updates/CHG-STATUS-001.yaml \
  --base-commit "$BASE" \
  --repo-root .

Expected output:

Change: CHG-STATUS-001
Changed records: 1
Affected shards: 1
Record hash comparison: PASS
Index verification: PASS
Manifest verification: PASS
Journal verification: PASS
Verification: PASS

15.6 Journal entry

{"change_id":"CHG-STATUS-001","base_commit":"<BASE>","generation":2,"record_id":"TASK-042","shard_id":"shard-0001","before_sha256":"<old-record-sha256>","after_sha256":"<new-record-sha256>"}

15.7 Inspect the result

git status --short
git diff --stat
git diff -- board/shards/shard-0001.yaml
git diff -- board/indexes/records.jsonl
git diff -- WORK_BOARD.yaml
git diff -- board/operations/write-journal.jsonl

Exactly six files are touched:

board/updates/CHG-STATUS-001.yaml
board/shards/shard-0001.yaml
board/indexes/records.jsonl
WORK_BOARD.yaml
board/operations/write-journal.jsonl
board/staging/updates/CHG-STATUS-001-size-report.json

No other shard changes.
Every other shard must remain byte-identical.

15.8 Validate

BOARD_STORAGE_MODE=sharded \
BOARD_MANIFEST_PATH=WORK_BOARD.yaml \
BOARD_MIN_RECORDS=1620 \
python scripts/validate_collaboration.py

Expected:

Exit code: 0
Records: 1620
Duplicate IDs: 0
Missing records: 0
Invalid references: 0
Collaboration validation: PASS

15.9 Commit and open the PR

git add board/updates/CHG-STATUS-001.yaml
git add board/shards/shard-0001.yaml
git add board/indexes/records.jsonl
git add WORK_BOARD.yaml
git add board/operations/write-journal.jsonl
git add board/staging/updates/CHG-STATUS-001-size-report.json

git diff --cached --check

git commit -m "Update TASK-042 status through sharded board builder"

git push -u origin board/CHG-STATUS-001

gh pr create \
  --base main \
  --head board/CHG-STATUS-001 \
  --title "Board update — TASK-042 status change" \
  --body "Status flip for TASK-042 from QUEUED to IN_PROGRESS, claimed by sentinel-agent. Generation 1 to 2. One shard changed."

15.10 Read-back

get_record("TASK-042")

The returned record must show:

status: IN_PROGRESS
owner: sentinel-agent

The previous status remains recoverable through Git history and the transaction's previous canonical hash.

Worked-example acceptance: Exactly one logical status change is applied, exactly one existing shard changes, the index and manifest are regenerated, and no other shard changes.

16. Worked example — evidence addition

16.1 Transaction

File: board/updates/CHG-EVIDENCE-001.yaml

format: work-board-update
schema_version: 1
change_id: CHG-EVIDENCE-001
base_commit: "<BASE>"
requested_by: coordinator
reason: "Attach execution log to TASK-042"
changes:
  - op: add_evidence
    record_id: TASK-042
    source_path: board/staging/evidence/CHG-EVIDENCE-001/execution-log.md
    destination_path: board/evidence/TASK-042/execution-log.md
    type: execution_log
    description: "Execution log for TASK-042"

16.2 Stage, copy and hash

The builder copies the source file to the permanent evidence location and calculates its actual checksum and byte count.

The record receives only the five-field reference:

evidence_refs:
  - path: board/evidence/TASK-042/execution-log.md
    type: execution_log
    sha256: "<calculated-sha256>"
    bytes: 18432
    description: "Execution log for TASK-042"

The evidence content itself is never embedded in the shard.

16.3 Files changed

board/updates/CHG-EVIDENCE-001.yaml
board/evidence/TASK-042/execution-log.md
board/shards/shard-0001.yaml
board/indexes/records.jsonl
WORK_BOARD.yaml
board/operations/write-journal.jsonl

16.4 Validation

BOARD_STORAGE_MODE=sharded \
BOARD_MANIFEST_PATH=WORK_BOARD.yaml \
BOARD_MIN_RECORDS=1620 \
python scripts/validate_collaboration.py

Expected:

Evidence files found: PASS
Evidence byte counts: PASS
Evidence SHA-256: PASS
Record canonical hash: PASS
Index verification: PASS
Manifest verification: PASS

17. Worked example — queue top-up

17.1 Transaction

File: board/updates/CHG-QUEUE-001.yaml

format: work-board-update
schema_version: 1
change_id: CHG-QUEUE-001
base_commit: "<BASE>"
requested_by: coordinator
reason: "Add three queued tasks"
changes:
  - op: add_record
    record:
      record_id: TASK-1621
      status: QUEUED
      owner: unassigned
      title: "Example queued task"
  - op: add_record
    record:
      record_id: TASK-1622
      status: QUEUED
      owner: unassigned
      title: "Example queued task"
  - op: add_record
    record:
      record_id: TASK-1623
      status: QUEUED
      owner: unassigned
      title: "Example queued task"

The example fields are illustrative. All records must conform to the actual repository schema, including required fields, state values and owner rules.

17.2 New ordinals

Current records: 1620
Records added: 3

New ordinals:
  TASK-1621: 1621
  TASK-1622: 1622
  TASK-1623: 1623

New shard: shard-0010
Manifest records: 1623

17.3 Files changed

board/updates/CHG-QUEUE-001.yaml
board/shards/shard-0010.yaml
board/indexes/records.jsonl
WORK_BOARD.yaml
board/operations/write-journal.jsonl

Existing shard ranges are untouched.

17.4 Validation

BOARD_STORAGE_MODE=sharded \
BOARD_MANIFEST_PATH=WORK_BOARD.yaml \
BOARD_MIN_RECORDS=1620 \
python scripts/validate_collaboration.py

Expected:

Manifest records: 1623
Index records: 1623
Shard records: 1623
Duplicate IDs: 0
Missing ordinals: 0

17.5 Acceptance

A successful queue top-up is therefore an ordinary sharded board PR, not a migration or board-rebuild operation.


18. Exit codes and failure output

18.1 The updater must use the following fixed exit codes.

Exit code | Meaning
0 | Success
2 | Invalid CLI arguments or incompatible flag combination
3 | Stale base commit or provenance failure
4 | Invalid transaction schema or invalid operation
5 | Missing record, duplicate record ID, or invalid record operation
6 | Shard boundary or shard size failure
7 | Evidence path, size or checksum failure
8 | Existing manifest, index or shard integrity failure
9 | Manifest, index, transaction or operation size-budget failure
10 | Atomic publication or filesystem failure
11 | Reused change ID or duplicate journal entry
12 | Unexpected internal error or dependency failure

18.2 Failures must produce exactly one structured JSON object on standard error.

Required fields:

status
exit_code
error
change_id
base_commit
message
file (when applicable)
record_id (when applicable)

No Python tracebacks may be printed for expected failures.

If publication fails, restore the previous manifest, index, shards and journal from the transaction's rollback directory.

A partial generation must never become an accepted PR state.

19. One transaction, one commit

One accepted base commit produces one change transaction.
One change transaction produces one generation increment.
One generation increment produces one board PR.

Accepted main
    |
    v
Coordinator change request
    |
    v
--plan
    |
    v
--apply
    |
    v
--verify
    |
    v
Validator (sharded)
    |
    v
PR review and merge
    |
    v
New accepted main

19.1 The change request, modified shards, index, manifest and journal must all be present in that same commit.

A second change must wait for the active PR to merge and must be rebuilt from the new main commit.

20. Day-to-day coordinator checklist

Before creating a board-update PR:

Fetch the latest main commit.
Write the transaction file.
Run --plan and confirm the expected generation.
Run --apply and confirm the affected files.
Run --verify and confirm PASS.
Run sharded validation and confirm exit code 0.
Confirm the size report is within every budget.

Before merging a board-update PR:

Confirm the transaction base commit matches the PR base.
Confirm exactly one active generated board-update PR.
Confirm all required CI checks are green.
Confirm the legacy regression test is green.
Confirm no unrelated shard changed.
Confirm no record was deleted.
Confirm no evidence was deleted.

After merging a board-update PR:

Confirm the new generation is the accepted generation.
Confirm the write journal contains the change.
Confirm get_record returns the updated record.
Confirm the next coordinator starts from the new main commit.

21. Final implementation contract

The responsibilities of the day-to-day builder are deliberately narrow.
scripts/build_sharded_board_update.py must apply one coordinator transaction to the current accepted board and regenerate the affected integrity artifacts deterministically.

Its fundamental invariants are:

CANONICAL RECORD STORAGE
    = board/shards/

ROOT MANIFEST
    = WORK_BOARD.yaml

RECORD INDEX
    = board/indexes/records.jsonl

EVIDENCE
    = board/evidence/

TRANSACTIONS
    = board/updates/<change-id>.yaml

WRITE JOURNAL
    = board/operations/write-journal.jsonl

MANIFEST <= 262144 bytes

SHARD <= 524288 bytes

INDEX <= 1048576 bytes

NORMAL BRIDGE OPERATION <= 1048576 bytes

TOTAL RECORDS >= 1620

MANIFEST TOTAL == INDEX COUNT == SHARD RECORD COUNT

ONE ACCEPTED BASE COMMIT -> ONE CHANGE TRANSACTION -> ONE GENERATION INCREMENT

ONE ACTIVE GENERATED BOARD-UPDATE PR AT A TIME

NO record deletion
NO evidence deletion
NO silent history loss
NO unverified record replacement
NO partial publication

The script must never rebuild the entire board from the legacy source.
The script must never renumber existing shards.
The script must never insert a new record into an old ordinal range.
The script must never delete a record.
The script must never delete evidence.
The script must never silently rewrite history.

Final acceptance criterion: An engineer implementing this specification must be able to apply a coordinator transaction, regenerate the affected shard, index, manifest and journal, verify the result, and merge a board PR that changes only the affected storage units.

After cutover, coordinators must update records, not rebuild boards.

A status flip changes one canonical record in one shard. A claim changes the relevant ownership field in the same record.

The index and root manifest are regenerated from the resulting canonical data. The write journal records the change.

This makes routine board operations bounded, deterministic, auditable and recoverable, while preserving the complete historical record.

The complete board is the logical union of its manifest, index, shards and evidence — not a single YAML file.
