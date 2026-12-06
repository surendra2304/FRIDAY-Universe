# Surge filing 2026-12-05 — TASK-FRD-OOM-001
# Source file: reviews/chatgpt-frd-oom-record-2026-12-04.md
# Design authored by the Dec-4 reviewer lanes (ChatGPT 6); normalized to
# TASK-STANDARD-v1 shape by the surge preparer. Substance not invented —
# gaps are marked BLOCKED_SOURCE inside this record.
# Source-fidelity note: the filed Dec-4 source is a summary; the full record
# text lives in ChatGPT conversation 6b1268f7-fdc0-83ee-88c9-0348b04ef7b8.
# Only substance present in the filed summary is carried into this record.

task_id: TASK-FRD-OOM-001
legacy_id: null
title: FRIDAY OOM recovery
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
lane: FRIDAY
affected_agents:
  - FRIDAY
component: FRIDAY service memory allocation / OOM recovery
task_type: recovery
priority: P0
author: ChatGPT 6
worker_queue: null
assigned_worker: ""

# Host and scoreboard
# Strict-enum check (TASK-STANDARD-v1 v1.1): target_host FRIDAY-Server is a
# valid strict-enum value and matches the source; scoreboard_tier
# P0_SCOREBOARD follows the source's P0 designation and the standard's §10
# P0 lane list (FRIDAY).
target_host: FRIDAY-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  The FRIDAY service on FRIDAY-Server is being OOM-killed (16 kills in one
  day, 2026-12-02 pattern). The memory allocator that caps the service
  (unit MemoryMax / drop-in / container / parent cgroup) has not been
  named from the live host, and no verified fix or kill-free proof window
  exists.
user_impact: >-
  Every OOM kill takes the owner's voice companion down mid-use; FRIDAY
  cannot be talked to reliably until the cap is corrected at the right
  allocator and proven under real load.
desired_outcome: >-
  The capping allocator is named from live-host evidence, exactly one
  change raises the cap 256M → 512M at that allocator only, and a
  24-continuous-hour proof window under defined real load shows zero new
  OOM kills.
original_claim: null
canonical_claim: >-
  When the named allocator's cap for the FRIDAY service is raised from
  256M to 512M as the single change, and the service then runs 24
  continuous hours under the defined real load (>=16 real /api/chat turns
  across >=8 distinct clock-hours plus >=1 complete LiveKit voice
  session), the kernel oom_kill counter for the service must remain
  unchanged and the journal must contain zero OOM entries across the
  window, with a real chat turn answered at the window's end.

scope_in:
  - >-
    Phase 1 (read-only): name the allocator (unit MemoryMax / drop-in /
    container / parent cgroup) from the live host, plus peak RSS over
    2026-12-02 and the kernel OOM history.
  - >-
    Phase 2: ONE change at the named allocator only, 256M → 512M.
  - >-
    Phase 3: the 24-hour proof window under the defined real load.

scope_out:
  - Any change at an allocator other than the one named in Phase 1.
  - Layered or stacked caps as a workaround.
  - A further unilateral cap raise if kills continue at 512M (that path
    is the named follow-up TASK-FRD-MEMORY-GROWTH-001, not this task).
  - Any allocator change outside the standing clearance (stop outcome
    BLOCKED_EXTERNAL_ALLOCATOR_CHANGE).

expected_deliverables:
  - Named allocator with live-host evidence (Phase 1).
  - The single 256M → 512M change at the named allocator (Phase 2).
  - >-
    24-hour proof-window evidence: oom_kill counter readings, journal
    OOM scan, load log (>=16 turns / >=8 clock-hours / >=1 voice
    session), end-of-window answered chat turn (Phase 3).

# Sizing and execution
estimated_worker_hours: 4.5
size_band: M
sizing_rationale: >-
  Source sizing: 4.5h active work plus the 24h async proof window
  (waiting time does not count as worker hours, per TASK-STANDARD-v1
  §4). 4.5h falls in band M (3–6h).
implementation_approach: >-
  Phase 1 read-only: name the allocator (unit MemoryMax / drop-in /
  container / parent cgroup) from the live host + peak RSS over
  2026-12-02 + kernel OOM history. Phase 2: ONE change at the named
  allocator only, 256M → 512M; if the allocator sits outside the
  standing clearance, stop with outcome BLOCKED_EXTERNAL_ALLOCATOR_CHANGE
  (no workarounds, no layered cap). Phase 3 proof: 24 continuous hours
  under defined real load (>=16 real /api/chat turns across >=8 distinct
  clock-hours + >=1 complete LiveKit voice session); PASS = oom_kill
  counter unchanged + zero journal OOM entries + a real chat turn
  answered at the window's end; an under-loaded window is INCONCLUSIVE.
  Kills continuing at 512M → diagnosis + named follow-up
  TASK-FRD-MEMORY-GROWTH-001, never a unilateral further raise.
affected_files_or_services:
  - FRIDAY service on FRIDAY-Server.
  - The single memory allocator named in Phase 1 (unit MemoryMax /
    drop-in / container / parent cgroup — identity is a Phase 1
    deliverable, not pre-stated).
test_fixtures:
  - ">=16 real /api/chat turns across >=8 distinct clock-hours within the proof window."
  - ">=1 complete LiveKit voice session within the proof window."
resource_requirements:
  - FRIDAY-Server live-host access (read-only in Phase 1).
  - Standing clearance covering the named allocator for the Phase 2 change.
  - No credential values embedded in this record.
risk_level: null
rollback_plan: >-
  BLOCKED_SOURCE — no rollback procedure is stated in the filed source
  summary; the full record text lives in the ChatGPT conversation named
  in source_record_url.

# Acceptance criteria — as given in the source (phase outcomes and PASS
# conditions transcribed; none fabricated).
acceptance_criteria:
  - ac_id: FRD-OOM-001-AC-01
    description: >-
      Phase 1 (read-only): the capping allocator is named from live-host
      evidence.
    given: >-
      Read-only access to FRIDAY-Server and the FRIDAY service's
      systemd/cgroup state, RSS history and kernel logs.
    when: >-
      The worker inspects the live host for the unit MemoryMax, any
      drop-in, container limits and the parent cgroup, plus peak RSS
      over 2026-12-02 and the kernel OOM history.
    then: >-
      Exactly one allocator is named as the capping allocator, backed by
      the peak-RSS and OOM-history evidence; no host state is mutated.
    measurable_assertion: >-
      The Phase 1 report names one allocator and cites the observed peak
      RSS over 2026-12-02 and the kernel OOM history; the host shows no
      configuration change attributable to Phase 1.
    evidence_to_capture:
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      The allocator cannot be named from the evidence, or Phase 1 mutates
      any host state.
  - ac_id: FRD-OOM-001-AC-02
    description: >-
      Phase 2: exactly one change, 256M → 512M, at the named allocator
      only.
    given: >-
      Phase 1 has named the allocator and it sits inside the standing
      clearance.
    when: >-
      The worker applies the cap change.
    then: >-
      The cap at the named allocator reads 512M and no other allocator or
      layered cap is introduced.
    measurable_assertion: >-
      Post-change inspection shows 512M at the named allocator only; the
      change set contains exactly one change.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      The named allocator sits outside the standing clearance → stop with
      outcome BLOCKED_EXTERNAL_ALLOCATOR_CHANGE (no workarounds, no
      layered cap); or more than one change is made.
  - ac_id: FRD-OOM-001-AC-03
    description: >-
      Phase 3: 24 continuous hours under defined real load with zero new
      OOM kills.
    given: >-
      The Phase 2 change is in place and the 24-hour window starts.
    when: >-
      The window runs with >=16 real /api/chat turns across >=8 distinct
      clock-hours plus >=1 complete LiveKit voice session.
    then: >-
      PASS = the oom_kill counter is unchanged, the journal contains
      zero OOM entries, and a real chat turn is answered at the window's
      end.
    measurable_assertion: >-
      oom_kill counter delta over the window = 0; journal OOM entries in
      the window = 0; load log meets the >=16 turns / >=8 clock-hours /
      >=1 voice session definition; the end-of-window chat turn is
      answered.
    evidence_to_capture:
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Any new OOM kill in the window (→ diagnosis + named follow-up
      TASK-FRD-MEMORY-GROWTH-001, never a unilateral further raise); an
      under-loaded window is INCONCLUSIVE, not PASS.

# Dependencies
dependencies: []
dependency_status: >-
  No prerequisites are named in the filed source summary. The named
  conditional follow-up TASK-FRD-MEMORY-GROWTH-001 is a downstream
  outcome of AC-03 failure, not a dependency of this task.

# Live-proof route: all 13 TASK-STANDARD-v1 keys.
live_proof_route:
  proof_route_id: TASK-FRD-OOM-001
  proof_mode: PRODUCTION_LIVE
  target_server: FRIDAY-Server
  target_service: >-
    FRIDAY service (voice companion) on FRIDAY-Server, under its named
    memory allocator.
  target_environment: >-
    FRIDAY-Server live production runtime.
  entrypoint: >-
    Phase 1 live-host inspection of the FRIDAY service's allocator,
    followed (after the Phase 2 change) by the 24-hour observation
    window driven by real /api/chat turns and a LiveKit voice session.
  trigger: >-
    Start of the 24-continuous-hour proof window after the Phase 2 cap
    change.
  input_fixture: >-
    >=16 real /api/chat turns across >=8 distinct clock-hours plus >=1
    complete LiveKit voice session inside the window.
  expected_observable_result: >-
    oom_kill counter unchanged, zero journal OOM entries, and a real
    chat turn answered at the window's end.
  verification_method: >-
    Compare the kernel oom_kill counter before and after the window;
    scan the journal for OOM entries across the window; check the load
    log against the fixture definition; issue a real chat turn at the
    window's end.
  evidence_destination: >-
    BLOCKED_SOURCE — no evidence destination is named in the filed
    source summary (one of the source's declared retrieval items).
  safety_constraints: >-
    Phase 1 is read-only. Phase 2 is a single change at the named
    allocator only; an allocator outside the standing clearance stops
    the task (BLOCKED_EXTERNAL_ALLOCATOR_CHANGE) — no workarounds, no
    layered cap. No unilateral raise beyond 512M under any outcome.
  cleanup_procedure: >-
    BLOCKED_SOURCE — no cleanup procedure is stated in the filed source
    summary.

# BLOCKED_SOURCE register
blocked_source_register:
  - >-
    The source declares 11 BLOCKED_SOURCE retrieval items; their
    enumeration lives only in the full conversation text
    (source_record_url) and is not present in the filed summary —
    retrieval owed before gate.
  - "risk_level: not stated in the filed source summary."
  - "rollback_plan: not stated in the filed source summary."
  - "live_proof_route.evidence_destination: not named in the source."
  - "live_proof_route.cleanup_procedure: not stated in the source."
  - "worker_queue: not named in the source."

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
