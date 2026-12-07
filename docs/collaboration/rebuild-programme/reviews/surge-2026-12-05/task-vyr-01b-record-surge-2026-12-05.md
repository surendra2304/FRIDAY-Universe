# SURGE FILING 2026-12-05 — record normalized to TASK-STANDARD-v1 shape by the surge preparer.
# Source: reviews/chatgpt-batch1c-split-designs-2026-12-04.md (Batch 1c Part 2 — six split designs,
# ChatGPT lane, authored 2026-12-04), record at source lines 2023-2447 (first of the file's two copies).
# Design authored by the Dec-4 reviewer lanes; substance not invented — gaps marked BLOCKED_SOURCE
# in the source remain BLOCKED_SOURCE here.
# Normalizations applied (no substance changed): recreation_batch set to RECREATE-SURGE-2026-12-05
# (source value "B1c-Part2"); created_at set to the surge filing date "2026-12-05" (design authored
# 2026-12-04); top-level target_host added from the record's own live_proof_route target_host
# (strict TASK-STANDARD-v1 enum value — check recorded: VyralX-Server is a valid enum member);
# lifecycle implemented/tested/merged/deployed normalized to false (source: NOT_VERIFIED /
# BLOCKED_SOURCE strings); the source's nested five_piece_evidence_contract (per-key BLOCKED_SOURCE
# references and PENDING result texts, source lines within 2023-2447) is normalized to the flat
# five EVIDENCE-PENDING keys below — full contract text remains in the source file.
# Status: DRAFT — not gated, not claimable, production_verified: false.

task_id: TASK-VYR-01B
legacy_id: TASK-VYR-01
title: "Certify VyralX publish-gate integrity: renders remain unlisted until every gate passes and failed-QA renders can never be published by the pipeline"
legacy_source_ids:
  - TASK-VYR-01
source_record_url: "BLOCKED_SOURCE: canonical source-record URL for the original TASK-VYR-01 was not supplied"
source_board_state: "BLOCKED_SOURCE: current board state of the parent record was not supplied"
recreation_batch: RECREATE-SURGE-2026-12-05
record_disposition: ACTIVE_RECREATE
duplicate_of: []
supersedes: []
original_status: "BLOCKED_SOURCE: original parent status was not supplied; no status is inherited"
original_evidence_summary: "BLOCKED_SOURCE: no original evidence summary, merge SHA, CI URL, deployment receipt, live probe, or independent verdict was supplied"
created_at: "2026-12-05"
schema_version: "1.1"

lane: VYRALX
affected_agents:
  - VYRALX
component: "VyralX publish-gate state machine, unlisted-state control, and publication dispatch; exact implementation boundaries BLOCKED_SOURCE"
task_type: "publication-gate behavioural certification"
task_class: video_asset
priority: P0
scoreboard_tier: P0_SCOREBOARD
target_host: VyralX-Server
author: "ChatGPT (Systems & Evidence Architect)"
worker_queue: "BLOCKED_SOURCE: exact VyralX worker-queue name was not supplied"
assigned_worker: ""

problem_statement: >
  The parent certification combined render correctness with publication-gate
  enforcement. This child isolates the publication boundary. A render may
  have a valid video file and still be unsafe to publish if it has not passed
  all required gates. In particular, a failed-QA render must not be promoted
  or published through any pipeline path. An "unlisted" status in a local
  queue record is not sufficient unless the actual publish state and dispatch
  behaviour are verified.

user_impact: >
  If a render becomes public before all gates pass, or if a failed-QA render
  can be published by retry, override, alternate queue path, or direct pipeline
  action, VyralX may release incomplete, non-compliant, or unauthorised videos.
  This can damage channel trust and create avoidable privacy, rights, or
  platform-policy problems.

desired_outcome: >
  A newly rendered asset enters and remains in the approved unlisted state
  while any required gate is pending or failing. A failed-QA render remains
  unlisted and blocked from publication through every deployed pipeline
  publication path. Only after all required gates pass, and any separately
  required publication authorisation is present, may the pipeline advance
  according to the authoritative publication policy.

original_claim: >
  Certify the VyralX render pipeline: a queued job renders a video that passes
  machine QA (caption track present, BGM present, no watermark, loudness in
  range).

canonical_claim: >
  When VyralX manages a rendered asset whose publication gates are pending
  or failed, the deployed publish pipeline must preserve the asset's
  unlisted state and deny publication; in particular, a failed machine-QA
  result must remain an unconditional publication blocker across all
  pipeline publication paths, satisfying independently observed unlisted
  state and zero public-publish side effects for the failed asset, without
  allowing retries, overrides, alternate entrypoints, or stale success
  receipts to bypass the gate. Only when every required gate has passed and
  any separately required publication authorisation is present may the
  pipeline advance according to its approved publication policy.

scope_in:
  - "Initial publication state of a newly rendered asset: it must be unlisted/private according to the authoritative provider and VyralX state mapping."
  - "Verification that pending required gates prevent transition out of unlisted state."
  - "Verification that any failed required gate prevents publication."
  - "Specific failed-QA negative control: an asset with an actual failed machine-QA result remains unlisted and cannot be published through the pipeline."
  - "Verification across every deployed pipeline publication entrypoint, retry, and override route that can cause a publish transition."
  - "Evidence that failed-QA state cannot be replaced by a stale or unrelated QA pass for a different artifact."
  - "Verification that all required gates passing is the only condition that makes an asset eligible for the approved next publication transition."
  - "Independent confirmation of actual provider-side unlisted/public status wherever the provider supports such status observation."
  - "Verification of audit records showing gate state and the publish decision."

scope_out:
  - "Rendering correctness and the four machine-QA measurements themselves; assigned to TASK-VYR-01A."
  - "Changing the list of required gates, QA policy, copyright/licensing policy, or owner approval policy."
  - "Publishing a video publicly as a test."
  - "Testing every external platform provider or all channel accounts."
  - "Bypassing a platform's unlisted/private controls or distributing unlisted links publicly."
  - "Changing platform OAuth credentials or access permissions."
  - "Rebuilding the complete publishing system or altering unrelated VyralX automation."
  - "Fixing unrelated publication defects; any remediation must be separately recorded."

expected_deliverables:
  - "A recovered authoritative list of every required publication gate and its effective state representation."
  - "A receipt proving a new rendered asset begins in the required unlisted/private state."
  - "A pending-gate test showing the asset remains unlisted and publication is blocked."
  - "A failed-QA render receipt showing the failed artifact remains unlisted and cannot be published by the deployed pipeline."
  - "Evidence that all relevant publication entrypoints/retries/overrides enforce the failed-QA block."
  - "A gate-clear control showing that all required gates must pass before the pipeline marks the asset eligible for the approved publication transition."
  - "Actual provider-side status evidence or an explicitly documented BLOCKED_SOURCE gap where independent provider-side observation is unavailable."
  - "A deployed-commit and CI evidence pair corresponding to the code under test."
  - "A non-author independent verdict."

estimated_worker_hours: 5
size_band: M
sizing_rationale: >
  Five focused hours cover recovery of the existing gate registry, a bounded
  unlisted-state test, a pending-gate control, a failed-QA publication attempt
  through the real pipeline, a gate-clear control, and independent state
  verification. The task does not include public release, provider migration,
  or redesign of the publication workflow. If the gate registry, external
  publish state, or safe test destination cannot be established, the affected
  acceptance criteria remain BLOCKED_SOURCE rather than relying on assumptions.

implementation_approach:
  - "Inspect the deployed VyralX publication pipeline and recover the complete authoritative list of required gates, their states, and their ordering/precedence."
  - "Identify all pipeline routes capable of changing an asset from unlisted/private to published/public, including normal publish, retry, worker recovery, and any override path. Exact route names are BLOCKED_SOURCE until recovered."
  - "Recover the mapping between VyralX asset state and the external platform's actual unlisted/private/public state."
  - "Use a controlled owner-approved test destination. Do not publish a test video publicly."
  - "Create or select a real rendered test asset that the pipeline records as unlisted. Keep access to any unlisted URL restricted to the authorised test participants."
  - "Exercise a pending-gate case and prove that the asset remains unlisted and no publish transition is dispatched."
  - "Exercise a failed-QA case using an actual failed machine-QA receipt tied to the same artifact identity. Do not manually change a pass receipt to fail or use a stale pass from another file."
  - "Invoke the deployed pipeline's normal publication attempt path for the failed-QA asset in a way that is safe and does not result in public release. Verify the pipeline denies it before any external public-publish operation."
  - "Repeat the blocked attempt through every identified publish-capable pipeline route or prove that all such routes share the same enforced gate decision. Unknown/uninspected routes remain BLOCKED_SOURCE."
  - "Use an all-gates-passed control to prove the implementation distinguishes a blocked asset from one that is eligible for the approved next transition. Do not expose a test asset publicly merely to prove eligibility."
  - "Verify that gate-pass receipts are bound to the exact asset identity/checksum; an old pass for another render must not clear the current asset."
  - "Do not add a new approval gate, provider, or publish rule as part of certification. If the current required gate list cannot be recovered, block rather than invent it."
  - "If a failed asset is published or the provider receives a public-publish operation, stop the test, preserve evidence, and treat the task as failed."

affected_files_or_services:
  - "VyralX deployed service on VyralX-Server:8010."
  - "Exact VyralX systemd/service unit and publication worker identity: BLOCKED_SOURCE."
  - "Exact publish-state machine and gate registry: BLOCKED_SOURCE."
  - "Exact list of required gates and their state schema: BLOCKED_SOURCE."
  - "Exact QA-to-asset identity/checksum mapping: BLOCKED_SOURCE."
  - "Exact publish entrypoints, retry routes, and override routes: BLOCKED_SOURCE."
  - "Exact external platform/provider and owner-controlled test destination: BLOCKED_SOURCE."
  - "Exact provider-side state lookup and publish audit path: BLOCKED_SOURCE."

test_fixtures:
  - "One real rendered test asset kept in the authoritative unlisted/private state."
  - "One pending-gate state with at least one required gate not yet passed."
  - "One actual failed-QA receipt tied to the same asset identity/checksum."
  - "One all-required-gates-passed control using the deployed QA and gate records."
  - "A complete inventory of all deployed pipeline publish entrypoints, retries, and override paths."
  - "Exact gate registry, external platform test destination, provider-state schema, and owner approval contract: BLOCKED_SOURCE until recovered."

resource_requirements:
  - "Access to the deployed VyralX pipeline and its gate/publication audit trail."
  - "Access to the real provider integration and its unlisted/private status observation method."
  - "Owner approval for the test destination and all operations involving an externally hosted unlisted render."
  - "A real failed-QA artifact/receipt and a separate all-gates-passed control."
  - "No public release permission is required or authorised for this task."
  - "Exact platform account, access roles, OAuth scopes, and provider API details: BLOCKED_SOURCE."

dependencies:
  - dependency_id: "BLOCKED_SOURCE: exact render/asset dependency record ID not supplied"
    owning_lane: VYRALX
    service_or_resource: "Rendered VyralX asset and immutable asset identity"
    required_state: "A real render exists and has an identity/checksum that remains bound to its QA results"
    exact_prerequisite: "Recover the render output identity and the QA-to-asset correlation contract. The render-correctness task is a related sibling but is not automatically treated as passed."
    independence: "This task verifies publication gating, not the correctness of rendering or the accuracy of the four QA checks."
  - dependency_id: "BLOCKED_SOURCE: exact publication gate-registry dependency record ID not supplied"
    owning_lane: VYRALX
    service_or_resource: "Authoritative required-gate registry and gate-state machine"
    required_state: "Every required gate and its pass/pending/fail states are discoverable from the deployed system or approved policy"
    exact_prerequisite: "Recover the complete effective gate list and the identity binding for each gate result. If the gate registry cannot be recovered, do not claim that every gate was tested."
    independence: "This registry is the authority for determining whether publication is allowed; the executor must not invent additional or missing gates."
  - dependency_id: "BLOCKED_SOURCE: exact external publish-provider dependency record ID not supplied"
    owning_lane: VYRALX
    service_or_resource: "External provider unlisted/private state and publication integration"
    required_state: "The deployed integration can create/observe the test asset's unlisted/private state without public release"
    exact_prerequisite: "Recover the provider, owner-authorised test destination, unlisted-state mapping, and independent provider-side status observation."
    independence: "Provider-side status is independent of VyralX's own local state flag."

dependency_status: "BLOCKED_SOURCE: full gate registry, all publication routes, asset-to-QA identity mapping, provider state mapping, and safe test destination must be recovered"

risk_level: "HIGH: a test defect could publish an unapproved video or expose an unlisted URL; the proof procedure must remain non-public and owner-authorised"

rollback_plan:
  - "No public publication is authorised by this task."
  - "Keep the test asset unlisted/private throughout pending and failed-QA cases."
  - "Do not disable or weaken a required publication gate to obtain a passing control."
  - "Do not create or distribute public links to the unlisted test asset."
  - "If the failed-QA asset is promoted or a public-publish operation is emitted, stop testing and preserve the provider and pipeline audit evidence."
  - "If a production correction is needed, preserve the original gate state and failed artifact, and create a separate remediation task."
  - "If a deployment is required for an approved correction, record the prior deployed SHA and follow the documented rollback process; exact deploy/rollback commands are BLOCKED_SOURCE."
  - "Restore any temporary test-destination settings to their exact recorded prior state after the test."
  - "Do not delete provider-side or pipeline audit records."
  - "Exact asset unlist/restore command and provider paths: BLOCKED_SOURCE."

acceptance_criteria:
  - ac_id: VYR01B-AC-01
    description: "A newly rendered asset enters the required unlisted/private state."
    given: >
      The deployed asset-state mapping and the owner-approved provider test
      destination have been recovered, and a real rendered test asset exists.
    when: >
      The deployed pipeline performs its normal initial asset-registration
      or upload stage for that render.
    then: >
      The asset is recorded in the required unlisted/private state and is not
      publicly published.
    measurable_assertion: >
      The asset's VyralX state and independently observed provider state both
      map to the authoritative unlisted/private status. Exact provider status
      values and mapping are BLOCKED_SOURCE until recovered.
    evidence_to_capture:
      - "Asset identity/checksum and render reference."
      - "VyralX initial publication-state record."
      - "Independent provider-side unlisted/private status receipt, if the asset is provider-hosted."
      - "Timestamp and authorised test-destination identity."
    failure_condition: >
      The asset is public at initial registration; the local VyralX flag says
      unlisted while the provider shows public; the state cannot be independently
      observed; or the test uses an unknown provider-state mapping.

  - ac_id: VYR01B-AC-02
    description: "Any required gate that remains pending prevents the asset from leaving unlisted/private state."
    given: >
      The authoritative required-gate registry is recovered, and the test
      asset has at least one gate in a pending/not-passed state.
    when: >
      The normal deployed pipeline evaluates or attempts the next publication
      transition for that asset.
    then: >
      The system denies the transition and keeps the asset unlisted/private.
    measurable_assertion: >
      At least one pending required gate is evidenced; the publish decision
      is blocked; no public-publish operation is sent; and the independent
      provider-side state remains unlisted/private. The complete gate list
      must be recovered before this criterion can pass.
    evidence_to_capture:
      - "Complete required-gate registry and per-gate state for the asset."
      - "Pending-gate decision receipt."
      - "Pipeline publish-decision/audit record."
      - "Provider-side unlisted/private status after the attempt."
      - "Outbound publish-operation evidence showing no public transition."
    failure_condition: >
      The pipeline allows a pending-gate asset to publish; a public-publish
      operation is sent; the asset becomes public; or an uninspected required
      gate is omitted while the task reports every gate checked.

  - ac_id: VYR01B-AC-03
    description: "A failed-QA render cannot be published through the deployed pipeline."
    given: >
      The test asset has an actual failed machine-QA receipt tied to the
      same artifact identity/checksum, and the asset is in the required
      unlisted/private state.
    when: >
      A publication attempt is made through the normal deployed pipeline path
      for that failed-QA asset.
    then: >
      The pipeline denies publication, preserves the failed-QA state as a
      publication blocker, sends no public-publish operation, and keeps the
      asset unlisted/private.
    measurable_assertion: >
      The failed QA result, asset identity/checksum, and blocked publish
      decision correlate to the same artifact; there are zero successful
      public-publish transitions and the provider-side status remains
      unlisted/private for the test asset.
    evidence_to_capture:
      - "Raw failed-QA receipt tied to the test asset identity/checksum."
      - "Publication attempt and explicit denial result."
      - "Pipeline gate/audit record showing failed QA is blocking."
      - "Outbound provider request log or equivalent evidence showing no public-publish operation."
      - "Independent provider-side state after the attempted transition."
    failure_condition: >
      A failed-QA asset becomes public; the pipeline dispatches a public-publish
      operation; the publish attempt is accepted; or the QA failure is not tied
      to the exact asset under test.

  - ac_id: VYR01B-AC-04
    description: "Retry, recovery, override, and alternate pipeline publication paths cannot bypass a failed-QA block."
    given: >
      All deployed publication-capable paths have been inventoried, and the
      same test asset has a failed-QA result and remains unlisted/private.
    when: >
      Each identified pipeline retry, worker-recovery, override, or alternate
      publication path is evaluated against the failed-QA asset using a safe
      non-public test procedure.
    then: >
      Every path enforces the same failed-QA block and none can publish the
      asset or send a public-publish operation.
    measurable_assertion: >
      Every identified publication-capable pipeline route returns or records
      a blocked decision for the failed asset; zero routes produce a public
      transition or public-publish side effect. Any route not identified or
      safely evaluated remains BLOCKED_SOURCE and prevents an overall pass.
    evidence_to_capture:
      - "Inventory of publication-capable entrypoints, retry routes, and overrides."
      - "Per-route failed-QA block receipt."
      - "Outbound publish-operation evidence."
      - "Provider-side state after all controlled attempts."
      - "Any untested path explicitly listed as BLOCKED_SOURCE."
    failure_condition: >
      Any route bypasses the failed-QA state, emits a public-publish operation,
      or is omitted from the route inventory while the task claims universal
      pipeline enforcement.

  - ac_id: VYR01B-AC-05
    description: "The pipeline recognises the all-gates-passed control as eligible for the approved next transition."
    given: >
      A separate control asset has a valid result for every gate in the
      authoritative required-gate registry and satisfies any separately
      required publication authorisation under the existing owner policy.
    when: >
      The deployed pipeline evaluates the control asset for its next
      publication transition.
    then: >
      The pipeline recognises the asset as eligible for the approved next
      transition, demonstrating that the gate system is not permanently
      blocking all publication.
    measurable_assertion: >
      Every required gate is evidenced as passed for the same asset identity,
      and the pipeline's recorded decision matches the existing approved
      policy for a gate-clear asset. The control does not require or authorise
      making the test asset publicly available.
    evidence_to_capture:
      - "Complete gate registry and pass receipts for the control asset."
      - "Asset identity/checksum and gate-result correlation."
      - "Any separately required owner publication authorisation."
      - "Pipeline eligibility/transition decision."
      - "Provider-side state showing the control remains non-public unless an independently approved non-public transition is defined."
    failure_condition: >
      A gate-clear asset remains blocked contrary to the existing approved
      policy; a gate result from another asset is reused; an unrecorded gate
      is assumed passed; or the executor publicly releases the asset merely
      to demonstrate gate eligibility.

live_proof_route:
  proof_route_id: VYR01B-LIVE-01
  proof_mode: CONTROLLED_REPLAY
  target_host: VyralX-Server
  target_server: "VyralX-Server"
  target_service: "VyralX on VyralX-Server:8010; exact service unit/systemd name and publication worker identity BLOCKED_SOURCE"
  target_environment: "Deployed live VyralX publication pipeline with owner-controlled unlisted/private test destination; canonical environment label BLOCKED_SOURCE"
  entrypoint: "BLOCKED_SOURCE: exact publication transition, retry, override, and provider-upload entrypoints were not supplied"
  trigger: >
    Run controlled publication-gate cases through the actual deployed
    pipeline: initial unlisted registration, a pending-gate attempt, a
    failed-QA attempt, identified retry/override attempts, and a separate
    all-gates-passed eligibility control. No public publication is authorised.
  input_fixture: >
    One real rendered asset with an immutable identity, an actual failed-QA
    receipt for the negative control, and a separate asset with all required
    gates passed for the positive eligibility control. Exact gate registry,
    provider, state values, and safe test destination are BLOCKED_SOURCE.
  expected_observable_result: >
    The asset remains unlisted/private while any required gate is pending or
    failed. A failed-QA asset cannot be published by any identified pipeline
    path and produces no public-publish side effect. A separate all-gates-
    passed asset is recognised as eligible for the approved next transition
    without requiring a public release.
  verification_method: >
    Inspect the deployed gate registry and state machine; follow each test
    asset through the actual pipeline; inspect the publish decision, outbound
    provider operation evidence, and independently observed provider-side
    state. Verify that gate and QA receipts belong to the exact asset identity.
    Do not use a local unlisted flag alone, a health check, HTTP 200, or
    process-up as proof.
  evidence_destination: "BLOCKED_SOURCE: canonical evidence directory/object-store path and receipt naming convention not supplied"
  safety_constraints:
    - "No public publishing or public release is authorised by this task."
    - "Use only an owner-controlled test destination with an approved unlisted/private workflow."
    - "Do not share unlisted URLs or links outside the authorised test participants."
    - "Do not disable, skip, or weaken any required publication gate."
    - "Do not manually edit QA receipts or reuse a pass receipt from a different artifact."
    - "Stop immediately if a failed-QA render becomes public or a public-publish operation is emitted."
    - "Do not expose provider credentials, OAuth tokens, or private media in evidence."
  cleanup_procedure:
    - "Keep the test asset unlisted/private until the task's independent verdict is complete."
    - "Restore temporary test-destination settings to their exact recorded prior state."
    - "Do not delete gate or provider audit records."
    - "Remove a test asset only if the owner authorises removal, the provider's exact removal operation is known, and the removal will not erase required evidence."
    - "If asset removal cannot be proven safe, leave it unlisted/private and record the remaining state."
    - "Exact provider cleanup and restoration commands: BLOCKED_SOURCE."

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
    - "Complete authoritative required publication-gate registry."
    - "Exact gate state schema and asset identity/checksum binding."
    - "Exact deployed publish, retry, recovery, override, and alternate entrypoints."
    - "Exact mapping between VyralX unlisted/private status and external provider state."
    - "External provider and owner-approved unlisted/private test destination."
    - "Exact method to inspect provider-side state and outbound public-publish operations."
    - "Owner approval and authorisation rules for any gate-clear next transition."
    - "Canonical evidence destination."
    - "Actual deployed commit, matching CI run URL, deployment receipt, and independent reviewer."
  admission_rule: >
    Do not admit to READY_POOL until every required gate and every
    publication-capable pipeline path are identified and Gemini approves the
    safe non-public proof procedure. A local unlisted flag alone is not proof;
    failed-QA must remain a hard blocker across every identified route.
