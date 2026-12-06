# Surge filing 2026-12-05 — TASK-REL-159-SPEED
# Source file: reviews/chatgpt-rel159-speed-record-2026-12-04.md
# Design authored by the Dec-4 reviewer lanes (ChatGPT 6); normalized to
# TASK-STANDARD-v1 shape by the surge preparer. Substance not invented —
# gaps are marked BLOCKED_SOURCE inside this record.
# Source-fidelity note: the filed Dec-4 source is a summary; the full record
# text lives in ChatGPT conversation 6b1268f7-fdc0-83ee-88c9-0348b04ef7b8.
# Only substance present in the filed summary is carried into this record.

task_id: TASK-REL-159-SPEED
legacy_id: REL-159
title: Bridge per-call latency floor — measure, attribute, fix
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - REL-159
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
lane: PLATFORM
affected_agents:
  - CROSS_AGENT
component: FRIDAY Universe bridge client session lifecycle / per-call latency
task_type: performance
priority: P1
author: ChatGPT 6
worker_queue: null
assigned_worker: ""

# Host and scoreboard
# Strict-enum check (TASK-STANDARD-v1 v1.1): target_host Oracle Server 2
# is a valid strict-enum value; it is the primary bridge ingress host.
# The proof route itself spans all three source transports (primary /
# backup-name / backup-s1) as recorded in live_proof_route. The source
# states priority P1 and task_class live_service ("it changes the
# production client session lifecycle"); scoreboard_tier P1_UNIVERSE is
# aligned to that P1 (no separate tier is stated in the source).
target_host: Oracle Server 2
scoreboard_tier: P1_UNIVERSE

# Problem and outcome
problem_statement: >-
  Every bridge call pays a per-call latency floor (the ~3s per-call MCP
  handshake floor identified under REL-159). The floor's owning stage
  has not been attributed by measurement, and no fix bound to a measured
  attribution exists.
user_impact: >-
  The bridge is the control plane for every agent operation on all
  servers; a per-call floor multiplies across every crew call and slows
  all fleet work.
desired_outcome: >-
  The floor is measured and attributed to its owning stage; the
  smallest fix bound to that attribution removes it, proven by the same
  measurement series re-run plus a >=200-call crew-style workload with
  zero failover regressions and zero parsing failures — with failover
  behaviour unchanged.
original_claim: null
canonical_claim: >-
  When the bridge client applies the smallest fix bound to the measured
  stage attribution, the attributed stage's median cost per transport
  must fall by at least min(250ms, 10% of that stage's median) on the
  re-run series, and a >=200-call crew-style workload must show zero
  failover regressions and zero parsing failures, without changing the
  failover order or the transport-failure-only advance rule.

scope_in:
  - >-
    Phase 1 measurement: 5 warm-up + 30 identical lightweight calls per
    transport (primary / backup-name / backup-s1), per-stage timing
    (DNS/TCP/TLS/MCP-initialize/request/processing/response/parsing).
  - >-
    Phase 2: smallest fix bound to the attribution.
  - >-
    Phase 3: the same series re-run + a >=200-call crew-style workload
    regression check.

scope_out:
  - Any speculative fix before attribution (inconclusive attribution →
    stop + ATTRIBUTION-FOLLOWUP; floor not reproducing →
    NO_REPRODUCIBLE_FLOOR).
  - Pre-authorising session reuse (it is the expected candidate only).
  - Any change to the failover order or the transport-failure-only
    advance rule.
  - Treating an unobservable stage as zero cost (unobservable stages
    are NOT_OBSERVABLE, never zero).

expected_deliverables:
  - Phase 1 measurement series per transport with per-stage timings and
    a named owning-stage attribution (or a stop outcome).
  - Phase 2 fix bound to the attribution, with the failover behaviour
    preserved.
  - Phase 3 re-run series meeting the PASS threshold per transport, plus
    the >=200-call workload result (zero failover regressions, zero
    parsing failures).

# Sizing and execution
estimated_worker_hours: 10.0
size_band: XL
sizing_rationale: >-
  Source sizing: 10.0h active. NOTE (surge preparer, flagged for the
  gate): 10.0h exceeds the TASK-STANDARD-v1 §4 split threshold (XL >8h
  must split). The source sizing is preserved as given; no split has
  been performed by the surge preparer.
implementation_approach: >-
  Phase 1 measurement: 5 warm-up + 30 identical lightweight calls per
  transport (primary / backup-name / backup-s1), per-stage timing
  (DNS/TCP/TLS/MCP-initialize/request/processing/response/parsing);
  unobservable stages = NOT_OBSERVABLE, never zero. Attribution must
  name the owning stage; inconclusive → stop + ATTRIBUTION-FOLLOWUP;
  floor not reproducing → NO_REPRODUCIBLE_FLOOR; no speculative fix.
  Phase 2: smallest fix bound to the attribution (session reuse =
  expected candidate, NOT pre-authorized); failover order +
  transport-failure-only advance UNCHANGED; a dead reused session fails
  over exactly like a fresh call; client-side flag for instant fallback.
  Phase 3: same series re-run; PASS threshold per transport =
  attributed-stage median cost minus min(250ms, 10% of it); plus a
  >=200-call crew-style workload with zero failover regressions and zero
  parsing failures (prefix-line + tail-truncation quirks preserved).
affected_files_or_services:
  - FRIDAY Universe bridge client (production session lifecycle).
  - Bridge transports: primary, backup-name, backup-s1.
test_fixtures:
  - 5 warm-up + 30 identical lightweight calls per transport (Phase 1
    and Phase 3 series).
  - A >=200-call crew-style workload (Phase 3 regression check).
resource_requirements:
  - Bridge access on all three transports (primary / backup-name /
    backup-s1).
  - Per-stage timing instrumentation on the client path.
  - No credential values embedded in this record.
risk_level: null
rollback_plan: >-
  PARTIAL FROM SOURCE: Phase 2 requires a client-side flag for instant
  fallback, and a dead reused session must fail over exactly like a
  fresh call. A full rollback procedure is not stated in the filed
  source summary — the remainder is BLOCKED_SOURCE (full record text in
  the ChatGPT conversation named in source_record_url).

# Acceptance criteria — as given in the source (phase rules, thresholds
# and stop outcomes transcribed; none fabricated).
acceptance_criteria:
  - ac_id: REL-159-SPEED-AC-01
    description: >-
      Phase 1: the latency floor is measured per transport and
      attributed to a named owning stage.
    given: >-
      Bridge access on all three transports (primary / backup-name /
      backup-s1) and per-stage timing instrumentation.
    when: >-
      The worker runs 5 warm-up + 30 identical lightweight calls per
      transport with per-stage timing (DNS/TCP/TLS/MCP-initialize/
      request/processing/response/parsing).
    then: >-
      The attribution names the owning stage; unobservable stages are
      recorded NOT_OBSERVABLE, never zero.
    measurable_assertion: >-
      A complete per-transport, per-stage timing set exists for the 30
      measured calls, and the attribution names exactly the owning
      stage (or a stop outcome is recorded).
    evidence_to_capture:
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Attribution inconclusive → stop + ATTRIBUTION-FOLLOWUP; floor not
      reproducing → NO_REPRODUCIBLE_FLOOR. No speculative fix may be
      attempted under either outcome.
  - ac_id: REL-159-SPEED-AC-02
    description: >-
      Phase 2: the smallest fix bound to the attribution is applied
      with failover behaviour unchanged.
    given: >-
      AC-01 produced a named owning-stage attribution.
    when: >-
      The worker implements the fix (session reuse is the expected
      candidate, NOT pre-authorized).
    then: >-
      The fix is bound to the attributed stage; the failover order and
      the transport-failure-only advance rule are unchanged; a dead
      reused session fails over exactly like a fresh call; a
      client-side flag gives instant fallback.
    measurable_assertion: >-
      The change set is confined to the attributed stage's mechanism;
      failover order and advance rule are demonstrably unchanged; the
      fallback flag exists and a dead-session failover behaves like a
      fresh call.
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      The fix is not bound to the attribution, exceeds the smallest
      change, alters the failover order or the advance rule, or lacks
      the instant-fallback flag.
  - ac_id: REL-159-SPEED-AC-03
    description: >-
      "Phase 3: the re-run series meets the source PASS threshold per
      transport."
    given: >-
      The Phase 2 fix is deployed on the production client.
    when: >-
      The identical Phase 1 series is re-run (5 warm-up + 30 identical
      lightweight calls per transport, per-stage timing).
    then: >-
      Per transport, the attributed stage's median cost falls by at
      least min(250ms, 10% of its Phase 1 median).
    measurable_assertion: >-
      For every transport: Phase 3 attributed-stage median <= Phase 1
      attributed-stage median − min(250ms, 10% of the Phase 1 median).
    evidence_to_capture:
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Any transport misses the threshold.
  - ac_id: REL-159-SPEED-AC-04
    description: >-
      "Phase 3: a >=200-call crew-style workload shows zero failover
      regressions and zero parsing failures."
    given: >-
      The Phase 2 fix is deployed on the production client.
    when: >-
      A crew-style workload of >=200 calls is executed.
    then: >-
      Zero failover regressions and zero parsing failures occur, with
      the known prefix-line and tail-truncation response quirks
      preserved (handled, not broken).
    measurable_assertion: >-
      Workload call count >=200; failover regression count = 0; parsing
      failure count = 0.
    evidence_to_capture:
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Any failover regression or any parsing failure in the workload.

# Dependencies
dependencies: []
dependency_status: >-
  No prerequisites are named in the filed source summary. This task is
  the speed leg of REL-159 (legacy_id REL-159); the REL-159 backup
  failover itself was fixed and proven 2026-12-04 and is not part of
  this task.

# Live-proof route: all 13 TASK-STANDARD-v1 keys.
live_proof_route:
  proof_route_id: TASK-REL-159-SPEED
  proof_mode: PRODUCTION_LIVE
  target_server: Oracle Server 2
  target_service: >-
    FRIDAY Universe bridge (primary ingress on Oracle Server 2; backup
    transports backup-name and backup-s1 measured as part of the same
    route).
  target_environment: >-
    Production bridge client used by the crews, across the primary /
    backup-name / backup-s1 transports.
  entrypoint: >-
    The production bridge client call path, exercised by the Phase 1 /
    Phase 3 measurement series (5 warm-up + 30 identical lightweight
    calls per transport) and the >=200-call crew-style workload.
  trigger: >-
    Phase 1: measurement start. Phase 3: deployment of the Phase 2 fix.
  input_fixture: >-
    30 identical lightweight calls per transport after 5 warm-up calls;
    a >=200-call crew-style workload for the regression leg.
  expected_observable_result: >-
    Phase 1: a named owning-stage attribution. Phase 3: per-transport
    attributed-stage median reduced by >= min(250ms, 10% of the Phase 1
    median), with zero failover regressions and zero parsing failures
    in the workload.
  verification_method: >-
    Compare the Phase 3 per-stage timing series against Phase 1 per
    transport; count failover regressions and parsing failures across
    the >=200-call workload; confirm the failover order and
    transport-failure-only advance rule are unchanged.
  evidence_destination: >-
    BLOCKED_SOURCE — no evidence destination is named in the filed
    source summary (among the source's declared retrieval items).
  safety_constraints: >-
    No speculative fix before attribution. Failover order +
    transport-failure-only advance UNCHANGED. A dead reused session
    fails over exactly like a fresh call. Client-side flag for instant
    fallback is mandatory in Phase 2. Unobservable stages are
    NOT_OBSERVABLE, never zero.
  cleanup_procedure: >-
    BLOCKED_SOURCE — no cleanup procedure is stated in the filed source
    summary.

# BLOCKED_SOURCE register
blocked_source_register:
  - >-
    The source declares 17 BLOCKED_SOURCE retrieval items; their
    enumeration lives only in the full conversation text
    (source_record_url) and is not present in the filed summary —
    retrieval owed before gate.
  - >-
    Sizing conflict flagged for the gate: source sizing 10.0h exceeds
    the TASK-STANDARD-v1 §4 split threshold (XL >8h must split); the
    source sizing is preserved as given and no split was performed.
  - "risk_level: not stated in the filed source summary."
  - >-
    rollback_plan: only partially stated in the source (instant-fallback
    flag + dead-session failover parity); the full procedure is
    BLOCKED_SOURCE.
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
