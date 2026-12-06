Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation and independent verdict pending)
# The certify group was assessed 0/24 READY; this record is NOT READY and NOT claimable.
#
# STRICT ENUM CHECK
# task_class: ops_only — valid TASK-STANDARD-v1 (v1.1) enum; value from the member's execution metadata in CERTIFY_DESIGNS.md.
# target_host: GitHub-CI — valid strict enum; value from the member's execution metadata (member-level governs over group labels).
# target_host note: SEC-002 host-enum deviation (source, recorded, not corrected): the strict target_host enum has no fleet-wide or repository-host value. ChatGPT assigned GitHub-CI as the closest valid target for TASK-SEC-002; the scan target is the repository itself (https://github.com/surendra2304/FRIDAY-Universe), stated explicitly in the design. History rewrite is STRICTLY FORBIDDEN for this member — the task verifies the completed purge; it must never re-run it.
# scoreboard_tier: P1_UNIVERSE — valid tier; value from the member's execution metadata.
# priority: BLOCKED_SOURCE — no P0-P3 priority is stated for this member in the source; not invented.

task_id: TASK-SEC-002-CERTIFY-R1
legacy_id: TASK-SEC-002
title: one-time Git history secret-purge verification
task_class: ops_only

# Identity and lineage
legacy_source_ids:
  - TASK-SEC-002
source_record_url: null
source_board_state: null
original_status: null
original_evidence_summary: null
recreation_batch: RECREATE-SURGE-2026-12-05
record_disposition: ACTIVE_RECREATE
duplicate_of: null
supersedes: null
created_at: "2026-12-05"
schema_version: "1.0"

# Ownership
lane: PLATFORM
affected_agents:
  - BLOCKED_SOURCE
component: Repository Git history secret purge (surendra2304/FRIDAY-Universe)
task_type: certification
priority: BLOCKED_SOURCE
author: ChatGPT
worker_queue: PLATFORM
assigned_worker: ""

# Host and scoreboard
target_host: GitHub-CI
scoreboard_tier: P1_UNIVERSE

# Problem and outcome
problem_statement: BLOCKED_SOURCE
user_impact: BLOCKED_SOURCE
desired_outcome: >-
  CERTIFY — explicit ops_only; read-only full-history scan and named independent verdict pending (source Groups 5-6 disposition).
original_claim: null
canonical_claim: >-
  When an independent security verifier scans the complete reachable Git history of surendra2304/FRIDAY-Universe after the recorded git-filter-repo purge, the system must produce a redacted history-scan report demonstrating zero confirmed live secrets … [truncated in page view] — claim rule truncated in the source page view; the missing words are NOT recovered and NOT invented.
scope_in: >-
  ops_only verification of the completed one-time Git history secret purge: a single prescribed Gitleaks history scan against a fresh full-depth clone of https://github.com/surendra2304/FRIDAY-Universe, with redaction on (source scope/route text). The exact Gitleaks invocation was truncated in the source page view — BLOCKED_SOURCE.
scope_out: >-
  Re-running the history rewrite — STRICTLY FORBIDDEN (source). Forbidden acceptance actions (source): do not run git-filter-repo, git push --force, history reset/rewrite, credential insertion, or any other ref-mutating remediation. A failed scan is an incident to triage, not a prompt to re-run the purge.
expected_deliverables: BLOCKED_SOURCE

# Sizing and execution
estimated_worker_hours: 2.5
size_band: S
sizing_rationale: >-
  S — 2–3 hours. This is one full-history scan, coverage/report review and independent sign-off. Any unresolved live-secret finding is out of scope for this certification task and must be handled as a separate incident (source sizing text). Estimated hours recorded as the band midpoint; the source states the range only.
implementation_approach: BLOCKED_SOURCE
affected_files_or_services: BLOCKED_SOURCE
test_fixtures: BLOCKED_SOURCE
resource_requirements: BLOCKED_SOURCE
risk_level: BLOCKED_SOURCE
rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — transcribed AS GIVEN in CERTIFY_DESIGNS.md.
# The source gives each AC as a single Given/When/Then/Fail sentence; sub-fields the
# source does not state separately (measurable_assertion) are marked BLOCKED_SOURCE.
acceptance_criteria:
  - ac_id: TASK-SEC-002-CERTIFY-R1-AC-01
    description: >-
      Fresh full-depth non-shallow clone with recorded ref coverage
    given: >-
      the repository is identified as https://github.com/surendra2304/FRIDAY-Universe.git
    when: >-
      a fresh, full-depth clone is prepared for scanning
    then: >-
      the clone must be non-shallow and the fetched branch, tag and accessible pull-request refs must be recorded.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if the clone is shallow, the fetch is incomplete, or the scan's ref coverage cannot be established.
  - ac_id: TASK-SEC-002-CERTIFY-R1-AC-02
    description: >-
      Prescribed Gitleaks history scan run once, redacted machine-readable report
    given: >-
      the full-depth clone and ref manifest are ready
    when: >-
      the prescribed Gitleaks history scan is run once
    then: >-
      the scan must examine all commits reachable from the fetched refs and produce a redacted machine-readable report.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if it scans only the checked-out branch, omits reachable refs, emits unredacted secret values, or does not produce a report.
  - ac_id: TASK-SEC-002-CERTIFY-R1-AC-03
    description: >-
      Zero confirmed live secrets in scanned repository history
    given: >-
      the Gitleaks report is produced
    when: >-
      findings are reviewed against the authorised credential status
    then: >-
      the result must establish zero confirmed live secrets in the scanned repository history.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if any live credential is found, any potential live finding remains unclassified, or the report cannot be tied to the scanned refs.
  - ac_id: TASK-SEC-002-CERTIFY-R1-AC-04
    description: >-
      Post-purge ref state consistent with recorded history-rewrite completion
    given: >-
      the original purge is recorded as a completed operation
    when: >-
      the repository refs and available operation evidence are reconciled
    then: >-
      the post-purge ref state must be consistent with the recorded history-rewrite completion.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if the evidence shows stale affected refs still reachable, or if the original operation cannot be substantiated.
  - ac_id: TASK-SEC-002-CERTIFY-R1-AC-05
    description: >-
      Strictly read-only: no history rewrite or ref mutation
    given: >-
      this task certifies a historical operation
    when: >-
      the acceptance procedure is executed
    then: >-
      it must be strictly read-only with respect to repository history and remote refs.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if anyone runs git-filter-repo, force-pushes rewritten refs, resets or rewrites repository history, or otherwise changes the repository history.
  - ac_id: TASK-SEC-002-CERTIFY-R1-AC-06
    description: >-
      Named non-author, non-executor security verifier signs the result
    given: >-
      the scan and operation evidence are assembled
    when: >-
      the final review is performed
    then: >-
      a named non-author and non-executor security verifier must sign the result.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if the verdict is attributed only to Claude, Zai, or the unnamed 'post-merge pass session.'

# Dependencies
dependencies:
  - description: >-
      Read access to the exact repository; a full-depth clone with access to the relevant refs; a pinned Gitleaks version (record the version used).
    owning_lane: PLATFORM
dependency_status: >-
  Source-stated dependencies as listed. Source note: the Gitleaks invocation itself was truncated in the page view — the exact command text is a gap to recover, not to invent (BLOCKED_SOURCE for the exact scan command).

# Evidence notes (source five-evidence-pieces text, including any explicit
# CI/merge exemptions for ops_only / ci_only members — recorded here, NOT as route values)
evidence_notes: >-
  OPS_ONLY EXEMPTIONS (source, recorded in evidence notes, NOT as invented route values): (1) merged_commit_sha — N/A — explicit ops_only exemption; there is no code merge for this historical repository-maintenance operation; record the original git-filter-repo operation identifier and the post-rewrite ref-head manifest as provenance; do not mislabel a ref-head as a merge SHA. (2) ci_run_url — N/A — explicit ops_only CI exemption. (3) deploy_proof — N/A — no runtime deployment for this ops_only task; attach the available history-rewrite operation record and the post-purge origin/ref evidence showing the rewrite completed. (4) live_behavioral_probe — attach the exact repository URL, clone/ref manifest, non-shallow confirmation, Gitleaks version, exact scan command, exit code and redacted report. (5) independent_verdict — the previous unnamed 'post-merge pass session' is not sufficient; obtain a named security verifier who was not the owner (Claude) or the executor (Zai) and who independently reviews the scan report and signs off. The source records the original history-purge milestone as owned by Claude and executed by Zai, but neither can be the certifying verifier.

# Live-proof route: 13 TASK-STANDARD-v1 keys. Only source-supported values are filled;
# every unsupported key is BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: >-
    TASK-SEC-002-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: >-
    GitHub-CI
  target_service: >-
    Repository https://github.com/surendra2304/FRIDAY-Universe (scan target, per source)
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    Prepare a fresh local clone on the GitHub-CI runner, fetch branches and tags, and fetch accessible GitHub pull-request refs; then run a single prescribed history scan once against that full-depth clone, with redaction on. Capture the scan's exit code and report. A clean pass requires zero confirmed live-secret findings. The scan's claim is bounded to commits reachable through the fetched repository refs at scan time. It does not prove anything about refs that were not fetched or about secrets outside the repository. The exact Gitleaks invocation is BLOCKED_SOURCE (truncated in the source page view).
  verification_method: BLOCKED_SOURCE
  evidence_destination: BLOCKED_SOURCE
  safety_constraints: >-
    Strictly read-only with respect to repository history and remote refs (source AC 5): no git-filter-repo, no force-push, no history reset/rewrite, no credential insertion, no ref-mutating remediation.
  cleanup_procedure: BLOCKED_SOURCE

# Lifecycle and evidence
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

End of TASK-SEC-002-CERTIFY-R1 record.
