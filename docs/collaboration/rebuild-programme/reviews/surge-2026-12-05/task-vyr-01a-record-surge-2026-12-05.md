# SURGE FILING 2026-12-05 — record normalized to TASK-STANDARD-v1 shape by the surge preparer.
# Source: reviews/chatgpt-batch1c-split-designs-2026-12-04.md (Batch 1c Part 2 — six split designs,
# ChatGPT lane, authored 2026-12-04), record at source lines 1615-2016 (first of the file's two copies).
# Design authored by the Dec-4 reviewer lanes; substance not invented — gaps marked BLOCKED_SOURCE
# in the source remain BLOCKED_SOURCE here.
# Normalizations applied (no substance changed): recreation_batch set to RECREATE-SURGE-2026-12-05
# (source value "B1c-Part2"); created_at set to the surge filing date "2026-12-05" (design authored
# 2026-12-04); top-level target_host added from the record's own live_proof_route target_host
# (strict TASK-STANDARD-v1 enum value — check recorded: VyralX-Server is a valid enum member);
# lifecycle implemented/tested/merged/deployed normalized to false (source: NOT_VERIFIED /
# BLOCKED_SOURCE strings); the source's nested five_piece_evidence_contract (per-key BLOCKED_SOURCE
# references and PENDING result texts, source lines within 1615-2016) is normalized to the flat
# five EVIDENCE-PENDING keys below — full contract text remains in the source file.
# Status: DRAFT — not gated, not claimable, production_verified: false.

task_id: TASK-VYR-01A
legacy_id: TASK-VYR-01
title: "Certify VyralX render correctness: queued job produces a real video file passing caption, BGM, watermark, and loudness machine QA"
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
component: "VyralX queued render pipeline and machine-QA checks; exact worker, output, and QA implementation boundaries BLOCKED_SOURCE"
task_type: "render asset behavioural certification"
task_class: video_asset
priority: P0
scoreboard_tier: P0_SCOREBOARD
target_host: VyralX-Server
author: "ChatGPT (Systems & Evidence Architect)"
worker_queue: "BLOCKED_SOURCE: exact VyralX worker-queue name was not supplied"
assigned_worker: ""

problem_statement: >
  The parent certification combined video rendering with the publication
  safety gate. This child isolates whether a queued job produces a real
  rendered video file and whether that exact artifact passes all four
  specified machine-QA properties: caption track present, BGM present,
  no watermark, and loudness within the approved range. A queue transition,
  render-worker process, output filename, placeholder file, or QA status
  without inspection of the actual rendered asset is not sufficient proof.

user_impact: >
  A broken render pipeline can create incomplete or unusable videos, including
  files without captions or background music, with an unwanted watermark,
  or with audio outside the approved loudness range. Such files may then
  proceed toward publication and damage the quality and trustworthiness of
  VyralX output.

desired_outcome: >
  A real queued VyralX job produces a decodable rendered video artifact.
  The exact resulting file passes each of the four specified machine-QA
  properties, with the QA result demonstrably tied to that file's identity
  and checksum. The artifact remains unpublished as part of this task.

original_claim: >
  Certify the VyralX render pipeline: a queued job renders a video that passes
  machine QA (caption track present, BGM present, no watermark, loudness in
  range).

canonical_claim: >
  When VyralX processes an authorised queued render job using the deployed
  render pipeline and approved source assets, the system must produce a real,
  decodable video artifact that passes machine QA for caption-track presence,
  BGM presence, watermark absence, and loudness within the authoritative
  configured range, satisfying file-to-QA-result identity and checksum
  correlation, without substituting a placeholder, bypassing a failed QA
  result, or publishing the artifact as part of this render-correctness task.

scope_in:
  - "A real render job enters the deployed VyralX queue through its normal queueing path."
  - "The deployed render worker processes the job and produces a non-empty, decodable video file."
  - "The actual rendered file is inspected for a present, valid caption track."
  - "The actual rendered file is inspected for a present, valid BGM/audio track."
  - "The actual rendered file is checked for watermark absence using the deployed approved machine-QA method."
  - "The actual rendered file is checked for loudness compliance against the authoritative configured range."
  - "The QA result is tied to the exact output artifact using its identity, checksum, or equivalent immutable artifact reference."
  - "The render result remains unpublished/unlisted pending the separate publication-gate certification."

scope_out:
  - "Publication, promotion, or public release of a rendered video; assigned exclusively to TASK-VYR-01B."
  - "Certification of all social/video platform integrations or channel accounts."
  - "Changing caption-generation, BGM-selection, watermark-detection, or loudness policy."
  - "Inventing a loudness range, unit, peak ceiling, caption format, or watermark-detection threshold."
  - "Video performance, view counts, monetisation, engagement, or audience quality."
  - "Rebuilding the complete VyralX product or changing its queue/storage architecture."
  - "Fixing unrelated render defects; remediation must be separately recorded."

expected_deliverables:
  - "A real queued job record and its queue-to-render execution trace."
  - "A non-empty rendered video artifact that can be independently opened/decoded."
  - "A caption-track machine-QA receipt tied to the output file."
  - "A BGM machine-QA receipt tied to the output file."
  - "A watermark machine-QA receipt tied to the output file."
  - "A loudness measurement and pass/fail receipt using the authoritative configured range."
  - "A file identity/checksum-to-QA reconciliation."
  - "Evidence that the artifact was not published by this task."
  - "A deployed-commit and CI evidence pair corresponding to the code under test."
  - "A non-author independent verdict."

estimated_worker_hours: 5
size_band: M
sizing_rationale: >
  Five focused hours cover one bounded real render job, artifact retrieval,
  independent media decoding, inspection of the four specified QA properties,
  and evidence assembly. Broad render benchmarking, multiple formats, model
  tuning, or publication integration are outside scope. If the approved
  loudness range or the QA detector's coverage cannot be recovered, the
  associated criterion remains BLOCKED_SOURCE rather than using an invented
  threshold or an unverified visual inspection.

implementation_approach:
  - "Inspect the deployed VyralX queue, render worker, output storage, and QA pipeline before triggering a job."
  - "Recover the normal queue entrypoint, job identity, output location, and immutable artifact reference."
  - "Select one owner-approved render input with documented rights/permission for the intended test use. Exact asset/source requirements are BLOCKED_SOURCE until recovered."
  - "Submit one real job through the normal deployed queue; do not call a render function directly and report it as queue-to-render proof."
  - "Capture the job's queue identity and follow the same identity through worker execution and file creation."
  - "Verify that the output is a non-empty, decodable video file and capture its checksum or equivalent immutable identity."
  - "Run the deployed machine-QA checks against that exact output artifact."
  - "Caption check: verify a valid caption track is present in the rendered artifact, not merely that a caption-generation job ran or a sidecar file exists. Exact format and required metadata are BLOCKED_SOURCE."
  - "BGM check: verify the rendered artifact contains a valid BGM/audio track. Exact BGM source, licence evidence, track metadata, and detection rule are BLOCKED_SOURCE."
  - "Watermark check: run the deployed approved watermark detector over the scope it is designed to cover. The detector, frame coverage, confidence threshold, and supported watermark definition are BLOCKED_SOURCE until recovered."
  - "Loudness check: capture the actual measurement and compare it to the authoritative configured range. Do not invent LUFS, true-peak, or other numeric limits."
  - "Ensure every QA result is tied to the exact artifact identity/checksum. A QA result from a different render is not transferable."
  - "Keep the resulting artifact unpublished/unlisted; publication-gate integrity is TASK-VYR-01B."
  - "If a QA property fails, preserve the file and failure receipt; do not manually edit the artifact and reuse the old QA pass."

affected_files_or_services:
  - "VyralX deployed service on VyralX-Server:8010."
  - "Exact VyralX systemd/service unit and render-worker process: BLOCKED_SOURCE."
  - "Exact queue entrypoint and job schema: BLOCKED_SOURCE."
  - "Exact render engine and asset-input path: BLOCKED_SOURCE."
  - "Exact rendered-file storage location and identity/checksum scheme: BLOCKED_SOURCE."
  - "Exact caption track format and machine-QA implementation: BLOCKED_SOURCE."
  - "Exact BGM track/source validation implementation: BLOCKED_SOURCE."
  - "Exact watermark detector, coverage, and threshold: BLOCKED_SOURCE."
  - "Exact loudness metric, units, and accepted numeric range: BLOCKED_SOURCE."

test_fixtures:
  - "One owner-approved queued render job using rights-cleared test input assets."
  - "The real output file produced by the deployed render worker."
  - "Machine-QA receipts for caption presence, BGM presence, watermark absence, and loudness."
  - "The artifact identity/checksum used to bind the QA results to the exact output."
  - "Authoritative loudness range and measurement definition."
  - "Exact media input requirements, caption/BGM schema, watermark rules, and QA detector configuration: BLOCKED_SOURCE until recovered."

resource_requirements:
  - "Access to the deployed VyralX queue and render worker."
  - "Read access to the generated video artifact and associated render metadata."
  - "Access to the deployed machine-QA runner and its configuration."
  - "Owner-approved, rights-cleared source media and BGM for the test."
  - "Sufficient local or remote storage to retain the render artifact and QA receipts."
  - "Exact permissions, storage path, asset licence records, and compute requirements: BLOCKED_SOURCE."

dependencies:
  - dependency_id: "BLOCKED_SOURCE: exact VyralX queue/render dependency record ID not supplied"
    owning_lane: VYRALX
    service_or_resource: "Deployed VyralX queue and render worker on VyralX-Server"
    required_state: "The normal production queue can accept and execute an authorised render job"
    exact_prerequisite: "Recover the actual queue entrypoint, job schema, worker identity, and queue-to-output correlation method."
    independence: "This is the production render path; a direct render function or mock queue cannot replace it."
  - dependency_id: "BLOCKED_SOURCE: exact media asset dependency record ID not supplied"
    owning_lane: VYRALX
    service_or_resource: "Owner-approved source video/image/audio assets and BGM"
    required_state: "Assets are available and authorised for the test render"
    exact_prerequisite: "Recover the approved test assets and evidence of rights/permission for their use."
    independence: "The render test must use actual approved assets; a missing source asset must not be silently replaced with an unapproved external asset."
  - dependency_id: "BLOCKED_SOURCE: exact machine-QA dependency record ID not supplied"
    owning_lane: VYRALX
    service_or_resource: "Deployed caption, BGM, watermark, and loudness QA checks"
    required_state: "All four QA checks can evaluate the exact generated artifact"
    exact_prerequisite: "Recover the four checker implementations, their result schema, and authoritative thresholds/coverage."
    independence: "QA must inspect the generated file, not merely trust the render job's own success field."

dependency_status: "BLOCKED_SOURCE: queue/render path, media assets, exact output identity, machine-QA implementations, and loudness policy must be recovered"

risk_level: "MEDIUM: render jobs consume compute/storage and may involve rights-restricted media; accidental publication is excluded and must not occur"

rollback_plan:
  - "This is a verification-first task; do not change production render settings or QA thresholds."
  - "Do not delete existing render outputs or modify unrelated queued jobs."
  - "Do not publish the generated artifact; keep it in the approved unlisted/private state."
  - "If the render worker becomes unstable or jobs accumulate, stop submitting new test jobs and preserve queue state."
  - "If a production code correction is needed, preserve the failed artifact and QA receipts and create a separate remediation task."
  - "If a deployment is required for an approved correction, record the prior deployed SHA and use the documented rollback procedure; exact deploy/rollback commands are BLOCKED_SOURCE."
  - "Remove only temporary test assets or outputs when their identity is unambiguous and retention policy permits removal; retain the evidence artifact until the independent verdict is complete."
  - "Exact artifact and temporary-file cleanup paths: BLOCKED_SOURCE."

acceptance_criteria:
  - ac_id: VYR01A-AC-01
    description: "A real queued job produces a non-empty, decodable rendered video artifact."
    given: >
      The deployed VyralX queue and worker path have been recovered, and an
      owner-approved render job with authorised source assets is available.
    when: >
      The job is submitted through the normal deployed queue and processed by
      the actual render worker.
    then: >
      The worker produces a real output video artifact that can be independently
      retrieved and decoded.
    measurable_assertion: >
      One queue job identity maps to one non-empty output artifact with a
      captured checksum or equivalent immutable identity; independent media
      decoding succeeds for the output. Exact file-format acceptance rules
      are BLOCKED_SOURCE unless already specified by the deployed contract.
    evidence_to_capture:
      - "Queued job identity and submission timestamp."
      - "Worker execution record and completion timestamp."
      - "Output file path/reference, size, and checksum."
      - "Independent media decode/inspection result."
    failure_condition: >
      No output artifact is produced; the output is empty or not decodable;
      the artifact cannot be correlated to the submitted job; or a placeholder,
      mock, or pre-existing file is presented as the newly rendered output.

  - ac_id: VYR01A-AC-02
    description: "The rendered video contains a valid caption track."
    given: >
      The output artifact from VYR01A-AC-01 has been retrieved and its
      identity/checksum recorded.
    when: >
      The deployed caption machine-QA check evaluates the exact rendered file.
    then: >
      The QA check reports caption-track presence and the artifact independently
      contains a valid decodable caption track under the deployed format rules.
    measurable_assertion: >
      The exact output artifact contains at least one valid caption track
      recognised by the authoritative deployed QA rule, and the QA pass is
      bound to the same artifact identity/checksum. Exact caption format and
      mandatory metadata are BLOCKED_SOURCE until recovered.
    evidence_to_capture:
      - "Rendered artifact identity/checksum."
      - "Raw caption machine-QA receipt."
      - "Independent media-container/track inspection result."
      - "Caption track metadata and sample evidence, with private content redacted if required."
    failure_condition: >
      The caption track is absent, empty, malformed, not decodable, exists only
      as a detached sidecar when the rendered artifact is required to contain
      it, or the QA pass belongs to a different artifact.

  - ac_id: VYR01A-AC-03
    description: "The rendered video contains a valid BGM/audio track."
    given: >
      The output artifact from VYR01A-AC-01 has been retrieved and its
      identity/checksum recorded, with an approved BGM source available.
    when: >
      The deployed BGM machine-QA check evaluates the exact rendered file.
    then: >
      The QA check confirms BGM presence and independent inspection confirms
      that the rendered artifact contains the required valid audio track.
    measurable_assertion: >
      The exact output artifact contains a decodable audio track that satisfies
      the deployed BGM-presence rule, and the QA receipt is bound to the same
      artifact identity/checksum. Exact audio activity thresholds and track
      metadata are BLOCKED_SOURCE until recovered.
    evidence_to_capture:
      - "Rendered artifact identity/checksum."
      - "Raw BGM machine-QA receipt."
      - "Independent media-container/audio-track inspection."
      - "BGM source/provenance record and applicable rights evidence."
    failure_condition: >
      BGM is absent, the audio track is empty/invalid, the track belongs to a
      different artifact, the BGM source is not authorised for the test, or
      the check merely proves that a source file was queued.

  - ac_id: VYR01A-AC-04
    description: "The rendered video passes the approved machine watermark-absence check."
    given: >
      The exact rendered artifact has been retrieved and the authoritative
      deployed watermark-detection rule, coverage, and threshold have been
      recovered.
    when: >
      The deployed watermark machine-QA check scans the exact rendered file.
    then: >
      The QA system reports no disallowed watermark under the authoritative
      detection policy.
    measurable_assertion: >
      The detector returns the approved no-watermark pass for the exact
      artifact, with its documented scan coverage and result linked to the
      artifact identity/checksum. If detector coverage or acceptance threshold
      cannot be recovered, this criterion is BLOCKED_SOURCE.
    evidence_to_capture:
      - "Rendered artifact identity/checksum."
      - "Raw watermark detector output."
      - "Detector version/configuration and scan coverage."
      - "Frame/time-range coverage or equivalent machine-QA scan receipt."
    failure_condition: >
      A disallowed watermark is detected; required portions of the artifact
      are not scanned; the detector's coverage/threshold is unknown but
      treated as passing; or the result is not tied to the exact output file.

  - ac_id: VYR01A-AC-05
    description: "The rendered video passes the approved loudness-range check."
    given: >
      The exact rendered artifact has been retrieved, and the authoritative
      loudness measurement definition, units, and accepted range have been
      recovered from the deployed configuration or approved requirement.
    when: >
      The deployed loudness machine-QA check measures the exact output file.
    then: >
      The measured loudness satisfies the authoritative configured range.
    measurable_assertion: >
      The raw measured value and measurement definition are recorded and the
      value falls within the recovered lower and upper bounds. Exact numeric
      bounds, units, and any separate peak constraints are BLOCKED_SOURCE
      until recovered; no executor-selected threshold is permitted.
    evidence_to_capture:
      - "Rendered artifact identity/checksum."
      - "Raw loudness measurement and units."
      - "Authoritative configured range and source of that range."
      - "Machine-QA pass/fail receipt."
    failure_condition: >
      The measured value falls outside the authoritative range; measurement
      units or definition are unknown; the executor invents or changes the
      range; or a loudness pass from another file is reused.

live_proof_route:
  proof_route_id: VYR01A-LIVE-01
  proof_mode: PRODUCTION_LIVE
  target_host: VyralX-Server
  target_server: "VyralX-Server"
  target_service: "VyralX on VyralX-Server:8010; exact service unit/systemd name and worker identity BLOCKED_SOURCE"
  target_environment: "Deployed live VyralX render environment; canonical environment label BLOCKED_SOURCE"
  entrypoint: "BLOCKED_SOURCE: exact queue submission entrypoint and render-worker route were not supplied"
  trigger: >
    Submit one authorised real render job through the normal deployed VyralX
    queue and observe that worker's actual output and QA evaluation.
  input_fixture: >
    One owner-approved, rights-cleared render job with real source assets and
    the configured caption/BGM inputs. Exact job schema, source asset IDs,
    render format, and input requirements are BLOCKED_SOURCE.
  expected_observable_result: >
    A non-empty decodable video artifact is generated. The exact artifact
    passes caption-track presence, BGM presence, watermark absence, and
    loudness-range machine QA, with every result tied to its file identity.
    The artifact remains unpublished as part of this task.
  verification_method: >
    Follow the real queue job through worker execution, retrieve and decode
    the output file, capture its checksum, and run the deployed QA checks
    against that exact artifact. Independently inspect caption and audio
    tracks, watermark scan coverage, and the measured loudness against the
    authoritative bounds. Do not use queue status, process-up, HTTP 200,
    /health, or a detached QA status as proof.
  evidence_destination: "BLOCKED_SOURCE: canonical evidence directory/object-store path and artifact retention convention not supplied"
  safety_constraints:
    - "Use only owner-approved and rights-cleared source assets and BGM."
    - "Do not change production QA thresholds or media policy."
    - "Do not publish or publicly share the rendered artifact."
    - "Do not overwrite or delete unrelated output files or queued jobs."
    - "Do not expose provider credentials, private media, or restricted assets in evidence."
    - "Stop additional job submissions if the render worker or storage becomes unstable."
  cleanup_procedure:
    - "Keep the proof artifact and QA receipts until the independent verdict is complete."
    - "Remove only temporary test files whose identity and ownership are unambiguous and whose removal is permitted by the applicable retention rule."
    - "Do not remove production render records or queue audit history."
    - "Ensure the artifact remains unpublished/unlisted."
    - "Exact output, temporary-file, and cleanup paths: BLOCKED_SOURCE."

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
    - "Exact deployed queue entrypoint, job schema, worker, and job-to-artifact correlation."
    - "Exact output storage path and artifact identity/checksum scheme."
    - "Exact caption track format and caption QA rule."
    - "Exact BGM requirement, source/provenance rule, and QA rule."
    - "Exact watermark detector, coverage, and acceptance threshold."
    - "Exact loudness metric, units, and approved numeric range."
    - "Owner-approved rights-cleared test assets."
    - "Canonical evidence destination."
    - "Actual deployed commit, matching CI run URL, deployment receipt, and independent reviewer."
  admission_rule: >
    Do not admit to READY_POOL until the four machine-QA requirements are
    tied to the exact rendered file and the authoritative loudness and
    watermark rules are recovered. A queue status or a file existing is not
    proof that the video passes QA.
