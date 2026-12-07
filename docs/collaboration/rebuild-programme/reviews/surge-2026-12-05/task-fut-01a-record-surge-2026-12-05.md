# SURGE FILING 2026-12-05 — record normalized to TASK-STANDARD-v1 shape by the surge preparer.
# Source: reviews/chatgpt-batch1c-split-designs-2026-12-04.md (Batch 1c Part 2 — six split designs,
# ChatGPT lane, authored 2026-12-04), record at source lines 801-1190 (first of the file's two copies).
# Design authored by the Dec-4 reviewer lanes; substance not invented — gaps marked BLOCKED_SOURCE
# in the source remain BLOCKED_SOURCE here.
# Normalizations applied (no substance changed): recreation_batch set to RECREATE-SURGE-2026-12-05
# (source value "B1c-Part2"); created_at set to the surge filing date "2026-12-05" (design authored
# 2026-12-04); top-level target_host added from the record's own live_proof_route target_host
# (strict TASK-STANDARD-v1 enum value — check recorded: IntelX-Server is a valid enum member);
# lifecycle implemented/tested/merged/deployed normalized to false (source: NOT_VERIFIED /
# BLOCKED_SOURCE strings); the source's nested five_piece_evidence_contract (per-key BLOCKED_SOURCE
# references and PENDING result texts, source lines within 801-1190) is normalized to the flat
# five EVIDENCE-PENDING keys below — full contract text remains in the source file.
# Status: DRAFT — not gated, not claimable, production_verified: false.

task_id: TASK-FUT-01A
legacy_id: TASK-FUT-01
title: "Certify Futuris scheduled forecast production and persistence: each scheduled cycle creates and stores forecasts with resolution dates"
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
component: "Futuris forecast scheduler, forecast production, and forecast persistence; exact scheduler/storage implementation boundaries BLOCKED_SOURCE"
task_type: "live behavioural certification"
task_class: live_service
priority: P2
scoreboard_tier: P2_HYGIENE
target_host: IntelX-Server
author: "ChatGPT (Systems & Evidence Architect)"
worker_queue: "BLOCKED_SOURCE: exact Futuris worker-queue name was not supplied"
assigned_worker: ""

problem_statement: >
  The parent certification combined production of scheduled forecasts with
  later scoring of matured forecasts. This child isolates production and
  persistence. A scheduler process running, a scheduler endpoint responding,
  or an in-memory forecast object being created does not prove that a
  scheduled cycle actually ran, produced a forecast, and stored a durable
  record containing the resolution date required for later scoring.

user_impact: >
  If scheduled cycles fail silently, forecasts are not persisted, or their
  resolution dates are missing or incorrect, Futuris cannot provide a
  reliable history for later outcome resolution and scoring. The owner may
  incorrectly believe that forecast production is operating when only the
  scheduler machinery is alive.

desired_outcome: >
  At least one naturally scheduled live Futuris cycle is observed producing
  real forecast output, and every forecast produced within the bounded
  certification window is durably stored with a valid resolution date that
  can be retrieved later. The evidence must distinguish scheduled production
  from a manually invoked test or a synthetic in-memory object.

original_claim: >
  Futuris forecast production: the scheduler produces real forecasts on
  schedule and every forecast is stored with its resolution date for later
  scoring.

canonical_claim: >
  When the deployed Futuris scheduler reaches an eligible configured schedule
  boundary, the system must execute the scheduled forecast cycle, produce
  forecast records, and durably persist each produced forecast with its
  corresponding resolution date, satisfying a one-to-one reconciliation
  between forecasts produced and forecasts stored with valid resolution
  dates, without counting a manual invocation, an in-memory object, a health
  response, or an unlabelled synthetic forecast as successful scheduled
  production.

scope_in:
  - "One or more naturally scheduled forecast cycles on the deployed Futuris service."
  - "Evidence that the configured scheduler boundary was reached and the cycle actually executed."
  - "Real forecast production through the deployed production forecast path."
  - "Reconciliation of every forecast produced within the bounded certification window to a durable stored forecast record."
  - "Verification that every produced forecast record contains a valid resolution date corresponding to its configured forecast horizon or resolution rule."
  - "Read-back of stored records through an independent retrieval path."
  - "Truthful provenance for each forecast, including an explicit synthetic/unmeasured designation if the deployed pipeline supports such outputs."

scope_out:
  - "Scoring matured forecasts against actual outcomes; assigned exclusively to TASK-FUT-01B."
  - "Forecast accuracy, calibration, profitability, or model-quality claims."
  - "Changing forecast models, training data, scheduler cadence, or forecast horizons."
  - "Inventing a scheduler interval, resolution-date calculation, storage schema, or forecast-count threshold."
  - "Treating synthetic fixtures or in-memory forecast objects as live production forecasts."
  - "Testing every model, series, asset, or forecast category unless the approved source brief separately requires it."
  - "Repairing unrelated Futuris scheduler, storage, or model defects. Any required remediation must be separately recorded."

expected_deliverables:
  - "A timestamped receipt showing the natural scheduler boundary and completed forecast cycle."
  - "A list of all forecast records produced within the bounded test window."
  - "A durable storage read-back for every forecast in that list."
  - "Evidence that every corresponding stored record contains a valid resolution date."
  - "A reconciliation showing forecast-produced count equals forecast-stored-with-resolution-date count for the test window."
  - "A deployed-commit and CI evidence pair corresponding to the code under test."
  - "A non-author independent verdict."
  - "A list of unresolved schedule, schema, storage, and provenance gaps."

estimated_worker_hours: 5
size_band: M
sizing_rationale: >
  Five focused hours cover discovery of the actual scheduler and storage paths,
  observation of a naturally scheduled cycle, forecast-to-storage
  reconciliation, resolution-date validation, and evidence assembly. Time
  spent waiting for a future scheduler boundary is not worker effort. If the
  configured cycle cannot be observed within the available execution window,
  the result remains pending/BLOCKED_SOURCE rather than being replaced with a
  manual invocation and reported as a scheduled-cycle pass.

implementation_approach:
  - "Inspect the deployed Futuris configuration and identify the actual scheduler, schedule definition, forecast-generation path, and durable store."
  - "Recover the authoritative cadence, timezone, eligibility rules, and scheduler event/journal representation. Do not create an assumed schedule."
  - "Observe a naturally scheduled cycle. A manually invoked scheduler function or direct forecast API call may support diagnostics but cannot satisfy the scheduled-cycle criterion."
  - "Capture the complete set of forecast identities produced within the bounded observation window."
  - "Read the same forecast identities back from the durable store using the actual deployed storage path."
  - "For every produced forecast, verify that a resolution date is persisted, parses as a valid date/time representation, and corresponds to the forecast's configured resolution horizon/rule."
  - "Compare the stored record with the production output and confirm that no produced forecast in the test window is omitted from the persistence reconciliation."
  - "Inspect provenance fields so a synthetic or fallback output is not silently represented as a real model-backed production forecast. Exact provenance schema is BLOCKED_SOURCE."
  - "Do not score forecasts or claim forecast quality; scoring is TASK-FUT-01B."
  - "If a scheduler, persistence, or date-validation defect is discovered, preserve the failing evidence and create a separately scoped remediation task."

affected_files_or_services:
  - "Futuris deployed service on IntelX-Server:8004."
  - "Exact Futuris service unit/systemd name: BLOCKED_SOURCE."
  - "Exact scheduler job/module and schedule definition: BLOCKED_SOURCE."
  - "Exact forecast production entrypoint and model/provider selection: BLOCKED_SOURCE."
  - "Exact storage engine, database/table/collection, and record key: BLOCKED_SOURCE."
  - "Exact forecast resolution-date field and serialization format: BLOCKED_SOURCE."
  - "Exact scheduler journal/log and evidence locations: BLOCKED_SOURCE."

test_fixtures:
  - "Naturally scheduled live forecast cycle; an artificial/manual trigger is not a substitute."
  - "The full set of forecast IDs/output records produced during the observation window."
  - "Storage read-back for each produced forecast."
  - "Configured forecast horizon/resolution rule used to validate the stored resolution date."
  - "Exact schedule, record fields, and storage identifiers: BLOCKED_SOURCE until recovered."

resource_requirements:
  - "Read-only access to the deployed Futuris service, scheduler journal, and forecast store."
  - "Access to the authoritative scheduler configuration and service clock/timezone."
  - "Ability to retrieve forecast records independently from the production generation path."
  - "No production data deletion, store reset, or model retraining is required."
  - "Exact permissions, database role, and evidence location: BLOCKED_SOURCE."

dependencies:
  - dependency_id: "BLOCKED_SOURCE: exact Futuris scheduler dependency record ID not supplied"
    owning_lane: FUTURIS
    service_or_resource: "Deployed Futuris scheduler"
    required_state: "Enabled, configured, and able to execute its natural schedule on IntelX-Server"
    exact_prerequisite: "Recover the authoritative schedule, timezone, eligible cycle definition, and actual scheduler journal. The service being active is not proof that a cycle ran."
    independence: "This dependency supports scheduled production and does not depend on scoring."
  - dependency_id: "BLOCKED_SOURCE: exact forecast-provider/model dependency record ID not supplied"
    owning_lane: FUTURIS
    service_or_resource: "Configured forecast production path and its source data"
    required_state: "Available to the deployed scheduled cycle and truthfully identified in forecast provenance"
    exact_prerequisite: "Recover the production model/provider and the deployed fallback/synthetic behaviour. Do not assume a provider or count synthetic output as real production."
    independence: "This dependency supports generation only; it is not evidence of persistence or scoring."
  - dependency_id: "BLOCKED_SOURCE: exact Futuris forecast-store dependency record ID not supplied"
    owning_lane: FUTURIS
    service_or_resource: "Durable forecast storage and independent read-back path"
    required_state: "Available for writes and independent retrieval of the records created by the scheduled cycle"
    exact_prerequisite: "Recover the canonical storage path, record identity, and resolution-date field."
    independence: "Storage evidence must be read independently of the scheduler's in-memory success response."

dependency_status: "BLOCKED_SOURCE: scheduler definition, production forecast path, storage schema, and resolution-date field must be recovered"

risk_level: "MEDIUM: scheduler observation is read-only, but accidental manual triggers or store modifications could create misleading forecasts or corrupt later scoring inputs"

rollback_plan:
  - "This is a verification-first task; do not change the production scheduler cadence, model settings, or forecast horizon."
  - "Do not manually trigger additional production cycles merely to replace a missed scheduled boundary."
  - "Do not delete, rewrite, or backdate stored forecast records."
  - "If a production code correction is necessary, stop certification, preserve all forecast records, and create a separate remediation task."
  - "If a deployment is required for an approved correction, record the prior deployed SHA and use the documented rollback mechanism; exact deploy/rollback commands are BLOCKED_SOURCE."
  - "Retain the scheduler journal and all forecast IDs involved in the proof."
  - "No database restore or destructive cleanup is authorised by this task."

acceptance_criteria:
  - ac_id: FUT01A-AC-01
    description: "A naturally scheduled Futuris cycle executes at the configured schedule boundary."
    given: >
      The deployed scheduler configuration, timezone, and next eligible
      schedule boundary have been recovered from an authoritative source.
    when: >
      The deployed Futuris scheduler reaches that naturally occurring
      configured boundary without a manual scheduler invocation.
    then: >
      The scheduler records an actual cycle execution with a traceable cycle
      identity or equivalent authoritative journal evidence.
    measurable_assertion: >
      At least one naturally scheduled cycle is observed, with its configured
      boundary time and actual execution time captured. The exact acceptable
      scheduling tolerance is BLOCKED_SOURCE unless an approved schedule
      tolerance exists.
    evidence_to_capture:
      - "Authoritative schedule configuration and timezone."
      - "Scheduler journal/event proving the natural cycle boundary."
      - "Cycle execution record and timestamp."
      - "Host and deployed service/build identity."
    failure_condition: >
      No natural scheduled cycle is observed; only a manual/API invocation is
      shown; schedule or timezone is guessed; or a running process/health
      endpoint is presented as proof of execution.

  - ac_id: FUT01A-AC-02
    description: "The scheduled cycle produces forecast output through the deployed production path."
    given: >
      A naturally scheduled cycle has executed, and the configured forecast
      production path is available under its normal production settings.
    when: >
      The cycle completes its forecast-generation work.
    then: >
      The deployed production path produces forecast records attributable to
      that scheduler cycle.
    measurable_assertion: >
      At least one forecast record is produced and linked to the observed
      cycle. Its provenance must be visible or explicitly BLOCKED_SOURCE;
      synthetic/fallback output must never be silently counted as real
      model-backed output.
    evidence_to_capture:
      - "Cycle identity and start/completion timestamps."
      - "Raw forecast output and forecast identity/keys."
      - "Production provider/model provenance fields, if exposed."
      - "Any explicit fallback/synthetic status."
    failure_condition: >
      The cycle produces no forecast; the output cannot be linked to the
      scheduled cycle; output exists only in a mocked/in-memory fixture; or
      synthetic/fallback output is presented as real production output.

  - ac_id: FUT01A-AC-03
    description: "Every forecast produced in the certification window is durably stored."
    given: >
      The full set of forecasts produced by the observed scheduled cycle or
      bounded test window has been captured.
    when: >
      The executor retrieves the corresponding records independently from
      the deployed Futuris forecast store.
    then: >
      Every produced forecast has a matching durable stored record.
    measurable_assertion: >
      The number of produced forecast identities equals the number of
      independently read-back stored forecast identities for the test window,
      with no missing identity and no unexplained duplicate. Exact record
      keys and storage location are BLOCKED_SOURCE until recovered.
    evidence_to_capture:
      - "Complete list of forecast identities produced by the cycle."
      - "Independent storage read-back for every identity."
      - "Produced-to-stored reconciliation table."
      - "Storage read timestamp and deployed database/service identity."
    failure_condition: >
      Any produced forecast is missing from durable storage; only an in-memory
      object or success response is shown; records cannot be independently
      read back; or the reconciliation omits produced records.

  - ac_id: FUT01A-AC-04
    description: "Every stored forecast has a valid resolution date for later scoring."
    given: >
      All forecast records produced during the certification window have been
      independently retrieved from the durable store, and the configured
      resolution horizon/rule has been recovered.
    when: >
      The executor validates the resolution-date value of every stored
      forecast against its corresponding forecast horizon or approved
      resolution rule.
    then: >
      Every stored forecast has a present, parseable, semantically valid
      resolution date that can be used by a later scoring process.
    measurable_assertion: >
      For every forecast in the test window, the stored resolution date is
      non-null, parseable, and consistent with the authoritative horizon/
      resolution rule; no forecast is counted as complete when this field is
      missing or invalid. Exact field name and derivation rule are
      BLOCKED_SOURCE until recovered.
    evidence_to_capture:
      - "Read-back of the exact stored resolution-date field for each forecast."
      - "Authoritative horizon/resolution rule."
      - "Per-record validation result."
      - "A reconciliation of produced records to stored records with valid dates."
    failure_condition: >
      Any stored forecast lacks a resolution date; the value is not parseable;
      the date conflicts with the approved forecast horizon; the field is
      populated with a guessed default; or the exact resolution rule cannot
      be recovered and the executor assumes one.

  - ac_id: FUT01A-AC-05
    description: "The certification report distinguishes production from persistence and does not claim scoring or forecast quality."
    given: >
      Scheduler execution, forecast generation, storage read-back, and
      resolution-date checks have been recorded.
    when: >
      The executor assembles the final task receipt.
    then: >
      The receipt states separately whether scheduling, generation,
      persistence, and resolution-date requirements passed, and makes no
      forecast-quality or accuracy claim.
    measurable_assertion: >
      The receipt contains one result for each of the four stages and does
      not mark any forecast as scored or accurate merely because it was
      produced or stored.
    evidence_to_capture:
      - "Stage-by-stage result table."
      - "Forecast/store/date reconciliation."
      - "Explicit scope boundary stating scoring is TASK-FUT-01B."
      - "Independent reviewer confirmation."
    failure_condition: >
      The report conflates scheduler operation with forecast success,
      forecast production with durable persistence, or production/persistence
      with scoring or forecast quality.

live_proof_route:
  proof_route_id: FUT01A-LIVE-01
  proof_mode: PRODUCTION_LIVE
  target_host: IntelX-Server
  target_server: "IntelX-Server"
  target_service: "Futuris on IntelX-Server:8004; exact service unit/systemd name BLOCKED_SOURCE"
  target_environment: "Deployed live Futuris environment; canonical environment label BLOCKED_SOURCE"
  entrypoint: "BLOCKED_SOURCE: exact scheduler entrypoint and schedule/job identifier were not supplied"
  trigger: >
    Observe the next eligible natural scheduler boundary and follow that
    scheduled cycle through production generation and persistence. Do not
    replace the schedule trigger with a direct API call or manual job kick.
  input_fixture: >
    Production inputs naturally selected by the deployed scheduler. Exact
    source-data set, forecast model/provider, and cycle fixture identifiers
    are BLOCKED_SOURCE until recovered from the deployed configuration.
  expected_observable_result: >
    A naturally scheduled cycle produces forecast records; each produced
    record is independently read back from durable storage with a valid
    resolution date corresponding to its forecast horizon/resolution rule.
  verification_method: >
    Correlate the scheduler's authoritative cycle record with production
    forecast output and independent storage read-back. Reconcile every
    produced forecast identity to a stored record and validate the resolution
    date for every record. Do not use HTTP 200, /health, process-up, or a
    manual invocation as proof of a naturally scheduled cycle.
  evidence_destination: "BLOCKED_SOURCE: canonical evidence directory/object-store path and receipt naming convention not supplied"
  safety_constraints:
    - "Observe natural scheduler activity; do not change cadence or trigger extra production cycles."
    - "Do not alter forecast inputs, provider/model configuration, or horizons."
    - "Do not label synthetic or fallback output as real production output."
    - "Do not modify or delete forecast-store records."
    - "Do not make forecast-accuracy or profitability claims."
    - "Do not expose database credentials or provider secrets in evidence."
  cleanup_procedure:
    - "No production records are to be deleted or rewritten."
    - "Remove only temporary read-only query artifacts created for the certification, if their identity is unambiguous."
    - "Retain scheduler journals, forecast identities, and resolution-date validation receipts."
    - "Exact log, query, and cleanup locations: BLOCKED_SOURCE."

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
    - "Authoritative scheduler cadence, timezone, boundary, and job identity."
    - "Exact forecast production path and model/provider provenance rules."
    - "Exact forecast storage engine, schema, record identity, and independent read-back path."
    - "Exact resolution-date field and approved derivation rule."
    - "Canonical evidence destination."
    - "Actual deployed commit, matching CI run URL, deployment receipt, and independent reviewer."
  admission_rule: >
    Do not admit to READY_POOL until the scheduler, production, storage, and
    resolution-date paths are identified and Gemini approves the proof route.
    A manual forecast invocation, health check, or in-memory output cannot
    satisfy the scheduled-production requirement.
