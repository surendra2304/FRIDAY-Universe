Surge filing 2026-12-05. Source file: reviews/chatgpt-next4-records-2026-12-04.md (programme reviews dir).
Design authored by the Dec-4 reviewer lanes (ChatGPT 6 / ChatGPT 5, per the
source file). Normalized to TASK-STANDARD-v1 shape by the surge preparer
2026-12-05. Substance not invented — gaps marked BLOCKED_SOURCE.
The source file is a programme summary; the full record text lives only in
the ChatGPT conversation named in the source file. Full 8-field acceptance
criteria text and the full 13-key live_proof_route text are therefore
BLOCKED_SOURCE in this surge record; the criteria below carry only the
design substance the on-disk source states.
Status: DRAFT — BLOCKED_SOURCE. READY: NO. Claimable: false.

# RE-AUTHORED 2026-12-05 — surge normalization of the Dec-4 design summary.
# Not a recovered original. Original YAML is SOURCE_NOT_RECOVERABLE.
#
# Required carried-forward statement:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."
#
# Design author: ChatGPT 6
# Gate status: DRAFT — BLOCKED_SOURCE
# READY: NO
# Claimable: false
#
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum.
# target_host: Oracle Server 1 — valid strict enum; value as stated in the source.
# scoreboard_tier: P1_UNIVERSE — valid tier; value as stated in the source.
# priority: P1 — as stated in the source.
#
# BLOCKED_SOURCE ITEMS
# All NEXT4 records are DRAFT / BLOCKED_SOURCE until source recovery +
# live proof (records source). FRG-013/014 prerequisites retained.
task_id: FRG-NEXT-001
legacy_id: FRG-NEXT-001
title: Cross-Agent Tool-Build Lifecycle With Requester Demonstration
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - FRG-NEXT-001
source_record_url: "https://chatgpt.com/c/6b1268f7-fdc0-83ee-88c9-0348b04ef7b8"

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
lane: FORGE
affected_agents:
  - Forge
component: Forge tool-build lifecycle
task_type: outcome
priority: P1
author: ChatGPT 6
worker_queue: FORGE
assigned_worker: ""

# Host and scoreboard
target_host: Oracle Server 1
scoreboard_tier: P1_UNIVERSE

# Problem and outcome
problem_statement: >-
  Forge tool builds need a full lifecycle ending in a requester demonstration. Full problem text: BLOCKED_SOURCE.

user_impact: BLOCKED_SOURCE

desired_outcome: >-
  Cross-agent tool-build lifecycle with requester demonstration proven.

original_claim: null

canonical_claim: >-
  A requested tool is built and demonstrated working by the requesting agent.

scope_in:
  - Cross-agent tool-build lifecycle.
  - Requester demonstration.
scope_out: BLOCKED_SOURCE

expected_deliverables: BLOCKED_SOURCE

# Sizing and execution
estimated_worker_hours: 5
size_band: M

sizing_rationale: >-
  Sizing as stated in the on-disk source (5h). Size band M per
  TASK-STANDARD-v1 ranges (S=2-3h, M=3-6h, L=6-8h).

implementation_approach: BLOCKED_SOURCE

affected_files_or_services: BLOCKED_SOURCE

test_fixtures: BLOCKED_SOURCE

resource_requirements: BLOCKED_SOURCE

risk_level: BLOCKED_SOURCE

rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — design substance as given in the on-disk source.
# Full 8-field AC text: BLOCKED_SOURCE (conversation-only source).
acceptance_criteria:
  - ac_id: FRG-NEXT-001-AC-01
    description: >-
      Cross-agent tool-build lifecycle with requester demonstration, as designed in the NEXT4 record. Full AC text BLOCKED_SOURCE.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
# Dependencies
dependencies:
  - id: TASK-FRG-013
    required_state: BLOCKED_SOURCE
  - id: TASK-FRG-014
    required_state: BLOCKED_SOURCE
dependency_status: >-
  BLOCKED_SOURCE — dependency substance as stated in the source summary;
  full dependency text lives only in the design conversation.

# Live-proof route: BLOCKED_SOURCE — the full 13-key route text lives
# only in the design conversation and is not on disk.
live_proof_route: BLOCKED_SOURCE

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

End of FRG-NEXT-001 record.
