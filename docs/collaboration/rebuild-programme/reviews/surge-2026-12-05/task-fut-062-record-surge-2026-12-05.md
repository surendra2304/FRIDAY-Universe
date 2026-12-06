Surge filing 2026-12-05. Source: FUTURIS_DESIGNS.md + design date 2026-12-03 (Set 33). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY — BLOCKED_SOURCE (per source: all 3 Futuris designs are BLOCKED_SOURCE)
# STRICT ENUM CHECK: task_class live_service — valid; target_host IntelX-Server — valid strict enum; scoreboard_tier P1_UNIVERSE — valid.

task_id: TASK-FUT-062
legacy_id: TASK-P17-02
title: "Futuris: resolve the frozen synthetic single-series cohort and verify persisted scoring state"
task_class: live_service
legacy_source_ids:
  - TASK-P17-02
source_record_url: null
source_board_state: BLOCKED_SOURCE — see problem/lineage notes in source (value as given in design body)
original_status: BLOCKED_SOURCE
original_evidence_summary: BLOCKED_SOURCE — historical evidence as described in source problem statement; no separate summary supplied
recreation_batch: RECREATE-SURGE-2026-12-05
record_disposition: ACTIVE_RECREATE
duplicate_of: null
supersedes: null
created_at: "2026-12-05"
schema_version: "1.0"
lane: FUTURIS
affected_agents:
  - Futuris
component: Forecast resolution rules, persisted observations, outcome store, forecast score repository, scoring report
task_type: forecast_resolution_and_persisted_scoring
priority: P2
author: ChatGPT — Systems & Evidence Architect
worker_queue: FUTURIS
assigned_worker: ""
target_host: IntelX-Server
scoreboard_tier: P1_UNIVERSE
problem_statement: >-
  P14-06 evidence identified 389 matured-but-active forecasts at 2026-11-30 11:33 UTC. P17-02 evidence records the matured population grew (409 synthetic within 425 matured-but-active) and a read-only drill applied a proposed resolution rule; it did not persist outcomes or scores. Current code registers capacity-exceedance and fleet-demand rules but no synthetic single-series rule. Current public accuracy route returns total_evaluated: 0 and insufficient_data. Unresolved: median aggregation approval, event-named target semantics, exact immutable roster of original 389 rows. BLOCKED_SOURCE gaps listed in dependencies.
user_impact: >-
  Without a deterministic resolution rule and persisted outcomes/scores, synthetic forecasts can remain active after their horizons, be repeatedly skipped, or be misclassified. An unpersisted drill can be mistaken for completed scoring.
desired_outcome: >-
  The exact frozen P14-06 cohort is reconciled without substitution. Each record is resolved under an owner-approved, versioned rule using persisted observations only. Numeric outcomes are scored into the persistent scoring store; rows that cannot be numerically resolved retain an explicit reason. The task reports persisted state and cohort accounting, not forecast quality.
original_claim: >-
  Synthetic single-series forecasts are resolved under an explicit rule and the 389 are re-scored on IntelX-Server:8004, without claiming forecast quality proof from scoring machinery alone.
canonical_claim: >-
  When the Futuris resolution and scoring pipeline processes the exact frozen 389-record P14-06 cohort under owner-approved target and ground-truth rules, the system must persist an auditable outcome or explicit unscorable/deferred reason for every cohort member and exactly one score row for each numeric-observed outcome, satisfying a complete 389-record reconciliation and idempotent database read-back, without substituting fresh synthetic fetches for persisted observations, misclassifying synthetic inputs as live, or asserting forecast quality from scoring execution alone.
scope_in:
  - Recover and freeze exact 389 forecast IDs
  - Obtain owner decisions on target semantics, aggregation, ambiguity/deferral
  - Implement versioned synthetic resolution rule only after decisions
  - Route resolution to persisted observation store
  - Persist outcomes and rule version
  - Run scoring against persistent repository
  - Verify DB read-back and idempotency
  - Account for all 389
  - Report store state without forecast-quality verdict
scope_out:
  - Claiming 389 already production-scored from a read-only drill
  - Claiming forecast accuracy/calibration from scoring job completing
  - Changing unrelated model training/adapters/thresholds
  - Substituting later 409 rows or current count for original 389
  - Treating synthetic inputs as live telemetry
  - Forcing numeric scores for event-only/ambiguous/no-observation outcomes
expected_deliverables:
  - Immutable 389-ID cohort manifest
  - Owner-approved rule decision record
  - Versioned resolution rule and scheduler wiring
  - Persisted outcomes and score rows queryable by forecast ID
  - Complete cohort reconciliation summing to 389
  - Idempotency proof and report separating pipeline execution from forecast-quality evaluation
estimated_worker_hours: 8
size_band: L
sizing_rationale: >-
  Summary table: FUT-062 L 8h. Includes owner-approved semantic rule, resolver implementation, scheduler wiring, persistent outcome/score writes, complete cohort reconciliation, and idempotency verification. Bounded to the single historical cohort.
implementation_approach: >-
  First recover cohort and semantic approvals. Add exact target-specific rule; resolve from persisted observations; persist outcomes with rule-version provenance; execute existing scoring repository path; query persisted rows by exact cohort ID; rerun and prove idempotency.
affected_files_or_services:
  - Futuris/futuris/core/resolution.py
  - Scheduler resolution path in Futuris/futuris/infra/scheduler.py
  - Futuris/futuris/storage/score_repository.py
  - Outcome/forecast repositories and database tables
  - Futuris/scripts/run_forecast_tracker.py
  - Corresponding Futuris tests
test_fixtures:
  - Exact P14-06 389-ID manifest
  - Representative persisted observation windows
  - Explicit missing/gap fixtures
  - Synthetic provenance fixture
  - Duplicate-run fixture
  - Event-only outcome fixture
resource_requirements:
  - Futuris production DB access, verified :8004 host, source/score repositories, owner ruling artifact, test and backup capacity
risk_level: High
rollback_plan: >-
  Take pre-run database snapshot/export of target cohort records. Write only missing records tied to frozen cohort. Use rule-version provenance and transaction boundaries. On failure, stop, preserve evidence, use reviewed correction procedure; do not silently delete or overwrite prior scores.
acceptance_criteria:
  - ac_id: AC-FUT-062-01
    description: >-
      Freeze the exact cohort. BLOCKED_SOURCE gate: do not proceed to production writes if the manifest cannot be recovered.
    given: >-
      Given the P14-06 historical cohort is defined as 389 matured-but-active rows at 2026-11-30T11:33:00Z
    when: >-
      When the worker reconstructs the authoritative ID roster
    then: >-
      Then it produces an immutable manifest of precisely those 389 forecast IDs.
    measurable_assertion: >-
      manifest count is exactly 389; unique ID count is 389; every ID resolves to one stored forecast record; cohort timestamp and extraction source are recorded.
    evidence_to_capture:
      - manifest
      - source query
      - extraction timestamp
      - uniqueness and existence report
    failure_condition: >-
      fewer or more than 389 IDs; duplicate IDs; missing source rows; reliance on the later 409 synthetic drill roster; or any reconstructed roster that cannot be tied to the P14-06 snapshot.
  - ac_id: AC-FUT-062-02
    description: >-
      Owner-approved versioned resolution rule.
    given: >-
      Given the exact cohort manifest and written owner rulings are available
    when: >-
      When the worker implements the synthetic single-series rule
    then: >-
      Then the resolver matches only the approved explicit target set and records the approved rule ID/version on every resolved outcome.
    measurable_assertion: >-
      each target is either matched to exactly one approved rule or explicitly deferred/rejected; unknown targets never fall through to another rule; no unapproved aggregation or target interpretation is used.
    evidence_to_capture:
      - owner ruling
      - rule registry
      - target-to-rule mapping
      - unit tests for known and unknown targets
    failure_condition: >-
      missing owner ruling; wildcard matching that captures unapproved targets; unknown target falling through to capacity/fleet rules; or rule version absent from outcomes.
  - ac_id: AC-FUT-062-03
    description: >-
      Persisted observations only.
    given: >-
      Given a forecast has matured and the approved rule requires an observed value
    when: >-
      When the resolver calculates its outcome
    then: >-
      Then it reads the approved persisted observation series for the relevant horizon and never substitutes a fresh connector fetch.
    measurable_assertion: >-
      the resolved actual is traceable to persisted observation row identifiers/timestamps; no new SyntheticTelemetryConnector.fetch is used as the actual source for cohort rows; missing/inadequate observation coverage results in the approved deferral or ambiguity state.
    evidence_to_capture:
      - observation query
      - source row references
      - resolver trace
      - outcome rows
      - missing-data cases
    failure_condition: >-
      any synthetic forecast is resolved using freshly generated telemetry; any actual is invented, substituted, or cannot be traced to persisted observations; unresolved coverage is silently treated as a valid numeric actual.
  - ac_id: AC-FUT-062-04
    description: >-
      Durable outcome and score accounting.
    given: >-
      Given the approved rule has processed the frozen 389-ID cohort
    when: >-
      When the scoring pass completes and its transaction commits
    then: >-
      Then the system persists an outcome or explicit unscorable/deferred reason for every cohort ID and exactly one score row for each numeric-observed outcome.
    measurable_assertion: >-
      scored + unscorable + deferred/ambiguous = 389; every scored ID has exactly one persistent score row; no ID has duplicate score rows; all score rows are readable after a separate DB session reconnects.
    evidence_to_capture:
      - before/after store queries
      - outcome and score row IDs
      - per-ID reconciliation file
      - transaction result
      - read-back output
    failure_condition: >-
      score exists only in memory/log output; any ID is unaccounted for; duplicate rows exist; read-back differs from committed state; synthetic rows are marked live.
  - ac_id: AC-FUT-062-05
    description: >-
      Idempotency and honesty of reporting.
    given: >-
      Given one complete successful run has committed
    when: >-
      When the same scoring operation is executed again against the same frozen cohort
    then: >-
      Then no duplicate score rows or changed outcomes are created, and the report describes only the persisted sample and its evidence class.
    measurable_assertion: >-
      second-run newly inserted score-row count is zero; existing cohort score row IDs remain unchanged; report totals match database query totals; no forecast-quality verdict is produced solely from scoring completion or a wide-interval hit rate.
    evidence_to_capture:
      - first and second run outputs
      - DB row counts and IDs
      - report output
      - independent check of report language
    failure_condition: >-
      second run creates duplicate or altered score rows; report count differs from DB; synthetic input is described as real; or scoring execution is represented as proof that forecasts are accurate/calibrated.
dependencies:
  - id: TASK-FUT-002
    owning_lane: FUTURIS
    service_resource: Forecast provenance/honesty rules
    required_state: BLOCKED_SOURCE
    exact_prerequisite: Exact approved anchor text or owner-approved replacement must be supplied; only a TASK-FUT-003 completion note was found
    independence: Semantic gate; cannot be replaced by local worker interpretation
  - id: TASK-FUT-006
    owning_lane: FUTURIS
    service_resource: Persistent forecast score store
    required_state: BLOCKED_SOURCE
    exact_prerequisite: forecast_scores schema/repository and production deployment must be merged, deployed, live-read-back verified; board entry IN_PROGRESS, accuracy reports zero evaluated
    independence: Required for persisted scoring; unit tests or in-memory scores are not substitutes
  - id: TASK-FUT-017
    owning_lane: FUTURIS
    service_resource: Standing scoring and fit-cost integration
    required_state: MERGED (historical)
    exact_prerequisite: Confirm relevant scoring path is present in deployed runtime before relying on it
    independence: Supports scoring path but does not independently prove score persistence
  - id: RESOURCE-P14-06-389-COHORT
    owning_lane: FUTURIS
    service_resource: Original forecast store snapshot
    required_state: BLOCKED_SOURCE
    exact_prerequisite: Immutable complete roster of 389 forecast IDs at 2026-11-30T11:33:00Z must be recovered; only partial sample IDs available
    independence: Required for exact cohort reconciliation; later cohorts must not be substituted
  - id: OWNER-RULING-P17-02-SEMANTICS
    owning_lane: Owner / FUTURIS
    service_resource: Resolution semantics
    required_state: BLOCKED_SOURCE
    exact_prerequisite: Written decision on median aggregation, event-named target interpretation, and gap handling before resolver is changed
    independence: Cannot be inferred or waived by code/test results
dependency_status: >-
  BLOCKED_SOURCE — exact gaps: complete frozen 389-ID manifest; TASK-FUT-002 authoritative rules; TASK-FUT-006 production store readiness; owner rulings on proposed resolution semantics; verified direct production host/store identity.
live_proof_route:
  proof_route_id: PROOF-FUT-062-COHORT-RESOLUTION-PERSISTED-SCORING
  # proof_mode source value is non-enum prose — kept as given; enum mapping is a gate item, do not silently rewrite
  proof_mode: "Production resolver + scoring execution + database read-back behavioral probe"
  target_server: IntelX-Server — exact host identity still requires verification
  target_service: "Futuris production service :8004, resolver, persisted forecast/outcome/score store"
  target_environment: Production
  entrypoint: "On the verified host, first issue a domain request to http://127.0.0.1:8004/trends; then run the Futuris scoring CLI from the deployed Futuris checkout (python3 scripts/run_forecast_tracker.py --score) after the cohort rule is implemented and approved. Query the committed outcome/score rows through a new DB session, keyed by the frozen 389 IDs"
  trigger: Explicit operator-controlled run after all dependencies and owner rulings are satisfied
  input_fixture: Immutable P14-06 manifest; owner-approved target mapping/rule version; persisted observation windows; frozen database baseline
  expected_observable_result: Per-ID persisted outcome or explicit reason; exactly one score row for each numeric-observed cohort member; total cohort accounting equals 389; second pass inserts zero duplicate score rows
  verification_method: Capture the functional service response; execute the resolver/scorer; read back the database in a separate session; compare every cohort ID against the manifest; verify uniqueness/idempotency; compare report totals to persisted rows
  evidence_destination: docs/collaboration/TASK-FUT-062-EVIDENCE.md plus immutable cohort manifest, run output, and read-back artifacts
  safety_constraints: No score writes before exact cohort and owner rulings are approved. No fresh synthetic fetch as ground truth. No event/numeric substitution. No automatic overwrite or deletion of existing outcomes/scores. No claim of forecast quality from the machinery itself
  cleanup_procedure: Remove only temporary query/export files after their hashes and references are preserved. Keep cohort manifest, committed outcomes, scores, and all raw proof artifacts.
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

End of TASK-FUT-062 record.
