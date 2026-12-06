VER-TTL-003 RECOVERY — RECORD 4 CONFIRMED, FILER-READY YAML AND INSERTION PATH
    TASK-VER-TTL-003 — Host-Move Request Controller
    
    Live file state worked from: UNIVERSAL_TASKS.yaml, file sha b9eccaa2, 705 records, suite [TASK-PRB-001, TASK-VER-TTL-000, TASK-VER-TTL-001, TASK-VER-TTL-002]. UNIVERSAL_TASKS.yaml was not edited in this job; that file was not among the uploads.
    
    1. CONFIRMATION — RECORD 4 RECOVERED AND CONFIRMED
    
    Exact source match: The 17,835-character extract matches the full programme file exactly from character 60,778 to the end. Its full sha is 95342f484f4e90998421c94ea5f8127e67908762a71c3fb14e14bfa13f495dc5; the extract therefore confirms the supplied 95342f48 prefix. The programme file is chatgpt-verttl-000-001-002-003-records-2026-12-04.md (78,965 bytes, filed 2026-12-04); the extract is verttl-003-record4-extract-2026-12-05.md (17,835 chars, char 60778 to end).
    
    §1 identity and lineage — verbatim values: task_id VER-TTL-003; task_name Host-Move Request Controller; standard TASK-STANDARD-v1; task_class live_service; lane PLATFORM; component Verification registry host-move request and invalidation controller; priority P0; target_host BLOCKED_SOURCE — production registry host/service identity, sole remaining source blocker, do not substitute; scoreboard_tier P0_SCOREBOARD; estimated_size 7h; size_band L; status at filing NOT COMPLETE; design-gate status CLOSED — Gemini confirmation gate confirmed VER-TTL-003 gate-clean.
    
    Its §1 boundary is explicit: VER-TTL-003 consumes VER-TTL-001's canonical registry, prepares and controls the host-move request, and does not execute the move. VER-TTL-005 is the separate signed mutation/cutover executor; VER-TTL-003 must not consume VER-TTL-005 as its registry source. §6 requires VER-TTL-004 PASS before VER-TTL-003 begins. The downstream dependency is VER-TTL-005 waits for VER-TTL-003 PASS.
    
    Build-order position: 6 of 7: TASK-PRB-001 → TASK-VER-TTL-001 → TASK-VER-TTL-000 → TASK-VER-TTL-002 → TASK-VER-TTL-004 → TASK-VER-TTL-003 → TASK-VER-TTL-005. §6 has the same order, with the VER-TTL IDs shown there without the TASK- prefix.
    
    Final position: RECORD 4 is recovered and confirmed. It belongs between 004 and 005 in the settled build sequence, owns request control and old-host proof invalidation, and leaves the signed registry mutation exclusively to 005. Its source estimate is 7h, not 8h.
    
    2. CROSS-CHECK AGAINST THE FILED VER-TTL-004/005 RECORDS AND THE SETTLED BUILD ORDER
    
    Build order: Consistent: 004 precedes 003; 005 follows 003.
    Dependency direction: Consistent: 003 requires 004 PASS; 005 requires 003 PASS.
    Ownership: Consistent: 002 enforces and emits demotion evidence; 004 creates/closes regression issues; 003 controls the request; 005 performs signed mutation/cutover.
    Registry boundary: Consistent: 003 reads the canonical registry through 001; it does not use 005 as a registry source.
    Request/approval boundary: Consistent provided the stages remain distinct: 003 accepts and packages the host-move request; 005 validates the separate signed authorization and performs the mutation.
    Register placement: Consistent: 003 §8 has exactly one blocker, VER-TTL-003-BS-001; its pinned board reference is source metadata, not another blocker.
    
    Two qualifications matter before filing:
    1. The requested entry metadata says 8h, but authoritative RECORD 4 says 7h, and §9's individual estimates total 7.0h. The YAML below uses 7h; changing it to 8h would contradict the source record. The 8h figure in the recovery instruction was based on the premise that all suite records are 8h; RECORD 4 is 7h and is authoritative.
    2. The stated current suite membership is [TASK-PRB-001, TASK-VER-TTL-000, TASK-VER-TTL-001, TASK-VER-TTL-002]. That existing order places 000 before 001, whereas the settled build order places 001 before 000. The requested additions 004 → 003 → 005 are correctly sequenced, but appending them does not by itself resolve that pre-existing order difference. If the YAML list order is treated as execution order, it needs a deliberate correction; if it is only a membership list, keep execution order explicit in build_order.
    
    Ordering caveat: the supplied current membership list is [TASK-PRB-001, TASK-VER-TTL-000, TASK-VER-TTL-001, TASK-VER-TTL-002], while the settled build order places TASK-VER-TTL-001 before TASK-VER-TTL-000. Keep the explicit build_order field authoritative. Do not silently reorder existing records while performing these three insertions. If the records list itself is required to encode execution order, treat that existing 000/001 difference as an additional ordering issue to resolve before declaring the final list order correct.
    
    004/005 comparison caveat: the separately named 61,047-byte 004/005 Markdown file (chatgpt-verttl-004-005-records-2026-12-05.md, sha adf1fc22) could not be independently reopened or recomputed from the two current uploads. This comparison is against the 004/005 records previously delivered in this conversation, not a fresh byte-level verification of that separate file.
    
    No other inconsistency was found. RECORD 4's own §5 has six acceptance criteria (AC-001..AC-006), not seven; its proof mode is CONTROLLED_REPLAY (PR-VER-TTL-003-LIVE-01), not PRODUCTION_LIVE — both are RECORD 4's own values and are carried unchanged below.
    
    3. FILER-READY YAML ENTRY FOR TASK-VER-TTL-003
    
    The entry below preserves RECORD 4's TASK-STANDARD-v1 value and the source's 7h estimate. Task IDs in structured fields use the TASK- prefix. The YAML was parsed successfully as one list item after the six chunks were joined in order. other_open_blocked_sources is at indent 2 and is empty. The entry uses estimated_worker_hours: 7 as the numeric representation of the record's estimated_size: 7h.
    
    VER-TTL-003 ENTRY 1
    - task_id: TASK-VER-TTL-003
      task_name: "Host-Move Request Controller"
      standard: TASK-STANDARD-v1
      task_class: live_service
      lane: PLATFORM
      component: "Verification registry host-move request and invalidation controller"
      priority: P0
      target_host: "BLOCKED_SOURCE — production registry host/service identity, sole remaining source blocker, do not substitute"
      scoreboard_tier: P0_SCOREBOARD
      estimated_size: "7h"
      estimated_worker_hours: 7
      size_band: L
      status_at_filing: NOT COMPLETE
      design-gate_status: "CLOSED — Gemini confirmation gate confirmed VER-TTL-003 gate-clean"
      lineage:
        role: "host-move request controller in the TTL suite"
        canonical_registry_source: TASK-VER-TTL-001
        purpose: >-
          Consumes VER-TTL-001's canonical registry to determine affected entries
          and control the move request; it does not execute the move.
        executor_boundary: >-
          VER-TTL-003 is the request controller; VER-TTL-005 is the separate
          signed mutation/cutover executor; VER-TTL-003 must not consume
          VER-TTL-005 as its registry source.
        downstream_dependency: >-
          TASK-VER-TTL-005 requires TASK-VER-TTL-003 PASS before signed
          mutation/cutover work.
      lineage_consumers:
        - TASK-VER-TTL-005
      canonical_claim: >-
        When an authorized host-move request identifies a registry entry, its old
        host and its proposed new host, VER-TTL-003 must read the affected entries
        from VER-TTL-001, determine which evidence is pinned to the old host,
        produce the affected-entry manifest and a complete request package for
        VER-TTL-005, and ensure old-host proof does not count for the new host at
        read time until a fresh probe passes on the new host — without itself
        mutating registry host values or executing the cutover.
      problem_statement: >-
        Verification evidence is host-bound. A probe that passed on one host does
        not prove that the same service behaves correctly on another host. The
        registry composite identity is pinned to (target_host, probe_hash,
        expected_fixture_or_endpoint). A host move therefore changes the
        environment against which existing verification was established. Existing
        proof must not be carried across hosts, even if entries are
        VERIFIED_CURRENT, their read-only flag is true, or their due date has not
        passed. The suite separates request control from actual mutation:
        VER-TTL-003 consumes VER-TTL-001's canonical registry, determines
        affected entries, controls the move request and produces the package;
        VER-TTL-005 receives the signed mutation request and executes the actual
        host cutover after VER-TTL-003 PASS. This separation prevents the request
        controller from silently mutating registry host values or bypassing signed
        authorization. A host-move request must therefore carry enough information
        to identify the requested entry and the old/new host relationship.
    
    VER-TTL-003 ENTRY 2
      scope:
        "4.1_registry_consumption": >-
          VER-TTL-003 consumes VER-TTL-001's Git YAML registry and CLI as its
          canonical source. It must not maintain a shadow registry; reconstruct
          proof status from board records; use VER-TTL-005 as its registry source;
          infer currentness from historical task status; or treat the pinned board
          source as current-state evidence. Affected entries are identified from
          the registry's composite identity (target_host, probe_hash,
          expected_fixture_or_endpoint).
        "4.2_host_move_request_intake_and_control": >-
          The controller processes a request that identifies the registry entry or
          affected entry set, the old host, and the proposed new host. The request
          must be complete enough to compare the old host and proposed destination
          against the canonical registry. The controller must read the affected
          entries from VER-TTL-001; identify which evidence is pinned to the old
          host; produce the affected-entry manifest; preserve each entry's probe
          hash and expected fixture/endpoint identity; record the requested
          old/new host relationship; produce a request package for the separate
          signed cutover executor. The signed request's final authorization and
          mutation validation belong to VER-TTL-005; VER-TTL-003 must not
          pre-authorize the mutation.
        "4.3_read_time_invalidation": >-
          A host move invalidates affected verification for the new host at read
          time until a fresh probe passes on the new host. The controller must
          ensure verification evidence pinned to the old host is not transferred
          to the new host; an entry that is otherwise VERIFIED_CURRENT,
          read_only_verified == true and before next_due still does not count as
          verified for the new host when its evidence is bound to the old host;
          the registry's composite identity remains authoritative; a fresh probe
          on the new host is required before the entry can count for that
          destination. The normal registry predicate remains status ==
          VERIFIED_CURRENT ∧ read_only_verified == true ∧ now ≤ next_due; the host
          binding is also enforced — an entry whose target_host proof identity
          does not match the new host cannot be counted as proof for that new
          host. After the signed cutover, VER-TTL-005 performs the registry
          mutation and invalidates stored currentness until fresh new-host probing
          passes.
        "4.4_handoff_to_VER-TTL-005": >-
          VER-TTL-003 prepares and controls the request package required by
          VER-TTL-005. The package must carry entry identity, old host, new host,
          affected-entry manifest derived from the registry, the probe hash and
          expected fixture/endpoint identity for each affected entry, and the
          information needed for the separate signed cutover authorization.
          VER-TTL-005 remains the sole signed mutation/cutover executor; it must
          validate the signed request and perform the mutation. VER-TTL-005
          depends on VER-TTL-003 PASS; this dependency is not reversible —
          VER-TTL-003 must not call or consume VER-TTL-005 as a registry source.
        "4.5_explicitly_out_of_scope": >-
          Executing host moves or changing registry target_host values; signing
          requests or replacing VER-TTL-005's signature-validation responsibility;
          mutating the registry's current verification state as a substitute for
          the cutover executor; running probes on the new host; renewing evidence
          or changing proof dates; changing fixture_hash, proof_class, probe_hash
          or read_only_verified; treating an old-host probe as valid on the new
          host; using VER-TTL-005 as an input registry or source of truth.
    
    VER-TTL-003 ENTRY 3
      acceptance_criteria:
        - ac_id: AC-001
          description: "Controller consumes the canonical registry directly"
          given: >-
            VER-TTL-001 is deployed and contains the canonical Git YAML verification registry.
          when: "VER-TTL-003 processes a host-move request."
          then: >-
            It reads the affected verification entries from VER-TTL-001 and uses their registered composite identities.
          measurable_assertions:
            - "Affected entries are derived from the canonical registry."
            - "The controller uses (target_host, probe_hash, expected_fixture_or_endpoint) to identify proof scope."
            - "The controller does not use a shadow registry or board status as its evidence source."
            - "VER-TTL-005 is not read as a source of registry truth."
          evidence_to_capture: >-
            Registry read receipt, affected-entry calculation, composite identity values, controller request result.
          failure_condition: >-
            The controller uses a separate registry, infers currentness from the board, or consumes VER-TTL-005 as its source.
        - ac_id: AC-002
          description: "Host-move request identifies old host, new host and affected entry set"
          given: "A host-move request is submitted."
          when: >-
            The controller validates and processes the request against the canonical registry.
          then: >-
            It records the entry identity, old host, proposed new host and the affected verification entries.
          measurable_assertions:
            - "The request identifies an entry or explicit affected set."
            - "The old host is recorded."
            - "The proposed new host is recorded."
            - "Every affected registry entry is identified from the registry's pinned identity."
            - "Each affected entry retains its probe hash and expected fixture/endpoint reference."
            - "The controller reports any requested identity that does not match the registry rather than silently substituting it."
          evidence_to_capture: >-
            Submitted request, request validation result, registry-derived affected-entry manifest and resulting request record.
          failure_condition: >-
            The request omits an essential host/entry value, affected entries are incomplete, or identities are guessed or substituted.
        - ac_id: AC-003
          description: "Old-host proof is invalidated for the new host at read time"
          given: >-
            A host-move request is accepted for an entry or affected entry set.
          when: >-
            The controller evaluates those entries for currentness against the proposed new host.
          then: >-
            Verification evidence pinned to the old host does not count for the new host until a fresh probe passes on the new host.
          measurable_assertions:
            - "An old-host entry cannot count as proof for the new host."
            - "This remains true even if the entry's stored status is VERIFIED_CURRENT, read_only_verified == true, and now ≤ next_due."
            - "The controller preserves the original old-host identity rather than relabelling it as a new-host pass."
            - "New-host countability requires an entry bound to the new host and fresh successful probe evidence."
          evidence_to_capture: >-
            Before/after host binding, read-time count evaluation for the proposed destination and proof identity.
          failure_condition: >-
            An old-host entry counts as current on the new host without a fresh new-host probe, or the controller relabels old-host proof as new-host proof.
    
    VER-TTL-003 ENTRY 4
        - ac_id: AC-004
          description: "Request package is handed to the separate signed cutover executor"
          given: >-
            The host-move request is complete and the controller has identified the affected entries.
          when: "VER-TTL-003 finishes request control."
          then: >-
            It provides a complete request package for VER-TTL-005 without performing the signed mutation itself.
          measurable_assertions:
            - "The package contains the entry/affected set, old host, new host and per-entry identity data."
            - "The package preserves the registry-derived evidence scope."
            - "VER-TTL-003 does not mutate registry host values."
            - "VER-TTL-003 does not perform the actual signed cutover."
            - "The downstream handoff is explicitly to VER-TTL-005, which depends on VER-TTL-003 PASS."
          evidence_to_capture: >-
            Controlled request receipt, package read-back, registry before/after comparison and handoff evidence.
          failure_condition: >-
            The controller changes a registry host itself, performs cutover, omits affected entries, or claims the cutover as its own work.
        - ac_id: AC-005
          description: "New-host verification is required after cutover"
          given: >-
            VER-TTL-005 has completed the signed host cutover using the request package from VER-TTL-003.
          when: "The registry is evaluated for the new host."
          then: >-
            The affected entries cannot count as current until fresh probes pass on that host.
          measurable_assertions:
            - "The old-host evidence remains non-countable for the new host."
            - "A fresh new-host probe is required."
            - "The fresh probe must use the registered new-host identity and expected fixture/endpoint."
            - "Only a passing, read-only-verified result under the registry predicate can count."
            - "VER-TTL-003 does not mark the entries current or write read_only_verified."
          evidence_to_capture: >-
            Cutover handoff, registry host read-back from VER-TTL-005, fresh new-host probe reference, post-probe count evaluation.
          failure_condition: >-
            Old-host evidence is reused, the new host is counted before a fresh probe, or VER-TTL-003 writes a currentness or read-only value.
        - ac_id: AC-006
          description: "Request-controller proof preserves service and registry boundaries"
          given: >-
            A controlled host-move request is exercised against the deployed controller.
          when: >-
            The controller prepares the request and computes affected verification entries.
          then: >-
            It changes no registry host values and leaves actual signed mutation to VER-TTL-005.
          measurable_assertions:
            - "The canonical registry is read through VER-TTL-001."
            - "The request/impact result is recorded."
            - "Registry host values are unchanged by VER-TTL-003."
            - "No probe status, proof date, fixture hash, proof class or read-only flag is changed by VER-TTL-003."
            - "The handoff is available to VER-TTL-005 only after VER-TTL-003's own acceptance criteria pass."
          evidence_to_capture: >-
            Registry snapshots before and after, controlled request receipt, field-level mutation comparison and handoff record.
          failure_condition: >-
            VER-TTL-003 writes registry state, changes proof metadata, performs cutover, or fails to preserve the controller/executor boundary.
      build_order:
        - TASK-PRB-001
        - TASK-VER-TTL-001
        - TASK-VER-TTL-000
        - TASK-VER-TTL-002
        - TASK-VER-TTL-004
        - TASK-VER-TTL-003
        - TASK-VER-TTL-005
      build_order_position: "6 of 7"
      dependencies:
        - task_id: TASK-PRB-001
          lane: PLATFORM
          component: "shared probe runner; probes/lib/probe-runner.sh"
          required_state: "merged and deployed"
        - task_id: TASK-VER-TTL-001
          lane: PLATFORM
          component: "Git YAML registry and CLI"
          required_state: "PASS, merged and deployed"
          role: "canonical registry source for VER-TTL-003"
        - task_id: TASK-VER-TTL-000
          lane: PLATFORM
          component: "one-time bootstrap"
          required_state: "PASS, initial registry records established"
        - task_id: TASK-VER-TTL-002
          lane: PLATFORM
          component: "scheduler and result-state enforcement"
          required_state: "PASS and enforcing currentness/demotion"
        - task_id: TASK-VER-TTL-004
          lane: PLATFORM
          component: "regression-issue creator"
          required_state: "PASS before VER-TTL-003 begins"
      downstream_dependencies:
        - task_id: TASK-VER-TTL-005
          lane: PLATFORM
          component: "signed cutover executor"
          required_state: "waits for VER-TTL-003 PASS"
          handoff: "consumes the request package and performs the signed mutation"
      dependency_integration_boundary: >-
        The request controller's integration is independent of the signed mutation executor: it must be proven without executing a real cutover.
    
    VER-TTL-003 ENTRY 5
      live_proof_route:
        proof_route_id: PR-VER-TTL-003-LIVE-01
        proof_mode: CONTROLLED_REPLAY
        target_server: "BLOCKED_SOURCE — production registry host/service identity"
        target_service: "deployed host-move request controller consuming the production VER-TTL-001 registry"
        target_environment: >-
          production controller and registry, using a controlled host-move request that is not executed as a cutover
        entrypoint: >-
          the actual deployed request-controller intake/control operation, using the deployed interface discovered at execution time
        trigger: >-
          a controlled replay of a host-move request naming the entry/affected set, old host and proposed new host
        input_fixture: >-
          canonical registry snapshot/entries from VER-TTL-001 and the controlled host-move request
        expected_observable_result: >-
          the controller derives the affected set from the actual registry; it preserves each entry's composite identity; it marks old-host proof non-countable for the proposed new host at read time; it produces a request package for VER-TTL-005; it performs no host mutation and changes no registry proof fields
        verification_method: >-
          read the affected entries from VER-TTL-001; submit the controlled request through the deployed controller; compare the controller's affected-entry manifest with the registry's composite identities; evaluate old-host entries against the proposed new host and verify they do not count; inspect the request package; compare registry state before and after to prove there was no host/proof-field mutation; verify that the request package is available to VER-TTL-005 and that the controller did not call or consume VER-TTL-005 as a source
        evidence_destination: >-
          production task evidence pack, request-controller receipt and registry read-back
        safety_constraints: >-
          controlled request only; no actual host move; no signed mutation execution; no registry host update; no probe-status or proof-field change
        cleanup_procedure: >-
          withdraw/close the controlled request through the controller's supported operation after capture, preserving the registry's prior state
    
    VER-TTL-003 ENTRY 6
      five_piece_evidence_contract:
        - evidence_piece: merged_commit_sha
          required_content: "actual merged commit for the request controller and read-time invalidation behavior"
          must_include: [reference, timestamp, result]
        - evidence_piece: ci_run_url
          required_content: "real CI run URL tied to the merged commit and controller checks"
          must_include: [reference, timestamp, result]
        - evidence_piece: deploy_proof
          required_content: "deployed controller revision and actual production registry identity"
          must_include: [reference, timestamp, result]
        - evidence_piece: live_behavioral_probe
          required_content: >-
            controlled replay receipt, affected-entry manifest, destination count evaluation, unchanged registry read-back and request package
          must_include: [reference, timestamp, result]
        - evidence_piece: independent_verdict
          required_content: >-
            non-author reviewer verifies registry consumption, read-time invalidation and separation from the cutover executor
          must_include: [reference, timestamp, result]
      evidence_limit: "a local mock request package is not sufficient proof"
      blocked_source_register:
        - blocker_id: VER-TTL-003-BS-001
          category: PRODUCTION_REGISTRY_HOST_SERVICE_IDENTITY
          status: BLOCKED_SOURCE
          resolution: >-
            Retrieve the exact production registry host and deployed service identity from the live host/deployment record and bind it to the TASK-STANDARD-v1 target-host enum.
      other_open_blocked_sources: []
      pinned_board_source:
        repository: "surendra2304/FRIDAY-Universe"
        file: "docs/collaboration/WORK_BOARD.yaml"
        pinned_revision: "main @ 0d3e7a4e4"
        status: "source reference only, not current-state evidence"
        note: >-
          The pinned board is not a substitute for the production registry; VER-TTL-003 must consume the deployed VER-TTL-001 registry.
      sizing_breakdown:
        items:
          - work: "registry integration and composite-identity-based affected-entry discovery"
            hours: 1.5
          - work: "host-move request intake, completeness and old/new host validation"
            hours: 1.25
          - work: "read-time old-host evidence invalidation for the proposed destination"
            hours: 1.5
          - work: "request-package construction and VER-TTL-005 handoff boundary"
            hours: 1.0
          - work: "controlled production replay, registry non-mutation checks and evidence"
            hours: 1.75
      total_hours: 7.0
      excluded_work: >-
        No time is allocated to actual host mutation, signature execution, registry host updates, or fresh probing on the new host.
      completion_decision:
        status_at_filing: NOT COMPLETE AT FILING
        complete_only_when:
          - "It consumes VER-TTL-001's production registry as its sole registry source."
          - "The request identifies the affected entry/set, old host and new host."
          - "The controller derives the affected-entry manifest from the registry's composite identities."
          - "Old-host proof is non-countable for the new host at read time until fresh new-host probing passes."
          - "A complete request package is handed to VER-TTL-005."
          - "VER-TTL-003 itself does not mutate registry host values, execute the signed cutover, or change proof fields."
          - "The controlled production replay and registry non-mutation checks pass."
          - "All five evidence pieces and a non-author verdict are present."
        final_note: >-
          The confirmation gate is closed, but implementation and production proof are incomplete; VER-TTL-005 depends on VER-TTL-003 PASS.
    
    GAPS — fields not supplied by RECORD 4
    - Identity and lineage: legacy_source_ids, source_record_url, source_board_state as a current-state value, recreation_batch, record_disposition, duplicate_of, supersedes, created_at, and schema_version.
    - Ownership: affected_agents, task_type, author, worker_queue, and assigned_worker. The required prerequisite states are specified, but their current live states are not.
    - Problem and outcome: separate user_impact, desired_outcome, original_claim, and expected_deliverables fields.
    - Execution and risk: separate sizing_rationale, implementation_approach, affected_files_or_services, resource_requirements, risk_level, and rollback_plan. The source does provide an input fixture and cleanup procedure, but not all of these separate fields.
    - Lifecycle and evidence: independent current values for implemented, tested, merged, deployed, and production_verified, plus actual references, timestamps and results for the five evidence pieces. The source specifies what those pieces must prove, not completed evidence.
    - v1.1 batch metadata: legacy_id, original_status, and original_evidence_summary are not supplied.
    
    Two filing constraints: the record's standard is TASK-STANDARD-v1; do not silently relabel it v1.1. Also, its target_host remains BLOCKED_SOURCE, which is not one of the v1.1 target-host enum values. The record itself says to retrieve the exact production host and service identity and bind it to the enum; it does not authorize substituting a host now. The entry uses estimated_worker_hours: 7 as the numeric representation of the record's estimated_size: 7h. Do not change this to 8h unless the source record is formally amended: both §1 and the §9 total support 7h.
    
    4. INSERTION PATH — 004 → 003 → 005 INTO UNIVERSAL_TASKS.yaml
    
    Pre-edit backup is mandatory. Make a byte-for-byte backup of the current UNIVERSAL_TASKS.yaml before editing. Verify the live file matches the supplied SHA prefix b9eccaa2 and contains 705 records. Record the full file hash, byte size and record count for both the original and backup. Keep the backup unchanged.
    
    Make three separate one-record insertions, in this order:
    Step 1 — TASK-VER-TTL-004, after TASK-VER-TTL-002 in ver_ttl_suite.records.
    Step 2 — TASK-VER-TTL-003, immediately after TASK-VER-TTL-004.
    Step 3 — TASK-VER-TTL-005, immediately after TASK-VER-TTL-003.
    
    Gate every insertion independently. Before each write, verify the expected current file version and calculate the SHA-256 of the exact insertion span from the actual file. Do not invent or reuse a span hash: after each successful insertion, calculate the next span hash from the newly written file.
    
    After each insertion, require all four checks to pass:
    1. Span-hash: the expected pre-edit insertion span matches; the patch changes only the intended span.
    2. YAML parse: the complete UNIVERSAL_TASKS.yaml parses successfully.
    3. Record-header uniqueness: the new structured task_id appears exactly once; also check the relevant proof-route and blocker identifiers for collisions.
    4. Suite membership: the original four task IDs remain present exactly once, and the newly inserted task appears exactly once. No unintended membership or record changes are accepted.
    
    After step 1, the suite should contain the original four plus 004. After step 2, it should contain those five plus 003. After step 3, it should contain all seven suite members, including 005. With exactly three new records and no unrelated modifications, the overall count should move from 705 to 708.
    
    Ordering caveat: the supplied current membership list is [TASK-PRB-001, TASK-VER-TTL-000, TASK-VER-TTL-001, TASK-VER-TTL-002], while the settled build order places TASK-VER-TTL-001 before TASK-VER-TTL-000. Keep the explicit build_order field authoritative. Do not silently reorder existing records while performing these three insertions. If the records list itself is required to encode execution order, treat that existing 000/001 difference as an additional ordering issue to resolve before declaring the final list order correct.
    
    Status preservation: TASK-VER-TTL-003: NOT COMPLETE; design gate CLOSED. TASK-VER-TTL-004: NOT COMPLETE; design gate OPEN. TASK-VER-TTL-005: NOT COMPLETE; design gate OPEN.
    
    Insertion is not implementation, deployment, production proof, or gate approval. In particular, 004 and 005 must remain incomplete with their gates open, as requested.
    
    5. LIVE FILE STATE
    
    UNIVERSAL_TASKS.yaml currently sha b9eccaa2, 705 records, suite [TASK-PRB-001, TASK-VER-TTL-000, TASK-VER-TTL-001, TASK-VER-TTL-002]. No edit to UNIVERSAL_TASKS.yaml was made in this job; the file was not among the uploads. The next step is the filer's: produce the filer-ready YAML entries for TASK-VER-TTL-004 and TASK-VER-TTL-005 from their delivered record texts, then execute the three insertions above in order, each gated on the four checks.
