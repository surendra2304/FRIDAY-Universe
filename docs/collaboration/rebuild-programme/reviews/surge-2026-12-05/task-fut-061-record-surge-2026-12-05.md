Surge filing 2026-12-05. Source: FUTURIS_DESIGNS.md + design date 2026-12-03 (Set 33). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY — BLOCKED_SOURCE (per source: all 3 Futuris designs are BLOCKED_SOURCE)
# STRICT ENUM CHECK: task_class live_service — valid; target_host IntelX-Server — valid strict enum; scoreboard_tier P1_UNIVERSE — valid.

task_id: TASK-FUT-061
legacy_id: TASK-DB-006
title: "Futuris: create and restore-verify a fresh parquet snapshot backup on IntelX-Server"
task_class: live_service
legacy_source_ids:
  - TASK-DB-006
source_record_url: null
source_board_state: BLOCKED_SOURCE — see problem/lineage notes in source (value as given in design body)
original_status: BLOCKED_SOURCE
original_evidence_summary: BLOCKED_SOURCE — historical evidence as described in source problem statement; no separate summary supplied
recreation_batch: RECREATE-SURGE-2026-12-05
record_disposition: ACTIVE_RECREATE
duplicate_of: null
supersedes: null
created_at: "2026-12-05"
schema_version: "1.0"
lane: FUTURIS
affected_agents:
  - Futuris
component: Futuris local parquet storage backup and restore validation
task_type: storage_backup_restore
priority: P2
author: ChatGPT — Systems & Evidence Architect
worker_queue: FUTURIS
assigned_worker: ""
target_host: IntelX-Server
scoreboard_tier: P1_UNIVERSE
problem_statement: >-
  The legacy brief described the Futuris parquet source at Futuris/data/storage/ as having no backup. That condition was addressed by merged TASK-DB-006 work: historical evidence records a dated archive, a manifest, and a successful full checksum/read-back verification of 1,410 files on November 27, 2026. However, this was a point-in-time backup with no recurring schedule. It does not prove the current source tree is covered by a fresh backup. BLOCKED_SOURCE gaps: current IntelX-Server identity, current source file set, backup destination state.
user_impact: >-
  Without a fresh, integrity-checked copy of the current forecast files, a host or storage failure could destroy forecast artifacts created after the previous backup snapshot.
desired_outcome: >-
  A fresh, uniquely named backup representing the current parquet source set is created on the designated IntelX-Server host, then restored into an isolated temporary location. The restored set must match its captured source manifest byte-for-byte. The historical backup must remain intact.
original_claim: >-
  Futuris local data/storage parquet forecast files on IntelX-Server are backed up cleanly without data loss.
canonical_claim: >-
  When the Futuris storage operator captures the current parquet source set on the approved IntelX-Server host, the system must produce a dated, non-empty backup and a successful isolated restore, satisfying exact source-to-manifest file coverage and SHA-256 equality for every included file, without stopping Futuris, overwriting a prior backup, or deleting source data.
scope_in:
  - Verify authoritative IntelX-Server host identity and live source path
  - Enumerate current parquet files
  - Capture stable source manifest
  - Create new uniquely named dated backup
  - Generate archive checksum
  - Restore to isolated temporary directory
  - Verify restored set and checksums
  - Record outcome and probe output
scope_out:
  - Setting up a recurring backup timer
  - Changing Futuris forecast logic or schemas
  - Deleting or rotating previous backups
  - Stopping Futuris or suppressing live writes
  - Claiming row-level parquet validity
expected_deliverables:
  - New dated archive
  - Archive SHA-256 checksum file
  - Source manifest
  - Restore/read-back report
  - Raw probe output and independent verification record
estimated_worker_hours: 4
size_band: M
sizing_rationale: >-
  Summary table: FUT-061 M 4h. One bounded filesystem backup, manifest/checksum generation, isolated restore, and evidence capture. Historical evidence shows a 1,410-file restore check was feasible as one task.
implementation_approach: >-
  Verify host; enumerate source; capture manifest; create a unique dated archive; verify archive checksum; restore in a new temporary directory; compare restored file set and every checksum to captured manifest; remove only temporary restore data.
affected_files_or_services:
  - Futuris production filesystem
  - Backup destination on IntelX-Server
  - Any new task-specific backup/verification script or evidence artifact
test_fixtures:
  - Current live parquet directory
  - Dynamically generated file manifest
  - Newly created archive
  - Isolated restore directory. Do not reuse a historic file list as the current fixture.
resource_requirements:
  - Read access to source, write/read access to backup destination, sufficient disk space, shell utilities for archive and SHA-256 verification
risk_level: Medium
rollback_plan: >-
  Do not overwrite prior backups. On failure, retain source data and all previous backups; remove only an incomplete newly created archive after recording its checksum/status and confirming it is not the only valid backup. Remove temporary restore directory after verification report is written.
acceptance_criteria:
  - ac_id: AC-FUT-061-01
    description: >-
      Verified host and source.
    given: >-
      Given the worker is connected to the designated IntelX-Server host and the deployment identity has been resolved
    when: >-
      When the worker enumerates the configured Futuris parquet source
    then: >-
      Then the task records the exact canonical host identity, absolute source path, capture timestamp, and complete list of source parquet files.
    measurable_assertion: >-
      source enumeration is non-empty; every manifest path is unique; the file count in the manifest equals the number of files in the captured source set.
    evidence_to_capture:
      - host identity output
      - canonical path
      - source listing
      - manifest
      - timestamp
    failure_condition: >-
      host identity cannot be established; source path is absent or unreadable; source set is empty; or manifest paths are missing/duplicated.
  - ac_id: AC-FUT-061-02
    description: >-
      Stable snapshot and non-empty archive.
    given: >-
      Given a complete source manifest has been captured
    when: >-
      When the worker creates a uniquely named dated archive
    then: >-
      Then the archive contains the entire captured file set and is stored without replacing any prior archive.
    measurable_assertion: >-
      archive exists, archive size is greater than zero, archive listing count equals manifest file count, and every manifest path is represented exactly once.
    evidence_to_capture:
      - archive path
      - archive metadata
      - archive listing
      - archive SHA-256
      - source manifest
    failure_condition: >-
      archive is empty, incomplete, duplicates or omits a source file, or the process overwrites an existing backup.
  - ac_id: AC-FUT-061-03
    description: >-
      Restore/read-back integrity.
    given: >-
      Given the newly created archive and its manifest are available
    when: >-
      When the worker extracts the archive into a new isolated temporary directory
    then: >-
      Then the restored tree matches the captured source set and its content checksums.
    measurable_assertion: >-
      restored file count equals manifest file count; every file checksum matches; checksum failures equal zero.
    evidence_to_capture:
      - restore exit status
      - restored file listing
      - per-file SHA-256 verification output
      - aggregate pass/fail summary
    failure_condition: >-
      extraction fails, any file is missing or extra, any checksum differs, or the restore location overlaps the live source directory.
  - ac_id: AC-FUT-061-04
    description: >-
      Production behavioral route and safe cleanup.
    given: >-
      Given the task is executed on the verified IntelX-Server host
    when: >-
      When the worker performs the direct Futuris functional request and the backup/restore sequence with a 60-second minimum probe timeout
    then: >-
      Then the evidence proves the Futuris domain operation and the backup/restore result independently.
    measurable_assertion: >-
      the direct :8004 functional request returns a valid domain payload, not a health-only response; the backup restore meets AC-FUT-061-03; Futuris remains running and source files remain unchanged.
    evidence_to_capture:
      - raw request and response
      - elapsed time
      - service/process state before and after
      - backup and restore output
    failure_condition: >-
      only /health or process-up evidence is supplied; request fails; backup operation modifies/removes source files; service is stopped; or temporary restore artifacts are left behind.
dependencies:
  - id: RESOURCE-INTELX-SERVER-FILESYSTEM
    owning_lane: Infrastructure / Oracle operations
    service_resource: IntelX-Server S6 filesystem
    required_state: BLOCKED_SOURCE
    exact_prerequisite: Host identity must be confirmed; read access to source and write/read access to approved backup destination
    independence: Filesystem backup can be verified independently of Futuris HTTP availability once host and paths are confirmed
  - id: RESOURCE-FUTURIS-STORAGE-SOURCE
    owning_lane: FUTURIS
    service_resource: Futuris/data/storage/ parquet files
    required_state: BLOCKED_SOURCE
    exact_prerequisite: Directory must be reachable and contain current source set; current live file count not verified
    independence: Source manifest is generated from live filesystem, not copied from historical evidence
  - id: RESOURCE-FUTURIS-BACKUP-DESTINATION
    owning_lane: Infrastructure / Oracle operations
    service_resource: /var/backups/friday-universe/
    required_state: BLOCKED_SOURCE
    exact_prerequisite: Destination must exist or be provisioned, be writable, have sufficient capacity; current state BLOCKED_SOURCE
    independence: Backup destination check is independent of API health and must be proved on same host as source
dependency_status: >-
  BLOCKED_SOURCE — exact gaps: current S6 host identity, current source file set, and current backup destination availability/permissions.
live_proof_route:
  proof_route_id: PROOF-FUT-061-INTELX-FUTURIS-BACKUP-RESTORE
  # proof_mode source value is non-enum prose — kept as given; enum mapping is a gate item, do not silently rewrite
  proof_mode: "Production filesystem + functional HTTP behavioral probe"
  target_server: IntelX-Server — exact host identity still requires verification
  target_service: Futuris service on :8004 and the Futuris parquet storage filesystem
  target_environment: Production
  entrypoint: "On the verified IntelX-Server host: direct functional request to http://127.0.0.1:8004/trends, followed by the backup/manifest/restore verification against the verified Futuris/data/storage/ source and approved backup destination"
  trigger: Operator starts the task after confirming host identity and source/destination permissions
  input_fixture: Current live parquet directory, a newly generated source manifest, and the response from the functional /trends request
  expected_observable_result: Valid non-health Futuris response; fresh non-empty dated archive; manifest coverage equals source file count; restored tree has exact file and SHA-256 equality
  verification_method: Capture host identity; perform HTTP request; enumerate source; create archive; independently list archive contents; extract into isolated directory; verify all checksums; compare source and restored file sets
  evidence_destination: docs/collaboration/TASK-FUT-061-EVIDENCE.md plus immutable raw probe artifacts referenced there
  safety_constraints: Do not stop Futuris, change runtime configuration, overwrite old backups, expose credentials, or write into the source directory. If files change during capture, abort or re-run against a stable snapshot
  cleanup_procedure: Remove only the isolated temporary restore directory and incomplete task temp files after evidence capture. Keep the new backup, manifest, checksums, and all pre-existing backups.
status: DRAFT
claimable: false
implemented: false
tested: false
merged: false
deployed: false
production_verified: false
evidence:
  merged_commit_sha: EVIDENCE-PENDING
  ci_run_url: EVIDENCE-PENDING
  deploy_proof: EVIDENCE-PENDING
  live_behavioral_probe: EVIDENCE-PENDING
  independent_verdict: EVIDENCE-PENDING

End of TASK-FUT-061 record.
