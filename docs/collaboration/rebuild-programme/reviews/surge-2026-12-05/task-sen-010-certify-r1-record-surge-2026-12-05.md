Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation and independent verdict pending)
# The certify group was assessed 0/24 READY; this record is NOT READY and NOT claimable.
#
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 (v1.1) enum; value from the member's execution metadata in CERTIFY_DESIGNS.md.
# target_host: Oracle Server 1 — valid strict enum; value from the member's execution metadata (member-level governs over group labels).
# target_host note: target_host is Oracle Server 1 as the primary coordination target per the source execution metadata; the proof route must cover both S1 and S2.
# scoreboard_tier: P1_UNIVERSE — valid tier; value from the member's execution metadata.
# priority: BLOCKED_SOURCE — no P0-P3 priority is stated for this member in the source; not invented.
#
# BLOCKED_SOURCE — UNRESOLVED Sentinel host discrepancy (source, carried as BLOCKED_SOURCE): the Group 4 header names Oracle Server 1:8008, but that cannot be used as the execution host for every member. The job instruction described Sentinel as running on S2, while the retained connector output for S2 recorded Sentinel.service as 'Loaded: masked; Active: inactive (dead)'. Neither host is a verified active Sentinel service. All four Sentinel members carry dependency_status BLOCKED on this discrepancy in the source (SEN-003's block rests on the unresolved group host attribution + the PR #633 SHA reconciliation, not on Sentinel service liveness).

task_id: TASK-SEN-010-CERTIFY-R1
legacy_id: TASK-SEN-010
title: fleet-health-watcher liveness mode and timer spam fix
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-SEN-010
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
component: Sentinel fleet-health-watcher (--status liveness mode, systemd timers, :last -key log spam)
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
  CERTIFY — resolve full c42c8a3b SHA, backfill CI pair and obtain independent verdict (source Group 4 disposition).
original_claim: null
canonical_claim: >-
  When the fleet-health-watcher is invoked in --status liveness mode and its configured timers execute on Oracle Server 1 and Oracle Server 2, the system must … [truncated in page view] :last -key spam defect, satisfying the expected timer, status-output and log-behaviour assertions on both hosts … — claim rule truncated in the source page view; the missing words are NOT recovered and NOT invented.
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE

# Sizing and execution
estimated_worker_hours: 4.5
size_band: M
sizing_rationale: >-
  M — 3–6 hours. Both hosts' timers and status mode need behavioural verification, and the direct-commit CI backfill (sandbox pytest had 7 EPERM errors) needs reconciliation (source sizing text). Estimated hours recorded as the band midpoint; the source states the range only.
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
  - ac_id: TASK-SEN-010-CERTIFY-R1-AC-01
    description: >-
      --status reports actual liveness accurately on both hosts without mutation
    given: >-
      the deployed SEN-010 watcher binary/script and its expected status semantics are identified
    when: >-
      fleet-health-watcher --status is invoked on S1 and S2
    then: >-
      each host must report the actual liveness state accurately without triggering a restart or other mutation.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if either host reports false liveness, if output is not tied to that host, or if --status changes service state.
  - ac_id: TASK-SEN-010-CERTIFY-R1-AC-02
    description: >-
      Expected timers present on both hosts with matching execution state
    given: >-
      the SEN-010 timers are configured on both hosts
    when: >-
      the systemd timer and associated service state are inspected on S1 and S2
    then: >-
      the expected timers must be present and their observed execution state must match the approved current state.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if a timer is missing, disabled unexpectedly, attached to the wrong service, or checked only on one host.
  - ac_id: TASK-SEN-010-CERTIFY-R1-AC-03
    description: >-
      :last -key spam does not recur in timer logs
    given: >-
      the timers execute their normal watcher path
    when: >-
      their resulting logs are inspected over the agreed observation window
    then: >-
      the fixed :last -key spam must not recur.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if the known spam pattern recurs or if broad log filtering hides it.
  - ac_id: TASK-SEN-010-CERTIFY-R1-AC-04
    description: >-
      Status and timer evidence attributable per host and execution time
    given: >-
      watcher status and timer output have been captured
    when: >-
      the evidence is correlated across the two servers
    then: >-
      each status result and timer execution must be attributable to its specific host and execution time.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if S1 evidence is reused for S2, or if logs cannot be correlated to the timer execution.
  - ac_id: TASK-SEN-010-CERTIFY-R1-AC-05
    description: >-
      Direct commit c42c8a3b resolved to full SHA with validation pair linked
    given: >-
      the code change was recorded as a direct commit c42c8a3b
    when: >-
      CI certification is assembled
    then: >-
      the direct commit must be resolved to its full SHA and the required validation pair must be linked to it (or to a verified current-main SHA containing it).
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if the abbreviated SHA is treated as a complete identity, if only an unsuccessful sandbox test is attached, or if the CI pair is missing.

# Dependencies
dependencies:
  - description: >-
      The deployed watcher on both servers; current timer/service inventory for each host; canonical SEN-010 --status output and spam signature; full commit identity for c42c8a3b; ability to run/backfill both validation jobs.
    owning_lane: SENTINEL
dependency_status: >-
  BLOCKED — unresolved Sentinel host discrepancy (see BLOCKED_SOURCE note in this record). Source-stated dependencies as listed in the deps field.

# Evidence notes (source five-evidence-pieces text, including any explicit
# CI/merge exemptions for ops_only / ci_only members — recorded here, NOT as route values)
evidence_notes: >-
  Five evidence pieces per source: (1) merged_commit_sha — resolve direct commit c42c8a3b to its full SHA; verify the full commit exists in the intended repository history and is included in the deployed watcher. (2) ci_run_url — backfill both validation jobs against the resolved direct-commit SHA or a verified current-main SHA containing it; the sandbox pytest with 7 EPERM errors is not a pass. (3) deploy_proof — deployment/configuration evidence showing the watcher version and timer setup on S1 and S2. (4) live_behavioral_probe — both hosts' --status output, timer/service inventory, timer execution evidence and log-window analysis showing no recurrence of :last -key spam. (5) independent_verdict — a named non-author verifier reviews the full commit, both passing CI URLs, deployment identity on both hosts, and the live probe.

# Live-proof route: 13 TASK-STANDARD-v1 keys. Only source-supported values are filled;
# every unsupported key is BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: >-
    TASK-SEN-010-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: >-
    Oracle Server 1 (primary coordination); Oracle Server 2 also covered per source
  target_service: >-
    fleet-health-watcher on S1 and S2 (source design)
  target_environment: BLOCKED_SOURCE
  entrypoint: >-
    fleet-health-watcher --status invocation on S1 and S2 (source route)
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    On S1 and S2 separately, invoke fleet-health-watcher --status and capture output with host identity and timestamp; inspect the current systemd timer and associated service state on each host; check logs for the :last -key spam signature during the agreed observation window without suppressing unrelated messages. Do not infer S1:8008 Sentinel service state from this watcher check (source route).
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

End of TASK-SEN-010-CERTIFY-R1 record.
