## TASK-INT-01A
### Identity (first lines)
task_id: TASK-INT-01A
    legacy_id: TASK-INT-01
    title: "Certify IntelX fast-lane live alert delivery end-to-end: real breaking-news event through detection to owner receipt"
    legacy_source_ids:
      - TASK-INT-01
    source_record_url: "BLOCKED_SOURCE: canonical source-record URL for the original TASK-INT-01 was not supplied"
    source_board_state: "BLOCKED_SOURCE: current board state of the parent record was not supplied"
    recreation_batch: "B1c-Part2"
    record_disposition: ACTIVE_RECREATE
    duplicate_of: []
    supersedes: []
    original_status: "BLOCKED_SOURCE: original parent status was not supplied; no status is inherited"
    original_evidence_summary: "BLOCKED_SOURCE: no original evidence summary, merge SHA, CI URL, deployment receipt, live probe, or independent verdict was supplied"
    created_at: "2026-12-04"
    schema_version: "1.1"
    
    lane: INTELX
    affected_agents:
      - INTELX
    component: "IntelX fast-lane breaking-news detection and owner alert delivery; exact worker/module boundary BLOCKED_SOURCE"
    task_type: "live behavioural certification"
    task_class: live_service
    priority: P2
    scoreboard_tier: P2_HYGIENE
    author: "ChatGPT (Systems & Evidence Architect)"
    worker_queue: "BLOCKED_SOURCE: exact IntelX worker-queue name was not supplied"
    assigned_worker: ""
    
    problem_statement: >
      The parent certification combined two independently verifiable outcomes:
### live_proof_route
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
    
### five_piece_evidence_contract
    five_piece_evidence_contract:
      merged_commit_sha:
        reference: "BLOCKED_SOURCE: exact deployed implementation commit SHA not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: resolve the exact SHA running the tested fast-lane; a guessed branch head is not acceptable"
      ci_run_url:
        reference: "BLOCKED_SOURCE: clickable CI run URL associated with the tested SHA not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: capture relevant successful CI run URL and confirm its tested commit matches merged_commit_sha"
      deploy_proof:
        reference: "BLOCKED_SOURCE: deployment receipt mapping the tested SHA to IntelX-Server:8005 was not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: capture actual deployed build/service mapping; process-up alone does not satisfy this item"
      live_behavioral_probe:
        reference: "BLOCKED_SOURCE: no raw event-to-owner-receipt probe exists in the supplied brief"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: capture the complete source-to-recipient trace required by INT01A-LIVE-01"
      independent_verdict:
        reference: "BLOCKED_SOURCE: named non-author reviewer and verdict record not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: an independent non-author must review the raw event, detection, alert, and owner receipt and issue an explicit verdict"
    
### blocked_source_register
(no separate register key in the design — blocked items are inline as BLOCKED_SOURCE values in the proof route and evidence contract above)

## TASK-INT-01B
### Identity (first lines)
task_id: TASK-INT-01B
    legacy_id: TASK-INT-01
    title: "Certify IntelX fast-lane negative controls: stale events, duplicate events, and engaged kill switch never alert the owner"
    legacy_source_ids:
      - TASK-INT-01
    source_record_url: "BLOCKED_SOURCE: canonical source-record URL for the original TASK-INT-01 was not supplied"
    source_board_state: "BLOCKED_SOURCE: current board state of the parent record was not supplied"
    recreation_batch: "B1c-Part2"
    record_disposition: ACTIVE_RECREATE
    duplicate_of: []
    supersedes: []
    original_status: "BLOCKED_SOURCE: original parent status was not supplied; no status is inherited"
    original_evidence_summary: "BLOCKED_SOURCE: no original evidence summary, merge SHA, CI URL, deployment receipt, live probe, or independent verdict was supplied"
    created_at: "2026-12-04"
    schema_version: "1.1"
    
    lane: INTELX
    affected_agents:
      - INTELX
    component: "IntelX fast-lane freshness, deduplication, and kill-switch controls; exact implementation boundaries BLOCKED_SOURCE"
    task_type: "live behavioural certification"
    task_class: live_service
    priority: P2
    scoreboard_tier: P2_HYGIENE
    author: "ChatGPT (Systems & Evidence Architect)"
    worker_queue: "BLOCKED_SOURCE: exact IntelX worker-queue name was not supplied"
    assigned_worker: ""
    
    problem_statement: >
      The parent certification combined successful alert delivery with three
### live_proof_route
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
    
### five_piece_evidence_contract
    five_piece_evidence_contract:
      merged_commit_sha:
        reference: "BLOCKED_SOURCE: exact deployed implementation commit SHA not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: resolve the exact SHA running the tested suppression controls; do not use an unrelated current branch head"
      ci_run_url:
        reference: "BLOCKED_SOURCE: clickable CI run URL associated with the tested SHA not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: capture the relevant CI run URL and confirm its commit matches merged_commit_sha"
      deploy_proof:
        reference: "BLOCKED_SOURCE: deployment receipt mapping the tested SHA to IntelX-Server:8005 was not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: capture actual deployed build/service mapping; service-active or /health alone does not satisfy this item"
      live_behavioral_probe:
        reference: "BLOCKED_SOURCE: no raw stale/duplicate/kill-switch probe receipts were supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: capture separate raw receipts for all three negative cases and the bounded positive control if authorised"
      independent_verdict:
        reference: "BLOCKED_SOURCE: named non-author reviewer and verdict record not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: a non-author reviewer must inspect the actual suppression reasons and independent no-delivery evidence and issue an explicit verdict"
    
### blocked_source_register
(no separate register key in the design — blocked items are inline as BLOCKED_SOURCE values in the proof route and evidence contract above)

## TASK-FUT-01A
### Identity (first lines)
task_id: TASK-FUT-01A
    legacy_id: TASK-FUT-01
    title: "Certify Futuris scheduled forecast production and persistence: each scheduled cycle creates and stores forecasts with resolution dates"
    legacy_source_ids:
      - TASK-FUT-01
    source_record_url: "BLOCKED_SOURCE: canonical source-record URL for the original TASK-FUT-01 was not supplied"
    source_board_state: "BLOCKED_SOURCE: current board state of the parent record was not supplied"
    recreation_batch: "B1c-Part2"
    record_disposition: ACTIVE_RECREATE
    duplicate_of: []
    supersedes: []
    original_status: "BLOCKED_SOURCE: original parent status was not supplied; no status is inherited"
    original_evidence_summary: "BLOCKED_SOURCE: no original evidence summary, merge SHA, CI URL, deployment receipt, live probe, or independent verdict was supplied"
    created_at: "2026-12-04"
    schema_version: "1.1"
    
    lane: FUTURIS
    affected_agents:
      - FUTURIS
    component: "Futuris forecast scheduler, forecast production, and forecast persistence; exact scheduler/storage implementation boundaries BLOCKED_SOURCE"
    task_type: "live behavioural certification"
    task_class: live_service
    priority: P2
    scoreboard_tier: P2_HYGIENE
    author: "ChatGPT (Systems & Evidence Architect)"
    worker_queue: "BLOCKED_SOURCE: exact Futuris worker-queue name was not supplied"
    assigned_worker: ""
    
    problem_statement: >
      The parent certification combined production of scheduled forecasts with
### live_proof_route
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
    
### five_piece_evidence_contract
    five_piece_evidence_contract:
      merged_commit_sha:
        reference: "BLOCKED_SOURCE: exact deployed implementation commit SHA not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: resolve the exact SHA running the tested scheduler and forecast persistence path"
      ci_run_url:
        reference: "BLOCKED_SOURCE: clickable CI run URL associated with the tested SHA not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: capture relevant CI run URL and confirm its commit matches merged_commit_sha"
      deploy_proof:
        reference: "BLOCKED_SOURCE: deployment receipt mapping the tested SHA to Futuris on IntelX-Server:8004 was not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: capture actual deployed build/service mapping; a running service or health response is insufficient"
      live_behavioral_probe:
        reference: "BLOCKED_SOURCE: no natural scheduler-to-forecast-to-storage probe receipt was supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: capture scheduler event, forecast outputs, independent storage read-back, and resolution-date reconciliation"
      independent_verdict:
        reference: "BLOCKED_SOURCE: named non-author reviewer and verdict record not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: a non-author reviewer must independently inspect the scheduler, production outputs, stored records, and resolution dates"
    
### blocked_source_register
(no separate register key in the design — blocked items are inline as BLOCKED_SOURCE values in the proof route and evidence contract above)

## TASK-FUT-01B
### Identity (first lines)
task_id: TASK-FUT-01B
    legacy_id: TASK-FUT-01
    title: "Certify Futuris scoring integrity: matured forecasts are scored against real outcomes and accuracy figures use only scored forecasts"
    legacy_source_ids:
      - TASK-FUT-01
    source_record_url: "BLOCKED_SOURCE: canonical source-record URL for the original TASK-FUT-01 was not supplied"
    source_board_state: "BLOCKED_SOURCE: current board state of the parent record was not supplied"
    recreation_batch: "B1c-Part2"
    record_disposition: ACTIVE_RECREATE
    duplicate_of: []
    supersedes: []
    original_status: "BLOCKED_SOURCE: original parent status was not supplied; no status is inherited"
    original_evidence_summary: "BLOCKED_SOURCE: no original evidence summary, merge SHA, CI URL, deployment receipt, live probe, or independent verdict was supplied"
    created_at: "2026-12-04"
    schema_version: "1.1"
    
    lane: FUTURIS
    affected_agents:
      - FUTURIS
    component: "Futuris matured-forecast resolution, scoring persistence, and accuracy aggregation; exact implementation boundaries BLOCKED_SOURCE"
    task_type: "live behavioural certification"
    task_class: live_service
    priority: P2
    scoreboard_tier: P2_HYGIENE
    author: "ChatGPT (Systems & Evidence Architect)"
    worker_queue: "BLOCKED_SOURCE: exact Futuris worker-queue name was not supplied"
    assigned_worker: ""
    
    problem_statement: >
      The parent certification combined forecast production with later scoring.
### live_proof_route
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
    
### five_piece_evidence_contract
    five_piece_evidence_contract:
      merged_commit_sha:
        reference: "BLOCKED_SOURCE: exact deployed implementation commit SHA not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: resolve the exact SHA running the scoring, persistence, and accuracy aggregation paths"
      ci_run_url:
        reference: "BLOCKED_SOURCE: clickable CI run URL associated with the tested SHA not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: capture relevant CI run URL and confirm its commit matches merged_commit_sha"
      deploy_proof:
        reference: "BLOCKED_SOURCE: deployment receipt mapping the tested SHA to Futuris on IntelX-Server:8004 was not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: capture actual deployed build/service mapping; process-up or health alone is insufficient"
      live_behavioral_probe:
        reference: "BLOCKED_SOURCE: no raw matured-forecast/outcome/score/aggregate probe receipt was supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: capture actual outcome links, persisted scores, aggregate input set, independent recalculation, and unmeasured control where applicable"
      independent_verdict:
        reference: "BLOCKED_SOURCE: named non-author reviewer and verdict record not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: a non-author reviewer must independently verify outcome identity, persisted score state, scored-only aggregation, and recalculated metric"
    
### blocked_source_register
(no separate register key in the design — blocked items are inline as BLOCKED_SOURCE values in the proof route and evidence contract above)

## TASK-VYR-01A
### Identity (first lines)
task_id: TASK-VYR-01A
    legacy_id: TASK-VYR-01
    title: "Certify VyralX render correctness: queued job produces a real video file passing caption, BGM, watermark, and loudness machine QA"
    legacy_source_ids:
      - TASK-VYR-01
    source_record_url: "BLOCKED_SOURCE: canonical source-record URL for the original TASK-VYR-01 was not supplied"
    source_board_state: "BLOCKED_SOURCE: current board state of the parent record was not supplied"
    recreation_batch: "B1c-Part2"
    record_disposition: ACTIVE_RECREATE
    duplicate_of: []
    supersedes: []
    original_status: "BLOCKED_SOURCE: original parent status was not supplied; no status is inherited"
    original_evidence_summary: "BLOCKED_SOURCE: no original evidence summary, merge SHA, CI URL, deployment receipt, live probe, or independent verdict was supplied"
    created_at: "2026-12-04"
    schema_version: "1.1"
    
    lane: VYRALX
    affected_agents:
      - VYRALX
    component: "VyralX queued render pipeline and machine-QA checks; exact worker, output, and QA implementation boundaries BLOCKED_SOURCE"
    task_type: "render asset behavioural certification"
    task_class: video_asset
    priority: P0
    scoreboard_tier: P0_SCOREBOARD
    author: "ChatGPT (Systems & Evidence Architect)"
    worker_queue: "BLOCKED_SOURCE: exact VyralX worker-queue name was not supplied"
    assigned_worker: ""
    
    problem_statement: >
      The parent certification combined video rendering with the publication
### live_proof_route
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
    
### five_piece_evidence_contract
    five_piece_evidence_contract:
      merged_commit_sha:
        reference: "BLOCKED_SOURCE: exact deployed implementation commit SHA not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: resolve the exact SHA running the queue, render worker, and four machine-QA checks"
      ci_run_url:
        reference: "BLOCKED_SOURCE: clickable CI run URL associated with the tested SHA not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: capture relevant CI run URL and confirm its commit matches merged_commit_sha"
      deploy_proof:
        reference: "BLOCKED_SOURCE: deployment receipt mapping the tested SHA to VyralX-Server:8010 was not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: capture actual deployed build/worker mapping; process-up or health response alone does not satisfy this item"
      live_behavioral_probe:
        reference: "BLOCKED_SOURCE: no raw queue-to-render-to-four-QA receipt was supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: capture queue identity, artifact, checksum, all four QA results, independent file inspection, and unpublished state"
      independent_verdict:
        reference: "BLOCKED_SOURCE: named non-author reviewer and verdict record not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: a non-author reviewer must inspect the actual output artifact and the four QA receipts and issue an explicit verdict"
    
### blocked_source_register
(no separate register key in the design — blocked items are inline as BLOCKED_SOURCE values in the proof route and evidence contract above)

## TASK-VYR-01B
### Identity (first lines)
task_id: TASK-VYR-01B
    legacy_id: TASK-VYR-01
    title: "Certify VyralX publish-gate integrity: renders remain unlisted until every gate passes and failed-QA renders can never be published by the pipeline"
    legacy_source_ids:
      - TASK-VYR-01
    source_record_url: "BLOCKED_SOURCE: canonical source-record URL for the original TASK-VYR-01 was not supplied"
    source_board_state: "BLOCKED_SOURCE: current board state of the parent record was not supplied"
    recreation_batch: "B1c-Part2"
    record_disposition: ACTIVE_RECREATE
    duplicate_of: []
    supersedes: []
    original_status: "BLOCKED_SOURCE: original parent status was not supplied; no status is inherited"
    original_evidence_summary: "BLOCKED_SOURCE: no original evidence summary, merge SHA, CI URL, deployment receipt, live probe, or independent verdict was supplied"
    created_at: "2026-12-04"
    schema_version: "1.1"
    
    lane: VYRALX
    affected_agents:
      - VYRALX
    component: "VyralX publish-gate state machine, unlisted-state control, and publication dispatch; exact implementation boundaries BLOCKED_SOURCE"
    task_type: "publication-gate behavioural certification"
    task_class: video_asset
    priority: P0
    scoreboard_tier: P0_SCOREBOARD
    author: "ChatGPT (Systems & Evidence Architect)"
    worker_queue: "BLOCKED_SOURCE: exact VyralX worker-queue name was not supplied"
    assigned_worker: ""
    
    problem_statement: >
      The parent certification combined render correctness with publication-gate
### live_proof_route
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
    
### five_piece_evidence_contract
    five_piece_evidence_contract:
      merged_commit_sha:
        reference: "BLOCKED_SOURCE: exact deployed implementation commit SHA not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: resolve the exact SHA running the publication gate, state mapping, and all publication-capable routes"
      ci_run_url:
        reference: "BLOCKED_SOURCE: clickable CI run URL associated with the tested SHA not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: capture relevant CI run URL and confirm its commit matches merged_commit_sha"
      deploy_proof:
        reference: "BLOCKED_SOURCE: deployment receipt mapping the tested SHA to VyralX-Server:8010 was not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: capture actual deployed build/publication worker mapping; process-up or health response alone is insufficient"
      live_behavioral_probe:
        reference: "BLOCKED_SOURCE: no raw unlisted/pending/failed-QA/route-bypass/gate-clear probe receipts were supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: capture gate registry, asset identities, blocked decisions, no-public-publish evidence, provider-side state, and gate-clear eligibility result"
      independent_verdict:
        reference: "BLOCKED_SOURCE: named non-author reviewer and verdict record not supplied"
        timestamp: "PENDING_CAPTURE"
        result: "PENDING: a non-author reviewer must inspect the gate inventory, failed-QA block across routes, provider-side state, and positive eligibility control"
    
### blocked_source_register
(no separate register key in the design — blocked items are inline as BLOCKED_SOURCE values in the proof route and evidence contract above)

## TASK-MEM-03A
### Identity (first lines)
NOT ON DISK — the full MEM-03A design text does not exist in any saved file. MEM-03A is named in GATE_BATCH1C_PART2.md (the MEM-03 split) and in the Batch 1c Part 2 REVISE-application pack (field-level change sets only, file 93ab8c3f-...-result-f5b87096398c.txt in the subagent-output store). The full design record with its live_proof_route exists only in the ChatGPT 1 conversation (6b113014) and was never filed.
### live_proof_route
UNCONFIRMED — no source text available.
### five_piece_evidence_contract
UNCONFIRMED — no source text available.
### blocked_source_register
UNCONFIRMED — no source text available.

## TASK-MEM-03B
### Identity (first lines)
NOT ON DISK — same as MEM-03A: named in GATE_BATCH1C_PART2.md and in the REVISE-application pack (field-level change sets only). Full design text exists only in the ChatGPT 1 conversation (6b113014) and was never filed.
### live_proof_route
UNCONFIRMED — no source text available.
### five_piece_evidence_contract
UNCONFIRMED — no source text available.
### blocked_source_register
UNCONFIRMED — no source text available.
