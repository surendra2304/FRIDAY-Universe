WORK_BOARD.yaml — MIGRATION OPERATOR RUNBOOK
Option C: Hybrid Indexed and Sharded Board
Production Execution, Verification, Cutover and Rollback

Runbook status: Operator-ready
Migration baseline: 1,620 records
Target: FRIDAY Universe GitHub repository
Production mode before cutover: legacy
Production mode after cutover: sharded
Root manifest: WORK_BOARD.yaml
Manifest format: work-board-index, schema version 2

0. Operational objectives and fixed limits

The purpose of this runbook is to execute the approved Option C migration without losing any record, evidence, historical decision or Git history.

The migration must transform the monolithic board into:

WORK_BOARD.yaml = small versioned manifest
board/indexes/records.jsonl = 1,620-record lookup index
board/shards/ = complete canonical records
board/evidence/ = original supporting evidence
archive/board-snapshots/ = recovery documentation
Bridge = selective, verified, paginated retrieval

0.1 Fixed migration limits

Measurement | Required value
Baseline records | 1,620
Current reported headroom | Approximately 12 base64 characters
Transport ceiling | 4,193,996 base64 characters
Root manifest maximum | 262,144 bytes
Individual shard maximum | 524,288 bytes
Initial shard ranges | 9
Initial records per range | 180
Initial ordinal range coverage | 1–1,620
Normal bridge operation | ≤1 MiB raw
Record hash | SHA-256
Canonical serialization | Canonical YAML v1

No intermediate PR may increase the active legacy board's base64 transfer size.
No stage may delete original information.

0.2 Production safety principles

main is the authoritative source.
The original board is preserved before any transformation.
The original preservation tag is never moved or replaced.
The builder generates the staging manifest, index and shards.
Sharded validation is performed independently of legacy validation.
Legacy mode remains the rollback implementation.
No production cutover occurs before complete shadow verification.
No normal board writers operate during final reconciliation and cutover.
A failure never leaves the production board intentionally split between legacy and sharded representations.

1. Pre-flight checklist — mandatory GO/NO-GO assessment

Do not execute migration Step 1 until the coordinator signs off on pre-flight.

1.1 Board #112 state — reconcile before starting

The public repository evidence must be checked against the current live GitHub state.

The observed repository snapshot shows:

Item | Observed state
Board #112 | WATCH621
Associated PR | #3740
PR branch | coordinator/board-112-watch621
PR head shown | 270551b
PR state | Open
Board comment's claimed record count | 1,621
Board comment's reported transport margin | 44 base64 characters

The December 4 comment on PR #3740 states that the local validator found 1,621 records and that the board fitted by 44 base64 characters. It also reports that evidence lines had been dropped in earlier merged PRs to fit the transport ceiling.

This conflicts with the approved migration baseline of 1,620 records and the updated approximately 12-character headroom supplied for this execution plan.

This is not a harmless discrepancy.

The coordinator must establish which exact commit and board bytes are authoritative before creating the preservation references.

Required commands

gh pr view 3740 \
  --json number,state,headRefName,headRefOid,baseRefName,url

gh pr checks 3740

git fetch origin
git switch main
git pull --ff-only origin main

git rev-parse HEAD
git rev-parse HEAD:WORK_BOARD.yaml
wc -c WORK_BOARD.yaml

Count the records using the actual existing board parser, not a text-line count.

GO condition:

PR #3740 is resolved, merged or explicitly closed.
Any accepted changes from it are present on the selected main commit.
The current authoritative board contains exactly 1,620 records.
The source commit and raw board checksum are recorded.

NO-GO condition: If the accepted main board contains 1,621 records, stop. Do not force it into a 1,620-record manifest. Update the migration baseline and all associated specifications through a separately reviewed decision first.

1.2 CI state

The observed PR #3740 checks show:

FRIDAY Universe CI/CD run #8645 completed successfully.
Collaboration Registry Validation run #6868 failed.
Both jobs in the failed collaboration workflow reported exit code 1.

The latest visible main-branch workflow runs on December 4 also show failures in FRIDAY Universe CI/CD and Monorepo Structure and Safety CI, while other workflows, including Collaboration Registry Validation, passed.

Therefore, the observed repository state is NO-GO until the failures are resolved or explicitly dispositioned.

Required checks

gh pr checks 3740

gh run list \
  --branch main \
  --limit 20 \
  --json databaseId,status,conclusion,workflowName,headSha,createdAt

For the exact selected main commit, require:

All mandatory CI checks completed.
No failed required workflow.
No unexplained cancelled workflow.
Collaboration Registry Validation passes.
Monorepo Structure and Safety CI passes.
Python 3.11+ Import Gate passes.
FRIDAY Universe CI/CD passes.

A successful deployment workflow does not compensate for failing validation or safety checks.

1.3 Transport-size measurement

The operator must measure the payload using the actual bridge serializer.

Do not calculate base64 size from raw YAML size alone.

Record:

source_commit
raw_board_bytes
serialized_payload_bytes
base64_character_count
transport_ceiling
remaining_headroom

The supplied current headroom is approximately 12 base64 characters. The public Board #112 comment reports 44 characters, so the two measurements must not be mixed.

Required conditions

base64_character_count < 4193996

And every interim board PR must satisfy:

encoded_size_after <= encoded_size_before

No positive-growth allowance exists.

The interim migration must use GitHub's normal Git/PR route. Do not attempt to ship the complete legacy board again just to test the existing transport.

1.4 Ship utility discovery

The preceding specifications do not establish the exact repository path or argument syntax of ship.py. Do not invent its CLI.

Discover the checked-in implementation:

git ls-files '*ship.py'

For each relevant tracked script:

python <actual-discovered-path>/ship.py --help

Record its:

Exact path.
Supported dry-run operation.
Payload measurement operation.
Publication operation.
Whether it serializes the complete board or retrieves the GitHub manifest.

Decision: ship.py must not be used to transmit all shards as one combined base64 payload. During preparation, use GitHub PRs. At cutover, use the verified repository deployment/publishing mechanism only after confirming that it is manifest-aware.

If the existing ship.py has no dry-run or size-measurement operation, add that capability before using it for transport measurement.

1.5 Pre-flight acceptance checklist

Check | GO requirement
Board #112 / PR #3740 | Resolved and reconciled
Baseline record count | Exactly 1,620
Board source | Current accepted main
Working tree | Clean
CI | All mandatory workflows green
Legacy validator | Pass
Exact base64 measurement | Below 4,193,996
Interim size policy | Zero positive growth
Preservation branch/tag | Names available or verified identical
ship.py | Location and CLI inspected
Shard builder | Available and tested
Rollback owner | Assigned
Board writers | Migration freeze procedure available

NO-GO on the currently observed evidence

The recorded PR #3740 failure, 1,621-versus-1,620 record discrepancy and conflicting 44-versus-12-character transport measurements must be reconciled before migration execution.

A successful CI run on one workflow is not enough to override a failed required workflow.

The coordinator must record a signed GO decision against one exact source commit.

2. Nine migration steps — execution procedure

STEP 1 — Preserve the original board and establish recovery references

Objective: Preserve the exact current accepted legacy board before any migration PR modifies repository contents.

2.1 Establish baseline variables

Run from the repository root:

set -euo pipefail

git fetch origin
git switch main
git pull --ff-only origin main

test -z "$(git status --porcelain)"

BASE="$(git rev-parse HEAD)"
SHORT="$(printf '%s' "$BASE" | cut -c1-8)"

BACKUP_BRANCH="preserve/work-board-1620-${SHORT}"
BACKUP_TAG="work-board-pre-shard-20261205-${SHORT}"

echo "BASE=$BASE"
echo "SHORT=$SHORT"
echo "BACKUP_BRANCH=$BACKUP_BRANCH"
echo "BACKUP_TAG=$BACKUP_TAG"

The short SHA is exactly the first eight hexadecimal characters of the full commit SHA.

Do not use the first eight characters of the board blob SHA.

2.2 Verify board existence and baseline

test -f WORK_BOARD.yaml

wc -c WORK_BOARD.yaml

sha256sum WORK_BOARD.yaml

git rev-parse "${BASE}:WORK_BOARD.yaml"

The actual board parser must confirm exactly 1,620 records.

Record:

BASE_COMMIT
SOURCE_BLOB_SHA
SOURCE_SHA256
SOURCE_RAW_BYTES
RECORD_COUNT
BASE64_CHAR_COUNT

2.3 Create preservation branch

git branch "$BACKUP_BRANCH" "$BASE"

git push origin "$BACKUP_BRANCH"

Never use --force.

If the branch already exists, inspect its target. Reuse it only if it points to exactly $BASE. Otherwise stop.

2.4 Create annotated preservation tag

git tag -a "$BACKUP_TAG" "$BASE" \
  -m "Immutable pre-migration WORK_BOARD.yaml baseline: 1620 records"

git push origin "$BACKUP_TAG"

If the tag already exists, verify it. Never replace or move an existing preservation tag.

2.5 Prove byte-for-byte recovery

mkdir -p /tmp/work-board-recovery

git show "${BACKUP_TAG}:WORK_BOARD.yaml" \
  > /tmp/work-board-recovery/WORK_BOARD.pre-migration.yaml

cmp WORK_BOARD.yaml \
  /tmp/work-board-recovery/WORK_BOARD.pre-migration.yaml

sha256sum WORK_BOARD.yaml
sha256sum /tmp/work-board-recovery/WORK_BOARD.pre-migration.yaml

git rev-parse "$BACKUP_BRANCH"
git rev-parse "${BACKUP_TAG}^{}"

Expected:

Both SHA-256 values identical
cmp returns exit code 0
Backup branch SHA = BASE
Backup tag peeled SHA = BASE

2.6 Create migration branch

git switch -c migration/work-board-hybrid "$BASE"

git push -u origin migration/work-board-hybrid

Open the initial migration PR only after preservation passes.

PR title:

WORK_BOARD Option C — Preservation baseline and migration foundation

Read-back verification

Retrieve the actual remote branch and tag:

git ls-remote origin \
  "refs/heads/${BACKUP_BRANCH}" \
  "refs/tags/${BACKUP_TAG}" \
  "refs/tags/${BACKUP_TAG}^{}"

Expected: both references resolve to the same baseline commit. The annotated tag's peeled reference must match $BASE.

STEP 1 PASS: The original 1,620-record file is recoverable byte-for-byte through Git, and the preservation commit is independently recorded.

STEP 2 — Inventory the complete board and determine archival candidates

Objective: Measure the source before deciding which evidence must move and how the shards will be partitioned.

2.1 Generate the inventory

Use the read-only inventory utility introduced in the inventory PR:

python scripts/inventory_work_board.py \
  --source /tmp/work-board-recovery/WORK_BOARD.pre-migration.yaml \
  --records-path records \
  --expected-records 1620 \
  --output board/staging/inventory-report.json

The utility must report:

Total and unique record IDs.
Duplicate IDs.
Original ordinal of every record.
Individual record byte sizes.
Largest 50 records.
Largest fields across the board.
Evidence payload sizes.
Existing evidence references.
Cross-record relationships.
Estimated nine-range shard sizes.
Actual legacy base64 transfer size.

2.2 Inspect the report

python -m json.tool \
  board/staging/inventory-report.json

Confirm:

record_count = 1620
unique_record_ids = 1620
duplicate_record_ids = 0
missing_record_ids = 0

Identify any individual record whose serialized shard representation could exceed 524,288 bytes.

2.3 Read-only approval

The coordinator must approve the evidence archival allowlist.

Essential decisions, record identity, status, ownership and historical rationale must remain available.

Only independently retrievable bulky evidence may be externalized.

Expected output

board/staging/inventory-report.json

The report must include the baseline commit SHA and original source checksum.

STEP 2 PASS: The complete record inventory is available, all 1,620 records are accounted for, and evidence candidates are identified.

STEP 3 — Archive bulky evidence without losing the original

Objective: Externalize approved bulky evidence so the resulting canonical records can fit within individual 512 KiB shards.

This step must be performed only for fields approved in the evidence allowlist.

3.1 Evidence archival utility

The earlier specifications establish evidence-path and checksum requirements but do not define a dedicated archival script. The operational implementation choice is:

scripts/archive_work_board_evidence.py

Its required CLI:

python scripts/archive_work_board_evidence.py --help

It must support:

--source
--allowlist
--evidence-root
--output-board
--dry-run
--apply

It must preserve original evidence bytes, calculate SHA-256, write evidence references and produce a migration report.

3.2 Preview

python scripts/archive_work_board_evidence.py \
  --source WORK_BOARD.yaml \
  --allowlist board/staging/evidence-allowlist.yaml \
  --evidence-root board/evidence \
  --output-board /tmp/WORK_BOARD.archived.yaml \
  --dry-run

Review the proposed moves.

Confirm that:

Every selected field is on the approved allowlist.
No decisions or historical explanations are being summarized.
The original evidence is preserved exactly.
Every generated path belongs to the correct record.
Every replacement reference has a valid checksum and byte count.

3.3 Apply to the migration working branch

python scripts/archive_work_board_evidence.py \
  --source WORK_BOARD.yaml \
  --allowlist board/staging/evidence-allowlist.yaml \
  --evidence-root board/evidence \
  --output-board /tmp/WORK_BOARD.archived.yaml \
  --apply

The --apply operation writes the candidate board and evidence files into the migration working tree. It must not overwrite the original preservation snapshot.

Replace the working-tree board only after successful report verification:

cp /tmp/WORK_BOARD.archived.yaml WORK_BOARD.yaml

sha256sum WORK_BOARD.yaml

git diff --stat
git diff -- WORK_BOARD.yaml

Check the actual base64 payload again.

Required:

encoded_size_after <= encoded_size_before

3.4 Open evidence archival PR

git add WORK_BOARD.yaml board/evidence/ board/staging/

git commit -m "Archive WORK_BOARD bulky evidence with checksummed references"

git push origin migration/work-board-hybrid

gh pr create \
  --base main \
  --head migration/work-board-hybrid \
  --title "WORK_BOARD Option C — Evidence archival" \
  --body "Preserves original evidence in Git and replaces approved inline payloads with checksummed references. No record deletion. Legacy board remains active."

The actual branch must be refreshed from main before merging if it has diverged.

3.5 Preservation of the post-archival source

Once this PR is merged, the resulting legacy board is the source for the manifest build.

Set:

git switch main
git pull --ff-only origin main

SOURCE_COMMIT="$(git rev-parse HEAD)"
SHORT="$(printf '%s' "$SOURCE_COMMIT" | cut -c1-8)"

SOURCE_BRANCH="preserve/work-board-1620-${SHORT}"
SOURCE_TAG="work-board-pre-shard-20261205-${SHORT}"

If these references do not already exist:

git branch "$SOURCE_BRANCH" "$SOURCE_COMMIT"
git push origin "$SOURCE_BRANCH"

git tag -a "$SOURCE_TAG" "$SOURCE_COMMIT" \
  -m "Immutable WORK_BOARD migration source: 1620 records"

git push origin "$SOURCE_TAG"

If Step 3 did not modify the board, the original preservation references can be reused. Do not create unnecessary duplicate references.

If Step 3 changed the board, the original preservation branch/tag remain intact, and this new pair preserves the exact post-archival source.

Verify:

git rev-parse "$SOURCE_BRANCH"
git rev-parse "${SOURCE_TAG}^{}"

git show "${SOURCE_TAG}:WORK_BOARD.yaml" \
  > /tmp/WORK_BOARD.manifest-source.yaml

sha256sum /tmp/WORK_BOARD.manifest-source.yaml
sha256sum WORK_BOARD.yaml

cmp WORK_BOARD.yaml /tmp/WORK_BOARD.manifest-source.yaml

STEP 3 PASS: Evidence is recoverable byte-for-byte, the active board is no larger than before, and the final builder source has its own verified commit binding.

STEP 4 — Generate the manifest, index and shards

Objective: Produce all migration artifacts using the specified builder.

The builder is the sole authoritative shard generator.

The earlier proposed scripts/split_work_board.py must not independently generate production shards. Its shard-generation responsibility is superseded by scripts/build_work_board_manifest.py, which owns manifest, index and shard output together. This prevents competing implementations from assigning different shard boundaries.

4.1 Establish the build environment

git switch main
git pull --ff-only origin main

SOURCE_COMMIT="$(git rev-parse HEAD)"

test "$(git rev-parse "$SOURCE_BRANCH")" = "$SOURCE_COMMIT"
test "$(git rev-parse "${SOURCE_TAG}^{}")" = "$SOURCE_COMMIT"

mkdir -p /tmp/work-board-recovery

git show "${SOURCE_TAG}:WORK_BOARD.yaml" \
  > /tmp/work-board-recovery/WORK_BOARD.manifest-source.yaml

The recovered source must match the current accepted WORK_BOARD.yaml.

4.2 Run the builder

python scripts/build_work_board_manifest.py \
  --source /tmp/work-board-recovery/WORK_BOARD.manifest-source.yaml \
  --source-commit "$SOURCE_COMMIT" \
  --preservation-branch "$SOURCE_BRANCH" \
  --preservation-tag "$SOURCE_TAG" \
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

4.3 Expected result

Build: PASS
Source records: 1620
Indexed records: 1620
Unassigned records: 0
Duplicate record IDs: 0
Initial ordinal ranges: 9
Initial target records per range: 180
Manifest: <=262144 bytes
Every shard: <=524288 bytes
Canonical serialization: Canonical YAML v1
Publication: COMMITTED

The exact final shard count and actual file sizes must be reported by the builder.

Nine shards are expected only when all initial ranges fit within the byte limit.

4.4 Run the independent verification command

python scripts/build_work_board_manifest.py \
  --verify \
  --source /tmp/work-board-recovery/WORK_BOARD.manifest-source.yaml \
  --source-commit "$SOURCE_COMMIT" \
  --preservation-branch "$SOURCE_BRANCH" \
  --preservation-tag "$SOURCE_TAG" \
  --repo-root . \
  --legacy-board-path WORK_BOARD.yaml \
  --records-path records \
  --id-field auto \
  --manifest-output board/staging/WORK_BOARD.manifest.yaml \
  --shards-output-dir board/shards \
  --index-output board/indexes/records.jsonl

Expected:

Exit code: 0
Legacy records: 1620
Manifest records: 1620
Index records: 1620
Sharded records: 1620
Matched canonical hashes: 1620
Mismatches: 0
Missing records: 0
Duplicate records: 0
Unresolved shards: 0
Verification: PASS

4.5 Failure handling

Builder exit | Action
0 | Continue
3 | Stop; investigate preservation commit binding
4 | Stop; investigate legacy YAML or record structure
5 | Stop; investigate manifest generation
6 | Stop; investigate index
7 | Stop; investigate shard
8 | Stop; investigate canonical hashes
9 | Stop; externalize oversized evidence through Step 3
10 | Stop; recover prior staging generation
11 | Stop; investigate generation transition
12 | Stop; correct dependency or serialization version

Never bypass a failed builder check.

STEP 4 PASS: A complete, deterministic candidate manifest, index and shard collection exist, and the builder's independent verification reports 1,620/1,620 matching records.

STEP 5 — Stage canonical shards through bounded GitHub PRs

Objective: Commit the complete shard collection without replacing the active legacy root board.

The nine initial ordinal ranges are divided into three PR groups.

PR group | Original ordinal coverage
Group 1 | 1–540
Group 2 | 541–1,080
Group 3 | 1,081–1,620

If a range contains additional byte-based shards, every additional shard belonging to that range must be included in its group.

5.1 Group 1

Create the branch from the latest main:

git switch main
git pull --ff-only origin main

git switch -c migration/work-board-shards-001-540

Select the generated shards using their manifest ordinal ranges. The selection must include only complete shards whose first_ordinal and last_ordinal fall within 1–540.

Stage the selected shard files:

git add -- board/shards/

Before committing, inspect the staged files:

git diff --cached --stat
git diff --cached --name-only

The PR must contain only Group 1 shard files.

Commit and push:

git commit -m "Add WORK_BOARD canonical shards ordinals 1-540"

git push -u origin migration/work-board-shards-001-540

Open:

gh pr create \
  --base main \
  --head migration/work-board-shards-001-540 \
  --title "WORK_BOARD Option C — Shards 001–540" \
  --body "Adds complete canonical record shards for original ordinals 1-540. The active legacy WORK_BOARD.yaml remains unchanged."

Merge only after its required checks pass.

5.2 Group 2

Repeat for ordinals 541–1,080:

git switch main
git pull --ff-only origin main

git switch -c migration/work-board-shards-541-1080

git add -- board/shards/

git diff --cached --stat
git diff --cached --name-only

The staged files must contain only complete shards within the assigned ordinal range.

git commit -m "Add WORK_BOARD canonical shards ordinals 541-1080"

git push -u origin migration/work-board-shards-541-1080

gh pr create \
  --base main \
  --head migration/work-board-shards-541-1080 \
  --title "WORK_BOARD Option C — Shards 541–1080" \
  --body "Adds complete canonical record shards for original ordinals 541-1080. The active legacy board remains unchanged."

Merge after checks pass.

5.3 Group 3

Repeat for ordinals 1,081–1,620:

git switch main
git pull --ff-only origin main

git switch -c migration/work-board-shards-1081-1620

git add -- board/shards/

git diff --cached --stat
git diff --cached --name-only

git commit -m "Add WORK_BOARD canonical shards ordinals 1081-1620"

git push -u origin migration/work-board-shards-1081-1620

gh pr create \
  --base main \
  --head migration/work-board-shards-1081-1620 \
  --title "WORK_BOARD Option C — Shards 1081–1620" \
  --body "Adds complete canonical record shards for original ordinals 1081-1620. The active legacy board remains unchanged."

Merge after checks pass.

Important: The commands above use the builder-generated final shard paths. If a range has more than one shard, all of its files must be included. Never assume that exactly nine files exist after byte-based splitting.

5.4 Read-back verification

After all three PRs merge:

git switch main
git pull --ff-only origin main

git status --short

find board/shards -maxdepth 1 -type f -name 'shard-*.yaml' -print

Compare the committed shard files with the builder-generated inventory.

Confirm:

Every generated shard exists.
Every checksum matches.
No expected shard is missing.
No unexpected shard was introduced.
The active WORK_BOARD.yaml is still legacy format.
The legacy board's SHA-256 is unchanged.
The actual legacy bridge payload has not increased.

5.5 Commit the index and staging manifest

After all shard groups are merged, create a separate PR:

git switch -c migration/work-board-manifest-index

Stage:

git add board/indexes/records.jsonl
git add board/staging/WORK_BOARD.manifest.yaml

Verify:

git diff --cached --stat
git diff --cached --name-only

The manifest must reference only already-committed shard paths.

Commit and push:

git commit -m "Add WORK_BOARD indexed manifest and record lookup"

git push -u origin migration/work-board-manifest-index

gh pr create \
  --base main \
  --head migration/work-board-manifest-index \
  --title "WORK_BOARD Option C — Manifest and record index" \
  --body "Adds the verified staging manifest and the complete 1620-entry records.jsonl index. Production continues using the legacy root board."

Merge after checks pass.

Read-back verification

git switch main
git pull --ff-only origin main

test -f board/staging/WORK_BOARD.manifest.yaml
test -f board/indexes/records.jsonl

wc -c board/staging/WORK_BOARD.manifest.yaml
wc -c board/indexes/records.jsonl

Run the builder's --verify command from Step 4 again.

STEP 5 PASS: All canonical shards, the index and staging manifest exist in main, with valid checksums and no change to the active legacy board.

STEP 6 — Deploy dual-mode validator support

Objective: Make the repository capable of validating both storage representations before production cutover.

Create the validator implementation branch:

git switch main
git pull --ff-only origin main

git switch -c migration/work-board-validator-dual-mode

Implement the approved changes in:

scripts/validate_collaboration.py

Also include the shared Canonical YAML v1 serializer so that builder and validator use the same implementation.

6.1 Local legacy validation

BOARD_STORAGE_MODE=legacy \
python scripts/validate_collaboration.py

echo $?

Expected:

Exit code: 0

The original validator's output and behaviour must be unchanged.

6.2 Local sharded validation

BOARD_STORAGE_MODE=sharded \
BOARD_MANIFEST_PATH=board/staging/WORK_BOARD.manifest.yaml \
python scripts/validate_collaboration.py

echo $?

Expected:

Exit code: 0

The report must confirm:

records = 1620
index_records = 1620
shard_records = 1620

6.3 Required CI fixtures

Run the complete validator test suite:

pytest -q tests/

The migration-specific fixtures must cover both modes and all ten failure-case families, including both evidence failure variants.

Expected:

Legacy failure fixtures retain legacy behaviour.
Sharded corruption fixtures produce their specified failure rules.
Sharded mode never silently falls back to legacy.
Both modes execute the same collaboration rules.
The original record count remains 1,620.

6.4 Commit and PR

git add scripts/validate_collaboration.py
git add scripts/
git add tests/

Review the staged changes to ensure unrelated files have not been included.

git diff --cached --stat

git commit -m "Add WORK_BOARD dual-mode collaboration validation"

git push -u origin migration/work-board-validator-dual-mode

gh pr create \
  --base main \
  --head migration/work-board-validator-dual-mode \
  --title "WORK_BOARD Option C — Dual-mode validator" \
  --body "Preserves legacy behaviour and adds strict work-board-index v2 sharded validation. Production remains in legacy mode."

Merge only after all required checks pass.

Read-back verification

After merge:

git switch main
git pull --ff-only origin main

BOARD_STORAGE_MODE=legacy \
python scripts/validate_collaboration.py

BOARD_STORAGE_MODE=sharded \
BOARD_MANIFEST_PATH=board/staging/WORK_BOARD.manifest.yaml \
python scripts/validate_collaboration.py

Both must return exit code 0.

Production remains in legacy mode.

STEP 6 PASS: Both readers and both validation paths are available in main; the sharded candidate has passed strict validation.

STEP 7 — Full shadow verification

Objective: Prove that the original logical board and the staged sharded board are identical.

This is a mandatory independent acceptance gate.

7.1 Restore the exact source

git show "${SOURCE_TAG}:WORK_BOARD.yaml" \
  > /tmp/WORK_BOARD.shadow-source.yaml

sha256sum /tmp/WORK_BOARD.shadow-source.yaml

Verify that the SHA-256 matches the recorded source baseline.

7.2 Run builder verification

python scripts/build_work_board_manifest.py \
  --verify \
  --source /tmp/WORK_BOARD.shadow-source.yaml \
  --source-commit "$SOURCE_COMMIT" \
  --preservation-branch "$SOURCE_BRANCH" \
  --preservation-tag "$SOURCE_TAG" \
  --repo-root . \
  --legacy-board-path WORK_BOARD.yaml \
  --records-path records \
  --id-field auto \
  --manifest-output board/staging/WORK_BOARD.manifest.yaml \
  --shards-output-dir board/shards \
  --index-output board/indexes/records.jsonl

Expected:

Legacy records: 1620
Manifest records: 1620
Index records: 1620
Sharded records: 1620
Matched hashes: 1620
Mismatched hashes: 0
Verification: PASS

7.3 Run both validator modes

BOARD_STORAGE_MODE=legacy \
python scripts/validate_collaboration.py

Then:

BOARD_STORAGE_MODE=sharded \
BOARD_MANIFEST_PATH=board/staging/WORK_BOARD.manifest.yaml \
python scripts/validate_collaboration.py

Both must return 0.

7.4 Compare raw and semantic integrity

Two different comparisons are required.

Byte-level comparison:

Original legacy board SHA-256 == Preserved snapshot SHA-256

This proves that the recovery source remains intact.

Also compare every evidence archive file against its original SHA-256.

Semantic record comparison:

For every original record ID:

SHA256(CanonicalYAMLv1(legacy_record)) == SHA256(CanonicalYAMLv1(sharded_record))

The required match count is exactly:

1620 / 1620

Raw shard bytes are not required to match the old YAML file because sharding changes physical serialization and file layout. Semantic canonical record hashes must match.

7.5 Bridge retrieval tests

Using the bridge's implemented read interface, verify:

Manifest retrieval.
Record retrieval by ID.
First, middle and final record retrieval.
Historical record retrieval.
Evidence retrieval.
Pagination across shard boundaries.
Full logical-board export over multiple bounded pages.

The reconstructed logical result must match the preserved legacy dataset.

Normal operations must remain ≤1 MiB raw.

Shadow verification pass bar

Condition | Required
Legacy records | 1,620
Manifest records | 1,620
Index records | 1,620
Sharded records | 1,620
Canonical hash matches | 1,620
Canonical hash failures | 0
Missing IDs | 0
Duplicate IDs | 0
Unresolved evidence references | 0
Failed evidence checksums | 0
Failed shard checksums | 0
Missing shard files | 0
Oversized shards | 0
Oversized manifest | 0
Incomplete paginated responses | 0

Save the verification outputs in:

board/staging/verification/

The evidence must identify the source commit, manifest generation, record count and verification result.

STEP 7 PASS: Both readers validate, all 1,620 canonical hashes match, and the bridge can retrieve the logical board without a monolithic transfer.

STEP 8 — Maintenance preparation and final source freeze

Objective: Establish the exact source version that will be used for production cutover.

This step begins the dedicated maintenance window.

Ordinary preparation PRs must already be merged.

8.1 Announce maintenance

Announce:

WORK_BOARD Option C cutover maintenance
Board writers: PAUSED
Storage mode: legacy
Candidate manifest: board/staging/WORK_BOARD.manifest.yaml
Expected record count: 1,620

No board writes until cutover verification succeeds.

Pause:

FRIDAY board mutations.
All agent board updates.
Automated board maintenance.
Scheduled board-writing workflows.
Manual board edits.
Any process that writes WORK_BOARD.yaml.

Confirm that no in-flight board update remains.

8.2 Freeze the final main commit

git fetch origin
git switch main
git pull --ff-only origin main

git status --short

FINAL_SOURCE_COMMIT="$(git rev-parse HEAD)"

Calculate and compare:

sha256sum WORK_BOARD.yaml

git rev-parse "${FINAL_SOURCE_COMMIT}:WORK_BOARD.yaml"

wc -c WORK_BOARD.yaml

The current root must still be a valid legacy board containing exactly 1,620 records.

8.3 Determine whether the source changed

Compare the current board SHA-256 and source commit with the values recorded in the existing manifest.

Case A — Same source commit and same source bytes

Reuse the existing preservation branch/tag and generation.

Case B — Different source commit

Create new preservation references:

SOURCE_COMMIT="$FINAL_SOURCE_COMMIT"

SHORT="$(printf '%s' "$SOURCE_COMMIT" | cut -c1-8)"

SOURCE_BRANCH="preserve/work-board-1620-${SHORT}"
SOURCE_TAG="work-board-pre-shard-20261205-${SHORT}"

Create and push:

git branch "$SOURCE_BRANCH" "$SOURCE_COMMIT"
git push origin "$SOURCE_BRANCH"

git tag -a "$SOURCE_TAG" "$SOURCE_COMMIT" \
  -m "Final frozen WORK_BOARD source: 1620 records"

git push origin "$SOURCE_TAG"

Do not replace the original preservation references.

A different source commit requires the builder to advance the generation according to its generation rules.

Case C — Source record count is not 1,620

STOP.

Do not modify the manifest to accommodate an unexpected count. The migration specifications must first be reconciled and reviewed.

8.4 Rebuild the final candidate

Extract the final frozen board:

git show "${SOURCE_TAG}:WORK_BOARD.yaml" \
  > /tmp/WORK_BOARD.final-source.yaml

cmp WORK_BOARD.yaml /tmp/WORK_BOARD.final-source.yaml

Run the builder again using the final source variables:

python scripts/build_work_board_manifest.py \
  --source /tmp/WORK_BOARD.final-source.yaml \
  --source-commit "$SOURCE_COMMIT" \
  --preservation-branch "$SOURCE_BRANCH" \
  --preservation-tag "$SOURCE_TAG" \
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

Repeat verification:

python scripts/build_work_board_manifest.py \
  --verify \
  --source /tmp/WORK_BOARD.final-source.yaml \
  --source-commit "$SOURCE_COMMIT" \
  --preservation-branch "$SOURCE_BRANCH" \
  --preservation-tag "$SOURCE_TAG" \
  --repo-root . \
  --legacy-board-path WORK_BOARD.yaml \
  --records-path records \
  --id-field auto \
  --manifest-output board/staging/WORK_BOARD.manifest.yaml \
  --shards-output-dir board/shards \
  --index-output board/indexes/records.jsonl

Expected:

1620/1620 canonical hash matches
0 integrity failures
Manifest <= 262144 bytes
Every shard <= 524288 bytes

8.5 Final freeze validator checks

BOARD_STORAGE_MODE=legacy \
python scripts/validate_collaboration.py

BOARD_STORAGE_MODE=sharded \
BOARD_MANIFEST_PATH=board/staging/WORK_BOARD.manifest.yaml \
python scripts/validate_collaboration.py

Both must return exit code 0.

8.6 Cutover authorization record

Record:

FINAL_SOURCE_COMMIT
FINAL_SOURCE_SHA256
FINAL_SOURCE_BLOB_SHA
SOURCE_BRANCH
SOURCE_TAG
MANIFEST_SHA256
INDEX_SHA256
SHARD_INVENTORY
GENERATION
SHADOW_VERIFICATION_RESULT
LEGACY_VALIDATOR_RESULT
SHARDED_VALIDATOR_RESULT

STEP 8 PASS: A frozen, independently verified source and a complete final migration candidate exist.

No writes may resume between this gate and successful production cutover.

STEP 9 — Production cutover and first sharded-mode board PR

Objective: Replace the active monolithic root with the verified manifest and activate sharded-mode retrieval.

CONTROLLED PRODUCTION OPERATION

9.1 Create the dedicated cutover branch

git switch main
git pull --ff-only origin main

git switch -c migration/work-board-cutover

Confirm:

git rev-parse HEAD
git status --short

The branch must be based on the exact frozen main commit.

9.2 Replace the root board

Copy the verified staging manifest:

cp board/staging/WORK_BOARD.manifest.yaml WORK_BOARD.yaml

Verify byte identity:

cmp WORK_BOARD.yaml \
  board/staging/WORK_BOARD.manifest.yaml

sha256sum WORK_BOARD.yaml
sha256sum board/staging/WORK_BOARD.manifest.yaml

wc -c WORK_BOARD.yaml

Expected:

cmp exit code: 0
manifest size: <=262144 bytes

The new root must contain exactly the nine schema-v2 fields.

No complete record collection is allowed inside the root manifest.

9.3 Configure the sharded storage mode

The production configuration must be changed together with the root-manifest replacement.

Set:

BOARD_STORAGE_MODE=sharded
BOARD_MANIFEST_PATH=WORK_BOARD.yaml

Update the following configuration locations:

Location | Required setting
Bridge runtime environment | sharded
Bridge container/service environment | sharded
Board-reading worker processes | sharded
Production validator | sharded
Production CI workflow | sharded with root manifest
Local operator production test | sharded with root manifest
Legacy regression CI job | Remains explicitly legacy

Do not set legacy mode on the entire CI system. Maintain separate legacy regression and sharded production-validation jobs.

9.4 Stage the cutover commit

git add WORK_BOARD.yaml

git add <actual-bridge-configuration-files>
git add <actual-CI-configuration-files>

Inspect:

git diff --cached --stat
git diff --cached -- WORK_BOARD.yaml

The root diff must show replacement of the legacy board with the small manifest, not a rewritten record collection.

Commit:

git commit -m "Cut over WORK_BOARD to hybrid sharded storage"

Push:

git push -u origin migration/work-board-cutover

Open:

gh pr create \
  --base main \
  --head migration/work-board-cutover \
  --title "WORK_BOARD Option C — Production sharded cutover" \
  --body "Replaces the monolithic root board with the fully verified schema-v2 manifest and activates sharded retrieval. Preserves the legacy recovery tag, branch and reader. Shadow verification: 1620/1620 canonical hashes matched."

Merge only during the approved maintenance window, with all writers paused.

9.5 Bridge publication

After merge, read the actual deployed runtime configuration.

The bridge must retrieve:

WORK_BOARD.yaml
board/indexes/records.jsonl
board/shards/
board/evidence/

It must not receive all shard contents concatenated into a single payload.

If ship.py is responsible for deployment, use only the command verified during pre-flight. Confirm that it deploys the root manifest and enables repository-backed shard retrieval. Do not invoke an undocumented full-board serialization operation.

9.6 Immediate post-cutover checks

Run:

BOARD_STORAGE_MODE=sharded \
python scripts/validate_collaboration.py

Expected:

Exit code: 0
Records: 1620

Run:

BOARD_STORAGE_MODE=legacy \
python scripts/validate_collaboration.py

This must pass against the recovered legacy snapshot in the rollback test environment. It is not expected to pass against the new manifest as though it were a legacy record collection.

Run final verification against the frozen source:

python scripts/build_work_board_manifest.py \
  --verify \
  --source /tmp/WORK_BOARD.final-source.yaml \
  --source-commit "$SOURCE_COMMIT" \
  --preservation-branch "$SOURCE_BRANCH" \
  --preservation-tag "$SOURCE_TAG" \
  --repo-root . \
  --legacy-board-path WORK_BOARD.yaml \
  --records-path records \
  --id-field auto \
  --manifest-output WORK_BOARD.yaml \
  --shards-output-dir board/shards \
  --index-output board/indexes/records.jsonl

The builder's verification mode compares the supplied preserved legacy file against the sharded representation; it does not modify the root manifest.

Expected:

Verification: PASS
Canonical hashes: 1620/1620

9.7 First board PR in sharded mode

After all production smoke tests pass, permit one controlled board update.

Create:

git switch main
git pull --ff-only origin main

git switch -c migration/first-sharded-board-update

Make one legitimate change to one existing record.

The PR must update together:

The affected canonical shard.
The affected records.jsonl entry.
The root manifest's shard checksum, size and metadata.
The record's canonical hash and byte count.

If the index changes, update its manifest checksum and byte count too.

The update must not create a duplicate record or move an unrelated record.

Run:

BOARD_STORAGE_MODE=sharded \
python scripts/validate_collaboration.py

Then run the shadow-equivalence tests against the appropriate updated source snapshot and confirm the updated record hash.

Create and merge the PR through the regular GitHub review process.

First sharded PR acceptance: Only the affected bounded storage units and corresponding integrity metadata change. The entire 1,620-record collection is never transported as one board payload.

9.8 Size discipline after cutover

The old interim legacy-board zero-growth rule is now lifted.

It is no longer necessary to keep the complete historical record collection below the original 4 MiB base64 ceiling.

However, the following limits remain permanently enforced:

Manifest <= 262144 bytes
Every shard <= 524288 bytes
Normal bridge operation <= 1048576 bytes

The bridge must continue to use selective retrieval, bounded pages and separate evidence retrieval.

STEP 9 PASS: The production root is the verified manifest, sharded mode is active, all 1,620 records remain accessible, and the first controlled sharded-mode board PR succeeds.

3. Rollback — trigger points and exact recovery procedure

Rollback is mandatory when data integrity, complete retrieval or production validation cannot be established.

The original legacy board must remain recoverable throughout the operation.

3.1 Immediate rollback triggers

Trigger | Condition | Required response
R1 — Manifest failure | Root schema invalid, manifest missing or checksum failure | Stop sharded reads; coordinate legacy switch
R2 — Shard failure | Missing shard, oversized shard or incorrect checksum | Stop reads and writes; switch to legacy
R3 — Record integrity failure | Count mismatch, duplicate ID or any canonical hash mismatch | Immediate rollback
R4 — Evidence failure | Missing original evidence or failed checksum | Stop affected operations; rollback
R5 — Bridge retrieval failure | A valid record cannot be retrieved or pagination omits records | Stop sharded traffic; rollback
R6 — Payload limit failure | Normal operation exceeds 1 MiB raw | Stop oversized operation; do not truncate
R7 — Collaboration validation failure | Existing collaboration rules unexpectedly fail | Stop deployment and investigate; rollback if integrity or operational correctness is affected
R8 — CI failure | Required post-cutover validation becomes red | Block further rollout; rollback if production validation is no longer trustworthy
R9 — Mixed-generation state | Manifest points to a different generation of shards or index | Immediate rollback
R10 — Write divergence | Successful writes cannot be reconciled with canonical records | Freeze writers and enter recovery

A single record hash mismatch is sufficient to block production acceptance. A 1,619/1,620 result is not acceptable.

3.2 Exact locations where BOARD_STORAGE_MODE=legacy must be set

The rollback configuration must cover every process that reads the board.

The coordinator must inventory declarations using:

rg -n "BOARD_STORAGE_MODE|BOARD_MANIFEST_PATH" \
  .github bridge scripts deploy docker

The following locations must be addressed.

Location | Required rollback configuration
Bridge server runtime | BOARD_STORAGE_MODE=legacy
Bridge container environment | BOARD_STORAGE_MODE=legacy
Dokploy deployed bridge service | BOARD_STORAGE_MODE=legacy
Board-reading worker processes | BOARD_STORAGE_MODE=legacy
Board-reading agent services | BOARD_STORAGE_MODE=legacy
Production validator environment | BOARD_STORAGE_MODE=legacy
GitHub Actions production validation | Explicit legacy mode
GitHub Actions production deployment configuration | Legacy mode until restored
Scheduled board-reading workflows | Legacy mode
Local operator production checks | Explicit legacy mode

For each relevant environment, also set:

BOARD_MANIFEST_PATH=WORK_BOARD.yaml

Legacy mode ignores this path, but setting it consistently avoids a stale staging-manifest path confusing later operations.

Important: Retain the separate sharded CI job for investigation. Changing production to legacy does not mean deleting the sharded implementation or its test coverage.

Environment audit after rollback

Repeat:

rg -n "BOARD_STORAGE_MODE|BOARD_MANIFEST_PATH" \
  .github bridge scripts deploy docker

Also inspect the actual deployed runtime configuration. Repository text alone does not prove that the running containers received the new variables.

3.3 Rollback A — Failure before cutover

Examples:

Builder returns a non-zero exit.
Shard staging PR fails.
Validator PR fails.
Shadow verification produces a mismatch.

Procedure:

Do not replace WORK_BOARD.yaml.
Leave production in legacy mode.
Reject or keep the failed migration PR unmerged.
Preserve candidate outputs for investigation.
Recover any failed staging publication using the builder's publication journal.
Verify the original board checksum and tag.
Resume only ordinary board work that still satisfies the zero-growth rule.

No production mode switch is required because production never left legacy mode.

Verify:

BOARD_STORAGE_MODE=legacy \
python scripts/validate_collaboration.py

Expected: existing legacy result and exit code.

3.4 Rollback B — Failure after root-manifest cutover but before writers resume

This is the preferred and simplest production rollback scenario.

Trigger: Any R1–R9 failure during immediate post-cutover testing.

Procedure

1. Stop writes and pause bridge traffic.

Keep all board writers frozen.

2. Prepare the legacy recovery source.

Use the immutable pre-migration preservation tag:

git show "${BACKUP_TAG}:WORK_BOARD.yaml" \
  > /tmp/WORK_BOARD.rollback.yaml

sha256sum /tmp/WORK_BOARD.rollback.yaml

Verify against the original recorded SHA-256.

3. Create rollback branch from current main.

git fetch origin
git switch main
git pull --ff-only origin main

git switch -c rollback/work-board-legacy

4. Restore the original root.

cp /tmp/WORK_BOARD.rollback.yaml WORK_BOARD.yaml

5. Restore the runtime configuration.

Set:

BOARD_STORAGE_MODE=legacy
BOARD_MANIFEST_PATH=WORK_BOARD.yaml

Apply this to every location identified in Section 3.2.

The root and configuration must be deployed as one coordinated recovery release. Do not switch the process to legacy while its root still contains the sharded manifest.

6. Create the rollback PR.

git add WORK_BOARD.yaml
git add <actual-bridge-configuration-files>
git add <actual-CI-configuration-files>

git diff --cached --stat

git commit -m "Rollback WORK_BOARD to preserved legacy representation"

git push -u origin rollback/work-board-legacy

gh pr create \
  --base main \
  --head rollback/work-board-legacy \
  --title "ROLLBACK — Restore WORK_BOARD legacy storage" \
  --body "Restores the byte-for-byte preserved pre-migration root board and legacy runtime mode. Sharded files and migration history remain intact."

Merge and deploy through the emergency rollback process.

7. Verify legacy recovery.

cmp WORK_BOARD.yaml \
  /tmp/WORK_BOARD.rollback.yaml

sha256sum WORK_BOARD.yaml

BOARD_STORAGE_MODE=legacy \
python scripts/validate_collaboration.py

Required:

Original root checksum: MATCH
Legacy validator: PASS
Sharded migration data: RETAINED

Do not delete any generated shard or evidence files.

3.5 Rollback C — Failure after writers have resumed

A legacy rollback must not discard successful post-cutover updates.

Before writers resume following Step 9, require an append-only write journal or equivalent durable, independently verifiable transaction record.

Required journal location:

board/operations/write-journal.jsonl

Each successful mutation must record:

Operation ID.
Record ID.
Previous canonical record hash.
New canonical record hash.
Affected shard ID.
Index change.
Manifest generation.
Commit SHA.
Timestamp.

The journal must be retained in Git and must not be used as a substitute for the canonical shards.

Recovery procedure

Pause every writer.
Freeze the latest sharded generation.
Recover all successful post-cutover journal entries.
Verify that every operation ID is accounted for.
Reconstruct the current logical record collection.
Confirm no mutation is missing or duplicated.
Reconcile the restored legacy board with every successful mutation.
Verify all 1,620 current logical records and evidence.
Confirm the reconstructed legacy payload is within the transport limit.
Deploy the legacy root and BOARD_STORAGE_MODE=legacy together.
Run the legacy validator.
Retain all sharded artifacts and the journal.

If a correct legacy reconstruction cannot be established, do not perform a destructive rollback.

Keep writers paused and repair forward in sharded mode.

Rule: A legacy switch is never permission to lose a successful post-cutover write.

4. Operational correction — shard-group staging commands

The Step 5 shard-group PRs must stage only their own ordinal ranges.

The blanket command:

git add -- board/shards/

must not be used for a multi-group staging PR because it can stage every shard in the first PR.

Use the following manifest-driven selection instead.

mapfile -t SHARD_PATHS < <(
python - "$FIRST_ORDINAL" "$LAST_ORDINAL" <<'PY'
import sys
import yaml

first = int(sys.argv[1])
last = int(sys.argv[2])

with open(
    "board/staging/WORK_BOARD.manifest.yaml",
    encoding="utf-8"
) as f:
    manifest = yaml.safe_load(f)

selected = []

for shard in manifest["shards"]:
    lo = shard["first_ordinal"]
    hi = shard["last_ordinal"]

    overlaps = not (hi < first or lo > last)

    if overlaps:
        if lo < first or hi > last:
            raise SystemExit(
                f"Shard crosses PR boundary: {shard['id']}"
            )

        selected.append(shard["path"])

if not selected:
    raise SystemExit("No shards selected")

for path in selected:
    print(path)
PY
)

test "${#SHARD_PATHS[@]}" -gt 0

git add -- "${SHARD_PATHS[@]}"

git diff --cached --name-only

Run with:

FIRST_ORDINAL=1 LAST_ORDINAL=540

Then 541–1,080, and 1,081–1,620 respectively.

If the builder produces a shard crossing a PR grouping boundary, adjust the PR group boundary before staging. Never split an actual shard across PRs.

This correction supersedes the blanket staging command in Step 5. It does not change the migration architecture or shard assignment.

5. Completion gates A–G — final coordinator checklist

A gate is complete only when its evidence is retained and independently readable.

Gate A — Preservation complete

Required evidence:

archive/board-snapshots/preservation-record.json

The preservation record must contain:

Original full commit SHA.
Original board Git blob SHA.
Original board SHA-256.
Original raw byte count.
Record count of 1,620.
Preservation branch name.
Preservation tag name.
Exact short-SHA derivation.
Successful cmp result.
Branch and tag target verification.

Checklist:

Original accepted source identified.
Preservation branch pushed.
Annotated tag pushed.
Both references resolve to the same commit.
Byte-for-byte recovery verified.
Git history unchanged.

Gate A acceptance: The original board can be independently extracted and compared byte-for-byte.

Gate B — Manifest complete

Required evidence:

board/staging/WORK_BOARD.manifest.yaml
board/indexes/records.jsonl

Retain the builder's report showing:

Exactly nine top-level manifest fields.
Schema version 2.
Correct source-commit binding.
Exactly 1,620 index records.
Exactly five fields per index entry.
Correct record ordering.
Correct Canonical YAML v1 hashes.
Manifest size ≤262,144 bytes.
Index checksum and size.

Checklist:

Deterministic builder executed.
Generation valid.
Index complete.
Manifest schema correct.
Every record indexed exactly once.
Manifest size gate passed.

Gate B acceptance: A complete, deterministic and verified manifest exists.

Gate C — Shards complete

Required evidence:

board/shards/
board/evidence/

Retain:

Shard inventory report.
Shard checksums.
Original ordinal ranges.
Per-shard byte measurements.
Evidence migration report.
Evidence SHA-256 comparisons.

Checklist:

All 1,620 records assigned.
No duplicate shard assignments.
No missing ordinal ranges.
No range overlaps.
Every shard ≤524,288 bytes.
All shard checksums match.
Every original evidence item remains recoverable.
Evidence paths resolve.

Gate C acceptance: All original records and evidence are stored in Git-backed canonical files.

Gate D — Validator complete

Required evidence:

Updated scripts/validate_collaboration.py.
Shared Canonical YAML v1 serializer.
CI run links.
Legacy regression results.
Sharded validation results.
Ten failure-case test-family results.

Checklist:

Legacy mode remains default.
Sharded mode is explicitly selectable.
Manifest override works.
Both modes use the same collaboration rules.
Invalid structures fail explicitly.
Both CI jobs pass.
Production remains in legacy mode before cutover.

Gate D acceptance: Both storage formats are independently validated.

Gate E — Shadow verification complete

Required evidence:

board/staging/verification/

Must contain the machine-readable verification report and source identity.

Checklist:

Legacy source count = 1,620.
Sharded count = 1,620.
Ordered ID sets identical.
1,620/1,620 canonical hashes match.
Zero missing records.
Zero duplicate records.
Zero unexpected records.
Zero evidence checksum failures.
All shards validate.
Pagination passes.
Bridge retrieval passes.
Normal operations ≤1 MiB raw.

Gate E acceptance: Complete logical equivalence is proven, not merely inferred from file sizes or successful parsing.

Gate F — Cutover authorized

Required evidence:

Final frozen source commit.
Final preservation tag and branch.
Final manifest checksum.
Final index checksum.
Final shard inventory.
Final shadow-verification report.
Both validator results.
Approved maintenance record.
Rollback plan.
Cutover PR approval.

Checklist:

All writers paused.
No outstanding board changes.
Final record count confirmed.
Final builder verification passed.
Final validators passed.
All referenced files committed.
Runtime configuration reviewed.
Cutover PR approved.

Gate F acceptance: Coordinator explicitly authorizes the production switch.

Gate G — Production migration complete

Required evidence:

Cutover PR and merge commit.
Production runtime configuration.
Deployment result.
Post-cutover validation report.
Bridge smoke-test results.
First sharded board PR.
Write-journal verification.
Final size measurements.

Checklist:

Production root is the manifest.
Production mode is sharded.
Production manifest path is WORK_BOARD.yaml.
All 1,620 records remain retrievable.
Evidence retrieval works.
Historical record retrieval works.
Pagination works.
Production checks are green.
First sharded-mode board PR passes.
Write-journal protection is active before writers resume.
Legacy preservation references remain intact.
Shard and manifest size controls remain enabled.

Gate G acceptance: The sharded representation is the active production source, with all original information recoverable.

6. Failure protocol — mandatory reporting and containment

Every failed migration operation must create a formal failure record.

A failed command is not merely a console warning. It is a migration incident.

6.1 Failure-record location

Use:

archive/board-migration/runs/<RUN_ID>/failures/

Each failed step must generate:

STEP-NN.failure.json
STEP-NN.log
STEP-NN.recovery.md

The directory must also retain the run's source commit and migration generation.

Example:

archive/board-migration/runs/20261205-<SOURCE_SHORT>/
│
├── source.json
├── failures/
│   ├── STEP-04.failure.json
│   ├── STEP-04.log
│   └── STEP-04.recovery.md
│
└── verification/

6.2 Required failure-record fields

STEP-NN.failure.json must contain:

{
  "status": "FAIL",
  "run_id": "20261205-<source-short>",
  "step": "STEP-04",
  "source_commit": "<full-sha>",
  "generation": 1,
  "command": "Exact executed command",
  "exit_code": 9,
  "expected": "Every shard <=524288 bytes",
  "actual": "One record exceeds shard budget",
  "record_id": "<actual-record-id>",
  "action": "STOP_AND_ARCHIVE_EVIDENCE",
  "production_mode": "legacy",
  "rollback_required": false
}

All actual values must be populated from the execution.

Do not replace actual errors with generic success-oriented messages.

6.3 Failure handling sequence

For every failed step:

Stop the current migration sequence.
Preserve the exact command and output.
Generate the failure record.
Identify the failed acceptance gate.
Determine whether production was affected.
Preserve all original and candidate artifacts.
Decide whether to repair forward or invoke rollback.
Repeat the complete affected verification stage.
Obtain coordinator approval before continuing.
Never skip a failed gate to meet a deployment schedule.

6.4 Failure severity

Failure classification | Operator action
Build failure | Stop; production remains legacy
Index failure | Stop; do not publish manifest
Shard failure | Stop; recover previous staging generation
Evidence failure | Stop; preserve original evidence and references
Legacy validator failure | Stop; migration blocked
Sharded validator failure | Stop; staging rejected
Shadow mismatch | Stop; cutover prohibited
Cutover deployment failure | Freeze writers and initiate legacy recovery
Post-cutover read failure | Stop sharded traffic and evaluate rollback
Post-cutover write divergence | Freeze all writers; preserve journal and repair before any rollback

7. The no-mixed-state rule

This is the most important operational rule of the entire runbook.

A failed migration must never leave the production board in a mixed state.

The following are prohibited:

A manifest pointing to partially published shards.
A root file containing only some of the original records.
A production bridge running sharded mode with a legacy root.
A production bridge running legacy mode with a sharded manifest.
An index representing a different shard generation.
A partially updated record whose index hash has not been updated.
A write accepted by an agent but absent from the canonical repository.
A successful deployment that silently returns incomplete board data.

Required atomicity model

Before cutover:

Production:
    legacy root
    legacy mode

Staging:
    candidate manifest
    index
    shards
    evidence

Failure:
    staging rejected
    production untouched

During cutover:

Writers paused
    |
    v
Verified root + configuration PR
    |
    v
Single production switch
    |
    v
Smoke tests
    |
    +---- PASS ---> Resume writers
    |
    +---- FAIL ---> Restore legacy root and mode

After cutover:

Production:
    manifest
    canonical shards
    record index
    evidence archive
    sharded mode

All successful mutations must update canonical storage and the integrity metadata consistently.

The append-only write journal must make post-cutover recovery possible.

8. Final operator declaration

The coordinator may declare the migration complete only when Gates A through G have all passed.

The final operational state must satisfy:

Records:
    1620

Root manifest:
    <= 262144 bytes

Individual shards:
    <= 524288 bytes

Normal bridge operations:
    <= 1048576 bytes

Canonical record hash matches:
    1620 / 1620

Missing records:
    0

Duplicate records:
    0

Missing evidence:
    0

Failed evidence checksums:
    0

Unresolved shard references:
    0

Production mode:
    sharded

Legacy recovery:
    independently verified

The old approximately 4 MiB base64 transfer restriction no longer governs the total logical size of the board. It continues to be relevant only to any individual transport operation that still uses that ceiling.

The root manifest, shards and normal bridge operations retain their own strict size limits.

Final governing directive:

Preserve the original board first. Archive only by verified relocation. Build the manifest and shards deterministically. Validate both modes. Compare all 1,620 records. Freeze writers. Switch the root and runtime together. Verify production. Resume writes only after recovery protection is active.

If any stage fails, stop and preserve the last known-good state. Never sacrifice historical memory to complete a migration.
