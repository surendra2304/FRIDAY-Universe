Surge filing 2026-12-05. Source: chatgpt-set4-companion-reproofs-2026-12-04.md + design date 2026-12-04. Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY — BLOCKED_SOURCE (per extract: each companion names BLOCKED_SOURCE items)
# STRICT ENUM CHECK: task_class live_service — valid; target_host FRIDAY-Server — valid strict enum; scoreboard_tier P1_UNIVERSE — valid.
# Five-piece remap: deployed_sha_current_host / CI-for-that-SHA with POST_HOC_CI labelling / host_build_attestation / full-strength probe / full-strength verdict; all pieces PENDING; a re-proof never repairs what it certifies.
# record_purpose: RE_PROOF (companion — re-proves BOARD-ROW behaviour)

task_id: TASK-RP-WF-015-INFERENCE-001
legacy_id: TASK-RP-WF-015-INFERENCE-001
title: "Preserve explicit inference model and honest completion metadata through cache"
task_class: live_service
legacy_source_ids:
  - TASK-RP-WF-015-INFERENCE-001
source_record_url: BLOCKED_SOURCE — conversation 6b113014-a3b8-83ee-9596-905344937861 named in extract
source_board_state: BLOCKED_SOURCE
original_status: IN_PROGRESS
original_evidence_summary: BLOCKED_SOURCE — mandatory v1.1 field; not in extract
recreation_batch: RECREATE-SURGE-2026-12-05
record_disposition: ACTIVE_RECREATE
duplicate_of: null
supersedes: BLOCKED_SOURCE
created_at: "2026-12-05"
schema_version: "1.0"
lane: INFERENCE
affected_agents:
  - Inference
component: BLOCKED_SOURCE
task_type: BLOCKED_SOURCE
priority: P1
author: ChatGPT 1 (Set 4 reviewer lane)
worker_queue: INFERENCE
assigned_worker: ""
# legacy owner preserved from extract: arena_engineering_01
target_host: FRIDAY-Server
scoreboard_tier: P1_UNIVERSE
problem_statement: BLOCKED_SOURCE — per-record problem text not in extract beyond title/probe
user_impact: BLOCKED_SOURCE
desired_outcome: BLOCKED_SOURCE
original_claim: BLOCKED_SOURCE
canonical_claim: BLOCKED_SOURCE
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE
estimated_worker_hours: 2.5
size_band: S
sizing_rationale: >-
  As given in extract: TASK-RP-WF-015-INFERENCE-001 S 2.5h. Companion total 13.0 verifier hours.
implementation_approach: BLOCKED_SOURCE
affected_files_or_services: BLOCKED_SOURCE
test_fixtures: BLOCKED_SOURCE — cache-eligibility rule, metadata schema, approved fixture
resource_requirements: BLOCKED_SOURCE
risk_level: BLOCKED_SOURCE
rollback_plan: BLOCKED_SOURCE — a re-proof never repairs what it certifies
acceptance_criteria: "BLOCKED_SOURCE — AC full texts not in extract; source-given count: 3 ACs; probe substance: explicit-model completion on FRIDAY-Server:8001, cache miss then a GENUINE cache hit (a cache-hit observation is required — two successful responses alone do not prove it), field-by-field model-identity + metadata comparison against the deployed response contract"
dependencies: []
dependency_status: >-
  No hard dependencies among the four companions per extract. BLOCKED_SOURCE items: cache-eligibility rule, metadata schema, approved fixture
live_proof_route:
  proof_route_id: RP-WF-015-INFERENCE-001-LIVE-01
  proof_mode: BLOCKED_SOURCE
  target_server: FRIDAY-Server
  target_service: BLOCKED_SOURCE
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE — cache-eligibility rule, metadata schema, approved fixture
  expected_observable_result: >-
    explicit-model completion on FRIDAY-Server:8001, cache miss then a GENUINE cache hit (a cache-hit observation is required — two successful responses alone do not prove it), field-by-field model-identity + metadata comparison against the deployed response contract
  verification_method: BLOCKED_SOURCE — full-strength probe / full-strength verdict per remap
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

End of TASK-RP-WF-015-INFERENCE-001 record.
