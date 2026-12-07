Surge filing 2026-12-05. Source file: reviews/chatgpt-next3-records-2026-12-04.md (programme reviews dir).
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
# 10 blockers COR-BS-001…010 from the upgrade designs. The S1:8009
# telephony-runtime question is a named BLOCKED_SOURCE item in the
# records source: Cortex is live on Oracle Server 1 :8009 since
# 2026-12-02 (/health 200, slow ~13.4s; probes use a 30s timeout), but
# whether that deployment contains any voice/telephony runtime is
# genuinely unverified (coordinator correction, 2026-12-04).
task_id: CRM-004
legacy_id: CORTEX-CRM-004
title: One Tenant-Scoped Outcome Record Per Call
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - CORTEX-CRM-004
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
lane: CORTEX
affected_agents:
  - Cortex
component: Cortex CRM outcome records
task_type: outcome
priority: P1
author: ChatGPT 6
worker_queue: CORTEX
assigned_worker: ""

# Host and scoreboard
target_host: Oracle Server 1
scoreboard_tier: P1_UNIVERSE

# Problem and outcome
problem_statement: >-
  Each call must produce one tenant-scoped outcome record, with read-back comparison acceptance criteria against silent field loss. Full problem text: BLOCKED_SOURCE.

user_impact: BLOCKED_SOURCE

desired_outcome: >-
  One tenant-scoped outcome record per call, read-back verified against silent field loss.

original_claim: null

canonical_claim: >-
  Exactly one outcome record exists per call, tenant-scoped, with no silent field loss on read-back.

scope_in:
  - One tenant-scoped outcome record per call.
  - Read-back comparison against silent field loss.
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
  - ac_id: CRM-004-AC-01
    description: >-
      One tenant-scoped outcome record per call, with read-back comparison ACs against silent field loss, as designed in the NEXT3 record. Full AC text BLOCKED_SOURCE.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
# Dependencies
dependencies:
  - id: RESOLVE-003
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

End of CRM-004 record.
