Surge filing 2026-12-05. Source file: reviews/chatgpt-task-b1d-split-records-2026-12-04.md (programme reviews dir); parent design in reviews/chatgpt-task-b1d-turtle-baseline-2026-12-04.md.
Design authored by the Dec-4 reviewer lanes (ChatGPT 2, per the
source files). Normalized to TASK-STANDARD-v1 shape by the surge
preparer 2026-12-05. Substance not invented — gaps marked
BLOCKED_SOURCE.
The split source is a structured extract; full verbatim record texts
live only in the ChatGPT conversation named in the source file.
FILER CORRECTION carried from the source: the record's §1
legacy_source_ids cite source video dk9c7jC3VO4 (the Turtle video) —
an earlier draft citation of ncJKep-6vU8 was wrong and is corrected
at filing per the source's own flag.
Status: DRAFT — BLOCKED_SOURCE (register B1D-BS-10…17 allocated to
this record in the source). READY: NO. Claimable: false.

# RE-AUTHORED 2026-12-05 — surge normalization of the Dec-4 design summary.
# Not a recovered original. Original YAML is SOURCE_NOT_RECOVERABLE.
#
# Required carried-forward statement:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."
#
# Design author: ChatGPT 2
# Gate status: DRAFT — BLOCKED_SOURCE
# READY: NO
# Claimable: false
#
# STRICT ENUM CHECK
# task_class: research_only — valid TASK-STANDARD-v1 enum (coordinator
# amendment 2026-12-04); as stated in the split source.
# target_host: Stratex-Server — valid strict enum; family value
# carried in the source set; research is offline, no orders.
# scoreboard_tier: P0_SCOREBOARD — valid tier; TASK B family value,
# not separately stated for B-1D2 — flagged here.
# priority: null — not stated in the source.
#
# BLOCKED_SOURCE ITEMS
# Register B1D-BS-10…17 allocated to B-1D2 in the source (provenance
# gaps in the source video's own code/methodology).
task_id: TASK-B-1D2
legacy_id: TASK-B-1D2
title: Turtle Provenance Baseline Part 2 — System 2, Reversed-Skip Diagnostic, Claim Verdicts
task_class: research_only

# Identity and lineage
legacy_source_ids:
  - TASK-B-1D2
  - TASK-B-1D
  - "source video dk9c7jC3VO4"
source_record_url: "https://chatgpt.com/c/6b126648-6380-83e8-9e16-8877ccf9f9d9"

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
lane: STRATEX
affected_agents:
  - STRATEX
component: Turtle provenance reconstruction (part 2)
task_type: research
priority: null
author: ChatGPT 2
worker_queue: STRATEX
assigned_worker: ""

# Host and scoreboard
target_host: Stratex-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  Complete the Turtle provenance reconstruction on B-1D1's frozen
  artifact: System 2, the video-literal reversed-skip diagnostic,
  and the per-asset verdicts on the video's headline claims.

user_impact: BLOCKED_SOURCE

desired_outcome: >-
  System 2 (55/20) + VIDEO_LITERAL_REVERSED_SKIP_DIAGNOSTIC with
  independently initialized failsafe state + per-asset claim
  verdicts + final artifact. Campaign verdicts
  NOT_COMPARABLE_BY_CONSTRUCTION where constructions differ.

original_claim: null

canonical_claim: >-
  B-1D2 delivers the final reconstruction artifact with per-asset,
  per-claim verdicts REPRODUCED / NOT_REPRODUCED / NOT_COMPARABLE /
  UNVERIFIABLE_FROM_SOURCE against the video's claims (799 trades /
  40.3% win / 0.39 Sharpe / BTC +24% vs B&H), campaigns and unit
  fills counted separately.

scope_in:
  - System 2 (55/20) unconditional.
  - VIDEO_LITERAL_REVERSED_SKIP_DIAGNOSTIC with independently initialized failsafe state (the video states the skip filter BACKWARDS; the diagnostic measures the impact of the literal reading).
  - Per-asset claim verdicts and the final artifact.
  - Structural comparison vs TASK B's 4H house variant (parent baseline).
scope_out:
  - Any order submission (offline research, NO order permission of any kind).
  - Reproducing the 799-trade figure by summing unit fills is prohibited (campaigns vs unit fills counted separately per the parent baseline).

expected_deliverables:
  - Final artifact: System 2 + diagnostic ledgers + per-asset claim verdicts.

# Sizing and execution
estimated_worker_hours: 8
size_band: L

sizing_rationale: >-
  8h per the split source.

implementation_approach: >-
  Build on TASK-B-1D1's frozen artifact only; do not rebuild the
  engine or System 1.

affected_files_or_services:
  - Research artifact (offline; Binance Spot daily data)

test_fixtures: BLOCKED_SOURCE

resource_requirements: BLOCKED_SOURCE

risk_level: BLOCKED_SOURCE

rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — criteria as stated in the split source.
# Full 8-field AC text: BLOCKED_SOURCE (conversation-only source).
acceptance_criteria:
  - ac_id: TASK-B-1D2-AC-01
    description: System 2 (55/20) unconditional implemented on the shared engine.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-B-1D2-AC-02
    description: VIDEO_LITERAL_REVERSED_SKIP_DIAGNOSTIC run with independently initialized failsafe state, separately labelled from the classic-rule primary run.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-B-1D2-AC-03
    description: Per-asset claim verdicts delivered for the video's headline claims (799 trades / 40.3% win / 0.39 Sharpe / BTC +24% vs B&H), each REPRODUCED / NOT_REPRODUCED / NOT_COMPARABLE / UNVERIFIABLE_FROM_SOURCE, campaigns vs unit fills counted separately.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-B-1D2-AC-04
    description: Final artifact delivered, including the structural comparison vs TASK B's 4H house variant (parent baseline).
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE

# Dependencies
dependencies:
  - id: TASK-B-1D1
    owning_lane: STRATEX
    service_resource: Frozen handoff artifact (data + shared engine + System 1)
    required_state: FILED_AND_AVAILABLE
    exact_prerequisite: Hard dependency on B-1D1's frozen artifact (split source).
    independence: B-1D2 builds no engine or System 1 work of its own.
dependency_status: >-
  Hard-dependent on TASK-B-1D1.

# Live-proof route: REPRODUCIBLE_ARTIFACT per the split source
# (research_only adapted contract); production_verified permanently
# false.
live_proof_route:
  proof_route_id: TASK-B-1D2
  proof_mode: REPRODUCIBLE_ARTIFACT
  target_server: Stratex-Server
  target_service: Offline Turtle reconstruction artifact
  target_environment: Offline research (Binance Spot daily data)
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: TASK-B-1D1 frozen artifact
  expected_observable_result: Final artifact with System 2, reversed-skip diagnostic and per-asset claim verdicts
  verification_method: Reproducible-artifact replay
  evidence_destination: BLOCKED_SOURCE
  safety_constraints: No order permission of any kind; production_verified permanently false.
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

End of TASK-B-1D2 record.
