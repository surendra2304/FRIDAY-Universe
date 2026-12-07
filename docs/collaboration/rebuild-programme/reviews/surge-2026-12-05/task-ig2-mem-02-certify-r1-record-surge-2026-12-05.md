Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation and independent verdict pending)
# The certify group was assessed 0/24 READY; this record is NOT READY and NOT claimable.
#
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 (v1.1) enum; value from the member's execution metadata in CERTIFY_DESIGNS.md.
# target_host: Oracle Server 1 — valid strict enum; value from the member's execution metadata (member-level governs over group labels).
# scoreboard_tier: P1_UNIVERSE — valid tier; value from the member's execution metadata.
# priority: BLOCKED_SOURCE — no P0-P3 priority is stated for this member in the source; not invented.

task_id: TASK-IG2-MEM-02-CERTIFY-R1
legacy_id: TASK-IG2-MEM-02
title: Procedural /v1/skills/* loop independent of three-section memory (P1 orthogonal, lower priority)
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-IG2-MEM-02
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
lane: MEMORA
affected_agents:
  - Memora
component: Memora procedural /v1/skills/* loop
task_type: certification
priority: BLOCKED_SOURCE
author: ChatGPT
worker_queue: MEMORA
assigned_worker: ""

# Host and scoreboard
target_host: Oracle Server 1
scoreboard_tier: P1_UNIVERSE

# Problem and outcome
problem_statement: BLOCKED_SOURCE
user_impact: BLOCKED_SOURCE
desired_outcome: >-
  CERTIFY — resolve PR #819 SHA, backfill CI pair and obtain independent verdict; P1 orthogonal/lower priority (source Group 3 disposition).
original_claim: null
canonical_claim: >-
  When Memora exercises the procedural /v1/skills/* loop on Oracle Server 1:8002, the system must run it independently of three-section memory, satisfying the independence assertion, without the skills loop being superseded by or interfering with three-section memory.
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE

# Sizing and execution
estimated_worker_hours: 2.5
size_band: S
sizing_rationale: >-
  S — 2–3 hours. A focused independence probe plus CI/merge backfill. Lower priority than core recall/promotion work (P1 orthogonal) — sequence after IG2-MEM-01 and the core recall members (source sizing text). Estimated hours recorded as the band midpoint; the source states the range only.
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
  - ac_id: TASK-IG2-MEM-02-CERTIFY-R1-AC-01
    description: >-
      Procedural /v1/skills/* loop runs
    given: >-
      Memora is live on Oracle Server 1:8002
    when: >-
      /v1/skills/* is exercised
    then: >-
      the procedural loop must run.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if it does not run or is superseded.
  - ac_id: TASK-IG2-MEM-02-CERTIFY-R1-AC-02
    description: >-
      Skills loop remains independent of three-section memory
    given: >-
      three-section memory is active
    when: >-
      the skills loop runs
    then: >-
      it must remain independent.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if it depends on or interferes with three-section memory.
  - ac_id: TASK-IG2-MEM-02-CERTIFY-R1-AC-03
    description: >-
      Validate pair re-run, 'flake' failure not left unexplained
    given: >-
      the validate pair failed as 'flake'
    when: >-
      CI evidence is assembled
    then: >-
      the pair must be re-run on current main and linked.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if the flake is left unexplained.
  - ac_id: TASK-IG2-MEM-02-CERTIFY-R1-AC-04
    description: >-
      PR #819 full merge SHA recorded
    given: >-
      PR #819 is cited
    when: >-
      the merge identity is resolved
    then: >-
      the full merge SHA must be recorded.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if the SHA remains omitted.

# Dependencies
dependencies:
  - description: >-
      Memora live on Oracle Server 1:8002; /v1/skills/* loop; three-section memory; PR #819 (merge SHA omitted — to resolve).
    owning_lane: MEMORA
dependency_status: >-
  Source-stated dependencies as listed; PR #819 merge SHA omitted in source, to resolve. Sequence after IG2-MEM-01 and the core recall members (source).

# Evidence notes (source five-evidence-pieces text, including any explicit
# CI/merge exemptions for ops_only / ci_only members — recorded here, NOT as route values)
evidence_notes: >-
  Five evidence pieces per source: (1) merged_commit_sha — resolve PR #819 to its full merge SHA. (2) ci_run_url — re-run the validate pair on current main and link both runs. (3) deploy_proof — deployment evidence that IG2-MEM-02 is in live Memora on Oracle Server 1:8002 (probed Nov 17). (4) live_behavioral_probe — live /v1/skills/* independence probe. (5) independent_verdict — a named non-author verifier signs off on the post-fix live leg.

# Live-proof route: 13 TASK-STANDARD-v1 keys. Only source-supported values are filled;
# every unsupported key is BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: >-
    TASK-IG2-MEM-02-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: >-
    Oracle Server 1
  target_service: >-
    Memora on Oracle Server 1:8002
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    Live /v1/skills/* probe on Oracle Server 1:8002 asserting the procedural loop runs independently of three-section memory; backfill CI URLs and the merge SHA.
  verification_method: BLOCKED_SOURCE
  evidence_destination: BLOCKED_SOURCE
  safety_constraints: BLOCKED_SOURCE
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

End of TASK-IG2-MEM-02-CERTIFY-R1 record.
