Surge filing 2026-12-05. Source: chatgpt-set4-reproof-records-2026-12-04.md + design date 2026-12-04. Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY — BLOCKED_SOURCE (per source readiness: 12 records BLOCKED_SOURCE on named fixtures/facts)
# STRICT ENUM CHECK: task_class live_service — valid; target_host FRIDAY-Server — valid strict enum; scoreboard_tier P1_UNIVERSE — valid.
# Five-piece remap (source class policy): deployed_sha_current_host / CI-for-that-SHA (POST_HOC_CI if fresh) / host_build_attestation / full-strength behavioural probe / full-strength independent verdict; every piece starts PENDING; a re-proof never repairs what it certifies. Standard 5 evidence keys below remain EVIDENCE-PENDING.
# record_purpose: RE_PROOF

task_id: TASK-RP-P22-03-FIX
legacy_id: TASK-RP-P22-03-FIX
# legacy_id note: underlying board-row ID not separately given in extract; RP id itself used per task instruction
title: BLOCKED_SOURCE — per-record title not in extract (lives only in the ChatGPT conversation)
task_class: live_service
legacy_source_ids:
  - TASK-RP-P22-03-FIX
source_record_url: BLOCKED_SOURCE — conversation 6b113014-a3b8-83ee-9596-905344937861 named in extract; per-record URL BLOCKED_SOURCE
source_board_state: BLOCKED_SOURCE
original_status: BLOCKED_SOURCE
original_evidence_summary: BLOCKED_SOURCE — mandatory v1.1 field; per-record summary not in extract
recreation_batch: RECREATE-SURGE-2026-12-05
record_disposition: ACTIVE_RECREATE
duplicate_of: null
supersedes: BLOCKED_SOURCE
created_at: "2026-12-05"
schema_version: "1.0"
lane: FRIDAY
affected_agents:
  - Inference
component: BLOCKED_SOURCE
task_type: BLOCKED_SOURCE
priority: P1
author: ChatGPT 1 (Set 4 reviewer lane)
worker_queue: FRIDAY
assigned_worker: ""
target_host: FRIDAY-Server
scoreboard_tier: P1_UNIVERSE
problem_statement: BLOCKED_SOURCE — per-record problem text not in extract
user_impact: BLOCKED_SOURCE
desired_outcome: BLOCKED_SOURCE
original_claim: BLOCKED_SOURCE
canonical_claim: BLOCKED_SOURCE
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE
estimated_worker_hours: 3.5
size_band: M
sizing_rationale: >-
  Verifier hours as given in extract: TASK-RP-P22-03-FIX 3.5h M. Total for 13 records 36.5 verifier hours (active time only).
implementation_approach: BLOCKED_SOURCE
affected_files_or_services: BLOCKED_SOURCE
test_fixtures: BLOCKED_SOURCE — named fixtures are the readiness blocker per extract
resource_requirements: BLOCKED_SOURCE
risk_level: BLOCKED_SOURCE
rollback_plan: "BLOCKED_SOURCE — note class policy: a re-proof never repairs what it certifies; a failed probe opens a separate remediation task"
acceptance_criteria: BLOCKED_SOURCE — per-record AC texts not in extract (counts/texts live only in the ChatGPT conversation); do not invent
dependencies:
  - id: TASK-P22-03
    owning_lane: FRIDAY
    service_resource: FRIDAY-lane TASK-P22-03
    required_state: WAITING_ON_DEPENDENCY
    exact_prerequisite: The FRIDAY-lane TASK-P22-03 must pass first
    independence: BLOCKED_SOURCE — further detail not in extract
dependency_status: WAITING_ON_DEPENDENCY — FRIDAY-lane TASK-P22-03 must pass first
live_proof_route:
  proof_route_id: BLOCKED_SOURCE
  proof_mode: BLOCKED_SOURCE
  target_server: FRIDAY-Server
  target_service: BLOCKED_SOURCE
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: BLOCKED_SOURCE — full-strength behavioural probe per class policy
  verification_method: BLOCKED_SOURCE — full-strength independent verdict per class policy
  evidence_destination: BLOCKED_SOURCE
  safety_constraints: BLOCKED_SOURCE — a re-proof never repairs what it certifies
  cleanup_procedure: BLOCKED_SOURCE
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

End of TASK-RP-P22-03-FIX record.
