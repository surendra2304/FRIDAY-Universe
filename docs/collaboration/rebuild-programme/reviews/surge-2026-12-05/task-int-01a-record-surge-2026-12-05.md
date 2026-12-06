# SURGE FILING 2026-12-05 — record normalized to TASK-STANDARD-v1 shape by the surge preparer.
# Source: reviews/chatgpt-batch1c-split-designs-2026-12-04.md (Batch 1c Part 2 — six split designs,
# ChatGPT lane, authored 2026-12-04), record at source lines 28-395 (first of the file's two copies).
# Design authored by the Dec-4 reviewer lanes; substance not invented — gaps marked BLOCKED_SOURCE
# in the source remain BLOCKED_SOURCE here.
# Normalizations applied (no substance changed): recreation_batch set to RECREATE-SURGE-2026-12-05
# (source value "B1c-Part2"); created_at set to the surge filing date "2026-12-05" (design authored
# 2026-12-04); top-level target_host added from the record's own live_proof_route target_host
# (strict TASK-STANDARD-v1 enum value — check recorded: IntelX-Server is a valid enum member);
# lifecycle implemented/tested/merged/deployed normalized to false (source: NOT_VERIFIED /
# BLOCKED_SOURCE strings); the source's nested five_piece_evidence_contract (per-key BLOCKED_SOURCE
# references and PENDING result texts, source lines within 28-395) is normalized to the flat
# five EVIDENCE-PENDING keys below — full contract text remains in the source file.
# Status: DRAFT — not gated, not claimable, production_verified: false.

task_id: TASK-INT-01A
legacy_id: TASK-INT-01
title: "Certify IntelX fast-lane live alert delivery end-to-end: real breaking-news event through detection to owner receipt"
legacy_source_ids:
  - TASK-INT-01
source_record_url: "BLOCKED_SOURCE: canonical source-record URL for the original TASK-INT-01 was not supplied"
source_board_state: "BLOCKED_SOURCE: current board state of the parent record was not supplied"
recreation_batch: RECREATE-SURGE-2026-12-05
record_disposition: ACTIVE_RECREATE
duplicate_of: []
supersedes: []
original_status: "BLOCKED_SOURCE: original parent status was not supplied; no status is inherited"
original_evidence_summary: "BLOCKED_SOURCE: no original evidence summary, merge SHA, CI URL, deployment receipt, live probe, or independent verdict was supplied"
created_at: "2026-12-05"
schema_version: "1.1"

lane: INTELX
affected_agents:
  - INTELX
component: "IntelX fast-lane breaking-news detection and owner alert delivery; exact worker/module boundary BLOCKED_SOURCE"
task_type: "live behavioural certification"
task_class: live_service
priority: P2
scoreboard_tier: P2_HYGIENE
target_host: IntelX-Server
author: "ChatGPT (Systems & Evidence Architect)"
worker_queue: "BLOCKED_SOURCE: exact IntelX worker-queue name was not supplied"
assigned_worker: ""

problem_statement: >
  The parent certification combined two independently verifiable outcomes:
  successful delivery of a real breaking-news alert, and correct suppression
  of stale, duplicate, or kill-switch-blocked items. This child isolates only
  the positive live path. Without an end-to-end behavioural receipt, a detected
  event, a generated alert envelope, a successful HTTP response, or a running
  process could be mistaken for an alert that actually reached the owner.

user_impact: >
  The owner may miss a genuinely important breaking-news event if the
  detection-to-delivery path silently stops, routes incorrectly, or reports
  an alert as successful before the configured destination receives it.

desired_outcome: >
  One independently verified real breaking-news event is observed entering
  IntelX's deployed fast-lane, detected and converted into the expected alert,
  and received at the owner's configured destination. The evidence must link
  the source event, detection result, alert identity, delivery attempt, and
  actual owner receipt.

original_claim: >
  Certify IntelX's alert pipeline truthfulness: a real breaking-news event
  produces a real alert to the owner, and the fast-lane does not fire on stale
  or duplicate items.

canonical_claim: >
  When IntelX's deployed fast-lane processes an independently confirmed,
  genuinely breaking-news event that satisfies the currently approved
  freshness and alert-eligibility rules, the system must detect that event and
  deliver one traceable alert to the owner's configured destination, satisfying
  source-to-receipt correlation and the configured delivery-success condition,
  without claiming delivery merely from detection, queue insertion, an HTTP
  response, or an unconfirmed provider acknowledgement.

scope_in:
  - "The positive live path only: real event acquisition or ingestion, fast-lane detection, eligibility decision, alert creation, delivery dispatch, and owner receipt."
  - "One real, independently corroborated breaking-news event selected under an owner-approved test procedure."
  - "Correlation of the source event identifier or canonical event identity to the resulting alert and delivery receipt."
  - "Verification that the alert delivered to the configured owner destination contains the required event identity and source attribution."
  - "Verification of the actual deployed IntelX service and its real delivery integration; mocks are not acceptable as integration proof."
  - "Recording the observed processing and delivery timestamps. Any required maximum-latency threshold is BLOCKED_SOURCE unless an approved threshold is found."

scope_out:
  - "Stale-item suppression; assigned exclusively to TASK-INT-01B."
  - "Duplicate-item suppression; assigned exclusively to TASK-INT-01B."
  - "Kill-switch suppression; assigned exclusively to TASK-INT-01B."
  - "Changing alert prioritisation, source rankings, urgency rules, or delivery policy."
  - "Adding new feeds, notification providers, or owner destinations."
  - "Certifying all IntelX research, standing-watch, OSINT, or unrelated alert paths."
  - "Claiming a latency SLA or event coverage percentage not specified by an approved requirement."
  - "Repairing unrelated IntelX defects. Any required code correction must be separately recorded and reviewed."

expected_deliverables:
  - "A source-event-to-owner-receipt evidence record for the selected real breaking-news event."
  - "A raw behavioural probe receipt containing event identity, detection decision, alert identity, dispatch result, destination evidence, and timestamps."
  - "A clear pass/fail result for each applicable acceptance criterion."
  - "A deployed-commit and CI evidence pair corresponding to the code under test."
  - "A non-author independent verdict."
  - "A list of unresolved source/configuration gaps, with each gap marked BLOCKED_SOURCE."

estimated_worker_hours: 5
size_band: M
sizing_rationale: >
  Five focused hours are allocated to identify the real deployed path, select
  one genuine event, trace the event through detection and delivery, capture
  owner receipt, and assemble the evidence contract. This does not include
  waiting for a suitable news event or implementing a broad alert-system
  redesign. If the real route cannot be identified within this scope, the task
  remains BLOCKED_SOURCE rather than expanding beyond its estimate.

implementation_approach:
  - "Read the deployed IntelX configuration and service mapping before probing; do not assume that a related standing-watch path is the same as the fast-lane."
  - "Identify the actual fast-lane event source, ingestion entrypoint, eligibility decision, alert construction path, delivery provider, and owner destination. Record unknown identifiers as BLOCKED_SOURCE."
  - "Select one genuine breaking-news event and independently corroborate its event identity and publication/source timestamp."
  - "Follow that event through the deployed live system. Use event and alert correlation identifiers where the implementation provides them; if they do not exist, record the correlation gap and do not substitute a guessed identifier."
  - "Observe the actual destination. A detected event, alert object, queued delivery, provider API response, or service-health response alone is not proof of owner receipt."
  - "Capture raw source, worker, delivery, and recipient-side evidence with timestamps. Redact credentials and private notification content not needed for verification."
  - "Do not change suppression thresholds, delivery configuration, feed subscriptions, or notification permissions as part of this certification."
  - "If any criterion fails, preserve the failing receipt and raise a separately scoped remediation record; do not silently patch the service and certify the same run."

affected_files_or_services:
  - "IntelX deployed service on IntelX-Server:8005; related source material names IntelX.service."
  - "Exact fast-lane worker/module: BLOCKED_SOURCE."
  - "Exact ingestion/feed connector and event-source configuration: BLOCKED_SOURCE."
  - "Exact alert-delivery provider, transport, and owner destination: BLOCKED_SOURCE."
  - "Exact alert schema and correlation fields: BLOCKED_SOURCE."
  - "Exact deployed configuration and log locations: BLOCKED_SOURCE."

test_fixtures:
  - "One genuine, independently corroborated breaking-news event; exact source URL, event identifier, and source timestamp must be recorded at execution."
  - "Owner-approved live test procedure and alert destination; exact destination/channel is BLOCKED_SOURCE."
  - "A correlation record mapping the source event to the alert and the owner-side receipt."
  - "No fabricated event, synthetic success receipt, mocked notification provider, or substituted health check."

resource_requirements:
  - "Read-only access to the deployed IntelX service and its relevant logs."
  - "Authorised access to the real breaking-news source used by the fast-lane."
  - "Permission to observe the configured owner delivery destination."
  - "Existing deployment credentials must be used from the approved secret store; credentials must not be copied into task evidence."
  - "Exact access roles, provider account, and secret names: BLOCKED_SOURCE."

dependencies:
  - dependency_id: "BLOCKED_SOURCE: exact feed/connector dependency record ID not supplied"
    owning_lane: INTELX
    service_or_resource: "Real breaking-news event source and deployed fast-lane ingestion path"
    required_state: "Enabled, reachable, and processing the same live source path used by normal IntelX operation"
    exact_prerequisite: "Identify the configured source and prove that the selected event entered the deployed IntelX path; exact connector, endpoint, and configuration key are BLOCKED_SOURCE"
    independence: "This source dependency is required for the positive event path and is not a dependency on TASK-INT-01B suppression certification."
  - dependency_id: "BLOCKED_SOURCE: exact alert-delivery dependency record ID not supplied"
    owning_lane: INTELX
    service_or_resource: "Configured alert transport and owner destination"
    required_state: "Authorised and capable of receiving a real alert"
    exact_prerequisite: "Identify the deployed transport and obtain permission to observe the owner's receipt; exact provider/channel/account are BLOCKED_SOURCE"
    independence: "The destination must be observed independently of the IntelX process and its own delivery logs."

dependency_status: "BLOCKED_SOURCE: feed connector, alert transport, owner destination, and their canonical dependency IDs must be recovered before READY_POOL admission"

risk_level: "HIGH: a live test may create a real owner notification; a misconfigured probe could expose event content or generate duplicate notifications"

rollback_plan:
  - "This is a verification-first task; do not change production configuration or deploy code merely to make the acceptance test pass."
  - "If an accidental or duplicate notification occurs, stop further test triggers and preserve the delivery receipt for review."
  - "If a required implementation change is discovered, stop certification and create a separate remediation task."
  - "If a deployment is required for an approved correction, record the prior deployed SHA and use the documented deployment rollback procedure; exact deployment and rollback commands are BLOCKED_SOURCE."
  - "Do not delete event, alert, or delivery audit records."
  - "Do not revoke, rotate, or alter provider credentials as part of this task."

acceptance_criteria:
  - ac_id: INT01A-AC-01
    description: "A real breaking-news event is acquired or ingested by the deployed IntelX fast-lane."
    given: >
      The deployed IntelX fast-lane is configured against its real event source,
      and a genuinely breaking-news event has been independently corroborated.
      The exact source connector and event identity fields must be discovered
      before execution.
    when: >
      The selected event is observed entering the actual deployed ingestion path
      through the normal live mechanism.
    then: >
      The deployed system records the event with a traceable event identity
      and source provenance that can be correlated with the subsequent alert.
    measurable_assertion: >
      One selected real event is evidenced at the deployed ingestion boundary;
      the raw receipt contains its source reference, source timestamp, and
      system-side event identity or a documented BLOCKED_SOURCE gap where the
      implementation exposes no such identity.
    evidence_to_capture:
      - "Original source reference and publication/source timestamp."
      - "Raw deployed ingestion or event-journal record."
      - "IntelX event identity and correlation value, if present."
      - "Host and observation timestamp."
    failure_condition: >
      The event is not observed in the deployed ingestion path; the event is
      fabricated or cannot be independently corroborated; provenance is
      missing; or a test double is used in place of the deployed source path.

  - ac_id: INT01A-AC-02
    description: "The real event is positively detected and admitted by the fast-lane."
    given: >
      The selected event has entered the deployed ingestion path and satisfies
      the currently configured alert-eligibility policy.
    when: >
      The deployed fast-lane evaluates the event through its actual detection
      and eligibility logic.
    then: >
      The system records a positive detection/eligibility decision and creates
      the corresponding alert identity.
    measurable_assertion: >
      Exactly one corresponding positive detection and one alert identity are
      traceable to the selected event for this test execution; exact schema
      field names and any alert priority threshold are BLOCKED_SOURCE until
      recovered from the deployed implementation.
    evidence_to_capture:
      - "Raw detection/eligibility decision."
      - "Alert envelope or durable alert record."
      - "Event-to-alert correlation."
      - "Relevant worker log/journal lines."
    failure_condition: >
      No detection is produced for an eligible event; the alert is not created;
      the alert cannot be correlated to the source event; or the result is
      inferred only from an HTTP status, health response, or process state.

  - ac_id: INT01A-AC-03
    description: "The resulting alert is actually delivered to the configured owner destination."
    given: >
      A traceable alert has been created for the selected real event, and the
      configured owner destination has been identified and authorised for
      observation.
    when: >
      The deployed IntelX service performs its normal live delivery operation.
    then: >
      The owner receives the corresponding alert at the configured destination.
    measurable_assertion: >
      One owner-side receipt is captured and correlated to the alert identity
      created in INT01A-AC-02. Provider dispatch acknowledgement without
      destination-side receipt does not satisfy this criterion.
    evidence_to_capture:
      - "Raw delivery attempt and provider acknowledgement, if exposed."
      - "Independent destination-side receipt showing the alert arrived."
      - "Correlation between event, alert, and receipt."
      - "Dispatch and receipt timestamps."
    failure_condition: >
      The alert is only queued or dispatched but is not observed at the owner
      destination; the destination cannot be independently checked; or the
      receipt cannot be correlated to the selected real event.

  - ac_id: INT01A-AC-04
    description: "The live alert preserves the event's source identity and truthful content."
    given: >
      The owner-side alert receipt exists and can be compared with the
      independently corroborated source event.
    when: >
      The delivered alert is inspected against the source event and the
      deployed alert envelope.
    then: >
      The alert identifies the correct event and does not present invented,
      misattributed, or unsupported event details as facts.
    measurable_assertion: >
      The delivered alert's event identity and cited source match the selected
      event; every asserted event detail in the alert is traceable to the
      supplied source material or is explicitly labelled as inference.
      Exact mandatory alert fields are BLOCKED_SOURCE until the deployed schema
      is recovered.
    evidence_to_capture:
      - "Source event snapshot/reference."
      - "Delivered alert content with unnecessary private data redacted."
      - "Field-by-field source-to-alert comparison."
      - "Independent reviewer annotation for any ambiguous detail."
    failure_condition: >
      The alert references a different event, materially misstates the event,
      lacks source attribution required by the deployed schema, or presents
      unsupported assertions as verified facts.

  - ac_id: INT01A-AC-05
    description: "The proof package distinguishes detection, dispatch, and actual receipt."
    given: >
      The live run has produced event, detection, alert, and destination
      observations.
    when: >
      The executor assembles the certification receipt.
    then: >
      Each stage is independently evidenced and the final outcome is reported
      as delivered only when owner-side receipt is confirmed.
    measurable_assertion: >
      The receipt contains distinct evidence for ingestion, detection,
      alert creation, dispatch, and recipient-side arrival; no stage is
      represented solely by a health check, HTTP 200, or process-up result.
    evidence_to_capture:
      - "Timestamped stage-by-stage event trace."
      - "Owner-side delivery receipt."
      - "Host/service/build identity."
      - "Final pass/fail determination with unresolved gaps."
    failure_condition: >
      A stage is omitted, a downstream stage is inferred from an upstream
      acknowledgement, or the task reports delivery without a recipient-side
      receipt.

live_proof_route:
  proof_route_id: INT01A-LIVE-01
  proof_mode: PRODUCTION_LIVE
  target_host: IntelX-Server
  target_server: "IntelX-Server"
  target_service: "IntelX.service on IntelX-Server:8005; exact fast-lane worker/service boundary BLOCKED_SOURCE"
  target_environment: "Deployed live IntelX environment; canonical environment label BLOCKED_SOURCE"
  entrypoint: "BLOCKED_SOURCE: exact live feed ingestion entrypoint and fast-lane route were not supplied"
  trigger: >
    Observe one independently corroborated real breaking-news event enter the
    normal deployed IntelX source path and follow its processing without
    synthetic substitution.
  input_fixture: >
    One real event with source reference, source timestamp, and independently
    checked event identity. Exact feed/provider and input envelope are
    BLOCKED_SOURCE until recovered from live configuration.
  expected_observable_result: >
    One positive fast-lane detection, one correlated alert, and one actual
    owner-side receipt for the same event.
  verification_method: >
    Correlate raw source ingestion, deployed detection decision, alert record,
    delivery attempt, and independently observed owner receipt. Verify event
    identity and content against the original source. Do not treat HTTP 200,
    /health, process-up, or dispatch acknowledgement alone as proof.
  evidence_destination: "BLOCKED_SOURCE: canonical evidence directory/object-store path and receipt naming convention not supplied"
  safety_constraints:
    - "Use a genuine event; do not fabricate or misrepresent breaking news."
    - "Use only the owner's approved destination and test procedure."
    - "Limit the test to one selected event unless the owner explicitly authorises more."
    - "Do not expose credentials or private notification tokens in evidence."
    - "Do not alter source subscriptions, urgency thresholds, or live delivery policy."
  cleanup_procedure:
    - "Stop after the selected event has been traced and the owner receipt captured."
    - "Remove only temporary test annotations or temporary correlation markers created specifically for this run; retain audit evidence."
    - "Do not delete the real event, alert, or delivery history."
    - "If temporary markers cannot be safely distinguished from production records, leave them intact and document them."
    - "Exact cleanup command/path: BLOCKED_SOURCE."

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
    - "Exact live fast-lane entrypoint and worker/service boundary."
    - "Exact breaking-news feed/connector and event envelope."
    - "Exact alert schema and correlation identifiers."
    - "Owner delivery provider, destination, and independent receipt method."
    - "Canonical evidence destination."
    - "Actual deployed commit, matching CI run URL, deployment receipt, and independent reviewer."
  admission_rule: >
    Do not admit to READY_POOL until the live path and the evidence destination
    are identified and Gemini approves the complete proof route. A running
    IntelX process or successful health endpoint is not a substitute.
