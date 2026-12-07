# Surge filing 2026-12-05 — TASK-INTX-RECOVERY-001
# Source file: reviews/chatgpt-intx-recovery-record-2026-12-04.md
# Design authored by the Dec-4 reviewer lanes (ChatGPT 6); normalized to
# TASK-STANDARD-v1 shape by the surge preparer. Substance not invented —
# gaps are marked BLOCKED_SOURCE inside this record.
# Source-fidelity note: the filed Dec-4 source is a summary; the full record
# text lives in ChatGPT conversation 6b1268f7-fdc0-83ee-88c9-0348b04ef7b8.
# Only substance present in the filed summary is carried into this record.

task_id: TASK-INTX-RECOVERY-001
legacy_id: null
title: IntelX:8005 outage diagnosis and repair
task_class: live_service

# Identity and lineage
legacy_source_ids: []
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
lane: INTELX
affected_agents:
  - INTELX
  - FUTURIS
component: IntelX service (port 8005) availability
task_type: recovery
priority: P1
author: ChatGPT 6
worker_queue: null
assigned_worker: ""

# Host and scoreboard
# Strict-enum check (TASK-STANDARD-v1 v1.1): target_host IntelX-Server is
# a valid strict-enum value and is the host of the IntelX:8005 service in
# the source. scoreboard_tier P1_UNIVERSE is stated verbatim in the
# source ("P1_UNIVERSE (P0 would overstate — it unblocks, does not
# complete)"); priority P1 is aligned to that tier (no separate priority
# is stated in the source).
target_host: IntelX-Server
scoreboard_tier: P1_UNIVERSE

# Problem and outcome
problem_statement: >-
  The IntelX service on port 8005 is out (503 responses), blocking the
  downstream work MEM-CANON-02 and INT-015. The cause has not been
  established; no diagnosis or repair has been performed under a
  controlled, read-only-first procedure.
user_impact: >-
  IntelX research/alert consumers are blocked while :8005 is down;
  MEM-CANON-02 and INT-015 cannot proceed.
desired_outcome: >-
  The outage cause is established by read-only diagnosis; if (and only
  if) a cause is established, the smallest IntelX-only repair restores
  the service so a real read-only request succeeds, both consumers are
  re-checked, and a Futuris:8004 cause verdict is filed.
original_claim: null
canonical_claim: >-
  When the IntelX:8005 outage is diagnosed read-only and, on an
  established cause only, repaired with the smallest IntelX-only change
  (restart limited to IntelX.service), a real read-only request against
  the service must succeed (a /health 200 never counts), without any
  mutation during diagnosis and without touching any other service.

scope_in:
  - >-
    Phase 1 READ-ONLY diagnosis: service state, journal, listener,
    dependency reachability, host disk/memory, the 503 body verbatim —
    zero mutation.
  - >-
    Phase 2 (only on an established cause): smallest IntelX-only repair;
    restart limited to IntelX.service.
  - >-
    Verification: real read-only request; both consumers re-checked and
    filed separately; Futuris:8004 cause verdict.

scope_out:
  - Any mutation during Phase 1 diagnosis.
  - Any repair without an established cause (→ diagnosis-only completion
    + named follow-up TASK-INTX-RECOVERY-001-REPAIR-FOLLOWUP).
  - Restarts or changes to any service other than IntelX.service.
  - Treating a /health 200 as acceptance proof.

expected_deliverables:
  - Phase 1 diagnosis report (service state, journal, listener,
    dependency reachability, host disk/memory, 503 body verbatim).
  - Where a cause is established: the smallest IntelX-only repair record.
  - >-
    Acceptance evidence: a successful real read-only request.
  - Separate re-check filings for both consumers (MEM-CANON-02, INT-015).
  - "Futuris:8004 verdict: SHARED_CAUSE_CONFIRMED / INTELX_LOCAL_CAUSE /
    UNDETERMINED_NAMED_CANDIDATES."

# Sizing and execution
estimated_worker_hours: 6.5
size_band: L
sizing_rationale: >-
  Source sizing: max 6.5h total = diagnosis cap 2.5h (Phase 1 only) +
  repair <=2.5h + verification/handoff 1.5h. COORDINATOR RESOLUTION in
  the source: the 1.5h verification/handoff allowance applies in BOTH
  branches (it is post-diagnosis work); the 2.5h cap binds Phase 1 only;
  diagnosis-only completion therefore totals <=4.0h. 6.5h falls in band
  L (6–8h).
implementation_approach: >-
  Phase 1 READ-ONLY diagnosis (service state, journal, listener,
  dependency reachability, host disk/memory, the 503 body verbatim) —
  zero mutation. Phase 2 only on an established cause: smallest
  IntelX-only repair, restart limited to IntelX.service. Cause
  unestablished → diagnosis-only completion + named follow-up
  TASK-INTX-RECOVERY-001-REPAIR-FOLLOWUP. Acceptance: a real read-only
  request succeeds (a /health 200 never counts; the candidate
  GET /v1/research/live/{run_id} is a candidate to verify against the
  deployed route inventory, not an established endpoint); both
  consumers re-checked and filed separately; Futuris:8004 verdict
  SHARED_CAUSE_CONFIRMED / INTELX_LOCAL_CAUSE /
  UNDETERMINED_NAMED_CANDIDATES.
affected_files_or_services:
  - IntelX.service on IntelX-Server (port 8005).
  - Futuris:8004 (cause verdict only — no change authorised by this task).
test_fixtures:
  - A real read-only request against the deployed IntelX route inventory
    (candidate GET /v1/research/live/{run_id} — candidate only, to be
    verified against the deployed route inventory; endpoint and run_id
    are BLOCKED_SOURCE retrieval items).
resource_requirements:
  - IntelX-Server live-host access (read-only in Phase 1).
  - Restart authority limited to IntelX.service for Phase 2.
  - No credential values embedded in this record.
risk_level: null
rollback_plan: >-
  BLOCKED_SOURCE — no rollback procedure is stated in the filed source
  summary; the full record text lives in the ChatGPT conversation named
  in source_record_url.

# Acceptance criteria — as given in the source (phase rules and acceptance
# conditions transcribed; none fabricated).
acceptance_criteria:
  - ac_id: INTX-RECOVERY-001-AC-01
    description: >-
      Phase 1 read-only diagnosis is completed with zero mutation.
    given: >-
      The IntelX:8005 outage is live and read-only host access is
      available.
    when: >-
      The worker performs the diagnosis: service state, journal,
      listener, dependency reachability, host disk/memory, and captures
      the 503 body verbatim.
    then: >-
      A diagnosis report covering every listed element exists and no
      host or service state was mutated during Phase 1.
    measurable_assertion: >-
      The diagnosis report contains all six elements (service state,
      journal, listener, dependency reachability, host disk/memory, 503
      body verbatim) and the Phase 1 window shows zero mutations.
    evidence_to_capture:
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Any listed element missing, or any mutation during Phase 1.
  - ac_id: INTX-RECOVERY-001-AC-02
    description: >-
      Phase 2 repair happens only on an established cause and is the
      smallest IntelX-only repair.
    given: >-
      Phase 1 has established a cause for the outage.
    when: >-
      The worker applies the repair.
    then: >-
      The repair is confined to IntelX, and any restart is limited to
      IntelX.service.
    measurable_assertion: >-
      The repair record shows an IntelX-only change set and, where a
      restart occurred, IntelX.service as the only restarted unit.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Cause unestablished → no repair is attempted; the task completes
      diagnosis-only and names the follow-up
      TASK-INTX-RECOVERY-001-REPAIR-FOLLOWUP. Any change outside IntelX
      or any restart of another service also fails this criterion.
  - ac_id: INTX-RECOVERY-001-AC-03
    description: >-
      Acceptance: a real read-only request against the service succeeds.
    given: >-
      Phase 2 repair is complete (or, in the diagnosis-only branch, this
      criterion remains unmet by definition).
    when: >-
      A real read-only request is issued against the deployed route
      inventory.
    then: >-
      The request succeeds; a /health 200 is never accepted as this
      proof.
    measurable_assertion: >-
      The captured request/response pair shows a successful real
      read-only request (the candidate GET /v1/research/live/{run_id}
      counts only if first verified against the deployed route
      inventory).
    evidence_to_capture:
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      The real request fails, or the only success evidence offered is a
      /health 200.
  - ac_id: INTX-RECOVERY-001-AC-04
    description: >-
      Both blocked consumers are re-checked and filed separately.
    given: >-
      The acceptance request (AC-03) has succeeded.
    when: >-
      The worker re-checks MEM-CANON-02 and INT-015 against the restored
      service.
    then: >-
      Each consumer has its own filed re-check result.
    measurable_assertion: >-
      Two separate consumer re-check filings exist, one for MEM-CANON-02
      and one for INT-015.
    evidence_to_capture:
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Either consumer lacks its own filed re-check.
  - ac_id: INTX-RECOVERY-001-AC-05
    description: >-
      A Futuris:8004 cause verdict is filed in the source's verdict set.
    given: >-
      The Phase 1 diagnosis evidence is available.
    when: >-
      The worker assesses whether the Futuris:8004 state shares the
      IntelX cause.
    then: >-
      The verdict is exactly one of SHARED_CAUSE_CONFIRMED,
      INTELX_LOCAL_CAUSE, or UNDETERMINED_NAMED_CANDIDATES (with the
      candidates named).
    measurable_assertion: >-
      A filed verdict carries one of the three source verdict values;
      UNDETERMINED_NAMED_CANDIDATES names its candidates.
    evidence_to_capture:
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      No verdict filed, or a verdict outside the source's three-value set.

# Dependencies
dependencies: []
dependency_status: >-
  No prerequisites are named in the filed source summary. Downstream
  consumers blocked by the outage (unblocked by this task, not
  prerequisites): MEM-CANON-02 and INT-015. The conditional follow-up
  TASK-INTX-RECOVERY-001-REPAIR-FOLLOWUP is a downstream outcome of the
  cause-unestablished branch, not a dependency.

# Live-proof route: all 13 TASK-STANDARD-v1 keys.
live_proof_route:
  proof_route_id: TASK-INTX-RECOVERY-001
  proof_mode: PRODUCTION_LIVE
  target_server: IntelX-Server
  target_service: >-
    IntelX service on port 8005 (IntelX.service).
  target_environment: >-
    IntelX-Server live production runtime.
  entrypoint: >-
    A real read-only request against the deployed IntelX route
    inventory. The candidate GET /v1/research/live/{run_id} is a
    candidate to verify against the deployed route inventory, not an
    established endpoint (endpoint + run_id are BLOCKED_SOURCE).
  trigger: >-
    Completion of the Phase 2 repair (restart limited to
    IntelX.service).
  input_fixture: >-
    BLOCKED_SOURCE — the exact endpoint and run_id fixture are among
    the source's 8 declared BLOCKED_SOURCE retrieval items.
  expected_observable_result: >-
    The real read-only request succeeds against the restored service
    (a /health 200 never counts).
  verification_method: >-
    Issue the real read-only request and capture the response; re-check
    both consumers (MEM-CANON-02, INT-015) separately; file the
    Futuris:8004 cause verdict.
  evidence_destination: >-
    BLOCKED_SOURCE — the evidence destination is one of the source's 8
    declared BLOCKED_SOURCE items and is not named in the filed summary.
  safety_constraints: >-
    Phase 1 is strictly read-only (zero mutation). Phase 2 only on an
    established cause; smallest IntelX-only repair; restart limited to
    IntelX.service. No other service may be changed or restarted.
  cleanup_procedure: >-
    BLOCKED_SOURCE — no cleanup procedure is stated in the filed source
    summary.

# BLOCKED_SOURCE register
blocked_source_register:
  - >-
    The source declares 8 BLOCKED_SOURCE items (endpoint, run_id,
    dependencies, INT-015 entrypoint check, deployed revision, evidence
    destination, and the remainder enumerated only in the full
    conversation text at source_record_url) — retrieval owed before
    gate.
  - "risk_level: not stated in the filed source summary."
  - "rollback_plan: not stated in the filed source summary."
  - >-
    live_proof_route.input_fixture (endpoint + run_id): BLOCKED_SOURCE
    per the source.
  - "live_proof_route.cleanup_procedure: not stated in the source."
  - "worker_queue: not named in the source."
  - >-
    task_class is not stated in the source summary; live_service is
    applied per TASK-STANDARD-v1 for the repair of a running live
    service and is flagged here for the gate.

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
