# SURGE FILING 2026-12-05 — record normalized to TASK-STANDARD-v1 shape by the surge preparer.
# Source: reviews/chatgpt-batch1c-split-designs-2026-12-04.md (Batch 1c Part 2 — six split designs,
# ChatGPT lane, authored 2026-12-04), record at source lines 1197-1599 (first of the file's two copies).
# Design authored by the Dec-4 reviewer lanes; substance not invented — gaps marked BLOCKED_SOURCE
# in the source remain BLOCKED_SOURCE here.
# Normalizations applied (no substance changed): recreation_batch set to RECREATE-SURGE-2026-12-05
# (source value "B1c-Part2"); created_at set to the surge filing date "2026-12-05" (design authored
# 2026-12-04); top-level target_host added from the record's own live_proof_route target_host
# (strict TASK-STANDARD-v1 enum value — check recorded: IntelX-Server is a valid enum member);
# lifecycle implemented/tested/merged/deployed normalized to false (source: NOT_VERIFIED /
# BLOCKED_SOURCE strings); the source's nested five_piece_evidence_contract (per-key BLOCKED_SOURCE
# references and PENDING result texts, source lines within 1197-1599) is normalized to the flat
# five EVIDENCE-PENDING keys below — full contract text remains in the source file.
# Status: DRAFT — not gated, not claimable, production_verified: false.

task_id: TASK-FUT-01B
legacy_id: TASK-FUT-01
title: "Certify Futuris scoring integrity: matured forecasts are scored against real outcomes and accuracy figures use only scored forecasts"
legacy_source_ids:
  - TASK-FUT-01
source_record_url: "BLOCKED_SOURCE: canonical source-record URL for the original TASK-FUT-01 was not supplied"
source_board_state: "BLOCKED_SOURCE: current board state of the parent record was not supplied"
recreation_batch: RECREATE-SURGE-2026-12-05
record_disposition: ACTIVE_RECREATE
duplicate_of: []
supersedes: []
original_status: "BLOCKED_SOURCE: original parent status was not supplied; no status is inherited"
original_evidence_summary: "BLOCKED_SOURCE: no original evidence summary, merge SHA, CI URL, deployment receipt, live probe, or independent verdict was supplied"
created_at: "2026-12-05"
schema_version: "1.1"

lane: FUTURIS
affected_agents:
  - FUTURIS
component: "Futuris matured-forecast resolution, scoring persistence, and accuracy aggregation; exact implementation boundaries BLOCKED_SOURCE"
task_type: "live behavioural certification"
task_class: live_service
priority: P2
scoreboard_tier: P2_HYGIENE
target_host: IntelX-Server
author: "ChatGPT (Systems & Evidence Architect)"
worker_queue: "BLOCKED_SOURCE: exact Futuris worker-queue name was not supplied"
assigned_worker: ""

problem_statement: >
  The parent certification combined forecast production with later scoring.
  This child isolates scoring integrity. A scoring job running, a metric
  endpoint returning a value, or a score calculation completing in memory
  does not prove that matured forecasts were matched with real outcomes,
  that score state was durably persisted, or that aggregate accuracy figures
  were calculated exclusively from forecasts with valid persisted scores.

user_impact: >
  If pending forecasts are included in accuracy denominators, actual outcomes
  are not linked correctly, or scores are not persisted, Futuris can display
  misleading accuracy figures. The owner may mistake scoring machinery
  execution for evidence of forecast quality.

desired_outcome: >
  Matured forecasts with available real outcomes are resolved and scored
  against those outcomes; each score and outcome linkage is persisted; and
  every published accuracy figure is reproducible from the persisted scored
  forecast set only. Forecasts that are not mature, not resolved, or not
  scored must not enter scored-only accuracy aggregates.

original_claim: >
  Futuris forecast production: the scheduler produces real forecasts on
  schedule and every forecast is stored with its resolution date for later
  scoring.

canonical_claim: >
  When Futuris evaluates a forecast whose approved resolution date has
  matured and whose real outcome is available from the authorised outcome
  source, the system must persist a score linked to that forecast and outcome,
  and derive every reported accuracy figure exclusively from persisted
  scored forecasts, satisfying an independently reproducible reconciliation
  between the scored forecast set and the displayed metric inputs, without
  scoring immature or unresolved forecasts or presenting scoring machinery
  execution alone as proof of forecast quality.

scope_in:
  - "Identification of matured forecasts using their authoritative stored resolution date."
  - "Matching matured forecasts to actual outcomes from the authorised outcome source."
  - "Execution of the deployed resolution/scoring path for eligible matured forecasts."
  - "Durable persistence of each forecast's outcome linkage, score, scoring state, and scoring timestamp where supported by the deployed schema."
  - "Verification that accuracy aggregates use only the persisted eligible scored forecast set."
  - "Verification that pending, immature, unresolved, or unscored forecasts are excluded from accuracy aggregates."
  - "Independent recalculation or reconciliation of the reported metric from the underlying persisted scored records, using the already approved scoring formula."
  - "Honest unmeasured/empty accuracy behaviour when there are no eligible scored forecasts."

scope_out:
  - "Scheduler execution and creation of new forecasts; assigned exclusively to TASK-FUT-01A."
  - "Changing forecast models, forecast horizons, resolution rules, score formulas, or accuracy thresholds."
  - "Claiming future predictive performance or profitability from a small scoring sample."
  - "Using fabricated outcomes, synthetic score rows, mocked scoring state, or an in-memory calculation as production scoring evidence."
  - "Treating a scoring job's successful execution as a quality verdict."
  - "Re-scoring the historical population beyond the bounded certification fixture unless a separate approved task defines it."
  - "Resolving synthetic forecast types under a newly invented rule. Any required synthetic-resolution policy is BLOCKED_SOURCE and must be separately approved."

expected_deliverables:
  - "A list of forecasts whose stored resolution dates have matured."
  - "For each eligible forecast, an actual outcome reference and persisted score record."
  - "Evidence that immature, unresolved, and unscored forecasts are excluded from scored-only aggregates."
  - "A reproducible reconciliation between stored scored records and each reported accuracy figure."
  - "Evidence of honest unmeasured/empty reporting when no eligible scored forecasts exist."
  - "A deployed-commit and CI evidence pair corresponding to the code under test."
  - "A non-author independent verdict."
  - "A record of unresolved outcome-source, scoring-formula, and schema gaps."

estimated_worker_hours: 6
size_band: M
sizing_rationale: >
  Six focused hours cover discovery of the real outcome and scoring paths,
  selection of a bounded matured forecast sample, outcome linkage, persisted
  score inspection, scored-only aggregate reconciliation, and evidence
  assembly. Waiting for an un-matured forecast to reach its resolution date
  is not included as worker effort. If there are no matured forecasts with
  available real outcomes, or if the approved score formula cannot be
  recovered, the relevant criteria remain BLOCKED_SOURCE rather than being
  passed using fabricated data.

implementation_approach:
  - "Inspect the deployed Futuris schema and implementation to identify forecast maturity, outcome lookup, scoring, score persistence, and accuracy aggregation."
  - "Recover the authoritative resolution-date field, outcome provider/source, forecast eligibility states, and approved scoring formula. If any is unavailable, mark the affected criterion BLOCKED_SOURCE."
  - "Select a bounded set of genuinely matured production forecasts whose resolution dates have passed and whose actual outcomes are independently retrievable."
  - "For each selected forecast, verify the event/series/target and resolution window match the real outcome record before scoring."
  - "Run the deployed scoring path and capture the persisted result. A completed scoring function or API response without a durable stored result is not a pass."
  - "Inspect the accuracy aggregation's input population and reconcile it against persisted scored records."
  - "Prove that immature, unresolved, pending, and unscored forecasts are excluded from the scored-only population."
  - "Where the eligible scored set is empty, verify that accuracy is shown as unmeasured/not available according to the deployed truthfulness contract, rather than inventing a value."
  - "Recompute at least one reported accuracy figure independently from the underlying persisted scored records using the recovered approved formula; do not introduce a new formula or threshold."
  - "Do not claim forecast quality, predictive edge, or profitability from this certification. It verifies scoring integrity only."
  - "If the deployed aggregation includes ineligible forecasts or scores are not persisted, preserve the failing evidence and create a separate remediation task."

affected_files_or_services:
  - "Futuris deployed service on IntelX-Server:8004."
  - "Exact Futuris service unit/systemd name: BLOCKED_SOURCE."
  - "Exact forecast-resolution worker/job: BLOCKED_SOURCE."
  - "Exact outcome source/provider and outcome identity schema: BLOCKED_SOURCE."
  - "Exact scoring implementation and approved formula: BLOCKED_SOURCE."
  - "Exact score persistence table/collection and score-state fields: BLOCKED_SOURCE."
  - "Exact accuracy aggregation query/endpoint and denominator definition: BLOCKED_SOURCE."

test_fixtures:
  - "A bounded set of genuinely matured production forecasts with persisted resolution dates."
  - "Actual outcome records for those forecasts from the authorised outcome source."
  - "At least one pending/immature/unresolved forecast, if one exists in the live store, to verify exclusion."
  - "Persisted score records and the aggregate accuracy result derived from them."
  - "Approved formula, eligibility rules, outcome-source identity, and schema fields: BLOCKED_SOURCE until recovered."
  - "Do not create artificial outcomes or alter historical forecast values to make the test deterministic."

resource_requirements:
  - "Read-only access to production forecast and score records."
  - "Authorised access to the actual outcome source used by Futuris."
  - "Access to the deployed scoring path and accuracy aggregation."
  - "Independent calculation or review capability using the approved formula."
  - "No deletion, rewriting, or backdating of forecast/outcome records."
  - "Exact access roles, database role, outcome provider, and evidence location: BLOCKED_SOURCE."

dependencies:
  - dependency_id: "BLOCKED_SOURCE: exact matured-forecast store dependency record ID not supplied"
    owning_lane: FUTURIS
    service_or_resource: "Persisted forecast records and resolution dates"
    required_state: "A bounded set of forecasts is genuinely matured under the authoritative resolution rule"
    exact_prerequisite: "Recover the forecast store, resolution-date field, and maturity semantics; identify actual records whose resolution dates have passed."
    independence: "This child can use previously stored forecasts; it does not assume TASK-FUT-01A has just completed."
  - dependency_id: "BLOCKED_SOURCE: exact real-outcome source dependency record ID not supplied"
    owning_lane: FUTURIS
    service_or_resource: "Authorised actual outcome data source"
    required_state: "Real outcomes for selected matured forecasts are available and independently verifiable"
    exact_prerequisite: "Recover the outcome provider/source, outcome identity, observation time, and mapping to the forecast's target/horizon."
    independence: "Outcome evidence must be independent of the scoring function's own generated score."
  - dependency_id: "BLOCKED_SOURCE: exact scoring-policy dependency record ID not supplied"
    owning_lane: FUTURIS
    service_or_resource: "Approved scoring eligibility and metric formula"
    required_state: "An authoritative scoring formula and eligible-population rule are already defined"
    exact_prerequisite: "Recover the existing approved formula and the precise states included in the scored-only aggregate; do not invent either."
    independence: "Independent recalculation must use the recovered rule, not a formula chosen by the executor."

dependency_status: "BLOCKED_SOURCE: matured-forecast schema, real outcome source, approved score formula, score persistence, and aggregate input rules must be recovered"

risk_level: "HIGH: incorrect scoring or denominator handling can create misleading claims about forecast accuracy and quality"

rollback_plan:
  - "This is a verification-first task; do not change the approved scoring formula, resolution rule, or historical forecast values."
  - "Do not fabricate or backfill actual outcomes."
  - "Do not delete or overwrite score records to force a clean test population."
  - "If a scoring or aggregation defect is found, preserve the original forecast, outcome, and score evidence and create a separate remediation task."
  - "If a production deployment is required for a separately approved correction, record the prior deployed SHA and follow the documented rollback process; exact deploy/rollback commands are BLOCKED_SOURCE."
  - "Any test-only query or scoring action must be read-only or idempotent under the existing production contract; exact idempotency semantics are BLOCKED_SOURCE and must be recovered before a repeat execution."
  - "Do not label an accuracy metric as restored or validated until persisted score state and independent recalculation agree."

acceptance_criteria:
  - ac_id: FUT01B-AC-01
    description: "The test population is limited to forecasts whose authoritative resolution dates have matured."
    given: >
      The deployed forecast store and authoritative resolution-date field/rule
      have been recovered, and candidate forecast records are available.
    when: >
      The executor selects the bounded scoring population for the live
      certification.
    then: >
      Only forecasts whose approved resolution dates have passed are marked
      eligible for scoring; immature records remain pending and are excluded.
    measurable_assertion: >
      Every selected record has a stored resolution date at or before the
      evaluation time under the authoritative timezone/rule. Any record whose
      date has not matured is absent from the eligible scoring set. Exact
      field name and maturity boundary are BLOCKED_SOURCE until recovered.
    evidence_to_capture:
      - "Candidate forecast IDs and persisted resolution dates."
      - "Evaluation timestamp and timezone."
      - "Authoritative maturity rule."
      - "Eligible versus pending population reconciliation."
    failure_condition: >
      An immature forecast is included; a forecast is treated as matured using
      a guessed date rule; or the eligibility set cannot be reconstructed
      from persisted forecast records.

  - ac_id: FUT01B-AC-02
    description: "Each eligible matured forecast is matched to a real outcome and receives a persisted score."
    given: >
      A forecast has matured, and its actual outcome is available from the
      authorised outcome source with a verifiable identity and observation
      time.
    when: >
      The deployed Futuris resolution/scoring path evaluates that forecast
      against the actual outcome.
    then: >
      The system stores an outcome linkage and score for the forecast, with
      enough information to identify the scored forecast and the outcome used.
    measurable_assertion: >
      Each eligible forecast in the bounded scoring set has a persisted score
      record linked to its forecast identity and actual outcome identity.
      No forecast is counted as scored based solely on a returned API value,
      in-memory calculation, or scoring-job completion status.
    evidence_to_capture:
      - "Original forecast record and its identity/horizon."
      - "Actual outcome source reference and observed value/time."
      - "Raw scoring execution receipt."
      - "Independent storage read-back of the persisted score and outcome linkage."
    failure_condition: >
      A score is not persisted; the outcome is fabricated, mismatched, or
      unavailable; the score cannot be linked to the original forecast; or
      only the scoring machinery's successful execution is demonstrated.

  - ac_id: FUT01B-AC-03
    description: "Immature, unresolved, or unscored forecasts are excluded from scored-only accuracy aggregates."
    given: >
      The forecast store contains the bounded eligible scored set and, where
      available, pending, immature, unresolved, or otherwise unscored records.
    when: >
      The deployed accuracy aggregation is queried for the same series,
      period, or population represented by the scoring test.
    then: >
      The aggregate uses only forecasts with valid persisted score state and
      excludes all pending, immature, unresolved, and unscored records.
    measurable_assertion: >
      The aggregate's input identities equal the eligible persisted scored
      identities and contain no pending, immature, unresolved, or unscored
      forecast. The denominator/sample count must reconcile to the actual
      included scored set under the approved formula.
    evidence_to_capture:
      - "Persisted status of each candidate forecast."
      - "Actual input identities or auditable query result for the aggregate."
      - "Scored-set versus aggregate-input reconciliation."
      - "Aggregate denominator/sample-count evidence."
    failure_condition: >
      Any pending, immature, unresolved, or unscored forecast contributes to
      the aggregate; the aggregate's input population cannot be identified;
      or the denominator does not reconcile to the persisted scored set.

  - ac_id: FUT01B-AC-04
    description: "Reported accuracy figures are reproducible from persisted scored forecasts using the approved formula."
    given: >
      At least one persisted scored forecast set and the authoritative
      scoring/accuracy formula have been recovered.
    when: >
      The executor independently recalculates the reported accuracy metric
      from the underlying forecast, actual outcome, and persisted score
      records.
    then: >
      The independently derived result reconciles to the deployed reported
      figure within the precision and rounding rules already defined by the
      implementation or approved specification.
    measurable_assertion: >
      The included input identities, formula, intermediate values, and final
      result are reproducible. Exact precision/rounding tolerances are
      BLOCKED_SOURCE unless documented; the executor must not invent a
      tolerance to obtain a pass.
    evidence_to_capture:
      - "Persisted scored forecast identities and actual outcome values."
      - "Authoritative formula and precision/rounding policy."
      - "Independent recalculation worksheet or script output."
      - "Deployed accuracy result and sample/denominator details."
    failure_condition: >
      The metric cannot be reproduced from persisted scored records; the
      calculation uses an unapproved formula; the aggregate includes
      unscored records; or a pass is declared using an invented tolerance.

  - ac_id: FUT01B-AC-05
    description: "The system reports accuracy as unmeasured when no eligible persisted scored forecasts exist."
    given: >
      The relevant aggregation scope has no eligible persisted scored
      forecasts, or all candidate forecasts remain pending, unresolved, or
      otherwise unscored.
    when: >
      The deployed accuracy result is requested for that scope.
    then: >
      The system reports an explicit unmeasured/not-available state, or the
      exact equivalent in the approved contract, rather than presenting a
      fabricated accuracy number.
    measurable_assertion: >
      The response/state explicitly indicates that no eligible scored sample
      exists and contains no accuracy value derived from zero rows, pending
      records, synthetic values, or a default fallback. Exact response field
      name is BLOCKED_SOURCE until recovered.
    evidence_to_capture:
      - "Underlying empty/no-eligible-scored-set query result."
      - "Raw accuracy response/state."
      - "Approved unmeasured-state contract or deployed schema."
      - "Evidence that no pending/unscored records contributed."
    failure_condition: >
      The system reports a numeric accuracy value without eligible persisted
      scores; silently treats an empty sample as zero or perfect accuracy;
      or returns a value derived from pending/unresolved forecasts.

live_proof_route:
  proof_route_id: FUT01B-LIVE-01
  proof_mode: PRODUCTION_LIVE
  target_host: IntelX-Server
  target_server: "IntelX-Server"
  target_service: "Futuris on IntelX-Server:8004; exact service unit/systemd name BLOCKED_SOURCE"
  target_environment: "Deployed live Futuris environment; canonical environment label BLOCKED_SOURCE"
  entrypoint: "BLOCKED_SOURCE: exact forecast-resolution/scoring entrypoint and accuracy aggregation path were not supplied"
  trigger: >
    Select already matured persisted forecast records with corresponding
    actual outcomes and observe the normal deployed resolution/scoring path
    and scored-only accuracy aggregation. Do not fabricate outcomes or
    rewrite forecast records.
  input_fixture: >
    A bounded set of genuinely matured production forecast records, their
    persisted resolution dates, and actual outcomes retrieved from the
    authorised outcome source. Exact source, record fields, and formula are
    BLOCKED_SOURCE until recovered.
  expected_observable_result: >
    Each eligible forecast has an actual outcome and durable score linkage;
    ineligible forecasts are excluded; and reported accuracy is reproducible
    solely from persisted scored records. An empty eligible scored set is
    represented as unmeasured.
  verification_method: >
    Independently retrieve forecast, outcome, score, and aggregate inputs.
    Reconcile the actual scored population against the aggregate denominator
    and independently recalculate the metric using the approved formula.
    Verify exclusion of immature, pending, unresolved, and unscored records.
    A scheduler status, health response, HTTP 200, or in-memory score is not
    proof.
  evidence_destination: "BLOCKED_SOURCE: canonical evidence directory/object-store path and receipt naming convention not supplied"
  safety_constraints:
    - "Use real persisted forecasts and actual outcomes only."
    - "Do not fabricate outcome values or backdate resolution dates."
    - "Do not alter forecasts, scoring formulas, or historical score records."
    - "Do not claim forecast quality, profitability, or a predictive edge from score machinery alone."
    - "Do not expose private records, credentials, or provider secrets."
    - "If scoring is not safely repeatable under the current implementation, do not rerun it until exact idempotency behaviour is recovered."
  cleanup_procedure:
    - "Do not delete or rewrite any forecast, outcome, score, or aggregate record."
    - "Remove only temporary read-only query/export files created for the certification when their identity is unambiguous."
    - "Retain all raw scoring, source outcome, persisted read-back, and independent calculation evidence."
    - "Exact cleanup commands and paths: BLOCKED_SOURCE."

status: DRAFT
claimable: false

lifecycle:
  implemented: false
  tested: false
  merged: false
  deployed: false
  production_verified: false
  prior_verified_status_inherited: false

evidence:
  merged_commit_sha: EVIDENCE-PENDING
  ci_run_url: EVIDENCE-PENDING
  deploy_proof: EVIDENCE-PENDING
  live_behavioral_probe: EVIDENCE-PENDING
  independent_verdict: EVIDENCE-PENDING

readiness:
  design_status: "SPLIT_DESIGN_COMPLETE"
  gemini_review: "PENDING"
  ready_for_pool: false
  blockers:
    - "Exact forecast resolution-date and maturity semantics."
    - "Exact real outcome provider/source and forecast-to-outcome identity mapping."
    - "Exact scoring path and approved score/accuracy formula."
    - "Exact score persistence schema and state values."
    - "Exact aggregate input/denominator rules and empty-sample contract."
    - "Repeat-scoring idempotency behaviour."
    - "Canonical evidence destination."
    - "Actual deployed commit, matching CI run URL, deployment receipt, and independent reviewer."
  admission_rule: >
    Do not admit to READY_POOL until the actual outcome source, scoring
    formula, persisted score schema, and scored-only aggregation contract
    are grounded and Gemini approves the proof route. A running scoring job
    or an accuracy number by itself is never proof.
