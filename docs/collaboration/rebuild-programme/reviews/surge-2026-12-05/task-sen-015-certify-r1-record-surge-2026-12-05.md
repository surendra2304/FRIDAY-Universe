Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation and independent verdict pending)
# The certify group was assessed 0/24 READY; this record is NOT READY and NOT claimable.
#
# STRICT ENUM CHECK
# task_class: ops_only — valid TASK-STANDARD-v1 (v1.1) enum; value from the member's execution metadata in CERTIFY_DESIGNS.md.
# target_host: Oracle Server 1 — valid strict enum; value from the member's execution metadata (member-level governs over group labels).
# target_host note: target_host is Oracle Server 1 as the primary/coordinating target per the source execution metadata; the live proof route must also inspect Oracle Server 2.
# scoreboard_tier: P1_UNIVERSE — valid tier; value from the member's execution metadata.
# priority: BLOCKED_SOURCE — no P0-P3 priority is stated for this member in the source; not invented.
#
# BLOCKED_SOURCE — UNRESOLVED Sentinel host discrepancy (source, carried as BLOCKED_SOURCE): the Group 4 header names Oracle Server 1:8008, but that cannot be used as the execution host for every member. The job instruction described Sentinel as running on S2, while the retained connector output for S2 recorded Sentinel.service as 'Loaded: masked; Active: inactive (dead)'. Neither host is a verified active Sentinel service. All four Sentinel members carry dependency_status BLOCKED on this discrepancy in the source (SEN-003's block rests on the unresolved group host attribution + the PR #633 SHA reconciliation, not on Sentinel service liveness).

task_id: TASK-SEN-015-CERTIFY-R1
legacy_id: TASK-SEN-015
title: OCI port hardening, rpcbind and stale S1 Swarm rules
task_class: ops_only

# Identity and lineage
legacy_source_ids:
  - TASK-SEN-015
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
lane: SENTINEL
affected_agents:
  - Sentinel
component: Sentinel OCI port hardening (TCP/10000, rpcbind/TCP/111, stale S1 Docker Swarm UFW rules)
task_type: certification
priority: BLOCKED_SOURCE
author: ChatGPT
worker_queue: SENTINEL
assigned_worker: ""

# Host and scoreboard
target_host: Oracle Server 1
scoreboard_tier: P1_UNIVERSE

# Problem and outcome
problem_statement: BLOCKED_SOURCE
user_impact: BLOCKED_SOURCE
desired_outcome: >-
  CERTIFY — ops_only; read-only two-host security verification and independent verdict pending (source Group 4 disposition).
original_claim: null
canonical_claim: >-
  When the operations verifier inspects the Oracle Server 1 and Oracle Server 2 network-security state … [truncated in page view] — claim rule truncated in the source page view; the missing words are NOT recovered and NOT invented.
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE

# Sizing and execution
estimated_worker_hours: 2.5
size_band: S
sizing_rationale: >-
  S — 2–3 hours. This is a bounded cross-host, read-only security-state verification (source sizing text). Estimated hours recorded as the band midpoint; the source states the range only.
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
  - ac_id: TASK-SEN-015-CERTIFY-R1-AC-01
    description: >-
      TCP/10000 blocked on both S1 and S2
    given: >-
      the canonical SEN-015 security baseline and the intended interfaces are identified
    when: >-
      the verifier checks inbound TCP/10000 on S1 and S2
    then: >-
      the effective network policy must block the port on both servers.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if either server exposes it through an active listener or effective inbound rule, or if only one server is checked.
  - ac_id: TASK-SEN-015-CERTIFY-R1-AC-02
    description: >-
      rpcbind masked and TCP/111 not reachable on both servers
    given: >-
      rpcbind is part of the SEN-015 hardening scope
    when: >-
      the verifier inspects rpcbind service state and TCP/111 on S1 and S2
    then: >-
      rpcbind must be masked and TCP/111 must not be reachable on either server.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if rpcbind is enabled/running contrary to the approved baseline, TCP/111 is reachable, or the check is one-host only.
  - ac_id: TASK-SEN-015-CERTIFY-R1-AC-03
    description: >-
      Stale Docker Swarm UFW rules absent on S1
    given: >-
      the stale Docker Swarm UFW rules were removed from S1
    when: >-
      the effective UFW ruleset and relevant host firewall state are inspected on Oracle Server 1
    then: >-
      the identified stale Swarm rules must be absent.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if any targeted stale rule remains, is shadowed but still effective, or the inspected ruleset is not the effective one.
  - ac_id: TASK-SEN-015-CERTIFY-R1-AC-04
    description: >-
      Distinct host evidence for S1 and S2 plus S1 stale-rule evidence
    given: >-
      SEN-015 covers both Oracle hosts
    when: >-
      the evidence bundle is reviewed
    then: >-
      it must contain distinct host identity and result evidence for S1 and S2, plus the S1-specific stale-rule evidence.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if evidence from one host is reused as proof for the other or if the output does not identify the checked host.
  - ac_id: TASK-SEN-015-CERTIFY-R1-AC-05
    description: >-
      Read-only probes: no state-changing remediation
    given: >-
      the task is a read-only certification
    when: >-
      the probes are executed
    then: >-
      they must inspect configuration, service state and effective reachability without changing UFW rules, service state, or firewall policy.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if any state-changing remediation is run as part of this task.

# Dependencies
dependencies:
  - description: >-
      Read-only access to both Oracle hosts; authoritative SEN-015 baseline identifying the targeted stale rules and interfaces.
    owning_lane: SENTINEL
dependency_status: >-
  BLOCKED — unresolved Sentinel host discrepancy (see BLOCKED_SOURCE note in this record). Source-stated dependencies: read-only access to both Oracle hosts; authoritative SEN-015 baseline identifying the targeted stale rules and interfaces.

# Evidence notes (source five-evidence-pieces text, including any explicit
# CI/merge exemptions for ops_only / ci_only members — recorded here, NOT as route values)
evidence_notes: >-
  OPS_ONLY EXEMPTIONS (source, recorded in evidence notes, NOT as invented route values): (1) merged_commit_sha — N/A — explicit ops_only exemption; SEN-015 is an operational hardening record, not a code merge; record the original firewall/service-change operation evidence, where available. (2) ci_run_url — N/A — explicit ops_only CI exemption; no code or PR is being certified; an unrecorded CI run is not a pass. (3) deploy_proof — record the original hardening operation/audit evidence, where available, and the post-change host state. (4) live_behavioral_probe — S1 and S2 host identities, effective firewall evidence, TCP/10000 reachability results, rpcbind/TCP/111 results, and S1 stale-rule absence. (5) independent_verdict — a named non-author security verifier signs off on the evidence for both hosts and confirms that no state-changing remediation was run.

# Live-proof route: 13 TASK-STANDARD-v1 keys. Only source-supported values are filled;
# every unsupported key is BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: >-
    TASK-SEN-015-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: >-
    Oracle Server 1 (primary/coordinating); Oracle Server 2 also inspected per source
  target_service: BLOCKED_SOURCE
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    On both S1 and S2, record host identity, interface/address context, effective inbound rules and TCP/10000 reachability; check rpcbind masked and TCP/111 closed on both; on S1, separately inspect the effective UFW rules and verify the targeted stale Docker Swarm rules are absent.
  verification_method: BLOCKED_SOURCE
  evidence_destination: BLOCKED_SOURCE
  safety_constraints: >-
    Read-only certification: probes must inspect configuration, service state and effective reachability without changing UFW rules, service state, or firewall policy (source AC 5).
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

End of TASK-SEN-015-CERTIFY-R1 record.
