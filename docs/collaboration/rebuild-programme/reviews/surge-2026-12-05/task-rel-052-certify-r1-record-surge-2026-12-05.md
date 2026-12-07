Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation and independent verdict pending)
# The certify group was assessed 0/24 READY; this record is NOT READY and NOT claimable.
#
# STRICT ENUM CHECK
# task_class: ci_only — valid TASK-STANDARD-v1 (v1.1) enum; value from the member's execution metadata in CERTIFY_DESIGNS.md.
# target_host: GitHub-CI — valid strict enum; value from the member's execution metadata (member-level governs over group labels).
# scoreboard_tier: P1_UNIVERSE — valid tier; value from the member's execution metadata.
# priority: BLOCKED_SOURCE — no P0-P3 priority is stated for this member in the source; not invented.

task_id: TASK-REL-052-CERTIFY-R1
legacy_id: TASK-REL-052
title: current-main CI validation after PR #871
task_class: ci_only

# Identity and lineage
legacy_source_ids:
  - TASK-REL-052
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
lane: INFERENCE
affected_agents:
  - Inference
component: Repository CI validation (AST boundary re-fixed in PR #871)
task_type: certification
priority: BLOCKED_SOURCE
author: ChatGPT
worker_queue: INFERENCE
assigned_worker: ""

# Host and scoreboard
target_host: GitHub-CI
scoreboard_tier: P1_UNIVERSE

# Problem and outcome
problem_statement: BLOCKED_SOURCE
user_impact: BLOCKED_SOURCE
desired_outcome: >-
  CERTIFY — attach both validation URLs, prove current-main SHA contains PR #871, obtain independent verdict (source Groups 5-6 disposition).
original_claim: null
canonical_claim: >-
  When GitHub Actions validates the FRIDAY Universe main branch after the PR #871 AST-boundary fix has … [truncated in page view] — claim rule truncated in the source page view; the missing words are NOT recovered and NOT invented.
scope_in: >-
  CI validation of current main after PR #871: (1) Validate fleet layout and mirror safety — the check within the Monorepo Structure and Safety CI workflow. (2) Python 3.11+ Import Gate. (Source scope text.)
scope_out: >-
  Deployment or live-service behavioural probe — none owed (source: ci_only scope).
expected_deliverables: BLOCKED_SOURCE

# Sizing and execution
estimated_worker_hours: 2.5
size_band: S
sizing_rationale: >-
  S — 2–3 hours. This is CI evidence reconciliation and current-main validation, not a runtime rebuild (source sizing text). Estimated hours recorded as the band midpoint; the source states the range only.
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
  - ac_id: TASK-REL-052-CERTIFY-R1-AC-01
    description: >-
      PR #871 full merge SHA recorded and ancestor of the validated current-main commit
    given: >-
      PR #871 is the claimed re-fix for the AST boundary and its merge record is available
    when: >-
      its merge identity is resolved
    then: >-
      the full merge SHA must be recorded and shown to be an ancestor of the current main commit selected for validation.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if PR #871 is not merged, the SHA cannot be resolved, or the tested main commit does not contain the fix.
  - ac_id: TASK-REL-052-CERTIFY-R1-AC-02
    description: >-
      Raw Actions run IDs 44028593923 and 44028593961 opened and captured
    given: >-
      raw Actions run IDs 44028593923 and 44028593961 are recorded in the pre-audit
    when: >-
      their run pages are opened
    then: >-
      their clickable URLs, workflow/check names, head SHAs, statuses and conclusions must be captured.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if either run is not one of the two required validation checks, targets a pre-fix or unrelated SHA, or is represented only by prose.
  - ac_id: TASK-REL-052-CERTIFY-R1-AC-03
    description: >-
      Validate fleet layout and mirror safety succeeds on the current-main commit containing PR #871
    given: >-
      the current main commit contains the PR #871 fix
    when: >-
      Validate fleet layout and mirror safety runs against that commit
    then: >-
      the check must complete successfully with its actual validation steps executed.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if it is skipped, cancelled, fails, or passes only on a different SHA.
  - ac_id: TASK-REL-052-CERTIFY-R1-AC-04
    description: >-
      Python 3.11+ Import Gate succeeds on the same current-main commit
    given: >-
      the same current main commit is selected
    when: >-
      Python 3.11+ Import Gate runs against it
    then: >-
      the import gate must complete successfully.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if it is skipped, cancelled, fails, or passes only on a different SHA.
  - ac_id: TASK-REL-052-CERTIFY-R1-AC-05
    description: >-
      Both run URLs identify the same current-main head SHA with successful conclusions
    given: >-
      both validation checks have completed
    when: >-
      their run evidence is assembled
    then: >-
      both clickable run URLs must identify the same current-main head SHA containing PR #871 and show successful conclusions.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if the two runs target different SHAs, one is missing, or either result is represented only by prose.
  - ac_id: TASK-REL-052-CERTIFY-R1-AC-06
    description: >-
      Independent non-author verdict confirms ancestry, check names, conclusions and shared SHA
    given: >-
      the evidence bundle is complete
    when: >-
      an independent non-author verifier reviews it
    then: >-
      the verifier must confirm the PR #871 ancestry, both check names, both successful conclusions and the shared current-main SHA.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if the verdict is self-certified by muse_ai or does not identify the verifier.

# Dependencies
dependencies:
  - description: >-
      PR #871 merged; its full merge SHA resolved; access to the repository's Actions run pages; a current-main head SHA containing PR #871.
    owning_lane: INFERENCE
dependency_status: >-
  Source-stated dependencies as listed. Source scope: ci_only — this member certifies the CI boundary re-fixed in PR #871, which supersedes REL-042 because the same AST boundary broke again 3 days later and was re-fixed in PR #871. No deployment or live-service behavioural probe owed.

# Evidence notes (source five-evidence-pieces text, including any explicit
# CI/merge exemptions for ops_only / ci_only members — recorded here, NOT as route values)
evidence_notes: >-
  CI_ONLY EXEMPTIONS (source, recorded in evidence notes, NOT as invented route values): (3) deploy_proof — N/A — explicit ci_only exemption; this record is a CI validation certification and owes no deployment. (4) live_behavioral_probe — N/A — explicit ci_only exemption; no runtime live-service probe is owed; the equivalent proof is the two named validation checks passing on the same current-main SHA. Other pieces: (1) merged_commit_sha — resolve PR #871 to its full merge SHA; verify its commit object and ancestry to the current-main SHA selected for validation. (2) ci_run_url — construct and attach the two run URLs from the raw IDs 44028593923 and 44028593961 (github.com/surendra2304/FRIDAY-Universe/actions/runs/<id>); open each and record its displayed workflow/check name, head SHA, completion status and conclusion; do not assume the ID-to-check mapping; if either ID does not map to a required check, re-run the validate pair on current main and link the new runs. (5) independent_verdict — a named non-author verifier who independently opens both Actions runs, confirms the check names, head SHAs and successful conclusions, and signs off; muse_ai self-report is insufficient.

# Live-proof route: 13 TASK-STANDARD-v1 keys. Only source-supported values are filled;
# every unsupported key is BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: >-
    TASK-REL-052-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: >-
    GitHub-CI
  target_service: >-
    GitHub Actions validation checks: Validate fleet layout and mirror safety; Python 3.11+ Import Gate (source)
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    None owed as a live-service route. This task is CI-only. The proof is the two successful Actions runs on the same current-main head SHA. The latest main Actions head in the retained evidence, b6accdf15246d67ec4f292bec7c04e39152cc187, is a candidate reference only: at certification time confirm that it is still the relevant current-main head and contains PR #871. The workspace main SHA 0d3e7a4e4 was dirty and different; it must not be used as a substitute for a clean, verified GitHub Actions head SHA (source route).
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

End of TASK-REL-052-CERTIFY-R1 record.
