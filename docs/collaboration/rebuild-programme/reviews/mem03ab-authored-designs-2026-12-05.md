- browser: cloud
- declared sites:
  - https://chatgpt.com/c/6b113014-a3b8-83ee-9596-905344937861
- environment: Environment 1, the cloud browser environment this run used
- receipts:
  - None
- report:
  - status: completed
  - summary: Authored 2026-12-05 by ChatGPT, fresh, from the two sources supplied in this job only: BATCH1C_PART2_DESIGNS.md Task 03 (parent TASK-B1C17-MEM-03) and GATE_BATCH1C_PART2.md (Gemini gate split ruling). This is an AUTHORING job, not a recovery: the prior recovery check established that the complete child designs were never previously written. I have now acted on the new authoring instruction in this turn by re-reading the conversation tab (latest message remains the FRIDAY voice acceptance script v2, Today 1:47 AM). No value, pin, threshold, endpoint or fixture has been invented; every live-claim value not pinned in those two sources is marked TO_BE_PINNED below and in the records. Parent TASK-B1C17-MEM-03 is retained as SUPERSEDED_BY_SPLIT. Readiness for both records: NOT READY_FOR_POOL until a Gemini gate passes the records.
    
    ---
    
    # RECORD 1 — TASK-B1C17-MEM-03A
    
    task_id: TASK-B1C17-MEM-03A
    title: Memora credential boundary — own-key authentication, cross-agent impersonation, retired credentials, OBO privilege matrix and FRIDAY shared-store recall
    record_disposition: ACTIVE_RECREATE
    recreates: TASK-MEM-005-R1
    parent: TASK-B1C17-MEM-03 (retained as SUPERSEDED_BY_SPLIT)
    task_class: TO_BE_PINNED — v1.1 enum value required. Parent value "security_identity_and_delegation" was ruled non-enum in the gate ruling; the v1.1 enum value is not stated in either source, so it is not guessed here. Closest mapping to be confirmed by the Gemini gate: the security / identity area of the v1.1 enum.
    lane: MEMORA
    priority: P0
    scoreboard_tier: P0_UNIVERSE — the v1.1 tier form. The parent's bare "P0" was ruled non-conforming.
    target_host: Oracle Server 1
    affected_hosts: [Oracle Server 1, Oracle Server 2, FRIDAY-Server, Stratex-Server, VyralX-Server, IntelX-Server]
    size_band: M
    estimated_worker_hours: 5
    
    ## Problem / impact / outcome
    
    Problem: The Memora credential boundary has not been proved live: whether every active agent can authenticate with its own dedicated key, whether an agent can impersonate another agent, whether retired shared keys are still accepted, whether on-behalf-of (OBO) delegation respects its configured authorization boundary, and whether FRIDAY can complete a shared-store recall without a 401.
    Impact: This is a foundational prerequisite for the other Memora proofs (parent design). Until this record passes, no dependent Memora proof can claim a sound credential boundary.
    Outcome: The credential separation matrix is executed live with dedicated test credentials, every case matches its authorization boundary, and FRIDAY completes one shared-store recall without 401 — all without exposing secrets and without printing, committing, exporting or including plaintext API keys in evidence.
    
    ## canonical_claim
    
    Claim only when all active host environments can be inspected without exposing secrets and the identity matrix can be executed with dedicated test credentials, and when: every active agent's own-key operation returns HTTP 200; cross-agent impersonation returns 401; a retired shared key returns 401; every OBO case matches its authorization boundary (Master OBO 403, granted FRIDAY OBO read 200, FRIDAY OBO write without write permission 403, ungranted OBO read 403); and FRIDAY completes one shared-store recall without 401. Never print, commit, export or include plaintext API keys in evidence.
    
    ## scope_in
    
    - Parent AC-01 own-key authentication for each active agent, using that agent's dedicated {AGENT}_MEMORA_API_KEY.
    - Parent AC-02 cross-agent impersonation.
    - Parent AC-03 retired credentials.
    - Parent AC-04 OBO privilege matrix (the four cases stated in AC-04).
    - The FRIDAY-recall part of parent AC-06 only: FRIDAY must also complete one shared-store recall without 401.
    - Oracle Server 1 authenticated matrix and current fleet environment inspection.
    
    ## scope_out
    
    - Client-key precedence (memora_cloud_fallback resolution) — that is TASK-B1C17-MEM-03B.
    - Live polling, probe.coordinator envelope, and Futuris /v1/events cursor advance — that is TASK-B1C17-MEM-03B.
    - Any claim based on the historical six-host deployment assumed unchanged — the worker must build the matrix from the actual current fleet.
    - Any evidence containing plaintext API keys.
    
    ## acceptance_criteria
    
    ### AC-01 — Own-key authentication — parent AC-01
    statement: Each active agent, using its own dedicated key, is authorized on Memora.
    Given: Each active agent's dedicated {AGENT}_MEMORA_API_KEY. (Agent list: TO_BE_PINNED — the worker must build the matrix from the actual current fleet, rather than assume a historical six-host deployment remains unchanged.)
    When: That agent accesses Memora using its own key.
    Then: Its authorized operation returns HTTP 200. FAIL if a valid active agent receives 401 or 403.
    evidence: Sanitized credential matrix with HTTP outcomes for each active agent; no plaintext keys. (Artefact location/format: TO_BE_PINNED.)
    gate: TO_BE_PINNED
    weight: TO_BE_PINNED
    scope: in_scope
    lifecycle: all five TASK-STANDARD-v1.1 lifecycle states false (see lifecycle block below).
    source_record: BATCH1C_PART2_DESIGNS.md Task 03, parent AC-01; GATE_BATCH1C_PART2.md (allocated to MEM-03A, TASK-MEM-005-R1).
    
    ### AC-02 — Cross-agent impersonation — parent AC-02
    statement: An agent cannot authenticate as another agent.
    Given: An agent's own valid credential.
    When: It attempts to authenticate as another agent.
    Then: The operation returns 401. FAIL if cross-agent impersonation succeeds.
    evidence: Sanitized impersonation-attempt outcome(s), HTTP 401, no plaintext keys. (Artefact location/format: TO_BE_PINNED.)
    gate: TO_BE_PINNED
    weight: TO_BE_PINNED
    scope: in_scope
    lifecycle: all five TASK-STANDARD-v1.1 lifecycle states false.
    source_record: BATCH1C_PART2_DESIGNS.md Task 03, parent AC-02; GATE_BATCH1C_PART2.md (allocated to MEM-03A, TASK-MEM-005-R1).
    
    ### AC-03 — Retired credentials — parent AC-03
    statement: A retired shared key is no longer accepted by Memora.
    Given: A retired shared key. (Which retired shared key or keys, by labelled reference only, never in plaintext: TO_BE_PINNED.)
    When: It is submitted to Memora.
    Then: It returns 401. FAIL if retired credentials remain accepted.
    evidence: Sanitized retired-key submission outcome, HTTP 401, no plaintext keys. (Artefact location/format: TO_BE_PINNED.)
    gate: TO_BE_PINNED
    weight: TO_BE_PINNED
    scope: in_scope
    lifecycle: all five TASK-STANDARD-v1.1 lifecycle states false.
    source_record: BATCH1C_PART2_DESIGNS.md Task 03, parent AC-03; GATE_BATCH1C_PART2.md (allocated to MEM-03A, TASK-MEM-005-R1).
    
    ### AC-04 — OBO privilege matrix — parent AC-04
    statement: Every OBO case matches its configured authorization boundary.
    Given: The configured on-behalf-of delegation permissions. (Exact OBO permission configuration and exact endpoints for the four cases: TO_BE_PINNED.)
    When: The following cases are executed: Master credential attempting OBO: HTTP 403. Granted FRIDAY OBO read: HTTP 200. FRIDAY OBO write without write permission: HTTP 403. Ungranted OBO read: HTTP 403.
    Then: Every result matches its authorization boundary. FAIL if a forbidden operation succeeds or a granted read is unnecessarily denied.
    evidence: Sanitized OBO matrix with the HTTP outcome of each of the four cases, no plaintext keys. (Artefact location/format: TO_BE_PINNED.)
    gate: TO_BE_PINNED
    weight: TO_BE_PINNED
    scope: in_scope
    lifecycle: all five TASK-STANDARD-v1.1 lifecycle states false.
    source_record: BATCH1C_PART2_DESIGNS.md Task 03, parent AC-04; GATE_BATCH1C_PART2.md (allocated to MEM-03A, TASK-MEM-005-R1).
    
    ### AC-05 — FRIDAY shared-store recall — parent AC-06, FRIDAY-recall part only
    statement: FRIDAY completes one shared-store recall without 401.
    Given: FRIDAY accessing the Memora shared store with its own dedicated key. (Exact FRIDAY recall command and shared-store reference: TO_BE_PINNED.)
    When: FRIDAY completes one shared-store recall.
    Then: The recall completes without 401. (No HTTP 200 is claimed for this recall in the parent design, so none is claimed here.)
    evidence: FRIDAY recall trace, sanitized, no plaintext keys. (Artefact location/format: TO_BE_PINNED.)
    gate: TO_BE_PINNED
    weight: TO_BE_PINNED
    scope: in_scope
    lifecycle: all five TASK-STANDARD-v1.1 lifecycle states false.
    source_record: BATCH1C_PART2_DESIGNS.md Task 03, parent AC-06 (FRIDAY-recall part only; the polling/cursor part of AC-06 is in TASK-B1C17-MEM-03B); GATE_BATCH1C_PART2.md (FRIDAY recall allocated to MEM-03A).
    
    ## dependencies
    
    dependencies: None. This is a foundational prerequisite for the other Memora proofs (parent design).
    downstream / consumers: MEM-01 and MEM-02 now point to MEM-03A (re-pointed from the superseded parent MEM-03, per the gate split ruling as stated in the authoring instruction). A complete downstream list beyond MEM-01 and MEM-02 is TO_BE_PINNED.
    
    ## lifecycle
    
    lifecycle: All five TASK-STANDARD-v1.1 lifecycle states are false. The exact v1.1 lifecycle state names are not stated in either source, so they are TO_BE_PINNED and are not guessed here; no state is claimed as true.
    production_verified: false
    readiness: NOT READY_FOR_POOL until a Gemini gate passes this record.
    
    ## Five-piece evidence contract — PENDING
    
    1. Merged SHA covering credential separation — PENDING. (SHA value: TO_BE_PINNED.)
    2. Passing CI URL containing the complete identity and OBO test matrix for this child (AC-01 to AC-05) — PENDING. (CI URL: TO_BE_PINNED.)
    3. Deployment SHA for Memora — PENDING. (SHA value: TO_BE_PINNED. Whether additional deployment SHAs are required for this child: TO_BE_PINNED.)
    4. Sanitized credential matrix, HTTP outcomes and FRIDAY recall trace — PENDING. No plaintext API keys in any piece.
    5. Independent security reviewer verifies the matrix without seeing plaintext keys — PENDING. (Reviewer identity and verdict artefact: TO_BE_PINNED.)
    
    ## live_proof_route
    
    Oracle Server 1:8002 authenticated matrix, current fleet environment inspection, and FRIDAY shared-memory recall. (Exact deterministic live-host command(s) for the matrix and for the FRIDAY recall: TO_BE_PINNED.)
    Claim Header note: Each claim-time resolution is bound to ONE deterministic live-host command; the resolved path and sha256 are frozen into a Claim Header BEFORE the behavioural probe. (The Claim Header exact format and the command for this child: TO_BE_PINNED.)
    Note, from the parent design: the recent Memora journal already shows incoming event polling from Oracle Server 2, including Futuris cursor requests. That is evidence of active polling requests, not yet proof of the full credential matrix.
    
    ---
    
    # RECORD 2 — TASK-B1C17-MEM-03B
    
    task_id: TASK-B1C17-MEM-03B
    title: Memora client-key resolution — Futuris/Stratex memora_cloud_fallback precedence, live polling and Futuris /v1/events cursor advance
    record_disposition: ACTIVE_RECREATE
    recreates: TASK-MEM-005-R2
    parent: TASK-B1C17-MEM-03 (retained as SUPERSEDED_BY_SPLIT)
    task_class: TO_BE_PINNED — v1.1 enum value required. Parent value "security_identity_and_delegation" was ruled non-enum in the gate ruling; the v1.1 enum value is not stated in either source, so it is not guessed here. Closest mapping to be confirmed by the Gemini gate: the security / identity area of the v1.1 enum.
    lane: MEMORA
    priority: P0
    scoreboard_tier: P0_UNIVERSE — the v1.1 tier form. The parent's bare "P0" was ruled non-conforming.
    target_host: Oracle Server 1
    affected_hosts: [Oracle Server 1, IntelX-Server, Stratex-Server]
    size_band: M
    estimated_worker_hours: 4
    
    ## Problem / impact / outcome
    
    Problem: In the actual Futuris and Stratex client environments, memora_cloud_fallback code must resolve credentials so that the dedicated Memora key takes precedence over the generic API key, and the deployed clients must poll Memora live without authentication retry loops, with the Futuris /v1/events cursor advancing.
    Impact: If the generic key is selected when the dedicated Memora key is present, or if polling falls into 401 retry loops, client authentication and event delivery are not sound, even if the credential matrix in TASK-B1C17-MEM-03A passes.
    Outcome: {AGENT}_MEMORA_API_KEY takes precedence over {AGENT}_API_KEY in Futuris and Stratex; a live polling window has zero authentication 401 retry loops; a labelled inert probe.coordinator envelope produces HTTP 200 feed and HTTP 200 acknowledgement; and the Futuris /v1/events cursor advances — all without exposing secrets and without printing, committing, exporting or including plaintext API keys in evidence.
    
    ## canonical_claim
    
    Claim only when all active host environments can be inspected without exposing secrets and the identity matrix can be executed with dedicated test credentials, and when, in the actual Futuris and Stratex client environments: {AGENT}_MEMORA_API_KEY takes precedence over {AGENT}_API_KEY in memora_cloud_fallback resolution; an active polling window against Memora has zero authentication 401 retry loops; a labelled inert probe.coordinator envelope produces HTTP 200 feed and HTTP 200 acknowledgement; and the Futuris /v1/events cursor advances. Never print, commit, export or include plaintext API keys in evidence.
    
    ## scope_in
    
    - Parent AC-05 client-key precedence in the actual Futuris and Stratex client environments.
    - The polling/cursor part of parent AC-06 only: zero authentication 401 retry loops in an active polling window; labelled inert probe.coordinator envelope producing HTTP 200 feed and HTTP 200 acknowledgement; Futuris /v1/events cursor advancing.
    - Futuris/Stratex journals, Memora event endpoint, and the Futuris /v1/events cursor.
    
    ## scope_out
    
    - Own-key authentication, cross-agent impersonation, retired credentials and the OBO privilege matrix — that is TASK-B1C17-MEM-03A.
    - The FRIDAY shared-store recall — that is TASK-B1C17-MEM-03A.
    - Any evidence containing plaintext API keys.
    - Any polling or cursor claim based on the recent Memora journal alone — the parent design states that journal evidence of incoming event polling from Oracle Server 2, including Futuris cursor requests, is evidence of active polling requests, not yet proof of the full credential matrix.
    
    ## acceptance_criteria
    
    Parent AC-06's polling part contains three distinct assertions, so it is split here into three atomic criteria, AC-02 to AC-04, each mapped to parent AC-06 (polling part). This child therefore has four criteria in total, not two.
    
    ### AC-01 — Client-key precedence — parent AC-05
    statement: The dedicated Memora key takes precedence over the generic API key in Futuris and Stratex.
    Given: The actual Futuris and Stratex client environments. (Exact memora_cloud_fallback code location/path: TO_BE_PINNED.)
    When: Their memora_cloud_fallback code resolves credentials.
    Then: {AGENT}_MEMORA_API_KEY takes precedence over {AGENT}_API_KEY. FAIL if the generic API key is selected when the dedicated Memora key is present.
    evidence: Sanitized key-resolution outcome for Futuris and Stratex, showing the dedicated Memora key selected, no plaintext keys. (Artefact location/format: TO_BE_PINNED.)
    gate: TO_BE_PINNED
    weight: TO_BE_PINNED
    scope: in_scope
    lifecycle: all five TASK-STANDARD-v1.1 lifecycle states false (see lifecycle block below).
    source_record: BATCH1C_PART2_DESIGNS.md Task 03, parent AC-05; GATE_BATCH1C_PART2.md (allocated to MEM-03B, TASK-MEM-005-R2).
    
    ### AC-02 — Live polling, zero 401 retry loops — parent AC-06, polling part
    statement: An active polling window against Memora has zero authentication 401 retry loops.
    Given: The deployed Futuris and Stratex clients. (Polling window duration and definition: TO_BE_PINNED.)
    When: They perform an active polling window against Memora.
    Then: There are zero authentication 401 retry loops.
    evidence: Sanitized client polling window record showing zero 401 retry loops, no plaintext keys. (Artefact location/format: TO_BE_PINNED.)
    gate: TO_BE_PINNED
    weight: TO_BE_PINNED
    scope: in_scope
    lifecycle: all five TASK-STANDARD-v1.1 lifecycle states false.
    source_record: BATCH1C_PART2_DESIGNS.md Task 03, parent AC-06 (polling part); GATE_BATCH1C_PART2.md (allocated to MEM-03B, TASK-MEM-005-R2).
    
    ### AC-03 — Labelled inert probe.coordinator envelope — parent AC-06, polling part
    statement: A labelled inert probe.coordinator envelope produces HTTP 200 feed and HTTP 200 acknowledgement.
    Given: The deployed Futuris and Stratex clients and the Memora event endpoint. (Exact envelope contents and submission command: TO_BE_PINNED; the envelope is labelled and inert, as stated in the parent design.)
    When: The labelled inert probe.coordinator envelope is presented to Memora.
    Then: It produces HTTP 200 feed and HTTP 200 acknowledgement.
    evidence: Sanitized envelope feed and acknowledgement outcomes, HTTP 200 and HTTP 200, no plaintext keys. (Artefact location/format: TO_BE_PINNED.)
    gate: TO_BE_PINNED
    weight: TO_BE_PINNED
    scope: in_scope
    lifecycle: all five TASK-STANDARD-v1.1 lifecycle states false.
    source_record: BATCH1C_PART2_DESIGNS.md Task 03, parent AC-06 (polling part); GATE_BATCH1C_PART2.md (allocated to MEM-03B, TASK-MEM-005-R2).
    
    ### AC-04 — Futuris /v1/events cursor advancing — parent AC-06, polling part
    statement: The Futuris /v1/events cursor advances during live polling.
    Given: The deployed Futuris client and the Memora event endpoint. (Cursor starting value and the measure of advancement: TO_BE_PINNED; the parent design states only that the cursor advances.)
    When: Futuris performs an active polling window against Memora.
    Then: The Futuris /v1/events cursor advances.
    evidence: Sanitized Futuris /v1/events cursor record showing advancement, no plaintext keys. (Artefact location/format: TO_BE_PINNED.)
    gate: TO_BE_PINNED
    weight: TO_BE_PINNED
    scope: in_scope
    lifecycle: all five TASK-STANDARD-v1.1 lifecycle states false.
    source_record: BATCH1C_PART2_DESIGNS.md Task 03, parent AC-06 (polling part); GATE_BATCH1C_PART2.md (allocated to MEM-03B, TASK-MEM-005-R2).
    
    ## dependencies
    
    dependencies: TASK-B1C17-MEM-03A. This child depends on MEM-03A, per the gate split ruling.
    downstream / consumers: TO_BE_PINNED — no downstream consumer is stated for this child in either source.
    
    ## lifecycle
    
    lifecycle: All five TASK-STANDARD-v1.1 lifecycle states are false. The exact v1.1 lifecycle state names are not stated in either source, so they are TO_BE_PINNED and are not guessed here; no state is claimed as true.
    production_verified: false
    readiness: NOT READY_FOR_POOL until a Gemini gate passes this record.
    
    ## Five-piece evidence contract — PENDING
    
    1. Merged SHA covering client-key precedence — PENDING. (SHA value: TO_BE_PINNED.)
    2. Passing CI URL containing the complete key-resolution and polling test matrix for this child (AC-01 to AC-04) — PENDING. (CI URL: TO_BE_PINNED.)
    3. Deployment SHA for Memora, Futuris and Stratex — PENDING. (SHA values: TO_BE_PINNED.)
    4. Sanitized client polling window, event cursor advancement, envelope HTTP 200 feed and HTTP 200 acknowledgement, and zero 401 retry loops — PENDING. No plaintext API keys in any piece.
    5. Independent security reviewer verifies the key-resolution and polling evidence without seeing plaintext keys — PENDING. (Reviewer identity and verdict artefact: TO_BE_PINNED.)
    
    ## live_proof_route
    
    Futuris/Stratex journals, Memora event endpoint, Futuris /v1/events cursor, and an active polling window against Memora. (Exact deterministic live-host command(s) for the polling window, the journal paths, and the cursor check: TO_BE_PINNED.)
    Claim Header note: Each claim-time resolution is bound to ONE deterministic live-host command; the resolved path and sha256 are frozen into a Claim Header BEFORE the behavioural probe. (The Claim Header exact format and the command for this child: TO_BE_PINNED.)
    Note, from the parent design: the recent Memora journal already shows incoming event polling from Oracle Server 2, including Futuris cursor requests. That is evidence of active polling requests, not yet proof of the full credential matrix.
    
    ---
    
    ## Provenance (both records)
    
    Authored 2026-12-05 by ChatGPT from BATCH1C_PART2_DESIGNS.md Task 03 + GATE_BATCH1C_PART2.md split ruling, because the recovery established the child designs were never previously written. Parent TASK-B1C17-MEM-03 retained SUPERSEDED_BY_SPLIT. Readiness: NOT READY_FOR_POOL until a Gemini gate passes the records.
    
    ---
    
    ## TO_BE_PINNED — complete list across both records
    
    Common to both records:
    - task_class v1.1 enum value (parent "security_identity_and_delegation" ruled non-enum).
    - Exact TASK-STANDARD-v1.1 lifecycle state names (all five states false in both records).
    - Per-AC gate values (all ACs in both records).
    - Per-AC weight values (all ACs in both records).
    - Merged SHA (A: credential separation; B: client-key precedence).
    - Passing CI URL (A: identity/OBO matrix; B: key-resolution/polling matrix).
    - Deployment SHA(s) (A: Memora; B: Memora, Futuris and Stratex).
    - Independent security reviewer identity and verdict artefact (both records).
    - Claim Header exact format and the ONE deterministic live-host command per claim (both records).
    - Evidence artefact locations/formats (all ACs in both records).
    
    MEM-03A only:
    - Current fleet agent list for the authenticated matrix (do not assume the historical six-host deployment).
    - Dedicated test credential references per agent, labelled only, never in plaintext.
    - Exact live-host command(s) for the Oracle Server 1:8002 authenticated matrix and for the FRIDAY recall.
    - Retired shared key reference(s) for AC-03, labelled only, never in plaintext.
    - OBO delegation permission configuration and exact endpoints for the four AC-04 cases.
    - FRIDAY shared-store recall exact command and shared-store reference (AC-05).
    - Whether additional deployment SHAs beyond Memora are required for MEM-03A.
    - Complete downstream list beyond MEM-01 and MEM-02.
    
    MEM-03B only:
    - Exact memora_cloud_fallback code location/path (AC-01).
    - Polling window duration and definition (AC-02 to AC-04).
    - Exact live-host command(s) for the Futuris/Stratex polling window, journal paths, and cursor check.
    - probe.coordinator envelope exact contents and submission command (labelled, inert) (AC-03).
    - Futuris /v1/events cursor starting value and measure of advancement (AC-04).
    - Downstream consumers, if any (none stated in either source).