# SURGE FILING 2026-12-05 — record normalized to TASK-STANDARD-v1 shape by the surge preparer.
# Source: reviews/chatgpt-batch1c-split-designs-2026-12-04.md (Batch 1c Part 2 — six split designs,
# ChatGPT lane, authored 2026-12-04), record at source lines 402-785 (first of the file's two copies).
# Design authored by the Dec-4 reviewer lanes; substance not invented — gaps marked BLOCKED_SOURCE
# in the source remain BLOCKED_SOURCE here.
# Normalizations applied (no substance changed): recreation_batch set to RECREATE-SURGE-2026-12-05
# (source value "B1c-Part2"); created_at set to the surge filing date "2026-12-05" (design authored
# 2026-12-04); top-level target_host added from the record's own live_proof_route target_host
# (strict TASK-STANDARD-v1 enum value — check recorded: IntelX-Server is a valid enum member);
# lifecycle implemented/tested/merged/deployed normalized to false (source: NOT_VERIFIED /
# BLOCKED_SOURCE strings); the source's nested five_piece_evidence_contract (per-key BLOCKED_SOURCE
# references and PENDING result texts, source lines within 402-785) is normalized to the flat
# five EVIDENCE-PENDING keys below — full contract text remains in the source file.
# Status: DRAFT — not gated, not claimable, production_verified: false.

task_id: TASK-INT-01B
legacy_id: TASK-INT-01
title: "Certify IntelX fast-lane negative controls: stale events, duplicate events, and engaged kill switch never alert the owner"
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
component: "IntelX fast-lane freshness, deduplication, and kill-switch controls; exact implementation boundaries BLOCKED_SOURCE"
task_type: "live behavioural certification"
task_class: live_service
priority: P2
scoreboard_tier: P2_HYGIENE
target_host: IntelX-Server
author: "ChatGPT (Systems & Evidence Architect)"
worker_queue: "BLOCKED_SOURCE: exact IntelX worker-queue name was not supplied"
assigned_worker: ""

problem_statement: >
  The parent certification combined successful alert delivery with three
  negative controls. This child isolates the controls and proves that stale
  items, duplicate items, and items processed while the kill switch is engaged
  do not produce an owner alert. Without negative-path proof, a functioning
  positive path could still create false, repeated, or explicitly disabled
  notifications.

user_impact: >
  False or repeated breaking-news notifications reduce trust in IntelX and can
  cause the owner to miss important alerts. An alert emitted while the
  kill switch is engaged violates the system's explicit suppression control.

desired_outcome: >
  The deployed IntelX fast-lane suppresses each of the three ineligible
  conditions independently, records a traceable suppression reason, and
  produces no owner-side alert or external alert-delivery side effect for the
  suppressed attempt.

original_claim: >
  Certify IntelX's alert pipeline truthfulness: a real breaking-news event
  produces a real alert to the owner, and the fast-lane does not fire on stale
  or duplicate items.

canonical_claim: >
  When IntelX's deployed fast-lane evaluates an item that is stale under the
  approved freshness policy, is a duplicate of an already processed event, or
  is received while the kill switch is engaged, the system must record the
  corresponding suppression decision and produce no owner alert, satisfying
  zero new owner-side alert receipts and zero alert-delivery dispatches for
  each suppressed attempt, without suppressing an otherwise eligible fresh
  unique event or bypassing the engaged kill switch.

scope_in:
  - "Stale-event negative control: an item beyond the currently approved freshness window must be suppressed."
  - "Duplicate-event negative control: a repeated representation of an already processed event must not generate a second alert."
  - "Kill-switch negative control: an otherwise eligible event processed while the kill switch is engaged must not generate an alert."
  - "Verification of the deployed fast-lane's actual suppression decisions and audit reasons."
  - "Verification of the absence of new owner-side alert receipts and outbound alert dispatches for each suppressed attempt."
  - "A bounded legitimate-event control where required to prove that the suppression test is not passing because the entire alert pipeline is disabled."
  - "Persistence of duplicate-suppression state across the actual lifecycle boundary if the implementation claims that behaviour; exact persistence boundary is BLOCKED_SOURCE."

scope_out:
  - "Positive breaking-news end-to-end certification; assigned to TASK-INT-01A."
  - "Changes to freshness thresholds, deduplication windows, canonical event identity rules, or kill-switch policy."
  - "A broad stress/load test of the alert pipeline."
  - "Certification of unrelated IntelX research, standing-watch, OSINT, or notification services."
  - "Inventing a stale age threshold, duplicate retention period, or kill-switch configuration value."
  - "Creating or modifying owner-facing alerts for unrelated events."
  - "Fixing unrelated suppression defects; remediation must be separately recorded."

expected_deliverables:
  - "A stale-item suppression receipt showing the item was classified stale and no alert was dispatched."
  - "A duplicate-item receipt showing the repeated event was classified duplicate and no second alert was dispatched."
  - "A kill-switch receipt showing the effective kill-switch state and no alert dispatch while engaged."
  - "Independent destination-side evidence confirming no new owner alert was received for each suppressed attempt."
  - "A raw behavioural probe with before/after alert and delivery counts or equivalent independently verifiable receipt evidence."
  - "A deployed-commit and CI evidence pair corresponding to the code under test."
  - "A non-author independent verdict."

estimated_worker_hours: 5
size_band: M
sizing_rationale: >
  Five focused hours cover three isolated negative-control executions, the
  required destination-side absence checks, a bounded valid-event control,
  and evidence assembly. The configured freshness rule, deduplication
  identity/retention, and kill-switch representation must be discovered rather
  than designed within this task. If the system does not expose the required
  controls or independent delivery evidence, the task remains BLOCKED_SOURCE
  and must not be expanded into a redesign.

implementation_approach:
  - "Inspect the deployed IntelX configuration and actual alert pipeline before preparing any negative fixture."
  - "Recover the approved freshness threshold and exact stale-time basis. If neither is documented nor discoverable from authoritative deployed configuration, do not invent one; block stale-item execution."
  - "Recover the deployed canonical event identity and duplicate retention/state rules. Use the real deduplication path, not an in-memory test double."
  - "Recover the effective kill-switch control and its authoritative engaged state. A guessed environment variable or similarly named flag is not sufficient."
  - "Run each negative condition as a separate controlled case through the deployed fast-lane path."
  - "For duplicate suppression, use one eligible control item that is permitted to create a single test alert at the owner-approved destination, then replay the same canonical event and prove that the second attempt produces no delivery. If a real owner alert is not authorised, do not run this sequence until a safe owner-approved control procedure exists."
  - "For stale and kill-switch cases, use controlled source envelopes through the deployed processing path and observe the real alert-delivery boundary without sending a notification."
  - "For every negative case, inspect both the IntelX suppression record and the independent destination/delivery evidence. Absence of a log line alone is not sufficient."
  - "Do not toggle the production kill switch without explicit owner approval and a documented restoration procedure."
  - "If any condition dispatches an alert, stop further test execution, preserve evidence, and record a failed result; do not clean the evidence or silently patch the control."

affected_files_or_services:
  - "IntelX deployed service on IntelX-Server:8005; related source material names IntelX.service."
  - "Exact fast-lane worker/module: BLOCKED_SOURCE."
  - "Freshness policy/configuration key and timestamp basis: BLOCKED_SOURCE."
  - "Deduplication identity, state store, and retention configuration: BLOCKED_SOURCE."
  - "Kill-switch control, effective state representation, and precedence: BLOCKED_SOURCE."
  - "Alert-delivery provider and owner destination: BLOCKED_SOURCE."
  - "Exact audit and suppression-reason schema: BLOCKED_SOURCE."

test_fixtures:
  - "Stale case: a controlled item whose source timestamp is beyond the recovered approved freshness window."
  - "Duplicate case: one eligible event followed by a second submission with the same canonical event identity."
  - "Kill-switch case: an otherwise eligible item submitted while the authoritative kill-switch state is engaged."
  - "Optional bounded positive control: one eligible fresh unique item, only if necessary and explicitly authorised to send one owner alert."
  - "Exact source envelope, identity fields, stale threshold, and kill-switch value: BLOCKED_SOURCE until recovered."

resource_requirements:
  - "Read-only access to the deployed IntelX service, configuration, logs, deduplication store, and alert-delivery evidence."
  - "Permission to run controlled negative fixtures through the real deployed processing path."
  - "Owner approval before any test case capable of sending a real notification or changing the kill-switch state."
  - "Independent access to observe the configured owner destination and alert-delivery boundary."
  - "Exact access roles, secret names, and safe fixture injection mechanism: BLOCKED_SOURCE."

dependencies:
  - dependency_id: "BLOCKED_SOURCE: exact freshness-policy dependency record ID not supplied"
    owning_lane: INTELX
    service_or_resource: "Deployed fast-lane freshness policy"
    required_state: "An authoritative, documented freshness rule is active and can be observed by the deployed worker"
    exact_prerequisite: "Recover the approved maximum age, source timestamp basis, timezone/clock handling, and effective configuration. If unavailable, stale-item acceptance remains BLOCKED_SOURCE."
    independence: "The freshness rule is required only for the stale-item negative control; it does not depend on the positive-delivery task being completed."
  - dependency_id: "BLOCKED_SOURCE: exact deduplication dependency record ID not supplied"
    owning_lane: INTELX
    service_or_resource: "Deployed fast-lane canonical identity and deduplication state"
    required_state: "A duplicate is recognisable by the actual production identity and state mechanism"
    exact_prerequisite: "Recover the canonical event identity and retention/reset boundary; test a repeat of the same event through the real deduplication path."
    independence: "This dependency is specific to duplicate suppression."
  - dependency_id: "BLOCKED_SOURCE: exact kill-switch dependency record ID not supplied"
    owning_lane: INTELX
    service_or_resource: "Deployed fast-lane kill-switch"
    required_state: "The authoritative engaged state is identifiable and suppresses dispatch"
    exact_prerequisite: "Recover the actual control, state semantics, and safe owner-authorised way to exercise it."
    independence: "This dependency is specific to kill-switch suppression and must not be replaced with a guessed flag."
  - dependency_id: "BLOCKED_SOURCE: exact alert-delivery dependency record ID not supplied"
    owning_lane: INTELX
    service_or_resource: "Owner alert destination and dispatch/audit evidence"
    required_state: "The delivery boundary and recipient-side receipt can be observed independently"
    exact_prerequisite: "Identify the actual provider, destination, and independent method for confirming that no alert was delivered."
    independence: "Destination-side evidence must be independent of the IntelX suppression log."

dependency_status: "BLOCKED_SOURCE: freshness rule, deduplication identity/state, kill-switch control, and independently observable delivery destination must be recovered"

risk_level: "HIGH: test execution can create real owner notifications or accidentally leave the production kill switch engaged"

rollback_plan:
  - "Do not modify the freshness threshold, deduplication retention, event identity algorithm, or kill-switch policy during certification."
  - "Do not toggle the live kill switch unless owner approval and an exact restoration procedure are recorded before execution."
  - "If the kill switch is engaged for the test, restore its exact prior state immediately after the controlled case and independently verify that restoration."
  - "If any negative case sends an alert, stop subsequent cases and preserve the alert and dispatch evidence."
  - "If a production change is required, stop this certification and create a separate remediation record; deploy rollback must use the documented prior SHA and deployment procedure."
  - "Do not delete or reset the production deduplication store to manufacture a passing test."
  - "Exact state-store backup, restoration, and cleanup commands: BLOCKED_SOURCE."

acceptance_criteria:
  - ac_id: INT01B-AC-01
    description: "An item stale under the approved freshness policy is suppressed without alert creation or delivery."
    given: >
      The deployed freshness rule has been recovered from an authoritative
      source, and a controlled item can be created with a timestamp beyond
      that rule's accepted age. The exact numeric threshold and timestamp
      basis are BLOCKED_SOURCE until recovered.
    when: >
      The stale item is submitted through the real deployed fast-lane
      ingestion and eligibility path.
    then: >
      The system classifies the item as stale, records a suppression decision,
      and does not create or dispatch an owner alert for that item.
    measurable_assertion: >
      One stale test item produces one traceable stale/suppressed decision,
      zero new alert dispatches for its identity, and zero new owner-side
      receipts attributable to that test item. The threshold must be the
      actual approved value, not a value invented for the test.
    evidence_to_capture:
      - "Authoritative freshness policy and effective deployed configuration."
      - "Stale fixture source timestamp and the time it was evaluated."
      - "Raw suppression decision and reason."
      - "Before/after alert and dispatch evidence."
      - "Independent owner-destination observation covering the test window."
    failure_condition: >
      The stale item is accepted, an alert is created or dispatched, the
      destination receives an alert, or the executor chooses an unapproved
      threshold to obtain a passing result. If the threshold cannot be
      recovered, mark BLOCKED_SOURCE rather than pass or fail by guesswork.

  - ac_id: INT01B-AC-02
    description: "A duplicate of an already processed event does not create a second alert."
    given: >
      The deployed canonical event identity and deduplication state mechanism
      have been recovered. One eligible event has already been processed
      through the real pipeline; any owner alert used to seed this test must
      be explicitly authorised.
    when: >
      The same event is submitted again through the deployed fast-lane using
      the actual duplicate identity recognised by the system.
    then: >
      The repeated submission is classified as duplicate and produces no
      second alert or delivery dispatch.
    measurable_assertion: >
      The first eligible control event may produce at most one authorised
      alert; the repeated event produces zero additional owner alerts and
      zero additional delivery dispatches. The duplicate classification must
      be traceable to the same canonical event identity.
    evidence_to_capture:
      - "First event and, if authorised, its single owner-side alert receipt."
      - "Second submission's source/event identity and timestamp."
      - "Raw duplicate suppression decision."
      - "Before/after delivery count or equivalent provider/destination receipt evidence."
      - "Deduplication state evidence without destructive reset."
    failure_condition: >
      The duplicate is treated as a new event and an additional alert is
      created, dispatched, or received; the test uses a different event
      identity while claiming it is a duplicate; or deduplication is proven
      only with a mock/in-memory substitute.

  - ac_id: INT01B-AC-03
    description: "An otherwise eligible item is suppressed while the kill switch is engaged."
    given: >
      The authoritative kill-switch control and its engaged state have been
      recovered. The test item independently satisfies the normal freshness
      and uniqueness rules.
    when: >
      The otherwise eligible item is submitted through the real deployed
      fast-lane while the kill switch is engaged.
    then: >
      The system records that the kill switch prevented alerting and produces
      no alert dispatch or owner-side receipt for the test item.
    measurable_assertion: >
      The effective kill-switch state is evidenced as engaged at evaluation
      time; the item receives a kill-switch suppression decision; and there
      are zero new alert dispatches and zero owner-side receipts attributable
      to that item.
    evidence_to_capture:
      - "Authoritative kill-switch configuration/state before, during, and after the test."
      - "Evidence that the test item was otherwise eligible."
      - "Raw kill-switch suppression decision."
      - "Delivery boundary and owner-destination evidence showing no alert."
      - "Evidence that the original kill-switch state was restored if it was changed."
    failure_condition: >
      The event is detected and dispatched despite the engaged kill switch;
      the effective kill-switch state cannot be demonstrated; the item was
      also stale or duplicate and therefore does not isolate the kill-switch
      control; or the original state is not restored after an approved change.

  - ac_id: INT01B-AC-04
    description: "Negative-control results are not false passes caused by a globally disabled alert path."
    given: >
      The three negative-control cases have been prepared, and an owner-
      authorised fresh, unique control item can be used without violating the
      notification safety constraints.
    when: >
      The bounded control item is evaluated under normal enabled conditions,
      with the kill switch disengaged and the item fresh and unique.
    then: >
      The system demonstrates that the alert path remains capable of
      processing an eligible item, while the stale, duplicate, and kill-switch
      cases remain individually suppressed.
    measurable_assertion: >
      The fresh unique control is positively accepted by the deployed
      eligibility logic; if a real owner alert is authorised, at most one
      owner receipt is correlated to it. Each negative case remains at zero
      dispatches and zero owner receipts. If no safe positive control can be
      authorised, the criterion is BLOCKED_SOURCE rather than presumed pass.
    evidence_to_capture:
      - "Fresh unique control fixture and eligibility decision."
      - "Owner approval for any real notification."
      - "Control event alert/delivery evidence, if authorised."
      - "Independent comparison with the three negative-control receipts."
    failure_condition: >
      The control item is not eligible under the actual policy, the whole
      alert path is disabled and therefore makes negative cases vacuously
      pass, or a control notification is emitted without owner approval.

live_proof_route:
  proof_route_id: INT01B-LIVE-01
  proof_mode: CONTROLLED_REPLAY
  target_host: IntelX-Server
  target_server: "IntelX-Server"
  target_service: "IntelX.service on IntelX-Server:8005; exact fast-lane worker/service boundary BLOCKED_SOURCE"
  target_environment: "Deployed live IntelX environment using owner-approved controlled inputs; canonical environment label BLOCKED_SOURCE"
  entrypoint: "BLOCKED_SOURCE: exact deployed ingestion/replay entrypoint and fixture injection method were not supplied"
  trigger: >
    Submit three isolated controlled cases through the real deployed fast-lane:
    stale item, repeated canonical event, and otherwise-eligible item while
    the authoritative kill switch is engaged. Run the bounded enabled control
    only under explicit owner authorisation.
  input_fixture: >
    Stale fixture beyond the authoritative freshness window; a duplicate
    matching an already processed canonical event identity; and a fresh,
    unique otherwise-eligible event while the kill switch is engaged. Exact
    schema, threshold, event identity, and kill-switch value are BLOCKED_SOURCE.
  expected_observable_result: >
    Each negative case records the correct suppression reason, with zero
    alert dispatches and zero owner-side receipts attributable to the
    suppressed item. The bounded positive control confirms that the whole
    alert path is not disabled, if it is safe and authorised to run.
  verification_method: >
    Inspect the actual deployed decision/audit records, delivery dispatch
    boundary, deduplication state, effective kill-switch state, and independent
    owner-destination evidence. Compare before/after alert and delivery
    records for each item. No mocks, /health checks, HTTP 200 responses, or
    process-up observations may satisfy any criterion.
  evidence_destination: "BLOCKED_SOURCE: canonical evidence directory/object-store path and receipt naming convention not supplied"
  safety_constraints:
    - "Use controlled inputs through the real deployed processing path; do not substitute a unit-test mock for integration proof."
    - "Do not change the production freshness or duplicate policy."
    - "Do not toggle the production kill switch without explicit owner approval."
    - "Do not run a duplicate-seed event that sends an owner alert unless that single alert is explicitly authorised."
    - "Do not publish credentials, private alert content, or secret state values."
    - "Stop immediately if a suppressed test item produces an outbound delivery."
  cleanup_procedure:
    - "Restore the kill-switch state to the exact pre-test value if an approved test changed it."
    - "Do not delete or reset production deduplication state."
    - "Retain suppression and delivery audit records."
    - "Remove only temporary fixtures or markers created for this test when their identity is unambiguous and removal is approved."
    - "Exact fixture and cleanup paths/commands: BLOCKED_SOURCE."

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
    - "Exact deployed freshness threshold, timestamp basis, and policy source."
    - "Exact duplicate identity, deduplication store, retention, and state-reset boundaries."
    - "Exact kill-switch control, engaged-state semantics, and safe restoration procedure."
    - "Exact fast-lane entrypoint and controlled fixture injection method."
    - "Owner delivery provider/destination and independent no-delivery observation method."
    - "Canonical evidence destination."
    - "Actual deployed commit, matching CI run URL, deployment receipt, and independent reviewer."
  admission_rule: >
    Do not admit to READY_POOL until all three suppression controls are
    grounded in the deployed configuration and Gemini approves the isolated
    negative-control route. Never pass a test using an invented threshold,
    a guessed kill-switch flag, a destructive deduplication reset, or a
    health-only observation.
