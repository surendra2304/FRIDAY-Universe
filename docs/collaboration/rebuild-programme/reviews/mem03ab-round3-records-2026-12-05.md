RECORD 1 — TASK-B1C17-MEM-03A (ROUND-3 REVISED)
    YAML
    task_id: TASK-B1C17-MEM-03A
    title: "Memora credential boundary — own-key authentication, cross-agent impersonation, retired credentials, OBO privilege matrix and FRIDAY shared-store recall"
    
    legacy_id: TASK-MEM-005-R1
    legacy_source_ids:
      - TASK-MEM-005-R1
      - TASK-B1C17-MEM-03
    
    recreates: TASK-MEM-005-R1
    parent: TASK-B1C17-MEM-03
    parent_disposition: SUPERSEDED_BY_SPLIT
    supersedes: TASK-B1C17-MEM-03
    duplicate_of: null
    
    source_record_url: "TO_BE_PINNED — BLOCKING-REVISE — exact source-record URL for the parent/source record is not pinned."
    source_board_state: "TO_BE_PINNED — BLOCKING-REVISE — exact source-board snapshot/state for the parent/source record is not pinned."
    original_status: "TO_BE_PINNED — BLOCKING-REVISE — original status from the authoritative parent/source record is not pinned."
    original_evidence_summary: "TO_BE_PINNED — BLOCKING-REVISE — exact original evidence summary from the authoritative parent/source record is not pinned."
    original_claim: "TO_BE_PINNED — BLOCKING-REVISE — exact verbatim original_claim from parent TASK-B1C17-MEM-03 is not present in the supplied source material; do not substitute a paraphrase or the legacy TASK-MEM-005-R1 brief."
    
    recreation_batch: Batch1c Part2
    record_disposition: ACTIVE_RECREATE
    created_at: 2026-12-05
    schema_version: TASK-STANDARD-v1.1
    revision_round: 3
    revised_at: 2026-12-05
    revision_note: "Round-3 revision applying Gemini 1 re-gate corrections. All unresolved items in the supplied MEM-03A blocking register remain explicit and unresolved. No source value, command, endpoint, host, evidence location, or deployment scope has been invented."
    author: ChatGPT
    
    lane: MEMORA
    component: Memora credential boundary and FRIDAY shared-store recall
    affected_agents: "TO_BE_PINNED — CLAIM-TIME PIN — resolve the actual active fleet/agent list from the live host inventory and freeze it in the Claim Header before any probe."
    
    task_type: "TO_BE_PINNED — BLOCKING-REVISE — authoritative task_type value is not pinned."
    task_class: live_service
    priority: P1
    scoreboard_tier: P1_UNIVERSE
    worker_queue: "TO_BE_PINNED — BLOCKING-REVISE — authoritative worker_queue value is not pinned."
    assigned_worker: ""
    
    target_host: Oracle Server 1
    affected_hosts:
      - Oracle Server 1
      - Oracle Server 2
      - FRIDAY-Server
      - Stratex-Server
      - VyralX-Server
      - IntelX-Server
    
    affected_hosts_clarification:
      status: "TO_BE_PINNED — CLAIM-TIME PIN"
      note: "The six-host list is a historical fleet enumeration only. It is not an assertion that the current fleet or affected-agent set is unchanged."
      required_resolution: "Resolve the actual current fleet and affected agents with one deterministic live-host inventory command. Freeze the resolved host and agent list in the Claim Header before the probe. Do not assume the historical six-host list remains current."
    
    dependency_status: CLEAR
    dependencies: []
    downstream_consumers:
      - MEM-01
      - MEM-02
    
    gate_verdict: "REVISE — READY_FOR_POOL: NO"
    readiness: "NOT READY_FOR_POOL"
    production_verified: false
    
    ## Problem / impact / outcome
    
    problem_statement: >
      Memora on Oracle Server 1:8002 must enforce the per-agent credential
      boundary and scoped on-behalf-of (OBO) delegation in the actual active
      fleet. Each active agent must authenticate with its own dedicated
      Memora key; one agent must not impersonate another; retired shared
      credentials must be rejected; OBO access must match the configured
      permission boundary; and FRIDAY must complete a successful recall from
      the shared store without an authentication 401.
    
    user_impact: >
      If Memora accepts cross-agent credentials, retired shared credentials,
      or OBO requests outside the configured permission boundary, one agent
      may access or modify another agent's memory without authorization.
      If FRIDAY's shared-store recall fails, the shared memory path is not
      demonstrated to work for the user-facing agent. A green health check
      or an HTTP response that is merely not 401 does not prove this
      credential boundary or successful recall.
    
    desired_outcome: >
      The live Memora credential boundary is demonstrated through the
      authenticated matrix: each active agent's own dedicated key is
      accepted; cross-agent impersonation is rejected; every retired shared
      credential is rejected; the four OBO permission cases produce their
      specified authorization outcomes; and FRIDAY successfully recalls
      the selected shared-store test content without an HTTP 401 at any
      step. No plaintext API key is exposed in output, logs, commits,
      exports, or evidence.
    
    canonical_claim: >
      When each active agent in the claim-time-frozen fleet authenticates
      against Memora on Oracle Server 1:8002 using its own dedicated
      {AGENT}_MEMORA_API_KEY, when cross-agent impersonation and retired
      shared credentials are tested, when the four configured OBO
      authorization cases are exercised, and when FRIDAY performs a recall
      from the shared store, Memora must accept each active agent's own-key
      request with HTTP 200, reject every cross-agent impersonation attempt
      with HTTP 401, reject every retired shared credential with HTTP 401,
      enforce the configured OBO matrix as master OBO HTTP 403, granted
      FRIDAY OBO read HTTP 200, FRIDAY OBO write without write permission
      HTTP 403, and ungranted OBO read HTTP 403, and complete FRIDAY's
      shared-store recall successfully with no HTTP 401 at any step,
      without exposing plaintext API keys. The OBO endpoints and exact
      permission configuration, live commands, actual fleet list, and
      evidence destinations remain explicit pins and must not be invented.
    
    scope_in:
      - "Parent AC-01: own-key authentication for every active agent in the actual claim-time-frozen fleet."
      - "Parent AC-02: cross-agent impersonation rejection."
      - "Parent AC-03: rejection of retired shared credentials."
      - "Parent AC-04: the four-case OBO privilege matrix."
      - "Parent AC-06: FRIDAY shared-store recall portion only."
      - "Live authentication and authorization behaviour against Memora on Oracle Server 1:8002."
      - "Sanitized evidence of the credential and authorization outcomes, plus the successful FRIDAY recall."
    
    scope_out:
      - "Client-side {AGENT}_MEMORA_API_KEY versus {AGENT}_API_KEY precedence in Futuris and Stratex; this belongs to TASK-B1C17-MEM-03B."
      - "The active Futuris/Stratex polling window, polling 401 retry-loop observation, inert probe.coordinator envelope, and Futuris /v1/events cursor advancement; these belong to TASK-B1C17-MEM-03B."
      - "Any evidence containing plaintext API keys."
      - "Any assumption that a historical fleet list is the current fleet without claim-time confirmation."
    
    expected_deliverables:
      - "Sanitized own-key authentication matrix for every active agent in the actual claim-time-frozen fleet, showing the expected HTTP 200 outcomes and no plaintext keys."
      - "Sanitized cross-agent impersonation matrix showing HTTP 401 for every attempted cross-agent identity use and no plaintext keys."
      - "Sanitized retired-credential matrix showing HTTP 401 for every retired shared credential and no plaintext keys."
      - "Sanitized OBO authorization matrix showing master OBO 403, granted FRIDAY OBO read 200, FRIDAY OBO write without write permission 403, and ungranted OBO read 403."
      - "Sanitized FRIDAY shared-store recall trace demonstrating successful retrieval of the selected shared-store test content and no HTTP 401 at any step. No HTTP 200 status is claimed as the recall acceptance criterion."
      - "The complete five-piece evidence contract in the section below, once all five pieces have actually landed."
      - "No plaintext API keys in any deliverable or evidence artefact."
    
    ## Sizing / execution
    
    size_band: M
    estimated_worker_hours: 5
    sizing_rationale: >
      M / 5h is within the 2–6 hour band. The work is one bounded live
      credential-boundary and shared-store-recall sweep on the Memora service,
      covering five atomic acceptance criteria. Claim-time host discovery
      and unresolved source retrieval are not counted as completed
      implementation or proof.
    
    implementation_approach: >
      Resolve and freeze the actual active fleet and affected-agent list
      before the probe. Resolve the affected repository/host paths and
      labelled test-credential references without displaying secret values.
      Obtain the exact OBO permission configuration and endpoint definitions
      before attempting the OBO matrix. Execute the own-key, cross-agent,
      retired-key, and OBO cases against the live Memora service on Oracle
      Server 1:8002. Then execute FRIDAY's shared-store recall using the
      exact claim-time-pinned recall command and shared-store test reference.
      Capture sanitized request outcomes, authorization results, and the
      successful recall trace. Do not treat a non-401 response alone as a
      successful recall. Do not claim production verification until the
      five-piece evidence contract is complete and independently reviewed.
    
    affected_files_or_services:
      - "Memora service on Oracle Server 1:8002."
      - "Actual active fleet client environments — exact current host and agent set: TO_BE_PINNED — CLAIM-TIME PIN."
      - "Exact repository and host file paths affected by the credential boundary: TO_BE_PINNED — CLAIM-TIME PIN — resolve each path with a deterministic repository/host command and freeze the resolved paths and SHA-256 values in the Claim Header before the behavioural probe."
      - "OBO authorization configuration and the relevant live endpoints: TO_BE_PINNED — BLOCKING-REVISE — exact configuration and endpoint paths are not supplied."
    
    test_fixtures:
      dedicated_test_credentials:
        status: "TO_BE_PINNED — CLAIM-TIME PIN"
        requirement: "Labelled references to dedicated test credentials for each active agent in the claim-time-frozen fleet. Never include plaintext credential values in the task, command output, logs, or evidence."
      retired_shared_credentials:
        status: "TO_BE_PINNED — CLAIM-TIME PIN"
        requirement: "Labelled references identifying every retired shared credential to be tested. Resolve the references from host/vault metadata using the deterministic claim-time procedure. Never print or copy plaintext values."
      obo_configuration:
        status: "TO_BE_PINNED — BLOCKING-REVISE"
        requirement: "Exact OBO permission configuration, exact endpoint paths, and the permission state required to distinguish all four OBO cases must be pinned before READY_POOL."
      friday_shared_store_recall:
        status: "TO_BE_PINNED — BLOCKING-REVISE"
        requirement: "Exact FRIDAY live recall command and the shared-store reference/test item to be recalled must be supplied. A generic successful HTTP response is not sufficient."
      host_and_agent_inventory:
        status: "TO_BE_PINNED — CLAIM-TIME PIN"
        requirement: "The actual active fleet and agent set must be resolved by one deterministic live-host command and frozen in the Claim Header before the probe."
      plaintext_secret_rule: "No plaintext API key may appear in the record, terminal output, logs, commits, exports, screenshots, or evidence."
    
    resource_requirements:
      - "Live access to Memora on Oracle Server 1:8002."
      - "Read-only access to current fleet and host/vault metadata for resolving labelled credential references."
      - "Access to the actual active agent client environments after claim-time host resolution."
      - "Access to the live OBO permission configuration and exact OBO endpoints once their locations are pinned."
      - "Access to FRIDAY's live shared-store recall path and the selected shared-store test reference."
      - "A secure evidence destination that stores sanitized outcomes and never stores plaintext credential values."
    
    risk_level: "TO_BE_PINNED — BLOCKING-REVISE — authoritative risk_level value is not pinned."
    
    rollback_plan: >
      Exact restore steps remain TO_BE_PINNED — BLOCKING-REVISE. Before
      READY_POOL, the record must name the exact prior configuration state
      to restore, how any test-only credential material is removed or
      reverted, how the pre-probe state is read back, and how the operator
      verifies that the live credential configuration is restored. No
      credential rotation or production configuration change may be
      improvised as part of a verification probe. No plaintext key may be
      copied into the rollback record or evidence.
    
    ## Acceptance criteria
    
    acceptance_criteria:
    
      - ac_id: AC-01
        description: "Every active agent authenticates with its own dedicated Memora key — parent AC-01."
        source_mapping: "Parent TASK-B1C17-MEM-03 AC-01."
        given: >
          The actual active fleet and agent list have been resolved and
          frozen in the Claim Header. Each active agent has a labelled
          dedicated Memora test-credential reference. The plaintext
          credential values remain undisplayed.
        when: >
          Each active agent performs its own authenticated request against
          the live Memora service on Oracle Server 1:8002 using its own
          dedicated {AGENT}_MEMORA_API_KEY.
        then: >
          Every active agent's own-key request is accepted by Memora.
        measurable_assertion: >
          For every active agent in the claim-time-frozen fleet, the
          authenticated own-key request returns HTTP 200. The matrix
          identifies each agent and credential reference by safe label
          only; it contains no plaintext key value.
        evidence_to_capture: >
          Sanitized own-key matrix with the frozen agent/host list, safe
          credential-reference labels, request outcome, HTTP status, and
          timestamp. Artefact location and format:
          TO_BE_PINNED — BLOCKING-REVISE.
        failure_condition: >
          FAIL if any active agent's own dedicated key is rejected, if any
          expected own-key request does not return HTTP 200, if the matrix
          omits an active agent in the frozen fleet, or if plaintext key
          material is exposed.
        source_record: "BATCH1C_PART2_DESIGNS.md Task 03, parent AC-01; GATE_BATCH1C_PART2.md."
    
      - ac_id: AC-02
        description: "Cross-agent impersonation is rejected — parent AC-02."
        source_mapping: "Parent TASK-B1C17-MEM-03 AC-02."
        given: >
          The own-key identity map and actual active fleet have been
          frozen in the Claim Header. The matrix has labelled test
          credential references and does not expose plaintext keys.
        when: >
          A client attempts each required cross-agent impersonation case
          by using one agent's credential identity to claim another
          agent's identity against Memora.
        then: >
          Memora rejects every cross-agent impersonation attempt.
        measurable_assertion: >
          Every cross-agent impersonation test case returns HTTP 401.
          The sanitized matrix identifies the attempted actor and claimed
          identity using safe labels only.
        evidence_to_capture: >
          Sanitized cross-agent matrix showing each tested actor/claimed
          identity pair and its HTTP 401 outcome, without plaintext keys.
          Artefact location and format: TO_BE_PINNED — BLOCKING-REVISE.
        failure_condition: >
          FAIL if any cross-agent impersonation attempt succeeds, returns
          an outcome other than the required HTTP 401, is omitted from the
          matrix, or exposes plaintext credential material.
        source_record: "BATCH1C_PART2_DESIGNS.md Task 03, parent AC-02; GATE_BATCH1C_PART2.md."
    
      - ac_id: AC-03
        description: "Retired shared credentials are rejected — parent AC-03."
        source_mapping: "Parent TASK-B1C17-MEM-03 AC-03."
        given: >
          The complete set of retired shared credentials to be tested has
          been identified by labelled references resolved from host/vault
          metadata and frozen in the Claim Header. No plaintext key value
          is displayed.
        when: >
          Each identified retired shared credential is used in its
          corresponding authentication test against Memora.
        then: >
          Memora rejects every retired shared credential.
        measurable_assertion: >
          Every retired shared credential test case returns HTTP 401.
          The evidence identifies each retired credential only by its
          safe reference label.
        evidence_to_capture: >
          Sanitized retired-credential matrix showing each safe reference
          label and HTTP 401 outcome, without plaintext keys.
          Artefact location and format: TO_BE_PINNED — BLOCKING-REVISE.
        failure_condition: >
          FAIL if any retired shared credential is accepted, any tested
          retired credential returns an outcome other than HTTP 401, the
          complete set of pinned retired credentials is not tested, or
          plaintext key material is exposed.
        source_record: "BATCH1C_PART2_DESIGNS.md Task 03, parent AC-03; GATE_BATCH1C_PART2.md."
    
      - ac_id: AC-04
        description: "OBO authorization enforces the four-case privilege matrix — parent AC-04."
        source_mapping: "Parent TASK-B1C17-MEM-03 AC-04."
        given: >
          The exact OBO permission configuration, the exact OBO endpoints,
          and the four corresponding test cases have been pinned. The
          configured permissions distinguish the granted FRIDAY read from
          the forbidden master OBO, FRIDAY write without write permission,
          and ungranted OBO read cases.
        when: >
          The live OBO matrix is exercised against Memora using the exact
          pinned configuration and endpoint paths.
        then: >
          Each OBO case produces the authorization result required by the
          configured privilege boundary.
        measurable_assertion: >
          The four required outcomes are:
          1. Master OBO: HTTP 403.
          2. Granted FRIDAY OBO read: HTTP 200.
          3. FRIDAY OBO write without write permission: HTTP 403.
          4. Ungranted OBO read: HTTP 403.
          Each case is separately recorded and matched to the pinned
          permission configuration and endpoint.
        evidence_to_capture: >
          Sanitized OBO matrix showing the four case labels, configured
          permission references, endpoint references, HTTP outcomes,
          and timestamps. No plaintext key values.
          Artefact location and format: TO_BE_PINNED — BLOCKING-REVISE.
        failure_condition: >
          FAIL if a forbidden OBO operation succeeds, if a granted FRIDAY
          OBO read is unnecessarily denied, if any of the four cases is
          missing, or if the evidence cannot be tied to the actual pinned
          permission configuration and endpoint paths.
        source_record: "BATCH1C_PART2_DESIGNS.md Task 03, parent AC-04; GATE_BATCH1C_PART2.md."
    
      - ac_id: AC-05
        description: "FRIDAY successfully recalls from the shared store without an authentication 401 — parent AC-06, FRIDAY-recall part only."
        source_mapping: "Parent TASK-B1C17-MEM-03 AC-06, FRIDAY shared-store recall portion only. The polling portion of parent AC-06 belongs to MEM-03B."
        given: >
          FRIDAY is using its own dedicated key and the exact live recall
          command and selected shared-store test reference have been pinned.
          The shared-store reference identifies the expected content to be
          recalled. The exact command and shared-store reference remain
          TO_BE_PINNED — BLOCKING-REVISE until supplied.
        when: >
          FRIDAY performs the pinned live recall from the shared store
          through its actual production recall path.
        then: >
          The recall completes successfully and FRIDAY returns the
          expected content associated with the selected shared-store
          reference, with no HTTP 401 at any step in the recall flow.
        measurable_assertion: >
          The selected shared-store item is successfully recalled and the
          returned content matches the pinned expected content/reference.
          The complete recall trace contains zero HTTP 401 responses at
          every authentication/request step. A response that is merely
          not HTTP 401, but does not complete the recall or return the
          expected content, does not pass. No HTTP 200 status is claimed
          or required as the recall acceptance criterion.
        evidence_to_capture: >
          Sanitized FRIDAY recall transcript/trace tied to the pinned
          shared-store reference, demonstrating that the expected content
          was successfully recalled and that no step returned HTTP 401.
          Artefact location and format: TO_BE_PINNED — BLOCKING-REVISE.
          No plaintext keys.
        failure_condition: >
          FAIL if any step in the recall flow returns HTTP 401, if FRIDAY
          does not successfully complete the recall, if the returned
          content does not match the selected shared-store reference, or
          if evidence shows only a non-401 response without a successful
          recall.
        source_record: "BATCH1C_PART2_DESIGNS.md Task 03, parent AC-06 FRIDAY-recall part; GATE_BATCH1C_PART2.md."
    
    ## Dependencies
    
    dependencies: []
    dependency_status: CLEAR
    dependency_note: >
      No upstream task dependency is declared for MEM-03A. MEM-03B is
      downstream of MEM-03A and must not be treated as independent.
    
    ## Lifecycle
    
    implemented: false
    tested: false
    merged: false
    deployed: false
    production_verified: false
    readiness: NOT READY_FOR_POOL
    
    lifecycle_note: >
      Lifecycle fields are task-level only. No per-AC gate, weight, scope,
      or per-AC lifecycle fields are used. No lifecycle state is inherited
      from the legacy record or parent. This record remains REVISE and is
      not released to READY_POOL.
    
    ## Five-piece evidence contract — PENDING
    
    evidence_keys:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    
    evidence_contract:
      1_merged_commit_sha:
        status: EVIDENCE-PENDING
        required_content: >
          Merged SHA demonstrating the credential-boundary separation
          changes covered by this task.
        value: "TO_BE_PINNED — EVIDENCE-PENDING — merged SHA has not landed."
    
      2_ci_run_url:
        status: EVIDENCE-PENDING
        required_content: >
          Passing CI run URL containing the own-key, cross-agent
          impersonation, retired-credential, OBO authorization, and
          FRIDAY-recall test coverage required by this task.
        value: "TO_BE_PINNED — EVIDENCE-PENDING — passing CI run URL has not landed."
    
      3_deploy_proof:
        status: EVIDENCE-PENDING
        required_content: >
          Deployment SHA or SHAs for the services/configuration required
          by the final proof scope. Whether deployment proof requires
          Memora only or Memora plus client configuration deployments
          remains TO_BE_PINNED — BLOCKING-REVISE. Do not assume that
          Memora-only deployment proof is sufficient.
        value: "TO_BE_PINNED — EVIDENCE-PENDING — deployment SHA values have not landed; exact deployment scope is also BLOCKING-REVISE."
    
      4_live_behavioral_probe:
        status: EVIDENCE-PENDING
        required_content: >
          Sanitized own-key, cross-agent, retired-credential and OBO
          matrices, plus the successful FRIDAY shared-store recall trace
          demonstrating no HTTP 401 at any recall step. No plaintext keys.
        value: "TO_BE_PINNED — EVIDENCE-PENDING — sanitized live behavioural evidence has not landed."
    
      5_independent_verdict:
        status: EVIDENCE-PENDING
        required_content: >
          Independent security reviewer identity and verdict artefact.
          The reviewer must not be the task author and must be able to
          verify the credential-boundary and recall outcomes without
          seeing plaintext credential values.
        value: "TO_BE_PINNED — EVIDENCE-PENDING — independent reviewer identity and verdict artefact have not landed."
    
    production_verification_rule: >
      production_verified remains false until all five required evidence
      pieces are present, current, tied to this task's actual deployed
      state, and accepted by an independent non-author reviewer.
    
    ## live_proof_route
    
    live_proof_route:
      proof_route_id: "TO_BE_PINNED — BLOCKING-REVISE — unique proof_route_id is not supplied."
      proof_mode: PRODUCTION_LIVE
      target_server: Oracle Server 1
      target_service: "Memora (:8002)"
      target_environment: "TO_BE_PINNED — BLOCKING-REVISE — exact production environment identifier is not supplied."
    
      entrypoint: >
        TO_BE_PINNED — BLOCKING-REVISE. Exact deterministic live-host
        command(s) for the own-key matrix, cross-agent impersonation
        matrix, retired-credential matrix, OBO matrix, and FRIDAY
        shared-store recall are not supplied. The required live command
        for each claim must be pinned before READY_POOL.
    
      trigger: >
        TO_BE_PINNED — BLOCKING-REVISE. Exact probe trigger and the
        command sequence that exercises the authenticated matrix and
        FRIDAY shared-store recall are not supplied. The exact OBO
        configuration and endpoint definitions must be resolved first.
    
      input_fixture: >
        Labelled dedicated test-credential references for every active
        agent; labelled retired shared-credential references; exact OBO
        permission configuration and endpoints; and the FRIDAY
        shared-store recall reference and exact recall command.
        Dedicated and retired credential references are CLAIM-TIME PINs.
        The OBO configuration/endpoints and FRIDAY recall command/shared
        store reference remain BLOCKING-REVISE pins. No plaintext key
        values are permitted.
    
      expected_observable_result: >
        Every active agent's own dedicated key returns HTTP 200; every
        cross-agent impersonation attempt returns HTTP 401; every retired
        shared credential returns HTTP 401; the OBO matrix returns master
        OBO 403, granted FRIDAY OBO read 200, FRIDAY OBO write without
        write permission 403, and ungranted OBO read 403; FRIDAY
        successfully recalls the expected shared-store content with no
        HTTP 401 at any step. No HTTP 200 status is claimed as the
        FRIDAY-recall acceptance criterion. No plaintext key is exposed.
    
      verification_method: >
        TO_BE_PINNED — BLOCKING-REVISE. The exact Claim Header format
        and the required ONE deterministic live-host command per claim
        are not supplied. Each claim-time resolution must be bound to
        its own deterministic live-host command, and the resolved host
        list, agent list, labelled credential references, resolved paths,
        and relevant SHA-256 values must be frozen in the Claim Header
        before the behavioural probe. The exact OBO endpoints,
        permission configuration, FRIDAY recall command and shared-store
        reference must be specified before the live matrix is executable.
    
      evidence_destination: >
        TO_BE_PINNED — BLOCKING-REVISE. Exact artefact locations and
        formats for AC-01 through AC-05 are not supplied.
    
      safety_constraints: >
        Never print, commit, export, screenshot, or include plaintext API
        keys in the task, commands, logs, evidence or reviewer artefacts.
        Use labelled credential references only. Do not perform
        unapproved credential rotation or mutate production permissions
        as part of the verification probe. Do not substitute health
        checks or process status for behavioural proof.
    
      cleanup_procedure: >
        TO_BE_PINNED — BLOCKING-REVISE. Exact steps are not supplied.
        The procedure must state how the test credentials and any
        temporary OBO/test configuration are restored or removed; how
        the prior production state is read back; how the FRIDAY recall
        probe is confirmed to have left no unintended state; and how
        sanitized evidence is checked to confirm no plaintext key remains.
        Do not execute the probe until these exact cleanup steps are pinned.
    
    ## Gate-resolved items
    
    gate_resolved:
      task_class: live_service
      priority: P1
      scoreboard_tier: P1_UNIVERSE
      lifecycle_names:
        - implemented
        - tested
        - merged
        - deployed
        - production_verified
      lifecycle_values:
        implemented: false
        tested: false
        merged: false
        deployed: false
        production_verified: false
      ac_count: 5
      ac_mapping:
        AC-01: "Parent AC-01 own-key authentication."
        AC-02: "Parent AC-02 cross-agent impersonation."
        AC-03: "Parent AC-03 retired credentials."
        AC-04: "Parent AC-04 OBO privilege matrix."
        AC-05: "Parent AC-06 FRIDAY shared-store recall portion only."
      removed_non_v1_1_fields:
        - per-AC gate
        - per-AC weight
        - per-AC scope
        - per-AC lifecycle
      downstream_consumers:
        - MEM-01
        - MEM-02
      notes:
        - "The parent AC-05 client-key-precedence claim belongs to MEM-03B."
        - "The parent AC-06 polling portion belongs to MEM-03B."
        - "The FRIDAY shared-store recall portion remains in MEM-03A."
        - "AC-05 requires successful recall of the expected shared-store content with no HTTP 401 at any step. A merely non-401 response is insufficient; no HTTP 200 status is claimed as the recall criterion."
        - "The actual fleet and affected-agent set are resolved at claim time, not assumed from the historical six-host list."
        - "AC count and parent mapping remain unchanged from the accepted split."
    
    ## TO_BE_PINNED — TASK-B1C17-MEM-03A
    
    blocking_revise:
      - "source_record_url — exact URL to the authoritative source/parent record."
      - "source_board_state — exact authoritative source-board state/snapshot."
      - "original_claim — verbatim original claim from parent TASK-B1C17-MEM-03."
      - "original_status — exact original parent/source status."
      - "original_evidence_summary — exact original parent/source evidence summary."
      - "task_type — authoritative task_type value."
      - "worker_queue — authoritative worker_queue value."
      - "risk_level — authoritative risk_level value."
      - "Exact live-host command(s) for Oracle Server 1:8002 own-key, cross-agent, retired-credential, OBO, and FRIDAY-recall probes."
      - "OBO delegation permission configuration and exact endpoints for all four AC-04 cases."
      - "Exact FRIDAY shared-store recall command and shared-store test reference for AC-05."
      - "Whether deployment SHAs are required for Memora only or for Memora plus client-configuration deployments."
      - "Exact Claim Header format."
      - "Exactly one deterministic live-host command per claim."
      - "Evidence artefact locations and formats for AC-01 through AC-05."
      - "live_proof_route.proof_route_id."
      - "live_proof_route.target_environment."
      - "live_proof_route.entrypoint."
      - "live_proof_route.trigger."
      - "live_proof_route.verification_method."
      - "live_proof_route.evidence_destination."
      - "live_proof_route.cleanup_procedure — exact restore/cleanup steps."
      - "rollback_plan — exact restore steps."
    
    claim_time_pins:
      - "Actual current fleet and affected-agent list, resolved by one deterministic live-host command and frozen in the Claim Header."
      - "Dedicated test credential references for the active agents, labelled only."
      - "Retired shared-credential references, labelled only and resolved from host/vault metadata."
      - "Exact file paths under affected_files_or_services, resolved by deterministic repository/host commands; freeze resolved paths and SHA-256 values in the Claim Header."
    
    evidence_pending:
      - "Merged SHA covering credential separation."
      - "Passing CI URL covering the complete own-key, cross-agent, retired-key, OBO and FRIDAY-recall matrix."
      - "Deployment SHA or SHAs, with required host/service scope first resolved."
      - "Sanitized credential matrices, HTTP outcomes, and successful FRIDAY shared-store recall trace with no 401 at any step."
      - "Independent security reviewer identity and verdict artefact."
    
    ## Provenance and round-3 gate state
    
    provenance: >
      Authored 2026-12-05 by ChatGPT from BATCH1C_PART2_DESIGNS.md Task 03
      and GATE_BATCH1C_PART2.md split ruling, because recovery established
      that the child designs had not previously been written. Parent
      TASK-B1C17-MEM-03 is retained as SUPERSEDED_BY_SPLIT. Revised
      2026-12-05 under the Gemini re-gate verdict. Round-3 preserves all
      previously accepted field values and AC mapping, and retains every
      unresolved item in the supplied 23-item blocking register without
      inventing values.
    
    gemini_round_3_verdict: "REVISE — READY_FOR_POOL: NO"
    ready_for_pool: false
    production_verified: false
    RECORD 2 — TASK-B1C17-MEM-03B (ROUND-3 REVISED)
    YAML
    task_id: TASK-B1C17-MEM-03B
    title: "Memora client-key resolution — Futuris/Stratex memora_cloud_fallback precedence, live polling and Futuris /v1/events cursor advance"
    
    legacy_id: TASK-MEM-005-R2
    recreates: TASK-MEM-005-R2
    legacy_source_ids:
      - TASK-MEM-005-R2
      - TASK-B1C17-MEM-03
    
    parent: TASK-B1C17-MEM-03
    parent_disposition: SUPERSEDED_BY_SPLIT
    supersedes: TASK-B1C17-MEM-03
    duplicate_of: null
    
    source_record_url: "TO_BE_PINNED — BLOCKING-REVISE — exact source-record URL for the parent/source record is not pinned."
    source_board_state: "TO_BE_PINNED — BLOCKING-REVISE — exact source-board snapshot/state for the parent/source record is not pinned."
    original_claim: "TO_BE_PINNED — BLOCKING-REVISE — exact verbatim original_claim from parent TASK-B1C17-MEM-03 is not present in the supplied source material; do not substitute a paraphrase or the legacy TASK-MEM-005-R2 brief."
    original_status: "TO_BE_PINNED — BLOCKING-REVISE — original status from the authoritative parent/source record is not pinned."
    original_evidence_summary: "TO_BE_PINNED — BLOCKING-REVISE — exact original evidence summary from the authoritative parent/source record is not pinned."
    
    recreation_batch: Batch1c Part2
    record_disposition: ACTIVE_RECREATE
    created_at: 2026-12-05
    schema_version: TASK-STANDARD-v1.1
    revision_round: 3
    revised_at: 2026-12-05
    revision_note: "Round-3 revision applying Gemini 1 re-gate corrections. The strictly-greater-than-frozen-baseline cursor advancement rule remains defined in AC-04. The stale claim that the advancement rule is undefined has been removed from AC-04 Given and from the blocking register. The cursor's runtime starting value remains a CLAIM-TIME PIN. All other unresolved items remain explicitly pinned and unresolved."
    author: ChatGPT
    
    lane: MEMORA
    component: Memora client-key resolution and live event polling
    affected_agents:
      - Futuris
      - Stratex
    
    task_type: "TO_BE_PINNED — BLOCKING-REVISE — authoritative task_type value is not pinned."
    task_class: live_service
    priority: P1
    scoreboard_tier: P1_UNIVERSE
    worker_queue: "TO_BE_PINNED — BLOCKING-REVISE — authoritative worker_queue value is not pinned."
    assigned_worker: ""
    
    target_host: Oracle Server 1
    affected_hosts:
      - Oracle Server 1
      - IntelX-Server
      - Stratex-Server
    
    affected_hosts_clarification:
      Oracle Server 1: "Memora host (:8002)."
      Stratex-Server: "Listed as an affected host for the Stratex client environment."
      IntelX-Server: "TO_BE_PINNED — BLOCKING-REVISE — establish IntelX-Server's exact role in this task from an authoritative source, or remove it from affected_hosts with the documented reason."
      Futuris_client_host: "TO_BE_PINNED — CLAIM-TIME PIN — the current Futuris client host is not identified in the supplied source material."
      historical_host_note: >
        The parent journal note places Futuris polling/cursor requests as
        incoming from Oracle Server 2. That journal observation proves
        incoming polling requests were observed from that source at the
        time of the note; it does not identify the current Futuris client
        host. Oracle Server 2 is not equated with the Futuris client host.
      historical_legacy_brief_note: >
        The legacy TASK-MEM-005-R2 brief historically described Futuris
        as IntelX-Server:8004 and Stratex as Stratex-Server:8003. This is
        historical source information only and does not establish the
        current deployed Futuris host or the current role of IntelX-Server.
        Do not promote that historical host description into current
        affected-host evidence without claim-time verification.
    
    size_band: M
    estimated_worker_hours: 4
    sizing_rationale: "M / 4h is within the 2–6h band."
    
    dependency_status: "BLOCKED_BY_DEPENDENCY (until MEM-03A passes)"
    dependencies:
      - dependency_id: TASK-B1C17-MEM-03A
        owning_lane: MEMORA
        service: "Memora (:8002)"
        required_state: "production_verified: true"
        exact_prerequisite: >
          The credential-boundary matrix and FRIDAY shared-store recall
          must be proved by TASK-B1C17-MEM-03A.
        independence: >
          Not independent. This child is blocked by TASK-B1C17-MEM-03A
          until that task is production_verified.
    downstream_consumers: None stated.
    
    gate_verdict: "REVISE — READY_FOR_POOL: NO"
    readiness: "NOT READY_FOR_POOL"
    production_verified: false
    
    ## Problem / impact / outcome
    
    problem_statement: >
      In the actual Futuris and Stratex client environments,
      memora_cloud_fallback code must resolve credentials so that the
      dedicated Memora key takes precedence over the generic API key, and
      the deployed clients must poll Memora live without authentication
      retry loops, with the Futuris /v1/events cursor advancing.
    
    user_impact: >
      If the generic key is selected when the dedicated Memora key is
      present, or if polling falls into 401 retry loops, client
      authentication and event delivery are not sound, even if the
      credential matrix in TASK-B1C17-MEM-03A passes.
    
    desired_outcome: >
      {AGENT}_MEMORA_API_KEY takes precedence over {AGENT}_API_KEY in
      Futuris and Stratex; a live polling window has zero authentication
      401 retry loops; a labelled inert probe.coordinator envelope
      produces HTTP 200 feed and HTTP 200 acknowledgement; and the
      Futuris /v1/events cursor advances — all without exposing secrets
      and without printing, committing, exporting or including plaintext
      API keys in evidence.
    
    canonical_claim: >
      When Futuris and Stratex perform memora_cloud_fallback credential
      resolution in their actual client environments, when the deployed
      Futuris and Stratex clients perform an active polling window against
      Memora, when a labelled inert probe.coordinator envelope is
      presented to Memora, and when Futuris polls /v1/events, satisfying
      the measurable assertion that {AGENT}_MEMORA_API_KEY takes
      precedence over {AGENT}_API_KEY in Futuris and Stratex, that the
      active polling window has zero authentication 401 retry loops,
      that the labelled inert probe.coordinator envelope produces HTTP
      200 feed and HTTP 200 acknowledgement, and that the Futuris
      /v1/events cursor advances to a value strictly greater than its
      frozen baseline starting value, without exposing secrets and
      without printing, committing, exporting or including plaintext
      API keys in evidence.
    
    scope_in:
      - "Parent AC-05 client-key precedence in the actual Futuris and Stratex client environments."
      - "The polling/cursor part of parent AC-06 only: zero authentication 401 retry loops in an active polling window; labelled inert probe.coordinator envelope producing HTTP 200 feed and HTTP 200 acknowledgement; Futuris /v1/events cursor advancing."
      - "Futuris/Stratex journals, Memora event endpoint, and the Futuris /v1/events cursor."
    
    scope_out:
      - "Own-key authentication, cross-agent impersonation, retired credentials and the OBO privilege matrix — these belong to TASK-B1C17-MEM-03A."
      - "The FRIDAY shared-store recall — this belongs to TASK-B1C17-MEM-03A."
      - "Any evidence containing plaintext API keys."
      - "Any polling or cursor claim based on the recent Memora journal alone — the parent design states that journal evidence of incoming event polling from Oracle Server 2, including Futuris cursor requests, is evidence of active polling requests, not yet proof of the full credential matrix."
    
    expected_deliverables:
      - "Sanitized key-resolution outcome for Futuris and Stratex, showing the dedicated Memora key selected, no plaintext keys."
      - "Sanitized client polling window record showing zero 401 retry loops, no plaintext keys."
      - "Sanitized envelope feed and acknowledgement outcomes, HTTP 200 and HTTP 200, no plaintext keys."
      - "Sanitized Futuris /v1/events cursor record showing advancement, no plaintext keys."
      - "The five-piece evidence contract in the section below, with all five pieces landed before production verification."
      - "No plaintext API keys in any deliverable or evidence artefact."
    
    ## Sizing / execution
    
    implementation_approach: >
      In the actual Futuris and Stratex client environments, verify
      memora_cloud_fallback credential resolution, then run a live polling
      window against Memora, present a labelled inert probe.coordinator
      envelope, and check Futuris /v1/events cursor advancement; sanitize
      all evidence and include no plaintext API keys.
    
    affected_files_or_services:
      - "Memora (:8002) on Oracle Server 1."
      - "Futuris and Stratex client environments."
      - "Exact memora_cloud_fallback code location/path: TO_BE_PINNED — CLAIM-TIME PIN — resolve via a deterministic repository/host command; freeze the resolved path and SHA-256 in the Claim Header before the probe."
    
    test_fixtures:
      dedicated_and_generic_keys:
        status: "TO_BE_PINNED — CLAIM-TIME PIN"
        requirement: >
          Labelled references to the dedicated Memora keys and generic API
          keys in the actual Futuris and Stratex client environments.
          Never print, copy, export, or include plaintext key values.
      probe_coordinator_envelope:
        status: "TO_BE_PINNED — BLOCKING-REVISE"
        requirement: >
          Exact inert envelope contents and exact submission command are
          not supplied. Both must be pinned before READY_POOL and must be
          included in live_proof_route.input_fixture, trigger, and
          safety_constraints.
      futuris_cursor_baseline:
        status: "TO_BE_PINNED — CLAIM-TIME PIN"
        requirement: >
          Read and freeze the actual Futuris /v1/events cursor starting
          value in the Claim Header before the behavioural probe.
      polling_window:
        status: "TO_BE_PINNED — BLOCKING-REVISE"
        requirement: >
          Pin the polling window duration and exact definition/cycle
          count before READY_POOL. Without the duration and definition,
          AC-02 through AC-04 are unfalsifiable. Do not invent a duration
          or adopt a historical observation as the approved current
          acceptance window without an authoritative pin.
    
    resource_requirements:
      - "Live access to Memora on Oracle Server 1:8002."
      - "Live access to the deployed Futuris client environment."
      - "Live access to the deployed Stratex client environment."
      - "Read access to Futuris and Stratex journals."
      - "Read access to the Memora event endpoint and Futuris /v1/events cursor."
      - "Access to the labelled client credential references without displaying plaintext key values."
      - "A safe method of submitting the exact labelled inert probe.coordinator envelope after its fixture and command are pinned."
    
    risk_level: "TO_BE_PINNED — BLOCKING-REVISE — authoritative risk_level value is not pinned."
    
    rollback_plan: >
      If polling, the envelope probe, or the cursor check fails, or the
      probe is aborted, confirm the labelled inert probe.coordinator
      envelope leaves no dirty state, remove any test credentials created
      for the probe, and restore the prior client credential
      configuration. Exact restore steps: TO_BE_PINNED — BLOCKING-REVISE.
      The exact prior configuration values/references, restore commands,
      post-restore read-back, and evidence checks must be pinned before
      READY_POOL. Never place plaintext key values in this rollback plan
      or in the restore evidence.
    
    ## Acceptance criteria
    
    acceptance_criteria:
    
      - ac_id: AC-01
        description: "Client-key precedence — parent AC-05."
        source_mapping: "Parent TASK-B1C17-MEM-03 AC-05."
        statement: >
          The dedicated Memora key takes precedence over the generic API
          key in Futuris and Stratex.
        given: >
          The actual Futuris and Stratex client environments. Exact
          memora_cloud_fallback code location/path:
          TO_BE_PINNED — CLAIM-TIME PIN — resolve via a deterministic
          repository/host command; freeze the resolved path and SHA-256
          in the Claim Header before the probe.
        when: >
          Their memora_cloud_fallback code resolves credentials.
        then: >
          {AGENT}_MEMORA_API_KEY takes precedence over {AGENT}_API_KEY.
        measurable_assertion: >
          In both Futuris and Stratex, {AGENT}_MEMORA_API_KEY is selected
          when the dedicated Memora key is present, and {AGENT}_API_KEY
          is not selected in that case.
        evidence_to_capture: >
          Sanitized key-resolution outcome for Futuris and Stratex,
          showing the dedicated Memora key selected, no plaintext keys.
          Artefact location/format: TO_BE_PINNED — BLOCKING-REVISE.
        failure_condition: >
          FAIL if the generic API key is selected when the dedicated
          Memora key is present.
        source_record: "BATCH1C_PART2_DESIGNS.md Task 03, parent AC-05; GATE_BATCH1C_PART2.md (allocated to MEM-03B, TASK-MEM-005-R2)."
    
      - ac_id: AC-02
        description: "Live polling, zero 401 retry loops — parent AC-06, polling part."
        source_mapping: "Parent TASK-B1C17-MEM-03 AC-06, polling part."
        statement: >
          An active polling window against Memora has zero authentication
          401 retry loops.
        given: >
          The deployed Futuris and Stratex clients. Polling window
          duration and definition: TO_BE_PINNED — BLOCKING-REVISE.
          Without a defined duration/cycle count, AC-02 through AC-04
          are unfalsifiable; duration and definition must be pinned
          before READY_POOL.
        when: >
          They perform an active polling window against Memora.
        then: >
          There are zero authentication 401 retry loops.
        measurable_assertion: >
          Over the polling window of the pinned duration/definition,
          the count of authentication 401 retry loops is zero.
        evidence_to_capture: >
          Sanitized client polling window record showing zero 401 retry
          loops, no plaintext keys. Artefact location/format:
          TO_BE_PINNED — BLOCKING-REVISE.
        failure_condition: >
          FAIL if one or more authentication 401 retry loops occur in
          the polling window.
        source_record: "BATCH1C_PART2_DESIGNS.md Task 03, parent AC-06 polling part; GATE_BATCH1C_PART2.md (allocated to MEM-03B, TASK-MEM-005-R2)."
    
      - ac_id: AC-03
        description: "Labelled inert probe.coordinator envelope — parent AC-06, polling part."
        source_mapping: "Parent TASK-B1C17-MEM-03 AC-06, polling part."
        statement: >
          A labelled inert probe.coordinator envelope produces HTTP 200
          feed and HTTP 200 acknowledgement.
        given: >
          The deployed Futuris and Stratex clients and the Memora event
          endpoint. Exact envelope contents and submission command:
          TO_BE_PINNED — BLOCKING-REVISE — required in live_proof_route
          (input_fixture, trigger, safety_constraints) before READY_POOL.
          The envelope is labelled and inert, as stated in the parent
          design.
        when: >
          The labelled inert probe.coordinator envelope is presented
          to Memora.
        then: >
          It produces HTTP 200 feed and HTTP 200 acknowledgement.
        measurable_assertion: >
          The labelled inert probe.coordinator envelope produces
          HTTP 200 feed and HTTP 200 acknowledgement.
        evidence_to_capture: >
          Sanitized envelope feed and acknowledgement outcomes, HTTP
          200 and HTTP 200, no plaintext keys. Artefact location/format:
          TO_BE_PINNED — BLOCKING-REVISE.
        failure_condition: >
          FAIL if the feed is not HTTP 200, or the acknowledgement is
          not HTTP 200, or the envelope is not inert / leaves dirty state.
        source_record: "BATCH1C_PART2_DESIGNS.md Task 03, parent AC-06 polling part; GATE_BATCH1C_PART2.md (allocated to MEM-03B, TASK-MEM-005-R2)."
    
      - ac_id: AC-04
        description: "Futuris /v1/events cursor advancing — parent AC-06, polling part."
        source_mapping: "Parent TASK-B1C17-MEM-03 AC-06, polling part."
        statement: >
          The Futuris /v1/events cursor advances during live polling.
        given: >
          The deployed Futuris client and the Memora event endpoint.
          Cursor starting value: TO_BE_PINNED — CLAIM-TIME PIN —
          runtime state, frozen in the Claim Header before the probe.
          The cursor advancement rule is defined in measurable_assertion
          below as strictly greater than the frozen baseline starting
          value.
        when: >
          Futuris performs an active polling window against Memora.
        then: >
          The Futuris /v1/events cursor advances.
        measurable_assertion: >
          After the polling window of the pinned duration/definition,
          the Futuris /v1/events cursor value is strictly greater than
          the frozen baseline starting value.
        evidence_to_capture: >
          Sanitized Futuris /v1/events cursor record showing advancement,
          no plaintext keys. Artefact location/format:
          TO_BE_PINNED — BLOCKING-REVISE.
        failure_condition: >
          FAIL if the Futuris /v1/events cursor does not advance to a
          value strictly greater than the frozen baseline starting value.
        source_record: "BATCH1C_PART2_DESIGNS.md Task 03, parent AC-06 polling part; GATE_BATCH1C_PART2.md (allocated to MEM-03B, TASK-MEM-005-R2)."
    
    ## Dependencies
    
    dependencies:
      - dependency_id: TASK-B1C17-MEM-03A
        owning_lane: MEMORA
        service: "Memora (:8002)"
        required_state: "production_verified: true"
        exact_prerequisite: >
          Credential-boundary matrix and FRIDAY shared-store recall proved
          by TASK-B1C17-MEM-03A.
        independence: >
          Not independent — this child is blocked by TASK-B1C17-MEM-03A
          until that task is production_verified.
    
    dependency_status: "BLOCKED_BY_DEPENDENCY (until MEM-03A passes)"
    downstream_consumers: None stated.
    
    ## Lifecycle
    
    implemented: false
    tested: false
    merged: false
    deployed: false
    production_verified: false
    readiness: NOT READY_FOR_POOL
    
    lifecycle_note: >
      Lifecycle fields are task-level only. No per-AC gate, weight, scope,
      or per-AC lifecycle fields are used. The dependency on MEM-03A
      remains structured and mandatory. This task is not independent
      of MEM-03A and remains blocked until MEM-03A is production_verified.
    
    ## Five-piece evidence contract — PENDING
    
    evidence_keys:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    
    evidence_contract:
      1_merged_commit_sha:
        status: EVIDENCE-PENDING
        required_content: "Merged SHA covering client-key precedence."
        value: "TO_BE_PINNED — EVIDENCE-PENDING — merged SHA has not landed."
    
      2_ci_run_url:
        status: EVIDENCE-PENDING
        required_content: >
          Passing CI run URL containing the complete key-resolution and
          polling test matrix for AC-01 through AC-04.
        value: "TO_BE_PINNED — EVIDENCE-PENDING — passing CI run URL has not landed."
    
      3_deploy_proof:
        status: EVIDENCE-PENDING
        required_content: >
          Deployment SHAs for Memora, Futuris and Stratex.
        value: "TO_BE_PINNED — EVIDENCE-PENDING — deployment SHA values for Memora, Futuris and Stratex have not landed."
    
      4_live_behavioral_probe:
        status: EVIDENCE-PENDING
        required_content: >
          Sanitized client polling window, event cursor advancement,
          envelope HTTP 200 feed, envelope HTTP 200 acknowledgement,
          and zero authentication 401 retry loops. No plaintext API keys.
        value: "TO_BE_PINNED — EVIDENCE-PENDING — complete sanitized live behavioural evidence has not landed."
    
      5_independent_verdict:
        status: EVIDENCE-PENDING
        required_content: >
          Independent security reviewer identity and verdict artefact.
          The reviewer must not be the task author and must verify the
          key-resolution and polling evidence without seeing plaintext
          credential values.
        value: "TO_BE_PINNED — EVIDENCE-PENDING — independent reviewer identity and verdict artefact have not landed."
    
    production_verification_rule: >
      production_verified remains false until all five evidence pieces are
      present, current, tied to the deployed Memora/Futuris/Stratex
      configuration and live behaviour, and accepted by an independent
      non-author reviewer. MEM-03A must also be production_verified first.
    
    ## live_proof_route
    
    live_proof_route:
      proof_route_id: "TO_BE_PINNED — BLOCKING-REVISE — unique proof_route_id is not supplied."
      proof_mode: PRODUCTION_LIVE
      target_server: Oracle Server 1
      target_service: "Memora (:8002) + Futuris/Stratex clients"
      target_environment: "TO_BE_PINNED — BLOCKING-REVISE — exact production environment identifier and deployed client host mapping are not supplied."
    
      entrypoint: >
        TO_BE_PINNED — BLOCKING-REVISE. Exact deterministic live-host
        command(s) for the polling window, Futuris and Stratex journal
        inspection, and Futuris /v1/events cursor check are not supplied.
        The exact client host mapping must be established; do not assume
        that Oracle Server 2 is the Futuris host.
    
      trigger: >
        TO_BE_PINNED — BLOCKING-REVISE. Exact trigger and deterministic
        live-host command(s) for the polling window, journal paths,
        labelled inert probe.coordinator envelope submission, and cursor
        check are not supplied.
    
      input_fixture: >
        memora_cloud_fallback code location/path:
        TO_BE_PINNED — CLAIM-TIME PIN — resolve through a deterministic
        repository/host command; freeze the resolved path and SHA-256
        in the Claim Header before the probe.
        Labelled inert probe.coordinator envelope exact contents and
        submission command: TO_BE_PINNED — BLOCKING-REVISE.
        Futuris /v1/events cursor starting value:
        TO_BE_PINNED — CLAIM-TIME PIN — read runtime state and freeze
        the baseline in the Claim Header before the probe.
        Polling window duration and definition:
        TO_BE_PINNED — BLOCKING-REVISE.
    
      expected_observable_result: >
        {AGENT}_MEMORA_API_KEY takes precedence over {AGENT}_API_KEY in
        Futuris and Stratex; the active polling window has zero
        authentication 401 retry loops; the labelled inert
        probe.coordinator envelope produces HTTP 200 feed and HTTP 200
        acknowledgement; and the Futuris /v1/events cursor advances to
        a value strictly greater than its frozen baseline starting value.
        No plaintext API keys are exposed.
    
      verification_method: >
        TO_BE_PINNED — BLOCKING-REVISE. The exact Claim Header format
        and the required ONE deterministic live-host command per claim
        are not supplied. Each claim-time resolution must be bound to
        one deterministic live-host command. Freeze the resolved
        memora_cloud_fallback code path and SHA-256, actual client host
        mappings, and cursor baseline in the Claim Header before the
        behavioural probe. The polling window duration/definition,
        journal paths, envelope fixture and command, and cursor verification
        command must be pinned before READY_POOL.
    
      evidence_destination: >
        TO_BE_PINNED — BLOCKING-REVISE. Exact evidence artefact locations
        and formats for AC-01 through AC-04 are not supplied.
    
      safety_constraints: >
        Never print, commit, export or include plaintext API keys in
        commands, logs, commits, screenshots, exports or evidence. Use
        labelled credential references only. The probe.coordinator
        envelope must be labelled and inert. Do not use a probe that
        creates operational work, changes real coordinator state, or
        leaves dirty event/store state. HTTP 200 feed and acknowledgement
        are required for AC-03, but they do not replace the polling and
        cursor behaviour checks.
    
      cleanup_procedure: >
        Confirm the labelled inert probe.coordinator envelope leaves no
        dirty state; remove any test credentials created for the probe;
        restore the prior client credential configuration; and confirm
        no plaintext key remains in any evidence. Exact cleanup steps:
        TO_BE_PINNED — BLOCKING-REVISE. The precise read-back and cleanup
        commands, dirty-state inspection, credential-removal verification,
        and evidence sanitization procedure must be pinned before READY_POOL.
    
    ## Gate-resolved items
    
    gate_resolved:
      task_class: live_service
      priority: P1
      scoreboard_tier: P1_UNIVERSE
      lifecycle_names:
        - implemented
        - tested
        - merged
        - deployed
        - production_verified
      lifecycle_values:
        implemented: false
        tested: false
        merged: false
        deployed: false
        production_verified: false
      ac_count: 4
      ac_mapping:
        AC-01: "Parent AC-05 client-key precedence."
        AC-02: "Parent AC-06 polling part — zero authentication 401 retry loops."
        AC-03: "Parent AC-06 polling part — labelled inert probe.coordinator envelope, HTTP 200 feed and HTTP 200 acknowledgement."
        AC-04: "Parent AC-06 polling part — Futuris /v1/events cursor advancement."
      removed_non_v1_1_fields:
        - per-AC gate
        - per-AC weight
        - per-AC scope
        - per-AC lifecycle
      downstream_consumers: None stated.
      notes:
        - "The parent AC-06 FRIDAY shared-store recall portion belongs to MEM-03A."
        - "MEM-03B is blocked until MEM-03A is production_verified."
        - "The cursor advancement rule is defined: after the pinned polling window, the cursor value must be strictly greater than the frozen baseline starting value. This rule remains in AC-04 measurable_assertion and failure_condition."
        - "The stale TO_BE_PINNED claim that the AC-04 advancement rule is undefined has been removed from AC-04 Given and from the blocking register. It is not an unresolved blocker."
        - "The Futuris cursor starting value itself remains a CLAIM-TIME PIN and must be frozen in the Claim Header before the probe."
        - "The polling-window duration and definition remain BLOCKING-REVISE; their absence prevents AC-02 through AC-04 from being falsifiable."
        - "The actual Futuris client host is a claim-time pin; the historical Oracle Server 2 journal observation does not identify the current Futuris client host."
        - "IntelX-Server remains in affected_hosts only pending resolution of its exact role. It is not assumed to be the current Futuris host or an affected IntelX agent."
    
    ## TO_BE_PINNED — TASK-B1C17-MEM-03B
    
    blocking_revise:
      - "source_record_url — exact URL to the authoritative source/parent record."
      - "source_board_state — exact authoritative source-board state/snapshot."
      - "original_claim — verbatim original claim from parent TASK-B1C17-MEM-03."
      - "original_status — exact original parent/source status."
      - "original_evidence_summary — exact original parent/source evidence summary."
      - "task_type — authoritative task_type value."
      - "worker_queue — authoritative worker_queue value."
      - "risk_level — authoritative risk_level value."
      - "IntelX-Server role in affected_hosts — establish the exact role or remove IntelX-Server from affected_hosts with the documented reason."
      - "Polling window duration and definition for AC-02 through AC-04 — pin exact duration and definition/cycle count."
      - "Exact live-host command(s) for the polling window, journal paths, and Futuris cursor check."
      - "Exact probe.coordinator envelope contents and submission command for AC-03."
      - "Exact Claim Header format."
      - "Exactly one deterministic live-host command per claim."
      - "Evidence artefact locations and formats for all four ACs."
      - "live_proof_route.proof_route_id."
      - "live_proof_route.target_environment."
      - "live_proof_route.entrypoint."
      - "live_proof_route.trigger."
      - "live_proof_route.verification_method."
      - "live_proof_route.evidence_destination."
      - "live_proof_route.cleanup_procedure — exact cleanup steps, including confirmation that the inert envelope leaves no dirty state."
      - "rollback_plan — exact prior-configuration restore steps."
    
    claim_time_pins:
      - "Futuris client host — resolve the current host with a deterministic live-host command; freeze the result in the Claim Header. Do not infer it from the historical Oracle Server 2 journal observation."
      - "Exact memora_cloud_fallback code location/path for AC-01 — resolve with a deterministic repository/host command; freeze the resolved path and SHA-256 in the Claim Header."
      - "Futuris /v1/events cursor starting value — read runtime state and freeze the baseline in the Claim Header before the probe."
      - "Labelled dedicated and generic credential references in the actual Futuris and Stratex environments — never expose plaintext keys."
    
    resolved_in_round_3:
      - "AC-04 cursor advancement rule — resolved as strictly greater than the frozen baseline starting value. This exact rule is already present in measurable_assertion and failure_condition. The stale TO_BE_PINNED wording claiming the rule is undefined has been removed from AC-04 Given and from blocking_revise."
      - "The cursor baseline starting value remains a CLAIM-TIME PIN; resolving the rule does not resolve the runtime baseline value."
    
    evidence_pending:
      - "Merged SHA covering client-key precedence."
      - "Passing CI URL containing the complete key-resolution and polling test matrix for AC-01 through AC-04."
      - "Deployment SHAs for Memora, Futuris and Stratex."
      - "Sanitized client polling window, event cursor advancement, envelope HTTP 200 feed, envelope HTTP 200 acknowledgement, and zero authentication 401 retry loops."
      - "Independent security reviewer identity and verdict artefact."
    
    ## Provenance and round-3 gate state
    
    provenance: >
      Authored 2026-12-05 by ChatGPT from BATCH1C_PART2_DESIGNS.md Task 03
      and GATE_BATCH1C_PART2.md split ruling, because recovery established
      that the child designs had not previously been written. Parent
      TASK-B1C17-MEM-03 is retained as SUPERSEDED_BY_SPLIT. Revised
      2026-12-05 under the Gemini 1 re-gate verdict. Round-3 preserves
      the accepted client-key/polling/cursor AC split and structured
      dependency. The cursor advancement rule remains the strict
      greater-than-frozen-baseline comparison; only the stale claim that
      this rule was undefined has been removed. No current host, command,
      endpoint, polling duration, path, evidence destination or other
      unpinned value has been invented.
    
    gemini_round_3_verdict: "REVISE — READY_FOR_POOL: NO"
    ready_for_pool: false
    production_verified: false
    
    End of MEM-03A/B round-3 revised records.