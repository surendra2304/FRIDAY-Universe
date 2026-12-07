Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation and independent verdict pending)
# The certify group was assessed 0/24 READY; this record is NOT READY and NOT claimable.
#
# STRICT ENUM CHECK
# task_class: ops_only — valid TASK-STANDARD-v1 (v1.1) enum; value from the member's execution metadata in CERTIFY_DESIGNS.md.
# target_host: Oracle Server 2 — valid strict enum; value from the member's execution metadata (member-level governs over group labels).
# scoreboard_tier: P1_UNIVERSE — valid tier; value from the member's execution metadata.
# priority: BLOCKED_SOURCE — no P0-P3 priority is stated for this member in the source; not invented.
#
# BLOCKED_SOURCE — UNRESOLVED Sentinel host discrepancy (source, carried as BLOCKED_SOURCE): the Group 4 header names Oracle Server 1:8008, but that cannot be used as the execution host for every member. The job instruction described Sentinel as running on S2, while the retained connector output for S2 recorded Sentinel.service as 'Loaded: masked; Active: inactive (dead)'. Neither host is a verified active Sentinel service. All four Sentinel members carry dependency_status BLOCKED on this discrepancy in the source (SEN-003's block rests on the unresolved group host attribution + the PR #633 SHA reconciliation, not on Sentinel service liveness).

task_id: TASK-SEN-017-CERTIFY-R1
legacy_id: TASK-SEN-017
title: S2 stale Docker/Swarm UFW rules absent
task_class: ops_only

# Identity and lineage
legacy_source_ids:
  - TASK-SEN-017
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
component: Sentinel Oracle Server 2 UFW ruleset (stale Docker/Swarm rules, ports 2377, 7946, 4789)
task_type: certification
priority: BLOCKED_SOURCE
author: ChatGPT
worker_queue: SENTINEL
assigned_worker: ""

# Host and scoreboard
target_host: Oracle Server 2
scoreboard_tier: P1_UNIVERSE

# Problem and outcome
problem_statement: BLOCKED_SOURCE
user_impact: BLOCKED_SOURCE
desired_outcome: >-
  CERTIFY — ops_only; S2 firewall verification and independent verdict pending (source Group 4 disposition).
original_claim: null
canonical_claim: >-
  When the operations verifier inspects Oracle Server 2's effective UFW ruleset under the current host … [truncated in page view] — claim rule truncated in the source page view; the missing words are NOT recovered and NOT invented.
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE

# Sizing and execution
estimated_worker_hours: 2.5
size_band: S
sizing_rationale: >-
  S — 2–3 hours. This is a single-host read-only firewall verification, with extra care required to avoid treating the old layout as current evidence (source sizing text). Estimated hours recorded as the band midpoint; the source states the range only.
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
  - ac_id: TASK-SEN-017-CERTIFY-R1-AC-01
    description: >-
      Stale rules for ports 2377, 7946 and 4789 absent from effective UFW ruleset
    given: >-
      the current Oracle Server 2 host identity and active interfaces are established
    when: >-
      the effective UFW ruleset is inspected
    then: >-
      the stale SEN-017 rules for ports 2377, 7946 and 4789 must be absent.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if any targeted stale rule remains in the effective ruleset or if only an inactive or unrelated ruleset is inspected.
  - ac_id: TASK-SEN-017-CERTIFY-R1-AC-02
    description: >-
      No stale Docker/Swarm allow rule remains per port/protocol comparison
    given: >-
      the current firewall rules have been collected
    when: >-
      each targeted port and its relevant protocol/rule entries are compared with the SEN-017 baseline
    then: >-
      no stale Docker/Swarm allow rule may remain.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if a targeted port is omitted, a protocol-specific rule is overlooked, or the comparison uses an incomplete baseline.
  - ac_id: TASK-SEN-017-CERTIFY-R1-AC-03
    description: >-
      Current S2 context established independently of historical 8008/8009/8010 layout
    given: >-
      the pre-audit health checks referenced the old S2 8008/8009/8010 layout
    when: >-
      the verifier validates the host and network context
    then: >-
      the check must identify the current S2 interfaces and effective firewall policy independently of those historical ports.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if those historical ports are treated as proof of current UFW state or current Sentinel service identity.
  - ac_id: TASK-SEN-017-CERTIFY-R1-AC-04
    description: >-
      Read-only verification: S2 firewall rules unchanged
    given: >-
      the SEN-017 task is an ops-only post-cleanup certification
    when: >-
      the verification is performed
    then: >-
      all checks must be read-only and leave S2 firewall rules unchanged.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if the verifier adds, deletes, reloads or rewrites UFW rules during the certification.

# Dependencies
dependencies:
  - description: >-
      Read-only access to Oracle Server 2; current S2 interface/address inventory; authoritative SEN-017 baseline.
    owning_lane: SENTINEL
dependency_status: >-
  BLOCKED — unresolved Sentinel host discrepancy (see BLOCKED_SOURCE note in this record). Source-stated dependencies: read-only access to Oracle Server 2; current S2 interface/address inventory; authoritative SEN-017 baseline. Source route note: the Sentinel.service state discrepancy remains separate from this firewall claim.

# Evidence notes (source five-evidence-pieces text, including any explicit
# CI/merge exemptions for ops_only / ci_only members — recorded here, NOT as route values)
evidence_notes: >-
  OPS_ONLY EXEMPTIONS (source, recorded in evidence notes, NOT as invented route values): (1) merged_commit_sha — N/A — explicit ops_only exemption; this is an operational firewall cleanup, not a code merge; record the original cleanup operation/audit evidence. (2) ci_run_url — N/A — explicit ops_only CI exemption; no code or PR change is within this member's scope; an unrecorded CI run is not a pass. (3) deploy_proof — attach the original S2 firewall-cleanup operation record or configuration audit, if available, and the post-change host state. (4) live_behavioral_probe — current S2 host/interface identity, complete effective UFW evidence relevant to the targeted ports, and the read-only method. (5) independent_verdict — a named non-author verifier checks the actual S2 evidence and confirms each required port/rule is absent.

# Live-proof route: 13 TASK-STANDARD-v1 keys. Only source-supported values are filled;
# every unsupported key is BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: >-
    TASK-SEN-017-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: >-
    Oracle Server 2
  target_service: BLOCKED_SOURCE
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    Read-only firewall inspection on Oracle Server 2: capture the host identity and current interfaces first, then inspect the effective UFW ruleset and confirm 2377/7946/4789 are absent.
  verification_method: BLOCKED_SOURCE
  evidence_destination: BLOCKED_SOURCE
  safety_constraints: >-
    All checks must be read-only and leave S2 firewall rules unchanged (source AC 4).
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

End of TASK-SEN-017-CERTIFY-R1 record.
