- browser: cloud
- declared sites:
  - chatgpt.com
- environment: Environment 1, the cloud browser environment this run used
- receipts:
  - None
- report:
  - status: completed
  - summary: COMPLETE §7.2 SUPPLY DOCUMENT — full text below, as produced in the working ChatGPT conversation ("Design validation tasks", https://chatgpt.com/c/6b1268f7-fdc0-83ee-88c9-0348b04ef7b8, Thinking mode ON) from ONLY the four supplied files (execution plan, runbook, builder spec, CFG reconciliation, all uploaded to the conversation). One interruption occurred and was recovered: the first reply paused mid-sentence at the end of §7.2 SUPPLY 1 ("For each relevant checked-in script: python"); a CONTINUE message resumed it and the document was completed through §7.2 SUPPLY 9 with the closing "End of §7.2 SUPPLY DOCUMENT." line. The document was read back in full via the text view; tables below are restored to tabular form with the same values (the text extraction had flattened them). No file was edited; nothing was invented beyond the sources — every unresolved value is marked NOT OBTAINED with what would supply it, and all six HOUSE_DECISION items are PROPOSALS, never presented as decided.
    
    — BEGIN COMPLETE §7.2 SUPPLY DOCUMENT —
    
    §7.2 SUPPLY DOCUMENT — Option C board migration
    
    §7.2 SUPPLY 1 — CFG-07, BASELINE_SOURCE_COMMIT and re-baselining
    
    Source boundary: This supply uses only the four supplied files: the migration execution plan, operator runbook, sharded-mode board-builder specification, and CFG reconciliation. It distinguishes source-established requirements from decisions proposed for House approval.
    
    1. CFG-07 — Exact source revision and baseline selection
    
    OPEN — exact commit not supplied
    
    The source establishes that the baseline must be the latest accepted main commit, after Board #112 / PR #3740 has been reconciled. It does not supply the final commit SHA.
    
    The runbook records the following observed repository state in its pre-flight snapshot:
    
    | Item | Recorded observation |
    |---|---|
    | Board #112 | WATCH621 |
    | Associated PR | #3740 |
    | PR branch | coordinator/board-112-watch621 |
    | PR head shown | 270551b |
    | PR state | Open |
    | Board comment's claimed record count | 1,621 |
    | Board comment's reported transport margin | 44 base64 characters |
    | Approved migration baseline | 1,620 records |
    | Separately supplied approximate headroom | 12 base64 characters |
    
    These discrepancies are material. The runbook records the observed CI state as NO-GO until failed required checks are resolved or explicitly dispositioned. Its observed PR checks include FRIDAY Universe CI/CD run #8645 successful and Collaboration Registry Validation run #6868 failed. The recorded main-branch snapshot also contains failures in FRIDAY Universe CI/CD and Monorepo Structure and Safety CI.
    
    Required pre-flight commands, from the repository root:
    
    ```
    gh pr view 3740 --json number,state,headRefName,headRefOid,baseRefName,url
    
    gh pr checks 3740
    
    git fetch origin
    git switch main
    git pull --ff-only origin main
    
    git rev-parse HEAD
    git rev-parse HEAD:WORK_BOARD.yaml
    wc -c WORK_BOARD.yaml
    ```
    
    Count records with the actual existing board parser, not a text-line count.
    
    For the exact selected main commit, the runbook requires all mandatory CI checks to have completed, no failed required workflow, no unexplained cancelled workflow, and successful:
    
    - Collaboration Registry Validation
    - Monorepo Structure and Safety CI
    - Python 3.11+ Import Gate
    - FRIDAY Universe CI/CD
    
    The latest run list can be inspected using:
    
    ```
    gh run list --branch main --limit 20 --json databaseId,status,conclusion,workflowName,headSha,createdAt
    ```
    
    The ship utility must be discovered rather than assumed:
    
    ```
    git ls-files '*ship.py'
    ```
    
    For each relevant tracked script, inspect its documented command-line interface:
    
    ```
    python <actual-discovered-path>/ship.py --help
    ```
    
    Record the exact path and supported operations for each relevant script:
    
    - Dry-run operation.
    - Payload-measurement operation.
    - Publication operation.
    - Whether it serializes the complete board or retrieves the GitHub manifest.
    
    `<actual-discovered-path>` is a placeholder, not a supplied repository path. Obtain the actual path from `git ls-files '*ship.py'`. The runbook does not provide a verified ship.py path or CLI syntax, so neither may be invented.
    
    Transport decision: Do not use ship.py to transmit all shards as one combined base64 payload. During preparation, use GitHub PRs. At cutover, use the verified repository deployment/publishing mechanism only after confirming that it is manifest-aware. If the existing ship.py has no dry-run or size-measurement operation, add that capability before using it for transport measurement.
    
    The pre-flight GO checklist remains: PR #3740 resolved and reconciled; baseline count exactly 1,620; source is current accepted main; clean working tree; all mandatory CI green; legacy validator passing; actual base64 measurement below 4,193,996 characters; zero positive growth on interim board PRs; preservation branch/tag available or verified identical; ship.py inspected; shard builder available and tested; rollback owner assigned; and writer-freeze procedure available.
    
    The runbook records the then-observed PR #3740 state as a failure, a reported count of 1,621 rather than 1,620, and a 44-character headroom comment conflicting with the approximately 12-character supplied measurement. These are observations in the runbook, not a claim about the live repository today. They establish NO-GO on that recorded evidence until reconciled. The coordinator must record a signed GO against one exact source commit.
    
    Baseline source commit — decision wording
    HOUSE_DECISION PROPOSAL
    
    Decision requested: Select the exact accepted main commit that will be the source of the frozen 1,620-record migration baseline. Do not insert a guessed or shortened SHA into the manifest or fixture.
    
    The runbook's source-selection procedure is:
    
    ```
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
    
    test -f WORK_BOARD.yaml
    wc -c WORK_BOARD.yaml
    sha256sum WORK_BOARD.yaml
    git rev-parse "${BASE}:WORK_BOARD.yaml"
    ```
    
    The actual board parser — not a line count — must confirm exactly 1,620 records. Record BASE_COMMIT, SOURCE_BLOB_SHA, SOURCE_SHA256, SOURCE_RAW_BYTES, RECORD_COUNT, and BASE64_CHAR_COUNT. The short SHA is the first eight hexadecimal characters of the full commit SHA, not the board blob SHA.
    
    Current decision state: BASELINE_SOURCE_COMMIT is NOT OBTAINED. The four supplied files specify how to select and verify it, but they do not identify the exact accepted commit SHA. The house must select it from the reconciled repository state and verify the board blob, checksum and count before the value is entered into the fixture or manifest.
    
    Re-baselining decision wording
    HOUSE_DECISION PROPOSAL
    
    Decision requested: Do not authorize a re-baseline by implication, by a day-to-day queue top-up, or merely because a later board count differs. The existing migration fixture remains the 1,620-record baseline unless the programme explicitly authorizes a re-baseline.
    
    Any later proposal to re-baseline must be an explicit programme decision made before producing or approving a replacement fixture. That decision must identify the exact source commit and exact count being authorized; the resulting fixture must be regenerated and independently verified against that source. Until then:
    
    - Cutover fixture equality remains exactly 1,620.
    - Day-to-day board validation remains at least 1,620, with manifest/index/shard counts equal.
    - A day-to-day count of 1,621 is not, by itself, permission to replace the frozen cutover fixture.
    
    The sources do not define qualifying reasons for a re-baseline beyond the requirement for explicit programme authorization. They also do not name the authorizing person or provide a future re-baseline count. Those details remain NOT OBTAINED; do not invent them.
    
    Source basis: board-migration-runbook-2026-12-05.md (pre-flight, §§1.3–1.5 and preservation §2); board-migration-execution-plan-2026-12-05.md (baseline and preservation §§0–1); board-cutover-fixture-CFG-reconciliation-2026-12-05.md (CFG-07 and CFG-12 mapping).
    
    §7.2 SUPPLY 2 — CFG-08: fixture path, permanent storage and version retention
    
    Gap being closed: CFG-08 is only partially specified. The supplied materials establish staging paths, Git preservation references and day-to-day generation/journal paths. They do not establish an approved permanent location for the frozen fixture pair or a fixture retention/versioning policy.
    
    What is fixed by the supplied files
    
    | Purpose | Supplied path or mechanism | What it establishes |
    |---|---|---|
    | Staging manifest | board/staging/WORK_BOARD.manifest.yaml | Migration candidate manifest before cutover |
    | Cutover root | WORK_BOARD.yaml | The verified manifest becomes the root entrypoint at cutover |
    | Record index | board/indexes/records.jsonl | Manifest-referenced ordered record index |
    | Shards | board/shards/shard-NNNN.yaml | Manifest-enumerated canonical record shards |
    | Preservation documentation | archive/board-snapshots/README.md | Identifies preservation tag, branch, baseline commit and recovery procedure |
    | Original board bytes | Git object referenced by the preservation tag | Byte-for-byte recovery of the original WORK_BOARD.yaml |
    | Day-to-day journal | board/operations/write-journal.jsonl | Append-only record of accepted post-cutover mutations |
    | Day-to-day transaction | board/updates/<change-id>.yaml | Human-readable intent for an individual board update |
    
    The execution plan explicitly says that the actual byte-for-byte legacy snapshot remains recoverable from the Git object referenced by the preservation tag; it does not require duplicating the approximately 3.15 MB board into another active board file.
    
    The frozen fixture required for this programme is a paired baseline: the frozen legacy board snapshot and its matching manifest, representing the same selected source commit and same 1,620-record population. The manifest cannot be treated as a valid fixture if it was generated from a different source commit or a later mutable board state.
    
    What remains open
    
    The following are NOT OBTAINED from the four supplied files:
    
    - The permanent repository path or other approved storage location for the fixture pair.
    - Whether the fixture pair is to be retained as ordinary Git-tracked files, as Git objects reachable through an immutable tag, or through another house-approved archival mechanism.
    - The approved fixture identifier/naming convention.
    - The retention duration, deletion prohibition and any archival/retirement procedure.
    - The exact evidence record that proves the frozen board snapshot and matching manifest were approved together.
    
    board/staging/WORK_BOARD.manifest.yaml is a staging path, not an established permanent fixture location. archive/board-snapshots/README.md is specified as preservation documentation; the plan does not say that it contains the fixture pair. The preservation tag identifies the original legacy Git object, but the supplied files do not say that it also stores the matching fixture manifest.
    
    HOUSE_DECISION PROPOSAL — FIXTURE_STORAGE
    
    Approve a permanent, version-controlled or otherwise immutable storage arrangement for the paired board snapshot and matching manifest. Whichever mechanism the house selects must make both artifacts recoverable together and must preserve their exact bytes and source identity. The selected location must be recorded in archive/board-snapshots/README.md alongside the preservation references and recovery instructions.
    
    Do not treat the proposed requirement as an approved path. The actual storage path and storage mechanism remain NOT OBTAINED pending a house decision.
    
    Source basis: board-migration-execution-plan-2026-12-05.md (repository layout §3.3 and preservation §1); board-migration-runbook-2026-12-05.md (preservation §2 and builder/staging procedures); board-builder-spec-2026-12-05.md (repository layout §3 and journal §8); board-cutover-fixture-CFG-reconciliation-2026-12-05.md (CFG-08 mapping).
    
    §7.2 SUPPLY 3 — CFG-12: re-baselining authorization and count
    
    Gap being closed: CFG-12 asks who may authorize a re-baseline and what conditions/count govern it.
    
    Source-established rules
    
    The reconciliation identifies revised §5.4 as requiring explicit programme authorization only. It also states that qualifying reasons beyond that authorization requirement are not defined. The execution plan retains 1,620 as the current cutover count, subject to a separately accepted change legitimately altering the count. The builder specification distinguishes that migration baseline from day-to-day operation.
    
    The count rules must remain separate:
    
    | Context | Rule | Meaning |
    |---|---|---|
    | Frozen cutover baseline | total_records == 1620 | Exact count; 1,619 and 1,621 both fail the cutover equality check |
    | Day-to-day sharded board | total_records >= 1620 | Queue additions may increase the total |
    | Day-to-day integrity | manifest.total_records == index_entry_count == sum(shard.records) | The three current representations must agree |
    
    A day-to-day top-up does not re-baseline the frozen cutover fixture. The builder specification explicitly gives 1,621 as the first legitimate queue top-up count; it does not redefine the migration fixture as 1,621.
    
    HOUSE_DECISION PROPOSAL — re-baselining authorization and count
    
    Approve the following wording:
    
    No re-baseline is authorized by this decision. The migration baseline remains the frozen 1,620-record board. The cutover fixture must require exactly 1,620 records. Day-to-day validation continues to require at least 1,620 records and equality between the manifest total, index entry count and summed shard record count.
    
    A future re-baseline may occur only after explicit programme authorization. The authorization must identify the exact accepted source commit and exact proposed baseline count. A replacement fixture must then be generated from that exact source and independently verified before it can be used. An ordinary queue top-up, a count discrepancy, a validator failure, or a change in day-to-day total_records is not itself authorization to re-baseline.
    
    This wording preserves the supplied rules without selecting a replacement count or inventing qualifying reasons.
    
    Decisions still not supplied
    
    - Authorizing authority: the four files do not identify the person or role that constitutes the programme authority empowered to authorize re-baselining.
    - Qualifying reasons: beyond requiring explicit programme authorization, no eligible reasons or decision criteria are specified.
    - Replacement count: no future re-baseline count is supplied. The current cutover count remains 1,620.
    - Authorization record format/location: no exact approval-record schema or path is provided.
    
    Final state: The governing restriction can be recorded as a proposal for house approval. The authority identity, qualifying reasons and any replacement count are NOT OBTAINED. Until a separate explicit authorization is made, no re-baseline is permitted and the frozen cutover equality remains exactly 1,620.
    
    Source basis: board-cutover-fixture-CFG-reconciliation-2026-12-05.md (CFG-12 mapping and remaining opens); board-migration-execution-plan-2026-12-05.md (baseline and cutover checks); board-builder-spec-2026-12-05.md (§2, §7.3 and §12.1).
    
    §7.2 SUPPLY 4 — CFG-13: fixture producer, approver and approval evidence
    
    Gap being closed: CFG-13 requires defined producer and approver responsibilities and the evidence that establishes fixture approval. The supplied files specify the deterministic build and verification mechanics, but do not name the responsible people or approve a role allocation.
    
    What the source documents establish
    
    The migration-time generator is:
    
    ```
    scripts/build_work_board_manifest.py
    ```
    
    The day-to-day update builder is a different script:
    
    ```
    scripts/build_sharded_board_update.py
    ```
    
    The builder specification explicitly says the migration-time generator must not be used for day-to-day updates after cutover. The validation authority remains:
    
    ```
    scripts/validate_collaboration.py
    ```
    
    The migration runbook supplies the build procedure, including the source commit, preservation branch and tag, repository root, legacy board path, records path, ID-field selection, staging manifest output, shard output directory, index output, expected record count, target records per shard and byte limits. It also requires the candidate to be verified, shadow-compared and validated before cutover.
    
    The migration plan specifies the evidence that must be checked: exact source identity, preservation references, record count and order, index/shard integrity, per-record canonical hash equality, and a passing legacy-versus-sharded comparison against the same frozen source commit.
    
    HOUSE_DECISION PROPOSAL — FIXTURE_PRODUCER
    
    Approve the migration operator/coordinator executing the documented migration build as the accountable fixture producer. The producer would:
    
    - Use the selected full source commit and its byte-for-byte preserved legacy board.
    - Run the documented deterministic migration builder, not the day-to-day update builder.
    - Produce the manifest, index and shard artifacts using the documented paths and limits.
    - Preserve the exact source identity and build output.
    - Supply the complete verification evidence to the approver.
    - Make no manual edits to the frozen fixture after approval.
    
    This is a role proposal only. The four files do not name a person, team or account as producer. Actual producer identity: NOT OBTAINED.
    
    HOUSE_DECISION PROPOSAL — FIXTURE_APPROVER
    
    Approve an independent reviewer with programme authority to accept the fixture as the approver. The approver should not simply rely on the producer's statement that the build succeeded. The approver should inspect the source identity, fixture pair and verification outputs before recording approval.
    
    Proposed approval evidence, using fields and checks already present in the supplied specifications:
    
    - Full baseline source commit SHA.
    - Source board Git blob SHA, raw SHA-256 and raw byte count.
    - Actual parsed record count, which must be exactly 1,620 for this cutover fixture.
    - Preservation branch and annotated tag, with both verified to point to the same source commit.
    - Byte-for-byte recovery comparison of the preserved board snapshot.
    - Matching manifest identity, including source_commit, source_legacy_sha256 and total_records.
    - Index and shard integrity results, including ordered record identity and canonical per-record hash comparison.
    - Passing legacy-versus-sharded shadow-verification report for that precise source commit.
    - Passing validator/CI evidence and a recorded approval decision identifying the reviewer.
    
    These are proposed approval requirements assembled from the source's established preservation and verification controls; they are not evidence that approval has already happened.
    
    Decisions still not supplied
    
    The files do not identify the producer or approver by name, provide the house-approved role titles, state whether the approver must hold a particular programme authority, or specify the approval record's exact format and permanent path.
    
    Final state: The deterministic producer mechanism and validation responsibilities are CLOSED in substance by the source procedures. The assignment of accountable fixture producer and approver remains a HOUSE_DECISION PROPOSAL. Their actual identities and the approved approval-record format are NOT OBTAINED.
    
    Source basis: board-migration-runbook-2026-12-05.md (builder procedure, shadow verification and cutover); board-migration-execution-plan-2026-12-05.md (§§1–2 and §5); board-builder-spec-2026-12-05.md (§§1, 9 and 12); board-cutover-fixture-CFG-reconciliation-2026-12-05.md (CFG-13 mapping).
    
    §7.2 SUPPLY 5 — CFG-11: operator response, evidence retention and escalation after failure
    
    Gap being closed: The earlier fixture reconciliation had only partial coverage for CFG-11. The supplied runbook provides the missing operator procedure: failure capture, containment, escalation, recovery and rollback. This closes the runbook-owned procedural part without changing the migration's safety rules.
    
    1. Mandatory failure evidence
    
    Every failed migration operation is an incident, not merely a console warning. Store its evidence under:
    
    ```
    archive/board-migration/runs/<RUN_ID>/failures/
    ```
    
    Each failed step must produce:
    
    ```
    STEP-NN.failure.json
    STEP-NN.log
    STEP-NN.recovery.md
    ```
    
    The run directory must also retain the source commit and migration generation. The runbook's example layout is:
    
    ```
    archive/board-migration/runs/20261205-<SOURCE_SHORT>/
    ├── source.json
    ├── failures/
    │   ├── STEP-04.failure.json
    │   ├── STEP-04.log
    │   └── STEP-04.recovery.md
    └── verification/
    ```
    
    STEP-NN.failure.json must record the actual execution values for:
    
    ```json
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
    ```
    
    The example values are illustrative. Populate actual values from the run; do not copy the example's exit code, generation or record ID into a real failure record.
    
    2. Required operator sequence
    
    For every failed step:
    
    - Stop the current migration sequence.
    - Preserve the exact command and output.
    - Generate the failure record.
    - Identify the failed acceptance gate.
    - Determine whether production was affected.
    - Preserve all original and candidate artifacts.
    - Decide whether to repair forward or invoke rollback.
    - Repeat the complete affected verification stage.
    - Obtain coordinator approval before continuing.
    - Never skip a failed gate to meet a deployment schedule.
    
    3. Failure classification
    
    | Failure | Required operator response |
    |---|---|
    | Build failure | Stop; production remains legacy |
    | Index failure | Stop; do not publish manifest |
    | Shard failure | Stop; recover previous staging generation |
    | Evidence failure | Stop; preserve original evidence and references |
    | Legacy validator failure | Stop; migration blocked |
    | Sharded validator failure | Stop; staging rejected |
    | Shadow mismatch | Stop; cutover prohibited |
    | Cutover deployment failure | Freeze writers and initiate legacy recovery |
    | Post-cutover read failure | Stop sharded traffic and evaluate rollback |
    | Post-cutover write divergence | Freeze all writers; preserve journal and repair before any rollback |
    
    4. Rollback triggers and operator actions
    
    The runbook defines ten immediate triggers:
    
    - R1 Manifest failure: invalid/missing root schema or checksum failure.
    - R2 Shard failure: missing, oversized or incorrectly checksummed shard.
    - R3 Record-integrity failure: count mismatch, duplicate ID or any canonical hash mismatch.
    - R4 Evidence failure: missing original evidence or failed checksum.
    - R5 Bridge retrieval failure: valid record cannot be retrieved or pagination omits records.
    - R6 Payload-limit failure: normal operation exceeds 1 MiB raw; stop the oversized operation and do not truncate.
    - R7 Collaboration-validation failure: stop deployment and investigate; rollback if integrity or operational correctness is affected.
    - R8 CI failure: block rollout; rollback if production validation is no longer trustworthy.
    - R9 Mixed-generation state: manifest points to a different generation of shards or index; immediate rollback.
    - R10 Write divergence: freeze writers and enter recovery.
    
    A single record hash mismatch blocks production acceptance. A 1,619/1,620 result is not acceptable.
    
    Before or during rollback, the coordinator must audit every board-reading process. The runbook's exact discovery command is:
    
    ```
    rg -n "BOARD_STORAGE_MODE|BOARD_MANIFEST_PATH" .github bridge scripts deploy docker
    ```
    
    The rollback must set BOARD_STORAGE_MODE=legacy for every applicable bridge, container, Dokploy service, board-reading worker, agent service, production validator, GitHub Actions production validation/deployment, scheduled board-reading workflow and local operator production check. Also set:
    
    ```
    BOARD_MANIFEST_PATH=WORK_BOARD.yaml
    ```
    
    Retain sharded CI coverage; switching production to legacy does not mean deleting the sharded implementation or its tests. After rollback, repeat the rg audit and inspect the actual deployed runtime configuration; repository text alone does not prove what the running containers received.
    
    5. Rollback procedure by stage
    
    Before cutover: Do not replace WORK_BOARD.yaml; leave production in legacy mode; reject or keep the failed migration PR unmerged; preserve candidate outputs; recover failed staging publication using the builder's publication journal; verify the original checksum and tag. No production mode switch is required.
    
    The legacy validation command is:
    
    ```
    BOARD_STORAGE_MODE=legacy python scripts/validate_collaboration.py
    ```
    
    After root-manifest cutover, before writers resume: Stop writes and pause bridge traffic. Recover the exact original board from the immutable tag:
    
    ```
    git show "${BACKUP_TAG}:WORK_BOARD.yaml" > /tmp/WORK_BOARD.rollback.yaml
    
    sha256sum /tmp/WORK_BOARD.rollback.yaml
    ```
    
    Verify the recorded original SHA-256. Create rollback/work-board-legacy from current main, restore the root and legacy configuration together, and create the emergency PR:
    
    ```
    git fetch origin
    git switch main
    git pull --ff-only origin main
    
    git switch -c rollback/work-board-legacy
    
    cp /tmp/WORK_BOARD.rollback.yaml WORK_BOARD.yaml
    
    git add WORK_BOARD.yaml
    git add <actual-bridge-configuration-files>
    git add <actual-CI-configuration-files>
    
    git diff --cached --stat
    git commit -m "Rollback WORK_BOARD to preserved legacy representation"
    git push -u origin rollback/work-board-legacy
    
    gh pr create --base main --head rollback/work-board-legacy --title "ROLLBACK — Restore WORK_BOARD legacy storage" --body "Restores the byte-for-byte preserved pre-migration root board and legacy runtime mode. Sharded files and migration history remain intact."
    ```
    
    Deploy root and configuration as one coordinated recovery release. Then verify:
    
    ```
    cmp WORK_BOARD.yaml /tmp/WORK_BOARD.rollback.yaml
    
    sha256sum WORK_BOARD.yaml
    
    BOARD_STORAGE_MODE=legacy python scripts/validate_collaboration.py
    ```
    
    Required results: original root checksum MATCH, legacy validator PASS, sharded migration data RETAINED. Do not delete generated shards or evidence files.
    
    After writers have resumed: A legacy rollback must not discard successful post-cutover writes. Freeze all writers, preserve the latest sharded generation and journal, account for every successful mutation, reconstruct and verify the current logical record collection, reconcile the restored legacy board with those mutations, verify all 1,620 current logical records and evidence, confirm the reconstructed legacy payload is within the transport limit, and deploy the legacy root and mode together. If a correct reconstruction cannot be established, do not perform a destructive rollback; keep writers paused and repair forward in sharded mode.
    
    6. Cross-spec journal conflict — must not be silently resolved
    
    There is one important inconsistency between the supplied runbook and builder specification:
    
    - The runbook's post-writer-resume rollback procedure says each successful mutation must record an operation ID, record ID, previous and new canonical hashes, affected shard, index change, manifest generation, commit SHA and timestamp.
    - The builder specification says each journal entry has exactly seven fields: change_id, base_commit, generation, record_id, shard_id, before_sha256, after_sha256. It also prohibits timestamps and random identifiers, saying the Git commit supplies the authoritative timestamp.
    
    Both refer to board/operations/write-journal.jsonl. The supplied files do not define a mapping between these contracts or establish that one is intended to supersede the other. Do not add fields to the seven-field journal or omit the runbook's required recovery information by assumption. This needs an explicit house-level reconciliation before writers resume and before relying on the journal for post-cutover rollback.
    
    Final state: CFG-11's missing runbook procedures are CLOSED with source: failure evidence, operator response, escalation, failure classification, no-mixed-state rollback and recovery are specified in the runbook. The journal-schema compatibility issue remains a separate NOT OBTAINED implementation decision that must be settled before post-cutover writes are enabled.
    
    Source basis: board-migration-runbook-2026-12-05.md (rollback §§3.1–3.5, no-mixed-state rule §7, failure protocol §6); board-builder-spec-2026-12-05.md (§8 write journal); board-cutover-fixture-CFG-reconciliation-2026-12-05.md (CFG-11 mapping).
    
    §7.2 SUPPLY 6 — CFG-14: day-to-day sharded consistency after cutover
    
    Gap being closed: The cutover comparison already establishes equality for the original 1,620-record snapshot. The builder specification supplies the day-to-day rules for maintaining count and integrity as the board grows and changes. This closes the day-to-day count/integrity half; it does not invent a bridge-level multi-shard read-isolation contract that the builder specification expressly does not define.
    
    1. Day-to-day consistency invariant
    
    The authoritative day-to-day rule is:
    
    ```
    manifest.total_records >= 1620
    manifest.total_records == index_entry_count
    manifest.total_records == sum(shard.records)
    ```
    
    The total is read from WORK_BOARD.yaml's total_records field. A legitimate queue top-up may increase it to 1,621, 1,622 and beyond. Therefore:
    
    - Cutover fixture: exactly 1,620.
    - Day-to-day board: at least 1,620.
    - At every day-to-day generation: manifest total, index entry count and summed shard record count must agree.
    
    The supplied production validation command is:
    
    ```
    BOARD_STORAGE_MODE=sharded BOARD_MANIFEST_PATH=WORK_BOARD.yaml BOARD_MIN_RECORDS=1620 python scripts/validate_collaboration.py
    ```
    
    Expected result:
    
    ```
    Exit code: 0
    Records: >= 1620
    Duplicate IDs: 0
    Missing records: 0
    Invalid references: 0
    ```
    
    BOARD_MIN_RECORDS is the day-to-day minimum. BOARD_EXPECTED_RECORDS, when supplied, requires exact equality and is reserved for the migration cutover fixture.
    
    2. How daily changes preserve consistency
    
    After cutover, coordinators update canonical records; they do not rebuild the board from the legacy source. A change is expressed as a transaction at:
    
    ```
    board/updates/<change-id>.yaml
    ```
    
    The builder reads the current accepted Git tree, applies only the requested changes, regenerates affected integrity artifacts and publishes the new generation atomically.
    
    The documented commands are:
    
    ```
    BASE="$(git rev-parse origin/main)"
    
    python scripts/build_sharded_board_update.py --plan --change board/updates/CHG-001.yaml --base-commit "$BASE" --repo-root .
    
    python scripts/build_sharded_board_update.py --apply --change board/updates/CHG-001.yaml --base-commit "$BASE" --repo-root .
    
    python scripts/build_sharded_board_update.py --verify --change board/updates/CHG-001.yaml --base-commit "$BASE" --repo-root .
    ```
    
    The CHG-001 path is the specification's illustrative example; use the actual transaction path and change ID for a real update.
    
    The apply operation must generate candidate outputs under a temporary directory, verify them, and publish in this order:
    
    1. New evidence files.
    2. Modified and new shard files.
    3. board/indexes/records.jsonl.
    4. board/operations/write-journal.jsonl.
    5. WORK_BOARD.yaml last.
    
    The root manifest is the root pointer. It must not advertise a candidate generation until the index and shards have been published and verified.
    
    3. Generation, source and append rules
    
    The generation counter increments exactly once per successful transaction: new_generation = previous_generation + 1.
    
    Re-running the same transaction against the same base commit must produce byte-identical outputs; a no-op transaction fails.
    
    The manifest's source_commit identifies the accepted Git base commit used to build the transaction.
    
    source_legacy_sha256 remains fixed to the preserved original legacy board's SHA-256. The preservation branch and tag continue to identify that original immutable migration baseline; day-to-day transactions do not update them.
    
    Existing records retain their ordinal and shard assignment. Existing shard ranges are not redistributed for status changes, claims or evidence additions.
    
    New records take current_total_records + 1; the first queue top-up record is ordinal 1,621. New records are appended to the next ordinal window, never inserted into old ranges.
    
    New shard files start at board/shards/shard-0010.yaml; shard IDs increase monotonically.
    
    An update that would push an existing shard above 524,288 bytes aborts without publishing. A shard rebalance requires a separately approved maintenance PR.
    
    No record, evidence, field or historical list entry may be deleted by a transaction.
    
    4. Append-only write journal
    
    The builder specification defines exactly seven fields per journal entry:
    
    ```
    change_id
    base_commit
    generation
    record_id
    shard_id
    before_sha256
    after_sha256
    ```
    
    For a new record, before_sha256 is null; for an existing record it is the previous canonical record hash. There is one journal entry per changed record, including a record whose multiple fields are changed in one transaction. The journal is append-only. It permits no timestamps or random identifiers; the Git commit supplies the authoritative timestamp.
    
    5. Required concurrency and size controls
    
    Only one generated board-update PR may be active at a time. CI must enforce:
    
    ```
    transaction.base_commit == pull_request.base.sha
    manifest.source_commit == transaction.base_commit
    ```
    
    A second transaction built from an earlier base becomes stale after the first PR merges and must be rebuilt from the new accepted main commit. Do not manually resolve generated manifest or index conflicts.
    
    Day-to-day limits include:
    
    | Item | Maximum |
    |---|---|
    | Root manifest | 262,144 bytes |
    | Each shard | 524,288 bytes |
    | Index | 1,048,576 bytes |
    | Normal bridge operation | 1,048,576 bytes raw |
    | Individual evidence response | 1,048,576 bytes raw |
    | Transaction file | 65,536 bytes |
    | Record mutations per transaction | 180 |
    | New records per ordinary queue-top-up PR | 180 |
    
    The size report belongs at board/staging/updates/<change-id>-size-report.json and contains the change ID, base commit, result generation, changed-record count, changed shard IDs and sizes, root-manifest bytes, index bytes, normal-operation bytes and transaction bytes.
    
    6. Read-consistency boundary — what the source does not specify
    
    The builder specification expressly says it is not the bridge specification and does not define bridge retrieval, pagination or caching. It does define atomic publication, the manifest-last root-pointer rule, generation increments and the equality of manifest/index/shard counts.
    
    It does not state how a bridge request spanning multiple shard reads pins one immutable Git commit or generation for the entire request, nor does it provide a reader lock, snapshot token or cache-invalidation contract. Those details cannot be inferred from the count equality rule.
    
    Final state: CFG-14's day-to-day count and storage-integrity half is CLOSED with source: minimum 1,620, exact manifest/index/shard count equality, generation increment, stable shard assignment, append-only journal and atomic publication are specified. A request-level concurrent multi-shard read snapshot rule is NOT OBTAINED; the bridge/read implementation specification or a house-approved reader consistency rule would be needed to supply it.
    
    Source basis: board-builder-spec-2026-12-05.md (§§1–2, 5–9, 11–14 and 19–21); board-migration-execution-plan-2026-12-05.md (§5); board-cutover-fixture-CFG-reconciliation-2026-12-05.md (CFG-14 mapping).
    
    §7.2 SUPPLY 7 — remaining HOUSE_DECISION proposals: fixture producer, approver, storage and versioning
    
    The following are four proposals for the house to approve, not decisions already made. They convert the open fixture-governance items into concrete approval questions while leaving identities, paths and naming conventions unset where the source files do not provide them.
    
    HOUSE_DECISION PROPOSAL — FIXTURE_PRODUCER
    
    Proposed accountable role: The migration operator/coordinator who executes the documented migration build.
    
    The producer should use scripts/build_work_board_manifest.py against the selected, frozen legacy source commit. The producer must use the documented manifest, index, shard and byte-limit parameters; must not substitute the day-to-day builder scripts/build_sharded_board_update.py; and must not hand-edit the fixture artifacts after generation.
    
    The producer supplies the complete source and verification evidence to the approver. The actual person's name, team or account is NOT OBTAINED and must be assigned by the house.
    
    HOUSE_DECISION PROPOSAL — FIXTURE_APPROVER
    
    Proposed accountable role: An independent reviewer authorized by the programme to accept the frozen fixture. The approver should be separate from the producer.
    
    Approval should be withheld unless the evidence demonstrates the same source commit for the frozen board and matching manifest, exact 1,620-record cutover count, byte-for-byte legacy recovery, preserved branch/tag identity, complete ordered index/shard mapping, canonical record-hash equality, and passing shadow verification and required validation.
    
    The approver should record the decision and reviewer identity against the exact fixture version and source commit. The files do not identify the approver or define an approval-record path/schema. Both remain NOT OBTAINED pending house assignment.
    
    HOUSE_DECISION PROPOSAL — FIXTURE_STORAGE
    
    Proposed requirement: Store the frozen baseline board snapshot and its matching manifest as one logically paired, immutable fixture. Both must remain recoverable together, with the selected source commit, preservation references and recovery instructions discoverable from archive/board-snapshots/README.md.
    
    The house must select the actual permanent storage mechanism and path. The source-defined paths do not settle this: board/staging/WORK_BOARD.manifest.yaml is a staging manifest; archive/board-snapshots/README.md is preservation documentation; and the existing preservation tag recovers the original legacy board Git object but is not documented as storing the matching manifest.
    
    Actual permanent fixture path and mechanism: NOT OBTAINED.
    
    HOUSE_DECISION PROPOSAL — FIXTURE_VERSIONING
    
    Proposed rule: Each approved fixture version is immutable and non-overwritable. A newly authorized and approved re-baseline creates a new fixture version; it does not replace, mutate or delete the prior approved version. Retain prior versions so the programme can identify which exact source commit and matching manifest supported a given verification or cutover decision.
    
    For each version, record at minimum its full source commit SHA, source board SHA-256, manifest identity/checksum, exact record count, preservation references and approval evidence. These are source-grounded identity/evidence values; the version-label format itself is not specified.
    
    NOT OBTAINED from the files: the version-ID naming convention, retention duration, whether retention is indefinite, and the approved archival/retirement authority. The house must approve those details. Until then, no fixture version may be silently overwritten or treated as a mutable working copy.
    
    Source basis: board-migration-execution-plan-2026-12-05.md (preservation §1 and archive layout §3.3); board-migration-runbook-2026-12-05.md (preservation and builder procedures); board-builder-spec-2026-12-05.md (§§1, 6 and 8); board-cutover-fixture-CFG-reconciliation-2026-12-05.md (CFG-08 and CFG-13 mappings and six outstanding house decisions).
    
    §7.2 SUPPLY 8 — closing completeness register
    
    This register distinguishes closure supported by the four supplied files from decisions or implementation details that the files do not supply. A proposal is not an approval. No live repository state or external source has been assumed.
    
    | Gap / decision | Final state | Source or what must supply the missing item |
    |---|---|---|
    | CFG-07 — exact baseline source revision/commit | NOT OBTAINED | Runbook §2 gives the selection and preservation procedure. The house must select and verify the actual full accepted source commit SHA, blob SHA, board SHA-256, raw byte count and exact record count. |
    | CFG-08 — fixture paths, permanent storage and version retention | NOT OBTAINED in part | Staging, index, shard, preservation-documentation and Git-preservation locations are specified. The house must approve the permanent paired-fixture storage mechanism/path and version-retention convention. |
    | CFG-12 — re-baseline authorization and count | NOT OBTAINED in part | Reconciliation records the rule that re-baselining requires explicit programme authorization. The files do not name the authorizing authority, define qualifying reasons, provide a future replacement count or specify the approval-record format. Current cutover remains exactly 1,620. |
    | CFG-13 — fixture producer, approver and evidence | NOT OBTAINED in part | The migration builder, validator and evidence checks are specified. The house must approve role allocation, assign actual producer/approver identities, and establish the approval-record format/path. |
    | CFG-11 — operator response and evidence-retention runbook part | CLOSED with source | Runbook §§3 and 6–7 specify triggers, failure evidence location/files/fields, operator handling, escalation, recovery, rollback and the no-mixed-state rule. The separate journal-contract conflict must be reconciled before post-cutover writer resumption. |
    | CFG-14 — cutover snapshot consistency | CLOSED with source | Plan §5 specifies exact 1,620 legacy/sharded count, unique-ID, set/order equality and zero missing/unexpected/duplicate/unresolvable records, with canonical per-record hash comparison. |
    | CFG-14 — day-to-day count/storage consistency | CLOSED with source | Builder §§2, 6–8 and 12 specify total_records >= 1620, manifest/index/shard-count equality, generation increments, stable shard assignments, append-only journal and atomic publication. |
    | CFG-14 — concurrent multi-shard read snapshot semantics | NOT OBTAINED | Builder §1.1 expressly excludes bridge retrieval, pagination and caching. A bridge/read specification or house-approved read-consistency rule must state how a request spanning shards remains pinned to one accepted generation. |
    | BASELINE_SOURCE_COMMIT | NOT OBTAINED — HOUSE_DECISION PROPOSAL supplied | Select the exact accepted source commit and verify it using the runbook's preservation procedure. No SHA can be populated from these files. |
    | Re-baseline authorization + count | NOT OBTAINED — HOUSE_DECISION PROPOSAL supplied | Approve the explicit-authorization-only rule; name the approving authority and define any qualifying reasons. No replacement count is supplied. |
    | FIXTURE_PRODUCER | NOT OBTAINED — HOUSE_DECISION PROPOSAL supplied | House to approve the migration operator/coordinator role and assign its actual identity. |
    | FIXTURE_APPROVER | NOT OBTAINED — HOUSE_DECISION PROPOSAL supplied | House to approve an independent reviewer role, assign its identity and approve the evidence/sign-off mechanism. |
    | FIXTURE_STORAGE | NOT OBTAINED — HOUSE_DECISION PROPOSAL supplied | House to select the permanent storage mechanism and actual path for the immutable board-snapshot/manifest pair. |
    | FIXTURE_VERSIONING | NOT OBTAINED — HOUSE_DECISION PROPOSAL supplied | House to approve immutable version identifiers, retention duration and archival/retirement authority. |
    
    §7.2 SUPPLY 9 — complete CFG-01 to CFG-14 and HOUSE_DECISION status register
    
    This is the consolidated register for all 14 filed CFG gaps, including the gaps already closed by the supplied design and the newly supplied runbook/builder material.
    
    | Gap | Final state | Basis / remaining requirement |
    |---|---|---|
    | CFG-01 — exact board source paths and sharded source enumeration | CLOSED with source | Execution plan §3.3 and the runbook identify the preserved legacy source, staging manifest, index, shard directory and evidence paths. The manifest shard inventory enumerates the shards. |
    | CFG-02 — exact record inclusion rules for the 1,620-record baseline | CLOSED with source | The baseline is exactly 1,620 records, every record is included as a mapping, in original legacy order, with ordinals 1–1,620. The source specifies no omission. |
    | CFG-03 — exact fields retained in the baseline snapshot | CLOSED with source | The reconciliation records that no field may be omitted, summarized, shortened or rewritten. The plan requires byte-for-byte recoverability of the original legacy board. |
    | CFG-04 — canonicalization and hash input | CLOSED with source | The reconciliation records Canonical YAML v1: PyYAML==6.0.2, UTF-8, LF, one final newline, sorted mapping keys, two-space block style, no wrapping, with SHA-256 over the canonical bytes. |
    | CFG-05 — complete manifest schema | CLOSED with source | The reconciliation records schema v2, exactly nine top-level fields, exactly three record_index fields and seven shard-entry fields, with strict rejection of unknown or missing fields. |
    | CFG-06 — manifest source, identity and count fields | CLOSED with source | The schema requires a full source_commit SHA, a 64-character lowercase-hex source_legacy_sha256, and total_records: 1620 for the cutover baseline. The actual source commit value remains a separate open decision under CFG-07. |
    | CFG-07 — exact baseline source commit | NOT OBTAINED | The runbook supplies the selection, preservation and verification commands. The house must supply the actual selected full commit SHA and verified board blob SHA, raw SHA-256, raw byte count and record count. |
    | CFG-08 — fixture location, permanent storage and version retention | NOT OBTAINED in part | Staging and recovery paths are specified, but no permanent paired-fixture path, storage mechanism, version identifier or retention policy is approved. The house must decide these items. |
    | CFG-09 — cutover validator invocation and fixture lookup | CLOSED with source | The supplied builder/runbook material specifies BOARD_STORAGE_MODE, BOARD_MANIFEST_PATH, the staging manifest path and the production root path. The cutover fixture uses an exact expected-count check; day-to-day validation uses the minimum-count rule. |
    | CFG-10 — failure codes and output structure | CLOSED with source | The reconciliation records the validator's failure-code/output structure; the builder specification gives builder exit codes 0–12 and structured JSON error output. Expected failures must not produce Python tracebacks. |
    | CFG-11 — operator response, evidence retention and escalation | CLOSED with source | Runbook §§3 and 6–7 define failure artifacts, required fields, stop/repair/rollback handling, escalation and no-mixed-state rules. The separate journal-schema conflict below must be resolved before relying on the journal for post-cutover write recovery. |
    | CFG-12 — re-baseline approval authority and count | NOT OBTAINED in part | The reconciliation records the explicit-programme-authorization-only restriction. The named authority, qualifying reasons and any replacement count are not supplied. Current cutover remains exactly 1,620. |
    | CFG-13 — fixture producer, approver and approval evidence | NOT OBTAINED in part | The migration builder, validator and verification evidence are specified. Producer/approver role assignments, actual identities and the approved sign-off record/path require house approval. |
    | CFG-14 — cutover snapshot consistency | CLOSED with source | Plan §5 specifies exact count, unique IDs, ordered ID equality, set equality, zero missing/unexpected/duplicate records, and canonical per-record hash equality across legacy and sharded representations. |
    | CFG-14 — day-to-day count and storage consistency | CLOSED with source | Builder §§2, 6–8 and 12 specify total_records >= 1620, equality between manifest total, index count and shard record sum, generation increments, stable shard assignments, append-only journal and atomic publication. |
    | CFG-14 — request-level multi-shard read snapshot semantics | NOT OBTAINED | The builder specification expressly excludes bridge retrieval, pagination and caching. A bridge/read specification or house-approved reader rule must define how a read spanning multiple shards stays on one accepted generation. |
    
    All six HOUSE_DECISION items
    
    | HOUSE_DECISION item | Final state | What the house must supply |
    |---|---|---|
    | BASELINE_SOURCE_COMMIT | NOT OBTAINED — proposal supplied | Select and verify the exact accepted source commit and associated source identity values. No SHA is present in the four files. |
    | Re-baseline authorization + count | NOT OBTAINED — proposal supplied | Approve explicit authorization as the sole prerequisite; identify the authorizing authority and define qualifying reasons. No future replacement count is supplied. |
    | FIXTURE_PRODUCER | NOT OBTAINED — proposal supplied | Approve the migration operator/coordinator as producer and assign the actual responsible person or team. |
    | FIXTURE_APPROVER | NOT OBTAINED — proposal supplied | Approve an independent reviewer role, assign the actual approver and establish the approval record. |
    | FIXTURE_STORAGE | NOT OBTAINED — proposal supplied | Select the permanent storage mechanism and actual path for the immutable frozen-board/matching-manifest pair. |
    | FIXTURE_VERSIONING | NOT OBTAINED — proposal supplied | Approve the version-ID convention, retention duration and archival/retirement authority. |
    
    Other unresolved execution and specification items
    
    These are not additional filed CFG numbers, but they affect whether the package can safely proceed:
    
    - Journal-contract mismatch: The runbook's post-writer-resume recovery requirements include operation ID, index change and timestamp. The builder specifies exactly seven fields and prohibits timestamps and random identifiers. The house/implementation owners must reconcile the two contracts explicitly. Until then, do not assume the seven-field journal alone satisfies every runbook recovery requirement.
    - ship.py path and CLI: The runbook provides only the discovery sequence git ls-files '*ship.py' followed by python <actual-discovered-path>/ship.py --help. The actual tracked path, supported flags and manifest-aware publication operation are NOT OBTAINED. They must be inspected in the repository; no CLI should be invented.
    - Live pre-flight state: The runbook records a historical observed discrepancy involving PR #3740, a 1,621-record report, and conflicting 44-character versus approximately 12-character transport headroom. This supply does not establish the current live PR, branch, CI or transport state. The operator must rerun the runbook pre-flight against the selected exact source commit before issuing GO.
    - Separate revised-design truncations: The reconciliation file reports four truncated passages in a separate revised design and says a corrected output was requested. That revised design is not one of the four supplied files, so those passages cannot be verified or repaired in this supply round. The corrected revised-design copy would be needed to close that separate item.
    
    Final operating boundary
    
    The supplied material now closes the missing runbook procedure and the day-to-day board count/storage-integrity rules. It does not approve the outstanding house decisions or supply missing live repository values.
    
    Until the house decisions and implementation conflicts are resolved:
    
    - The frozen cutover fixture remains exactly 1,620 records.
    - Day-to-day board validation remains at least 1,620, with manifest/index/shard counts equal.
    - The fixture remains a frozen board snapshot paired with its matching manifest; it must not be hand-edited or silently replaced.
    - Re-baselining remains prohibited without explicit programme authorization.
    - The original legacy baseline remains authoritative until the controlled cutover succeeds.
    - No operator should treat a proposal in this document as an approved house decision or a GO authorization.
    
    End of §7.2 SUPPLY DOCUMENT.
    
    — END COMPLETE §7.2 SUPPLY DOCUMENT —
    
    Verification notes (reporter's notes, not part of the document): the document was produced in two ChatGPT replies (first reply "Worked for 4m 8s" covering §7.2 SUPPLY 1 up to the interrupted pre-flight command; second reply "Worked for 2m 19s" completing SUPPLY 1 and adding SUPPLY 2–9). I verified the document's completeness from the text view: all nine sections present, all six HOUSE_DECISION proposals marked as proposals, all NOT OBTAINED items named with what would supply them, and the closing "End of §7.2 SUPPLY DOCUMENT." line present. Two findings for the house to note: (1) the runbook vs builder-spec journal-contract conflict (runbook's post-writer-resume recovery fields incl. operation ID/timestamp vs the builder spec's exactly-seven-fields, no-timestamp journal) is flagged in the document as a NOT OBTAINED implementation decision that must be reconciled before post-cutover writes are enabled — it was not silently resolved; (2) the runbook's recorded PR #3740 state (1,621 records claimed, 44-char headroom comment vs ~12-char supplied measurement, failed Collaboration Registry Validation run #6868) is a historical observation, not current live state — the operator must rerun pre-flight before any GO. No file was edited in this job; the four source files were uploaded into the ChatGPT conversation only.