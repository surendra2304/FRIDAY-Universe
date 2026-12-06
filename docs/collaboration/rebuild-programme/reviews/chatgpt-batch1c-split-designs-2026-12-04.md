- browser: cloud
- declared sites:
  - chatgpt.com
- environment: Environment 1, the cloud browser environment this run used
- receipts:
  - None
- report:
  - status: completed
  - summary: Outcome: In the same ChatGPT conversation "Reverification programme design" at https://chatgpt.com/c/6b113014-a3b8-83ee-9596-905344937861, with Thinking mode ON, I sent ONE message at 12:46 PM IST on Fri 2026-12-04 asking ChatGPT to design the three Batch 1c Part 2 splits as six full split-design records. ChatGPT replied in full (worked for 3m 58s, finished, single reply in PART 1–PART 3 plus a consolidated register). All six children were delivered: TASK-INT-01A (5h, IntelX-Server, 5 ACs), TASK-INT-01B (5h, IntelX-Server, 4 ACs), TASK-FUT-01A (5h, IntelX-Server, 5 ACs), TASK-FUT-01B (6h, IntelX-Server, 5 ACs), TASK-VYR-01A (5h, VyralX-Server, 5 ACs), TASK-VYR-01B (5h, VyralX-Server, 5 ACs) — total 31 estimated worker hours, each child ≤8 hours. Every child is labelled a split design, has ready_for_pool: false, Gemini review PENDING, and extensive BLOCKED_SOURCE markings for facts not in the brief (entrypoints, thresholds, schemas, commit SHA, CI URL, deploy proof, named verifier). All six designs are carried verbatim below, exactly as ChatGPT delivered them.
    
    --- VERBATIM SPLIT DESIGNS FROM CHATGPT (begins) ---
    
    Batch 1c Part 2 — six split designs
    
    PART 1 of 3 — IntelX split designs
    
    These are fresh split designs, not verbatim copies of the three parent records. The child task IDs and boundaries follow the Gemini ruling in your brief. The record structure follows TASK-STANDARD-v1.md, including v1.1 fields, three to seven atomic acceptance criteria per task, the strict target_host enum, rollback, and the five-piece evidence contract.
    TASK-STANDARD-v1.md
    
    Source-boundary note: the related source material identifies IntelX as running on IntelX-Server:8005 and names IntelX.service; it does not establish the exact fast-lane worker, breaking-news feed, owner delivery channel, freshness threshold, or kill-switch configuration. Those details remain explicitly blocked below.
    Pasted text(20261203-134547).txt
    
    1A. TASK-INT-01A — live alert path end-to-end
    
    SPLIT DESIGN A BLOCKED_SOURCE details remain
    
    YAML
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
    
    lifecycle:
      implemented: "BLOCKED_SOURCE: implementation state not supplied"
      tested: "NOT_VERIFIED"
      merged: "NOT_VERIFIED"
      deployed: "NOT_VERIFIED"
      production_verified: false
      prior_verified_status_inherited: false
    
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
    
    1B. TASK-INT-01B — negative controls: stale, duplicate, and kill switch
    
    SPLIT DESIGN B BLOCKED_SOURCE details remain
    
    YAML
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
    
    lifecycle:
      implemented: "BLOCKED_SOURCE: implementation state not supplied"
      tested: "NOT_VERIFIED"
      merged: "NOT_VERIFIED"
      deployed: "NOT_VERIFIED"
      production_verified: false
      prior_verified_status_inherited: false
    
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
    
    IntelX split boundary: TASK-INT-01A owns the positive path through actual owner receipt. TASK-INT-01B owns stale, duplicate, and kill-switch suppression, including independent proof that no notification was delivered for each suppressed case. Neither child may claim the parent's whole objective by passing only its own half.
    
    Batch 1c Part 2 — six split designs
    
    PART 2 of 3 — Futuris split designs
    
    The source material identifies Futuris on IntelX-Server:8004. The precise systemd unit, scheduler cadence, forecast schema, storage tables, resolution-date field, outcome source, and scoring formula are not established by the available source material, so the records keep those details BLOCKED_SOURCE.
    Pasted text(20261203-160758).txt
    
    2A. TASK-FUT-01A — forecast production and persistence
    
    SPLIT DESIGN A BLOCKED_SOURCE details remain
    
    YAML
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
    
    lifecycle:
      implemented: "BLOCKED_SOURCE: implementation state not supplied"
      tested: "NOT_VERIFIED"
      merged: "NOT_VERIFIED"
      deployed: "NOT_VERIFIED"
      production_verified: false
      prior_verified_status_inherited: false
    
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
    
    2B. TASK-FUT-01B — scoring integrity and accuracy aggregation
    
    SPLIT DESIGN B BLOCKED_SOURCE details remain
    
    YAML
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
    
    lifecycle:
      implemented: "BLOCKED_SOURCE: implementation state not supplied"
      tested: "NOT_VERIFIED"
      merged: "NOT_VERIFIED"
      deployed: "NOT_VERIFIED"
      production_verified: false
      prior_verified_status_inherited: false
    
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
    
    Futuris split boundary: TASK-FUT-01A owns the scheduler-to-forecast-to-storage path, including resolution-date persistence. TASK-FUT-01B owns matured-forecast resolution, persisted scoring, exclusion of unscored records, and accuracy aggregation. Neither child may claim forecast quality solely because scoring machinery ran.
    
    Batch 1c Part 2 — six split designs
    
    PART 3 of 3 — VyralX split designs and consolidated handoff
    
    The related VyralX source material identifies the deployed VyralX host as VyralX-Server:8010. The exact render worker, systemd unit, output path, publishing provider, QA detector implementations, and gate registry are not established by the available source material and remain BLOCKED_SOURCE.
    Pasted text(20261203-134547).txt
    
    3A. TASK-VYR-01A — render correctness and machine QA
    
    SPLIT DESIGN A BLOCKED_SOURCE details remain
    
    YAML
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
    
    lifecycle:
      implemented: "BLOCKED_SOURCE: implementation state not supplied"
      tested: "NOT_VERIFIED"
      merged: "NOT_VERIFIED"
      deployed: "NOT_VERIFIED"
      production_verified: false
      prior_verified_status_inherited: false
    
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
    
    3B. TASK-VYR-01B — publish-gate integrity and failed-QA blocking
    
    SPLIT DESIGN B BLOCKED_SOURCE details remain
    
    YAML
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
    
    lifecycle:
      implemented: "BLOCKED_SOURCE: implementation state not supplied"
      tested: "NOT_VERIFIED"
      merged: "NOT_VERIFIED"
      deployed: "NOT_VERIFIED"
      production_verified: false
      prior_verified_status_inherited: false
    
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
    
    VyralX split boundary: TASK-VYR-01A owns the render artifact and its four machine-QA properties. TASK-VYR-01B owns publication state, pending-gate behaviour, the failed-QA hard block, and the all-gates-passed eligibility control. A successful render does not imply publication is permitted.
    
    Consolidated split register
    
    Parent | Child task | Outcome owned | Target host | Class | Priority / tier | Hours
    TASK-INT-01 | TASK-INT-01A | Real event through detection to owner receipt | IntelX-Server | live_service | P2 / P2_HYGIENE | 5
    TASK-INT-01 | TASK-INT-01B | Stale, duplicate, and kill-switch suppression | IntelX-Server | live_service | P2 / P2_HYGIENE | 5
    TASK-FUT-01 | TASK-FUT-01A | Scheduled forecast production and persistence with resolution dates | IntelX-Server | live_service | P2 / P2_HYGIENE | 5
    TASK-FUT-01 | TASK-FUT-01B | Matured-forecast scoring and scored-only accuracy aggregates | IntelX-Server | live_service | P2 / P2_HYGIENE | 6
    TASK-VYR-01 | TASK-VYR-01A | Rendered artifact and four machine-QA properties | VyralX-Server | video_asset | P0 / P0_SCOREBOARD | 5
    TASK-VYR-01 | TASK-VYR-01B | Unlisted state and failed-QA publication block | VyralX-Server | video_asset | P0 / P0_SCOREBOARD | 5
    
    Total: 6 child tasks · 31 estimated worker hours · each child is within the standard's 2–6 focused-hour target and below the 8-hour maximum.
    
    Dependency and readiness register
    
    Child | Critical information to recover before READY_POOL
    TASK-INT-01A | Fast-lane entrypoint, real breaking-news feed, event/alert identity, delivery provider, owner destination, and receipt method
    TASK-INT-01B | Approved freshness rule, deduplication identity/state, kill-switch semantics, safe fixture injection, and independent no-delivery observation
    TASK-FUT-01A | Natural scheduler cadence/timezone, production forecast path, storage schema/read-back, and resolution-date field/rule
    TASK-FUT-01B | Matured forecast identity, real outcome source, approved scoring formula, persisted score schema, and scored-only aggregation rule
    TASK-VYR-01A | Queue/render path, output identity, caption/BGM QA rules, watermark detector/coverage, and approved loudness range
    TASK-VYR-01B | Complete gate registry, all publish-capable paths, QA-to-asset binding, provider state mapping, and safe unlisted test destination
    
    Five-piece evidence and admission rule — all six children
    
    Every child begins with all lifecycle states unverified and production_verified: false. No parent's historical status or evidence is inherited by a split child.
    
    For each child, the required evidence must be independently captured:
    
    merged_commit_sha — exact code SHA corresponding to the behaviour being tested.
    
    ci_run_url — clickable CI run URL associated with that SHA.
    
    deploy_proof — evidence that the tested SHA is actually deployed to the child's target host and service.
    
    live_behavioral_probe — raw behavioural proof for that child's precise acceptance criteria.
    
    independent_verdict — named non-author reviewer's explicit verdict.
    
    A service health check, HTTP 200 response, process-up state, merge alone, or executor self-verdict cannot substitute for any behavioural proof or independent verdict.
    TASK-STANDARD-v1.md
    
    Handoff to Muse: preserve these as six separate child records linked to their original parent IDs. Recover the named BLOCKED_SOURCE implementation details from the actual deployed configuration and source records before execution. Do not merge the A/B proof routes back into one broad certification task.
    
    Handoff to Gemini: review each child independently against the claim rule, 3–7 atomic acceptance criteria, bounded sizing, strict host enum, live proof route, rollback/safety, and five-piece evidence contract. All six are designed; none is represented as approved, claimable, deployed, or production-verified.
    
    --- VERBATIM SPLIT DESIGNS FROM CHATGPT (ends) ---
    
    Note: none of the six children is READY_POOL — each has ready_for_pool: false and Gemini review PENDING, pending recovery of its BLOCKED_SOURCE details. The conversation tab is left open at the URL above.Outcome: In the same ChatGPT conversation "Reverification programme design" at https://chatgpt.com/c/6b113014-a3b8-83ee-9596-905344937861, with Thinking mode ON, I sent ONE message at 12:46 PM IST on Fri 2026-12-04 asking ChatGPT to design the three Batch 1c Part 2 splits as six full split-design records. ChatGPT replied in full (worked for 3m 58s, finished, single reply in PART 1–PART 3 plus a consolidated register). All six children were delivered: TASK-INT-01A (5h, IntelX-Server, 5 ACs), TASK-INT-01B (5h, IntelX-Server, 4 ACs), TASK-FUT-01A (5h, IntelX-Server, 5 ACs), TASK-FUT-01B (6h, IntelX-Server, 5 ACs), TASK-VYR-01A (5h, VyralX-Server, 5 ACs), TASK-VYR-01B (5h, VyralX-Server, 5 ACs) — total 31 estimated worker hours, each child ≤8 hours. Every child is labelled a split design, has ready_for_pool: false, Gemini review PENDING, and extensive BLOCKED_SOURCE markings for facts not in the brief (entrypoints, thresholds, schemas, commit SHA, CI URL, deploy proof, named verifier). All six designs are carried verbatim below, exactly as ChatGPT delivered them.

--- VERBATIM SPLIT DESIGNS FROM CHATGPT (begins) ---

Batch 1c Part 2 — six split designs

PART 1 of 3 — IntelX split designs

These are fresh split designs, not verbatim copies of the three parent records. The child task IDs and boundaries follow the Gemini ruling in your brief. The record structure follows TASK-STANDARD-v1.md, including v1.1 fields, three to seven atomic acceptance criteria per task, the strict target_host enum, rollback, and the five-piece evidence contract.
TASK-STANDARD-v1.md

Source-boundary note: the related source material identifies IntelX as running on IntelX-Server:8005 and names IntelX.service; it does not establish the exact fast-lane worker, breaking-news feed, owner delivery channel, freshness threshold, or kill-switch configuration. Those details remain explicitly blocked below.
Pasted text(20261203-134547).txt

1A. TASK-INT-01A — live alert path end-to-end

SPLIT DESIGN A BLOCKED_SOURCE details remain

YAML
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

lifecycle:
  implemented: "BLOCKED_SOURCE: implementation state not supplied"
  tested: "NOT_VERIFIED"
  merged: "NOT_VERIFIED"
  deployed: "NOT_VERIFIED"
  production_verified: false
  prior_verified_status_inherited: false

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

1B. TASK-INT-01B — negative controls: stale, duplicate, and kill switch

SPLIT DESIGN B BLOCKED_SOURCE details remain

YAML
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

lifecycle:
  implemented: "BLOCKED_SOURCE: implementation state not supplied"
  tested: "NOT_VERIFIED"
  merged: "NOT_VERIFIED"
  deployed: "NOT_VERIFIED"
  production_verified: false
  prior_verified_status_inherited: false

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

IntelX split boundary: TASK-INT-01A owns the positive path through actual owner receipt. TASK-INT-01B owns stale, duplicate, and kill-switch suppression, including independent proof that no notification was delivered for each suppressed case. Neither child may claim the parent's whole objective by passing only its own half.

Batch 1c Part 2 — six split designs

PART 2 of 3 — Futuris split designs

The source material identifies Futuris on IntelX-Server:8004. The precise systemd unit, scheduler cadence, forecast schema, storage tables, resolution-date field, outcome source, and scoring formula are not established by the available source material, so the records keep those details BLOCKED_SOURCE.
Pasted text(20261203-160758).txt

2A. TASK-FUT-01A — forecast production and persistence

SPLIT DESIGN A BLOCKED_SOURCE details remain

YAML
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

lifecycle:
  implemented: "BLOCKED_SOURCE: implementation state not supplied"
  tested: "NOT_VERIFIED"
  merged: "NOT_VERIFIED"
  deployed: "NOT_VERIFIED"
  production_verified: false
  prior_verified_status_inherited: false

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

2B. TASK-FUT-01B — scoring integrity and accuracy aggregation

SPLIT DESIGN B BLOCKED_SOURCE details remain

YAML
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

lifecycle:
  implemented: "BLOCKED_SOURCE: implementation state not supplied"
  tested: "NOT_VERIFIED"
  merged: "NOT_VERIFIED"
  deployed: "NOT_VERIFIED"
  production_verified: false
  prior_verified_status_inherited: false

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

Futuris split boundary: TASK-FUT-01A owns the scheduler-to-forecast-to-storage path, including resolution-date persistence. TASK-FUT-01B owns matured-forecast resolution, persisted scoring, exclusion of unscored records, and accuracy aggregation. Neither child may claim forecast quality solely because scoring machinery ran.

Batch 1c Part 2 — six split designs

PART 3 of 3 — VyralX split designs and consolidated handoff

The related VyralX source material identifies the deployed VyralX host as VyralX-Server:8010. The exact render worker, systemd unit, output path, publishing provider, QA detector implementations, and gate registry are not established by the available source material and remain BLOCKED_SOURCE.
Pasted text(20261203-134547).txt

3A. TASK-VYR-01A — render correctness and machine QA

SPLIT DESIGN A BLOCKED_SOURCE details remain

YAML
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

lifecycle:
  implemented: "BLOCKED_SOURCE: implementation state not supplied"
  tested: "NOT_VERIFIED"
  merged: "NOT_VERIFIED"
  deployed: "NOT_VERIFIED"
  production_verified: false
  prior_verified_status_inherited: false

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

3B. TASK-VYR-01B — publish-gate integrity and failed-QA blocking

SPLIT DESIGN B BLOCKED_SOURCE details remain

YAML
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

lifecycle:
  implemented: "BLOCKED_SOURCE: implementation state not supplied"
  tested: "NOT_VERIFIED"
  merged: "NOT_VERIFIED"
  deployed: "NOT_VERIFIED"
  production_verified: false
  prior_verified_status_inherited: false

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

VyralX split boundary: TASK-VYR-01A owns the render artifact and its four machine-QA properties. TASK-VYR-01B owns publication state, pending-gate behaviour, the failed-QA hard block, and the all-gates-passed eligibility control. A successful render does not imply publication is permitted.

Consolidated split register

Parent | Child task | Outcome owned | Target host | Class | Priority / tier | Hours
TASK-INT-01 | TASK-INT-01A | Real event through detection to owner receipt | IntelX-Server | live_service | P2 / P2_HYGIENE | 5
TASK-INT-01 | TASK-INT-01B | Stale, duplicate, and kill-switch suppression | IntelX-Server | live_service | P2 / P2_HYGIENE | 5
TASK-FUT-01 | TASK-FUT-01A | Scheduled forecast production and persistence with resolution dates | IntelX-Server | live_service | P2 / P2_HYGIENE | 5
TASK-FUT-01 | TASK-FUT-01B | Matured-forecast scoring and scored-only accuracy aggregates | IntelX-Server | live_service | P2 / P2_HYGIENE | 6
TASK-VYR-01 | TASK-VYR-01A | Rendered artifact and four machine-QA properties | VyralX-Server | video_asset | P0 / P0_SCOREBOARD | 5
TASK-VYR-01 | TASK-VYR-01B | Unlisted state and failed-QA publication block | VyralX-Server | video_asset | P0 / P0_SCOREBOARD | 5

Total: 6 child tasks · 31 estimated worker hours · each child is within the standard's 2–6 focused-hour target and below the 8-hour maximum.

Dependency and readiness register

Child | Critical information to recover before READY_POOL
TASK-INT-01A | Fast-lane entrypoint, real breaking-news feed, event/alert identity, delivery provider, owner destination, and receipt method
TASK-INT-01B | Approved freshness rule, deduplication identity/state, kill-switch semantics, safe fixture injection, and independent no-delivery observation
TASK-FUT-01A | Natural scheduler cadence/timezone, production forecast path, storage schema/read-back, and resolution-date field/rule
TASK-FUT-01B | Matured forecast identity, real outcome source, approved scoring formula, persisted score schema, and scored-only aggregation rule
TASK-VYR-01A | Queue/render path, output identity, caption/BGM QA rules, watermark detector/coverage, and approved loudness range
TASK-VYR-01B | Complete gate registry, all publish-capable paths, QA-to-asset binding, provider state mapping, and safe unlisted test destination

Five-piece evidence and admission rule — all six children

Every child begins with all lifecycle states unverified and production_verified: false. No parent's historical status or evidence is inherited by a split child.

For each child, the required evidence must be independently captured:

merged_commit_sha — exact code SHA corresponding to the behaviour being tested.

ci_run_url — clickable CI run URL associated with that SHA.

deploy_proof — evidence that the tested SHA is actually deployed to the child's target host and service.

live_behavioral_probe — raw behavioural proof for that child's precise acceptance criteria.

independent_verdict — named non-author reviewer's explicit verdict.

A service health check, HTTP 200 response, process-up state, merge alone, or executor self-verdict cannot substitute for any behavioural proof or independent verdict.
TASK-STANDARD-v1.md

Handoff to Muse: preserve these as six separate child records linked to their original parent IDs. Recover the named BLOCKED_SOURCE implementation details from the actual deployed configuration and source records before execution. Do not merge the A/B proof routes back into one broad certification task.

Handoff to Gemini: review each child independently against the claim rule, 3–7 atomic acceptance criteria, bounded sizing, strict host enum, live proof route, rollback/safety, and five-piece evidence contract. All six are designed; none is represented as approved, claimable, deployed, or production-verified.

--- VERBATIM SPLIT DESIGNS FROM CHATGPT (ends) ---

Note: none of the six children is READY_POOL — each has ready_for_pool: false and Gemini review PENDING, pending recovery of its BLOCKED_SOURCE details. The conversation tab is left open at the URL above.