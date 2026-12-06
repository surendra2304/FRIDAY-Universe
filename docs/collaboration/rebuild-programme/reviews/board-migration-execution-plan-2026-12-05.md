PLAN CHUNK 1
WORK_BOARD.yaml — Hybrid Migration Execution Plan
Coordinator Runbook: Preservation, Manifest, Sharding, Validation and Cutover

Programme: WORK_BOARD.yaml structural migration
Selected architecture: Option C — Hybrid indexed and sharded board
Execution model: Sequential, independently reviewable GitHub PRs with a controlled final cutover
Priority: Urgent — current bridge transport is effectively exhausted.

0. Updated baseline and execution rules

The original design used 1,619 records. The current execution baseline is 1,620 records.

Measurement | Current state
Records | 1,620
Approximate raw board size | 3.15 MB
Base64 transport ceiling | 4,193,996 characters
Latest base64 payload | Approximately 4,193,984 characters
Remaining headroom | Approximately 12 characters
Approximate decoded headroom | 9 bytes
Target root manifest | ≤ 256 KiB
Maximum individual shard | ≤ 512 KiB
Maximum normal bridge operation | ≤ 1 MiB raw

The 12-character headroom is not usable operating capacity. The existing board must be treated as being at its hard limit.

The coordinator must use actual measurements from the current Git commit rather than relying on the approximate figures above.

Non-negotiable rules

- All 1,620 current records must survive the migration.
- No historical evidence, decisions, fields or record relationships may be discarded.
- The original board must be recoverable byte-for-byte.
- Git history must remain intact. No force-pushes, history rewriting or destructive cleanup.
- Shards and archives must remain inside the GitHub repository.
- No bridge operation may silently truncate, omit or partially return board data.
- The old monolithic reader must remain available as the rollback implementation.
- The root manifest and every shard must be verified before the live bridge changes storage mode.
- Migration steps must not create a temporary transfer-size increase.

Execution principle

Separate the work into three phases:

Phase A — Prepare: Preserve the existing source, build the manifest, create shards and update validators without changing the live board entrypoint.

Phase B — Prove: Read the legacy and sharded versions independently and establish complete equivalence.

Phase C — Switch: Change the root entrypoint and bridge mode during a controlled maintenance window.

The live legacy board remains authoritative until Phase C succeeds.

1. Preservation step — immutable recovery baseline
MANDATORY FIRST STEP

Objective: Make the complete current 1,620-record board recoverable byte-for-byte before any transformation begins.

1.1 Establish the exact source commit

The coordinator must start from the latest accepted main commit.

Bash
git fetch origin
git switch main
git pull --ff-only origin main

git status --short

The working tree must be clean.

Resolve and record the exact source commit:

Bash
BASE=$(git rev-parse HEAD)

echo "BASE_COMMIT=$BASE"

git rev-parse "$BASE:WORK_BOARD.yaml"
sha256sum WORK_BOARD.yaml
wc -c WORK_BOARD.yaml

Record these four values in the migration evidence:

- Full Git commit SHA (BASE).
- Git blob SHA of WORK_BOARD.yaml.
- SHA-256 of the actual file bytes.
- Exact raw byte count.

Also record the bridge's actual serialized base64 character count.

Do not estimate the base64 size from the raw file size.

1.2 Create the preservation branch and immutable tag

Create a dedicated preservation branch pointing to the exact baseline commit:

Bash
SHORT=${BASE:0:8}

BACKUP_BRANCH="preserve/work-board-1620-${SHORT}"

git branch "$BACKUP_BRANCH" "$BASE"

git push origin "$BACKUP_BRANCH"

Create an annotated preservation tag:

Bash
BACKUP_TAG="work-board-pre-shard-20261205-${SHORT}"

git tag -a "$BACKUP_TAG" "$BASE" \
  -m "Immutable pre-migration WORK_BOARD.yaml baseline: 1620 records"

git push origin "$BACKUP_TAG"

The branch and tag must both point to the same exact commit.

Repository administrators should protect the preservation branch and tag against deletion or replacement.

Important: These references preserve the existing Git commit and its original blob. The coordinator does not need to duplicate the 3.15 MB board into another active board file, which could introduce unnecessary transport overhead.

1.3 Verify byte-for-byte recovery

Extract the board directly from the preservation tag:

Bash
git show "$BACKUP_TAG:WORK_BOARD.yaml" \
  > /tmp/WORK_BOARD.pre-migration.yaml

Compare it with the original:

Bash
cmp WORK_BOARD.yaml /tmp/WORK_BOARD.pre-migration.yaml

sha256sum WORK_BOARD.yaml
sha256sum /tmp/WORK_BOARD.pre-migration.yaml

Both SHA-256 values must match exactly.

Also verify:

Bash
git rev-parse "$BACKUP_TAG"
git rev-parse "$BACKUP_BRANCH"

Both must equal $BASE.

1.4 Create the migration branch

Only after preservation verification succeeds:

Bash
git switch -c migration/work-board-hybrid "$BASE"
git push -u origin migration/work-board-hybrid

All migration work proceeds through this branch and its reviewable PRs.

Preservation acceptance gate

Check | Required result
Baseline commit recorded | Pass
Git blob SHA recorded | Pass
Raw SHA-256 recorded | Pass
Raw file byte count recorded | Pass
Backup branch pushed | Pass
Annotated tag pushed | Pass
Branch and tag point to baseline | Pass
Extracted snapshot byte comparison | Exact match
Original record count | 1,620

STOP CONDITION: If any check fails, do not proceed to manifest generation or modify the live board.

2. Manifest build — root entrypoint and per-record inventory

Objective: Build a compact manifest that describes the complete sharded board without storing the complete records inside the manifest.

2.1 Proposed file layout

Build the candidate structure separately from the active legacy file:

Plain text
repository/
│
├── WORK_BOARD.yaml                 # Legacy until cutover
│
├── board/
│   ├── staging/
│   │   └── WORK_BOARD.manifest.yaml
│   │
│   ├── indexes/
│   │   └── records.jsonl
│   │
│   ├── shards/
│   │   ├── shard-0001.yaml
│   │   └── ...
│   │
│   └── evidence/
│       └── ...
│
└── scripts/
    ├── build_work_board_manifest.py
    ├── split_work_board.py
    └── validate_collaboration.py

The staging manifest does not replace the live WORK_BOARD.yaml during preparation.

At cutover, the verified manifest becomes the root WORK_BOARD.yaml.

2.2 Root manifest fields

The root manifest must contain:

YAML
format: work-board-index
schema_version: 2

generation: 1
source_commit: "<baseline-commit-sha>"
source_legacy_sha256: "<original-board-sha256>"

total_records: 1620
record_order: original_legacy_order

record_index:
  path: board/indexes/records.jsonl
  bytes: 0
  sha256: "<index-sha256>"

shards: []

Each shard entry must contain:

- id
- path
- first_ordinal
- last_ordinal
- records
- bytes
- sha256

The actual values must be generated from the finished files. No manually estimated shard sizes or record counts may be committed.

2.3 Per-record index fields

The separate records.jsonl file must contain exactly one index entry for every original record.

Each entry must identify:

Field | Purpose
ordinal | Original position in the legacy board
record_id | Immutable original record ID
shard_id | Assigned canonical shard
record_sha256 | Hash of the canonical complete record
record_bytes | Serialized record size

The index is a locator and integrity structure, not an alternative source of record content.

The full record remains in its assigned shard.

2.4 Size budget

The hard root-manifest limit is:

256 KiB = 262,144 bytes.

The manifest must be measured using its actual committed serialization.

The per-record index must also be measured and validated independently. Use compact deterministic JSONL to avoid unnecessary formatting overhead.

If the record index itself exceeds 256 KiB, divide it into deterministic index partitions and list those partitions in the root manifest. Never solve an index-size problem by removing record IDs or hashes.

The bridge must never need to load all shards just to resolve a single record.

PLAN CHUNK 2
2.5 Manifest generation procedure

Generate the manifest and index from the immutable baseline snapshot, not from a hand-edited copy.

Proposed command:

Bash
python scripts/build_work_board_manifest.py \
  --source /tmp/WORK_BOARD.pre-migration.yaml \
  --source-commit "$BASE" \
  --output board/staging/WORK_BOARD.manifest.yaml \
  --index-output board/indexes/records.jsonl

The generator must:

- Parse the legacy board using the same YAML interpretation as the existing validator.
- Enumerate all records in their original order.
- Extract every immutable record ID.
- Reject duplicate or missing IDs.
- Generate canonical per-record hashes.
- Record each record's original ordinal.
- Assign each record to its planned shard.
- Generate the per-record index.
- Generate the manifest and its shard metadata.
- Produce a size and integrity report.

The generator must be deterministic. Running it twice against the same baseline must produce identical output bytes.

2.6 Verify the manifest against the legacy source

The following conditions must hold:

Plain text
legacy_record_count = 1620
manifest_record_count = 1620
index_record_count = 1620

unique_legacy_ids = 1620
unique_index_ids = 1620

legacy_ID_set = index_ID_set

legacy_order = index_ordinal_order

For every record:

Plain text
legacy_record_sha256
    ==
index_record_sha256

The final manifest must also satisfy:

Plain text
manifest_size <= 262144 bytes

No missing records, duplicate IDs, invalid references or hash mismatches are permitted.

Manifest acceptance gate:

- Exact source commit identified.
- Exact source board checksum recorded.
- All 1,620 IDs represented.
- Per-record index complete.
- Every record assigned to a shard.
- Deterministic generation confirmed.
- Manifest within 256 KiB.
- All integrity checks pass.

The candidate manifest can now be reviewed in an ordinary PR. It must not yet replace the live board.

3. Shard split — deterministic record ranges

Objective: Store all canonical records in separate, manageable YAML files while preserving their original ordering and contents.

3.1 Partitioning rule

Use the record's original ordinal in the 1,620-record legacy board.

Do not sort by status, completion date, agent or priority during migration.

This avoids accidental reordering and keeps the mapping directly comparable with the original board.

The initial shard plan is nine contiguous ranges of 180 records each:

Shard | Original record ordinals | Initial record count
shard-0001 | 0001–0180 | 180
shard-0002 | 0181–0360 | 180
shard-0003 | 0361–0540 | 180
shard-0004 | 0541–0720 | 180
shard-0005 | 0721–0900 | 180
shard-0006 | 0901–1080 | 180
shard-0007 | 1081–1260 | 180
shard-0008 | 1261–1440 | 180
shard-0009 | 1441–1620 | 180
Total | 0001–1620 | 1,620

These are initial candidate boundaries, not permission to exceed the byte limit.

3.2 Hard shard-size rule

Every shard must satisfy:

Plain text
shard_bytes <= 524288

That is:

512 KiB maximum raw size per shard.

The splitting script must calculate actual serialized bytes after writing the shard.

If any initial 180-record range exceeds 512 KiB:

- Split that range at a record boundary.
- Preserve the original ordinal order.
- Create additional sequential shard files.
- Update the manifest and index.
- Recalculate every affected checksum and byte count.

Never split a record silently between two shards.

If a single record exceeds 512 KiB, first externalize its independently retrievable bulky evidence. If its irreducible canonical record still exceeds the limit, stop and design an explicit record-fragment/reassembly representation before proceeding. An oversized shard must never be accepted as an exception.

3.3 Physical repository layout

The final layout should be:

Plain text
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
│   │   ├── shard-0002.yaml
│   │   ├── shard-0003.yaml
│   │   ├── shard-0004.yaml
│   │   ├── shard-0005.yaml
│   │   ├── shard-0006.yaml
│   │   ├── shard-0007.yaml
│   │   ├── shard-0008.yaml
│   │   ├── shard-0009.yaml
│   │   └── ...
│   │
│   └── evidence/
│       └── <record-id>/
│           └── ...
│
├── archive/
│   └── board-snapshots/
│       └── README.md
│
└── scripts/
    ├── build_work_board_manifest.py
    ├── split_work_board.py
    └── validate_collaboration.py

archive/board-snapshots/README.md should identify the preservation tag, backup branch, baseline commit and recovery procedure. The actual byte-for-byte snapshot remains recoverable from the Git object referenced by the preservation tag.

3.4 Evidence externalization

For any large evidence fields moved out of a record:

- Preserve the original payload exactly.
- Use a stable repository path.
- Calculate SHA-256.
- Record byte size.
- Add the corresponding reference to the canonical record.
- Verify that the bridge can retrieve the evidence.

Do not summarize the evidence during migration.

Do not remove a decision, rationale or historical explanation simply because it is large.

3.5 Shard generation and verification

Proposed command:

Bash
python scripts/split_work_board.py \
  --source /tmp/WORK_BOARD.pre-migration.yaml \
  --output board/shards/ \
  --index board/indexes/records.jsonl \
  --max-shard-bytes 524288 \
  --target-records 180

The script must emit a report containing:

- Shard ID.
- First and last record ordinal.
- Record count.
- Actual byte count.
- SHA-256 checksum.
- Largest individual record size.
- Number of externalized evidence files.

All 1,620 ordinals must be covered exactly once, with no range gaps or overlaps.

3.6 Shard PR strategy

Do not introduce all shard files in one unnecessarily large PR.

Stage the files in sequential PR groups while keeping the active legacy WORK_BOARD.yaml unchanged:

- PR group 1: manifest generator, schema and index generation.
- PR group 2 onward: shard files in bounded groups.
- Final preparation PR: complete shard inventory, evidence references and generated checksums.

These preparation PRs may add repository files, but must not increase the active legacy board's bridge payload.

Before staging the shard groups, verify that the bridge does not automatically serialize every file under board/ as one combined payload. If it does, bulk shard staging must use GitHub's normal Git/PR path rather than the legacy whole-board bridge transport.

4. Validator changes — scripts/validate_collaboration.py

Objective: Make the validator understand both storage formats while preserving the existing validation rules.

4.1 Storage-mode configuration

Introduce:

Plain text
BOARD_STORAGE_MODE=legacy
BOARD_STORAGE_MODE=sharded

The default remains:

Plain text
BOARD_STORAGE_MODE=legacy

until the cutover has been approved.

Add an optional manifest-path override for staging and shadow verification:

Plain text
BOARD_MANIFEST_PATH=board/staging/WORK_BOARD.manifest.yaml

At cutover, the normal manifest path becomes:

Plain text
WORK_BOARD.yaml

4.2 Legacy-mode requirements

When:

Plain text
BOARD_STORAGE_MODE=legacy

the validator must:

- Read the existing monolithic WORK_BOARD.yaml.
- Apply the current schema and collaboration checks.
- Preserve existing ID, status, relationship and other validation behavior.
- Return the same logical record structure expected by existing consumers.
- Continue supporting the original pre-migration board.
- Do not remove or rewrite the legacy reader as part of this migration.

Legacy mode is the rollback implementation, not merely a temporary test fixture.

4.3 Sharded-mode requirements

When:

Plain text
BOARD_STORAGE_MODE=sharded

the validator must:

- Parse the root manifest.
- Check the supported format and schema versions.
- Load the record index.
- Resolve all shard paths relative to the repository root.
- Reject path traversal or references outside the repository.
- Check that every referenced shard exists.
- Verify shard byte sizes and SHA-256 checksums.
- Enforce the 512 KiB shard limit.
- Enforce the 256 KiB manifest limit.
- Validate the total record count of 1,620.
- Validate global record-ID uniqueness.
- Ensure the index maps every record to exactly one shard.
- Ensure ordinal ranges have no gaps or overlaps.
- Verify every record's canonical hash.
- Verify evidence paths and evidence checksums.
- Apply the existing collaboration validation rules to the logical record collection.

Most importantly, the collaboration rules must not be independently reimplemented for the new format. Introduce a storage adapter that gives the existing validation logic the same logical records regardless of storage mode.

An invalid sharded manifest must produce an explicit validation failure. It must never silently fall back to legacy mode when sharded mode was explicitly requested.

PLAN CHUNK 3
4.4 CI and validator test requirements

Update the collaboration validation workflow to exercise both storage modes.

Required test matrix:

Test configuration | Expected result
Legacy mode + preserved legacy board | Pass
Sharded mode + staging manifest | Pass
Sharded mode + missing shard | Fail
Sharded mode + incorrect checksum | Fail
Sharded mode + duplicate record ID | Fail
Sharded mode + missing index entry | Fail
Sharded mode + overlapping ordinal ranges | Fail
Sharded mode + shard above 512 KiB | Fail
Sharded mode + manifest above 256 KiB | Fail
Sharded mode + missing evidence file | Fail
Unsupported manifest schema | Fail

CI must also verify that a legacy-mode run still passes after all sharded-mode changes.

4.5 Validator PR acceptance

The validator PR is acceptable only when:

- Legacy behavior remains unchanged.
- Both modes are selectable through the environment variable.
- Sharded validation checks all structural and integrity conditions.
- Both modes use the same collaboration rules.
- CI tests cover both paths.
- No live board migration is included in the validator-only PR.

Release rule: Keep production configuration on BOARD_STORAGE_MODE=legacy until the cutover window.

5. Shadow verification — prove sharded reads equal legacy reads

Objective: Establish that the sharded board returns precisely the same logical records as the preserved 1,620-record legacy board.

This is the central migration acceptance test.

A smaller file or a green validator alone is insufficient.

5.1 Establish two independent readers

The verification process must read:

Legacy side:

Plain text
Preservation tag
    |
    v
Original WORK_BOARD.yaml blob
    |
    v
Legacy reader
    |
    v
Ordered logical record collection

Sharded side:

Plain text
Candidate manifest
    |
    v
Record index
    |
    v
All canonical shards
    |
    v
Sharded reader
    |
    v
Ordered logical record collection

Both readers must use the same baseline commit.

Do not compare a legacy snapshot from one commit against shards generated from another commit.

5.2 Canonical record hashing

YAML formatting may change when records are serialized into shards. Raw text hashes of individual YAML fragments are therefore not the correct equivalence test.

Use deterministic semantic canonicalization:

- Parse each YAML record.
- Preserve scalar types and array ordering.
- Normalize mapping-key ordering recursively.
- Serialize the normalized record as canonical UTF-8 JSON.
- Calculate SHA-256 over those canonical bytes.

The canonicalization implementation must be identical on both sides.

For each record:

Plain text
legacy_record_hash(record_id)
    ==
sharded_record_hash(record_id)

The original full-file SHA-256 remains separately recorded for byte-for-byte recovery.

5.3 Exact record-count and identity checks

The following must all pass:

Plain text
legacy_count = 1620

sharded_count = 1620

legacy_unique_ids = 1620

sharded_unique_ids = 1620

legacy_ID_set = sharded_ID_set

The original ordering must also be maintained:

Plain text
legacy_ordered_IDs
    ==
sharded_ordered_IDs

There must be:

- Zero missing records.
- Zero unexpected records.
- Zero duplicate records.
- Zero duplicated shard assignments.
- Zero unresolvable cross-record references.

5.4 Per-record hash comparison

Compare all 1,620 records individually.

Required result:

Verification | Required result
Records examined on legacy side | 1,620
Records examined on sharded side | 1,620
Matching record hashes | 1,620
Mismatching record hashes | 0
Missing record hashes | 0
Unexpected record hashes | 0

Produce a machine-readable report containing:

- Record ID.
- Legacy ordinal.
- Shard ID.
- Legacy canonical SHA-256.
- Sharded canonical SHA-256.
- Match result.

The report itself must be retained as migration evidence.

5.5 Evidence equivalence

For every externalized evidence item, compare:

Plain text
original_evidence_sha256
    ==
archived_evidence_sha256

Also verify that every evidence reference can be resolved through the sharded bridge reader.

Required result:

- Every original evidence item remains accounted for.
- Every moved file is readable.
- Every checksum matches.
- Every reference points to the correct record.
- No original evidence is replaced by a generated summary.

5.6 Full bridge-read verification

Test the real bridge interface, not just the Python migration script.

Required operations:

Plain text
get_board_manifest()

get_record(record_id)

list_records(filters, limit, cursor)

get_shard(shard_id)

get_evidence(record_id, evidence_id)

verify_board()

Perform a complete logical-board retrieval through multiple bounded pages.

Reassemble the returned pages and compare the result with the original legacy record collection.

Verify that pagination:

- Has no missing records between pages.
- Has no duplicated records between pages.
- Preserves deterministic ordering.
- Does not skip records when a shard boundary is crossed.
- Provides an unambiguous continuation cursor.
- Terminates correctly after record 1,620.

5.7 Exact shadow-verification pass criteria

All conditions below are mandatory.

Gate | Required result
Legacy records | Exactly 1,620
Sharded records | Exactly 1,620
Unique IDs | 1,620 on both sides
Ordered ID comparison | Exact match
Per-record canonical hash comparison | 1,620/1,620 match
Missing records | 0
Unexpected records | 0
Duplicate IDs | 0
Unresolved evidence references | 0
Failed evidence checksums | 0
Failed shard checksums | 0
Missing shard files | 0
Oversized shards | 0
Oversized manifest | 0
Incomplete paginated retrievals | 0
Unexplained validator failures | 0

The size gates are:

Plain text
manifest_bytes <= 262144

every_shard_bytes <= 524288

normal_bridge_operation_bytes <= 1048576

The bridge payload must also be measured in its actual serialized and base64-encoded form.

Shadow verification decision

PASS: Every required comparison succeeds, the machine-readable report is retained, and the coordinator approves the cutover candidate.

FAIL: Any mismatch blocks cutover. The legacy board remains active. The team investigates and corrects the candidate without weakening the acceptance criteria.

No percentage-based acceptance is permitted. A 1,619/1,620 comparison is a failed migration.

PLAN CHUNK 4
6. Cutover — controlled switch to sharded storage

Objective: Replace the live monolithic root board with the verified manifest and activate sharded bridge retrieval without an inconsistent intermediate state.

This is the main production migration operation.

6.1 Preparation before the maintenance window

All of the following should already be complete:

- Preservation tag and branch verified.
- Manifest committed and validated.
- All shard files committed.
- Evidence archive committed.
- Record index committed.
- Dual-mode validator deployed.
- CI passing in both modes.
- Full shadow-verification report passing.
- Bridge sharded-reader implementation deployed but inactive.
- Rollback procedure tested.
- Exact current legacy board checksum recorded.

The cutover must not be used to finish unfinished migration work.

6.2 Maintenance-window procedure

Step 1 — Announce and activate the write freeze.

Pause all board writers:

- Agent board updates.
- FRIDAY orchestration updates.
- Automated board maintenance.
- CI processes that write board records.
- Manual record-editing operations.

No record mutation may occur during the final snapshot and cutover.

Step 2 — Capture the final source version.

Fetch the final accepted main commit.

Record its full SHA, board blob SHA, raw file checksum and exact record count.

If it differs from the original preservation baseline, regenerate or reconcile the affected shards and index. Do not cut over using a stale candidate.

Step 3 — Regenerate and verify the final manifest.

Rebuild the final candidate from the latest frozen legacy source.

Confirm:

Plain text
total_records = 1620

Unless a separately accepted change has legitimately altered the count, the expected count remains exactly 1,620.

Recalculate every checksum and byte count.

Step 4 — Run final shadow verification.

Repeat the complete legacy-versus-sharded comparison against the final frozen source.

The cutover PR cannot proceed without a new passing report for that precise source commit.

Step 5 — Prepare one atomic cutover PR.

The cutover PR must contain the related changes together:

- Replace the monolithic root WORK_BOARD.yaml with the verified manifest.
- Confirm all referenced index and shard files exist in the same committed repository state.
- Update the production storage configuration to BOARD_STORAGE_MODE=sharded.
- Preserve the legacy reader and preservation references.
- Include the final shadow-verification report and source commit identity.

Do not merge a manifest-only PR before its referenced shards are available.

Do not activate sharded mode before the manifest and all referenced files are committed.

Step 6 — Merge and activate.

Merge the cutover PR during the maintenance window.

Activate the bridge using the sharded mode.

Confirm the bridge reads the root manifest and resolves records through the index.

Step 7 — Run production smoke tests.

Test:

- Root manifest retrieval.
- One record from the beginning of the board.
- One record from the middle.
- Record 1,620 or the final record in original ordering.
- One historical record.
- One evidence retrieval.
- One multi-page record listing.
- Full integrity verification.
- Check actual transfer sizes.

Step 8 — Resume board writers.

Only after all smoke tests succeed should normal board writes resume.

Record the cutover commit, activation time, test results and storage mode.

7. Rollback trigger points and procedure

Rollback must protect the data, not merely restore the old configuration.

7.1 Mandatory immediate rollback triggers

During cutover, any of the following requires stopping the deployment:

- Manifest checksum mismatch.
- Missing or inaccessible shard.
- Record count different from 1,620.
- Any per-record hash mismatch.
- Duplicate or missing record IDs.
- Unresolved evidence reference.
- Bridge cannot resolve a required record.
- Incomplete paginated response.
- Normal-operation payload exceeds 1 MiB raw.
- Root manifest exceeds 256 KiB.
- Any shard exceeds 512 KiB.
- Validator fails in sharded mode.
- Production smoke tests cannot establish complete record retrieval.

Do not resume writes after one of these failures.

7.2 Immediate rollback while writes remain frozen

If a failure occurs before normal writes resume:

- Stop sharded-mode traffic.
- Switch the production configuration back to:

Plain text
BOARD_STORAGE_MODE=legacy

- Restore WORK_BOARD.yaml from the immutable preservation tag or the final frozen legacy commit.
- Verify its original SHA-256.
- Verify the Git blob SHA.
- Confirm the legacy validator passes.
- Confirm the original bridge can read the board.
- Keep the new manifest, index, shards and evidence in Git for investigation.
- Leave writes paused until the legacy system is confirmed operational.

Rollback success requires exact checksum equality with the recorded legacy source.

7.3 Rollback after writes have resumed

After sharded-mode writes resume, the legacy baseline alone is no longer a complete representation of the current board.

Therefore, post-cutover rollback must not discard or overlook successful sharded writes.

Before writes resume, the implementation must have a durable way to preserve each successful post-cutover mutation, such as an append-only, recoverable write journal or equivalent migration-aware change log.

A post-cutover legacy rollback is permitted only when:

- All successful sharded writes since the baseline are accounted for.
- Those changes can be applied to the legacy representation without losing information.
- The reconstructed legacy board passes record and evidence comparisons.
- Its actual bridge payload fits the configured legacy transport limit.

If the reconstructed legacy board cannot fit, do not force a legacy rollback.

Instead:

- Pause writes.
- Keep the canonical sharded data intact.
- Disable the failing operation or reader path.
- Repair forward in sharded mode.

The original legacy mode remains available, but it must never be used to justify losing records created after cutover.

PLAN CHUNK 5
8. PR execution sequence — what is ordinary work and what needs a maintenance window

The coordinator should use small, reviewable PRs rather than one large migration PR.

The following sequence establishes the required dependencies.

Sequence | PR / operation | Scope | Execution type
0 | Preservation refs | Backup branch, annotated tag and recovery evidence | Coordinator operation; no board rewrite
1 | Inventory tooling | Read-only record and field-size inventory | Ordinary PR
2 | Manifest generator | Manifest schema, deterministic generation and index | Ordinary PR
3 | Shard generator | Deterministic splitting and shard-size enforcement | Ordinary PR
4 | Shard staging | Sequential groups of canonical shard files | Ordinary PRs
5 | Evidence archival | Evidence relocation, references and checksums | Ordinary PRs
6 | Validator dual-mode | scripts/validate_collaboration.py changes | Ordinary PR
7 | Shadow verification | Comparison tooling, test suite and verification report | Ordinary PR
8 | Final source reconciliation | Freeze writers, regenerate and verify final candidate | Dedicated maintenance preparation
9 | Root-manifest cutover | Replace legacy root and activate sharded bridge | Dedicated maintenance window
10 | Production verification | Smoke tests, integrity checks and controlled reopening | Same maintenance window

Ordinary PR rules

PRs 1–7 should be independently reviewable and mergeable.

They must not:

- Replace the active legacy root board.
- Remove the legacy reader.
- Activate sharded mode in production.
- Rewrite Git history.
- Delete original evidence.
- Make an unverified change to the canonical record set.

The shard-staging PRs can add canonical shard files progressively. Until cutover, the legacy board remains authoritative.

If the bridge cannot safely transport the staged files individually, stage them through normal GitHub PRs rather than attempting to send all their contents through the legacy board-transfer endpoint.

Dedicated maintenance-window operations

Only the final reconciliation, root-manifest replacement, production-mode activation and cutover verification require the controlled maintenance window.

The reason is consistency: the coordinator must prevent board writes between the final legacy snapshot and the activation of the verified sharded representation.

Do not combine unrelated feature work with the cutover PR.

9. Interim size discipline — until cutover
STRICT ZERO-GROWTH RULE

The latest board has approximately 12 base64 characters of headroom.

That is insufficient capacity for even normal small changes.

The coordinator must establish a measured baseline:

Plain text
B0 = exact base64 character count
     of the current accepted legacy board
     using the actual bridge serializer

The approximate current value is:

Plain text
B0 ≈ 4,193,984 characters

Transport ceiling = 4,193,996 characters

Available headroom ≈ 12 characters

The exact measurement recorded at the preservation commit becomes authoritative.

9.1 Every interim board PR must satisfy

Plain text
encoded_size_after <= encoded_size_before

encoded_size_after <= B0

encoded_size_after < transport_ceiling

There is no positive-growth allowance.

This applies to every PR that changes the legacy board while it remains the active transport payload.

Do not approve a PR because it technically remains below the ceiling. The target is zero net growth or a reduction.

9.2 Permitted interim board changes

The preferred changes are:

- Moving bulky evidence into repository files.
- Replacing inline evidence with compact, checksummed references.
- Correcting references without expanding record content.
- Removing redundant serialization overhead only where the original logical information remains fully recoverable.
- Updating migration metadata outside the active legacy payload.

All migrations must preserve the complete original information.

A new record or necessary field must not simply be inserted into an already full board.

During the preparation freeze, defer ordinary record mutations until cutover. If an emergency update is unavoidable, it must be synchronized into both the legacy source and the staged sharded candidate, with the complete comparison and size gates rerun.

9.3 What a size-neutral archival flip looks like

Consider a record containing an existing 40,000-byte execution log.

Before:

YAML
record_id: RECORD-001

execution_log: |
  <original 40000-byte log>

After:

YAML
record_id: RECORD-001

evidence_refs:
  - path: board/evidence/RECORD-001/execution-log.md
    sha256: "<original-log-sha256>"
    bytes: 40000

The same PR:

- Adds the original log to the repository evidence directory.
- Verifies its byte-for-byte contents and checksum.
- Replaces the inline payload with the reference.
- Runs the legacy board validator.
- Measures the actual bridge payload.
- Confirms that the resulting legacy board is no larger than before.

The information has moved, not disappeared.

The repository retains the original log. The active board-transfer payload becomes smaller.

This is the required size-neutral preservation pattern.

9.4 PR size-report requirement

Every interim board PR must attach a machine-generated report:

Measurement | Required report
Base commit | Full SHA
PR commit | Full SHA
Base raw board bytes | Exact
PR raw board bytes | Exact
Base base64 characters | Exact
PR base64 characters | Exact
Base64 delta | Exact
Ceiling margin after PR | Exact
Record count | 1,620 during the frozen migration
Record integrity | Pass
Evidence integrity | Pass

A PR with positive base64 growth must not merge.

If the serializer or bridge wrapper changes, measure the complete actual transfer envelope again. Comparing only raw YAML file sizes is insufficient.

9.5 What must not happen

Until cutover, do not:

- Add full shard contents to the active legacy YAML.
- Add a second copy of the entire 1,620-record board to the active payload.
- Expand evidence fields.
- Reformat the complete legacy board without a demonstrated need.
- Attempt to solve the transport problem by compressing everything into one base64 string.
- Increase the transport ceiling as a substitute for migration.
- Assume that moving data into a different directory automatically prevents the bridge from transmitting it.

The zero-growth gate remains active until the root manifest becomes the production entrypoint.

10. Completion gates and coordinator handoff

The coordinator should use the following ordered checklist.

Gate A — Preservation complete
- Exact baseline commit recorded.
- Preservation branch pushed.
- Annotated tag pushed.
- Tag and branch point to the same commit.
- Original board recovered and byte-compared.
- Original SHA-256 recorded.
- Original record count confirmed as 1,620.

Gate B — Manifest complete
- Root manifest schema implemented.
- Per-record index generated.
- All 1,620 records indexed.
- Original ordering preserved.
- All index hashes verified.
- Manifest ≤ 256 KiB.
- Deterministic generation confirmed.

Gate C — Shards complete
- All 1,620 records assigned exactly once.
- Contiguous ordinal ranges verified.
- Every shard ≤ 512 KiB.
- Every shard checksum verified.
- Evidence externalization verified.
- No missing cross-record references.
- All shard files committed to Git.

Gate D — Validator complete
- Legacy mode passes.
- Sharded mode passes.
- Both modes use the same collaboration rules.
- Invalid manifests fail explicitly.
- Missing files and checksum mismatches fail explicitly.
- CI covers both storage modes.
- Production remains in legacy mode.

Gate E — Shadow verification complete
- Legacy count = 1,620.
- Sharded count = 1,620.
- Ordered IDs match exactly.
- All 1,620 canonical record hashes match.
- Evidence checksums match.
- Full paginated retrieval matches legacy.
- No oversized manifest, shard or normal operation.
- Machine-readable verification report retained.

Gate F — Cutover authorized
- Maintenance window approved.
- Writers paused.
- Final source commit frozen.
- Final candidate regenerated.
- Final shadow verification passed.
- All shard files committed and accessible.
- Rollback configuration ready.
- Atomic cutover PR approved.

Gate G — Production migration complete
- Root WORK_BOARD.yaml is the verified manifest.
- Production bridge runs in sharded mode.
- Smoke tests pass.
- Historical records remain retrievable.
- Evidence retrieval works.
- Pagination works.
- Production payloads remain within targets.
- Rollback evidence retained.
- Writers safely resumed.

11. Final execution directive

The coordinator must execute Option C in the order specified above.

The first action is not splitting the board. It is establishing the immutable preservation baseline.

The second is building the deterministic manifest and record inventory.

The third is generating and staging the shards.

The fourth is upgrading the validator to support both formats.

The fifth is proving complete equivalence through independent shadow reads.

Only then may the coordinator execute the production cutover during a dedicated maintenance window.

The current baseline remains 1,620 records, with approximately 12 base64 characters of headroom. All interim board PRs must be size-neutral or reducing, and every successful archival operation must preserve the original data inside Git.

The final architecture must enforce:

Plain text
WORK_BOARD.yaml
    = small versioned manifest

board/indexes/
    = deterministic record lookup

board/shards/
    = all canonical records

board/evidence/
    = original supporting evidence

archive/
    = recovery references and historical snapshots

Bridge
    = selective, verified, paginated access

Definition of success:

The bridge can retrieve any of the 1,620 records, including historical records and their original evidence, without requiring the complete board to fit into one transfer. All original content remains recoverable from Git, the root manifest is no larger than 256 KiB, each shard is no larger than 512 KiB, and the legacy implementation remains available for safe rollback.

The governing rule is: preserve first, transform second, prove equivalence third, and switch production last.

[End of PLAN CHUNK 5 — plan complete]
