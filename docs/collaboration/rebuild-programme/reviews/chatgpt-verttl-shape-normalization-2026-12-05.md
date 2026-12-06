    — BEGIN COMPLETE DOCUMENT —
    
    VER-TTL shape-normalization decision document
    
    NORMALIZATION 1 — Decision
    
    Decision: Option A. Normalize VER-TTL-003, VER-TTL-004, and VER-TTL-005 to the canonical 001/002 record shape. Leave the existing 001/002 entries unchanged. Do not retain a second CG5 shape for these three records.
    
    Reasons
    
    The 001/002 shape is already the filed canonical shape. Extending it to the three later records preserves one predictable schema for the verification TTL suite.
    
    Existing readers can continue to consume .status, .design_gate_status, .evidence.required_five_piece_contract, .dependencies as a nested mapping, and .gate_adopted_validation_rules.
    
    The three later records contain the same concepts but express some of them under different keys or at different levels. They can be normalized without changing their substantive requirements, acceptance criteria, evidence wording, blockers, estimates, authority boundaries, or completion decisions.
    
    The settled build order and existing suite-list order are different and both must remain unchanged. Normalization changes neither order.
    
    The three canonical details now supplied resolve the prior uncertainty around dependency child keys, evidence structure, and the exact gate-rule block. No runner-test flag is to be added.
    
    Option B cost, restated: Keep both record shapes and update or maintain every affected downstream reader to understand both variants. That means compatibility branches for status, design-gate, evidence, dependencies, and adopted validation rules, plus tests for both forms and a continuing dual-schema maintenance burden. It avoids converting the three records now, but transfers the work into readers and future maintenance. No numeric cost estimate for Option B was supplied; none is invented here.
    
    Decision boundary: This is a shape-only normalization. It is not authorization to change task status, design-gate state, scope, dependency semantics, proof requirements, evidence wording, blockers, build order, sizing, or completion decisions.
    
    Fixed invariants:
    
    Record | Size | ACs | design_gate_status | status | Proof route
    VER-TTL-003 | 7.0h / L | 6 | CLOSED | NOT COMPLETE | PR-VER-TTL-003-LIVE-01
    VER-TTL-004 | 8.0h / L | 7 | OPEN | NOT COMPLETE | PR-VER-TTL-004-LIVE-01
    VER-TTL-005 | 8.0h / L | 7 | OPEN | NOT COMPLETE | PR-VER-TTL-005-LIVE-01
    
    Settled build order, identical in each suite record:
    
    TASK-PRB-001 → TASK-VER-TTL-001 → TASK-VER-TTL-000 → TASK-VER-TTL-002 → TASK-VER-TTL-004 → TASK-VER-TTL-003 → TASK-VER-TTL-005
    
    Suite-list order remains:
    
    TASK-PRB-001, TASK-VER-TTL-000, TASK-VER-TTL-001, TASK-VER-TTL-002, TASK-VER-TTL-004, TASK-VER-TTL-003, TASK-VER-TTL-005
    
    NORMALIZATION 2 — Key-by-key mapping
    
    The canonical field names and nesting below are to be used for all three normalized entries.
    
    Existing/differing key or form | Normalized disposition | Reason
    status_at_filing | Rename to status | Canonical 001/002 reader field; value remains NOT COMPLETE.
    design-gate status / design_gate_status | Use design_gate_status | Canonical key spelling; values remain CLOSED for 003 and OPEN for 004/005.
    Flat dependencies list or prose | Relocate to nested dependencies mapping | Canonical readers expect the three child keys below.
    five_piece_evidence_contract | Relocate to evidence.required_five_piece_contract | Canonical evidence path. Preserve each task's own §7 requirement wording.
    pinned_board_source | Relocate to lineage.source_provenance.board_source | Keep it as source provenance, not live-state evidence.
    build_order_position | Keep as top-level build-order metadata | Preserve the positions 6, 5, and 7; do not put another child under dependencies.
    build_order | Keep as a separate top-level key | Same settled seven-task list in every record.
    total_hours | Relocate to sizing_breakdown.total_hours | Preserve the source total: 7.0h or 8.0h.
    estimated_worker_hours | Drop as a duplicate/noncanonical field | estimated_size remains authoritative; no separate worker-hour value is supplied by these 004/005 records. Do not fabricate one.
    evidence_limit | Relocate to evidence.evidence_limit | Preserve the source's exact limitation wording.
    excluded_work | Relocate to sizing_breakdown.excluded_work | Preserve the work explicitly excluded from the estimate.
    dependency_integration_boundary | Preserve its sentence in lineage.dependency_boundary or the applicable scope text | The canonical dependencies child structure is fixed; do not add a competing dependency child.
    downstream_dependencies | Relocate to dependencies.downstream_consumers | Canonical dependency consumer list.
    lineage_consumers | Relocate to lineage.consumers | Preserve the lineage consumer information separately from prerequisite rows.
    
    Canonical dependencies structure
    
    The child keys are exactly:
    
    direct_prerequisite
    
    downstream_consumers
    
    consumer_claim_gate
    
    The 001/002 single-prerequisite example is:
    
    dependencies:
      direct_prerequisite:
        task_id: TASK-PRB-001
        lane: PLATFORM
        component: "Shared probe runner"
        resource: "probes/lib/probe-runner.sh"
        required_state: "Merged and deployed."
        prerequisite_detail: "The registry consumes the runner's output contract; VER-TTL-001 does not implement the shared runner."
      downstream_consumers:
        - task_id: TASK-VER-TTL-000
          lane: PLATFORM
          component: "One-time bootstrap"
          required_state: "VER-TTL-001 merged and deployed, with the initialization rule codified in the schema."
        - task_id: TASK-VER-TTL-002
          lane: PLATFORM
          component: "Scheduler and enforcement"
          required_state: "Consumes registry schema, CLI and read/write ACL; sole writer of read_only_verified = true."
        - task_id: TASK-VER-TTL-004
          lane: PLATFORM
          component: "Regression-issue creator"
          required_state: "Consumes demotion events and registry state."
        - task_id: TASK-VER-TTL-003
          lane: PLATFORM
          component: "Host-move request controller"
          required_state: "Consumes this registry as its canonical source."
        - task_id: TASK-VER-TTL-005
          lane: PLATFORM
          component: "Signed cutover executor"
          required_state: "Depends on VER-TTL-003 PASS and uses the registry mutation path."
      consumer_claim_gate: "VER-TTL-001 must pass before any of its consumers can claim a production registry integration result."
    
    For 003, 004, and 005, direct_prerequisite is a sequence of prerequisite mappings because each record's §6 table contains multiple prerequisite rows. Each row uses only task_id, lane, component, and required_state; include resource or prerequisite_detail only where that record supplies it. In particular, do not add prerequisite_detail to 004: its §6 does not supply that child value.
    
    build_order is a separate top-level key, not another child of dependencies.
    
    Canonical evidence structure
    
    Each task uses this exact structure, with that task's own requirement text inserted:
    
    evidence:
      required_five_piece_contract:
        merged_commit_sha:
          requirement: [that record's verbatim §7 requirement]
          reference: REQUIRED
          timestamp: REQUIRED
          result: REQUIRED
        ci_run_url:
          requirement: [that record's verbatim §7 requirement]
          reference: REQUIRED
          timestamp: REQUIRED
          result: REQUIRED
        deploy_proof:
          requirement: [that record's verbatim §7 requirement]
          reference: REQUIRED
          timestamp: REQUIRED
          result: REQUIRED
        live_behavioral_probe:
          requirement: [that record's verbatim §7 requirement]
          reference: REQUIRED
          timestamp: REQUIRED
          result: REQUIRED
        independent_verdict:
          requirement: [that record's verbatim §7 requirement]
          verifier_must_be_non_author: true
          reference: REQUIRED
          timestamp: REQUIRED
          result: REQUIRED
      merge_or_local_test_alone_sufficient: false
    
    The bracketed descriptions above are instructions for substitution, not literal YAML values. The normalized entries below contain the verbatim task-specific wording.
    
    Runner-test-flag finding
    
    No separate runner-test flag key exists in the filed 001/002 records. Strike any proposed runner-test flag from the normalization specification. The runner is referenced only through:
    
    current_state_evidence: false;
    
    the proof route's verification_method / live_behavioral_probe requirement; and
    
    dependencies.direct_prerequisite on TASK-PRB-001.
    
    Do not create a new flag name or insert a runner-test flag into any of the three entries.
    
    NORMALIZATION 3 — Adopted rules and reader effects
    
    Verbatim gate_adopted_validation_rules
    
    This block is byte-identical in 001 and 002 and must be copied unchanged into each normalized entry:
    
    gate_adopted_validation_rules:
      rejected_entry_status: STALE_UNVERIFIED
      rejected_entry_status_applies: "Every rejected registry entry, everywhere."
      deterministic_reject_reason:
        MISSING_REQUIRED_FIELD: "A required evidence field is missing."
        MALFORMED_REQUIRED_FIELD: "A required evidence field is malformed or fails its declared value constraint."
        FIXTURE_UNREADABLE_OR_HASH_MISMATCH: "The required fixture file is unavailable, unreadable, or its SHA-256 does not match the evidence pack."
        INVALID_SIGNATURE: "The required evidence-pack signature is missing or does not validate."
        SIGNER_NOT_INDEPENDENT: "The evidence-pack signer and probe author are the same person or agent."
      reject_reason_precedence:
        - MISSING_REQUIRED_FIELD
        - MALFORMED_REQUIRED_FIELD
        - FIXTURE_UNREADABLE_OR_HASH_MISMATCH
        - INVALID_SIGNATURE
        - SIGNER_NOT_INDEPENDENT
      one_reject_reason_per_rejected_pack: true
      pack_signer_independence:
        required: true
        rule: "The evidence-pack signer must be a different person or agent from the probe author."
        validation_timing: "Before pack acceptance."
        same_signer_rejection_reason: SIGNER_NOT_INDEPENDENT
      fixture_validation_rejection:
        response: "REJECTED: INVALID_FIXTURE_HASH"
        registry_entry_status: STALE_UNVERIFIED
    
    Downstream reader effects
    
    Reader/path | Effect of leaving 003/004/005 in CG5 shape | Option A effect
    .status | A reader expecting status would not find the filed value under status_at_filing. | All three entries expose status: NOT COMPLETE.
    .design_gate_status | A reader expecting the canonical underscore key could miss a differently spelled or labelled gate field. | All three expose design_gate_status, with the unchanged CLOSED/OPEN values.
    .evidence.required_five_piece_contract | A reader would not find a top-level five_piece_evidence_contract through the canonical path. | The five evidence pieces are placed under evidence.required_five_piece_contract.
    .dependencies as a dict | A reader expecting nested dependency children could fail against a flat list or prose dependency field. | The value is a mapping with direct_prerequisite, downstream_consumers, and consumer_claim_gate.
    .gate_adopted_validation_rules | A reader relying on the adopted rules could find no rules block in the newer shape. | The exact canonical rules are present in every normalized entry.
    
    Option A preserves those established read paths while retaining the later records' source-specific acceptance criteria, dependency facts, evidence requirements, proof routes, blockers, and sizing. It does not require readers to infer one record shape from another.
    
    Normalization-wide fields
    
    All three entries must also retain:
    
    current_state_evidence: false
    build_order:
      - TASK-PRB-001
      - TASK-VER-TTL-001
      - TASK-VER-TTL-000
      - TASK-VER-TTL-002
      - TASK-VER-TTL-004
      - TASK-VER-TTL-003
      - TASK-VER-TTL-005
    
    The current_state_evidence value is false; the pinned board reference is provenance only and is not current-state proof.
    
    NORMALIZATION 4 — Complete normalized YAML: TASK-VER-TTL-003 (part 1: identity, lineage, claim, problem and source-ID note)
    
    The 003 record below is re-derived from the recovered RECORD 4 source text. Its six acceptance criteria and §1–§10 content are source-backed. The recovered RECORD 4 does not contain a separate GAPS block; therefore no separate GAPS wording is manufactured.
    
    Task-ID spelling must be confirmed before filing: the recovered RECORD 4 identifies task_id: VER-TTL-003, while the settled build order and dependent records use TASK-VER-TTL-003. The filer must confirm the live filed identity before modifying the key. Do not silently change the identifier, create a duplicate, or assume which spelling the live record uses.
    
    task_id: VER-TTL-003
    task_name: "Host-Move Request Controller"
    standard: TASK-STANDARD-v1
    task_class: live_service
    lane: PLATFORM
    component: "Verification registry host-move request and invalidation controller"
    priority: P0
    target_host: "BLOCKED_SOURCE — production registry host/service identity, sole remaining source blocker, do not substitute"
    scoreboard_tier: P0_SCOREBOARD
    estimated_size: 7h
    size_band: L
    status: NOT COMPLETE
    design_gate_status: CLOSED
    build_order_position: 6
    current_state_evidence: false
    
    lineage:
      description: "Host-move request controller in the TTL suite; consumes VER-TTL-001's canonical registry to determine affected entries and control the move request; it does not execute the move."
      executor_boundary: "VER-TTL-003 is the request controller; VER-TTL-005 is the separate signed mutation/cutover executor; VER-TTL-003 must not consume VER-TTL-005 as its registry source."
      consumers:
        - TASK-VER-TTL-005
      source_provenance:
        board_source:
          repository: surendra2304/FRIDAY-Universe
          file: docs/collaboration/WORK_BOARD.yaml
          pinned_revision: "main @ 0d3e7a4e4"
          qualification: "Source reference only, never current-state evidence."
    
    canonical_claim: >
      When an authorized host-move request identifies a registry entry, its old
      host and its proposed new host, VER-TTL-003 must read the affected entries
      from VER-TTL-001, determine which evidence is pinned to the old host,
      produce the affected-entry manifest and a complete request package for
      VER-TTL-005, and ensure old-host proof does not count for the new host at
      read time until a fresh probe passes on the new host — without itself
      mutating registry host values or executing the cutover.
    
    problem_statement: >
      Verification evidence is host-bound. A probe that passed on one host does
      not prove that the same service behaves correctly on another host. The
      registry composite identity is pinned to (target_host, probe_hash,
      expected_fixture_or_endpoint). A host move therefore changes the
      environment against which existing verification was established. Existing
      proof must not be carried across hosts, even if entries are VERIFIED_CURRENT,
      their read-only flag is true, or their due date has not passed. The suite
      separates request control from actual mutation: VER-TTL-003 consumes
      VER-TTL-001's canonical registry, determines affected entries, controls
      the move request and produces the package; VER-TTL-005 receives the signed
      mutation request and executes the actual host cutover after VER-TTL-003
      PASS. This separation prevents the request controller from silently
      mutating registry host values or bypassing signed authorization. A
      host-move request must therefore carry enough information to identify the
      requested entry and the old/new host relationship.
    
    NORMALIZATION 5 — TASK-VER-TTL-003 (part 2: scope and acceptance criteria AC-001 through AC-003)
    
    scope:
      registry_consumption: >
        VER-TTL-003 consumes VER-TTL-001's Git YAML registry and CLI as its
        canonical source. It must not maintain a shadow registry; reconstruct
        proof status from board records; use VER-TTL-005 as its registry source;
        infer currentness from historical task status; or treat the pinned board
        source as current-state evidence. Affected entries are identified from
        the registry's composite identity (target_host, probe_hash,
        expected_fixture_or_endpoint).
      host_move_request_intake_and_control: >
        The controller processes a request that identifies the registry entry
        or affected entry set, the old host, and the proposed new host. The
        request must be complete enough to compare the old host and proposed
        destination against the canonical registry. The controller must read
        the affected entries from VER-TTL-001; identify which evidence is pinned
        to the old host; produce the affected-entry manifest; preserve each
        entry's probe hash and expected fixture/endpoint identity; record the
        requested old/new host relationship; produce a request package for the
        separate signed cutover executor. The signed request's final
        authorization and mutation validation belong to VER-TTL-005;
        VER-TTL-003 must not pre-authorize the mutation.
      read_time_invalidation: >
        A host move invalidates affected verification for the new host at read
        time until a fresh probe passes on the new host. The controller must
        ensure verification evidence pinned to the old host is not transferred
        to the new host; an entry that is otherwise VERIFIED_CURRENT,
        read_only_verified == true and before next_due still does not count as
        verified for the new host when its evidence is bound to the old host;
        the registry's composite identity remains authoritative; a fresh probe
        on the new host is required before the entry can count for that
        destination. The normal registry predicate remains
        status == VERIFIED_CURRENT ∧ read_only_verified == true ∧ now ≤ next_due;
        the host binding is also enforced — an entry whose target_host proof
        identity does not match the new host cannot be counted as proof for that
        new host. After the signed cutover, VER-TTL-005 performs the registry
        mutation and invalidates stored currentness until fresh new-host probing
        passes.
      handoff_to_ver_ttl_005: >
        VER-TTL-003 prepares and controls the request package required by
        VER-TTL-005. The package must carry entry identity, old host, new host,
        affected-entry manifest derived from the registry, the probe hash and
        expected fixture/endpoint identity for each affected entry, and the
        information needed for the separate signed cutover authorization.
        VER-TTL-005 remains the sole signed mutation/cutover executor; it must
        validate the signed request and perform the mutation. VER-TTL-005
        depends on VER-TTL-003 PASS; this dependency is not reversible —
        VER-TTL-003 must not call or consume VER-TTL-005 as a registry source.
      explicitly_out_of_scope:
        - "Executing host moves or changing registry target_host values."
        - "Signing requests or replacing VER-TTL-005's signature-validation responsibility."
        - "Mutating the registry's current verification state as a substitute for the cutover executor."
        - "Running probes on the new host."
        - "Renewing evidence or changing proof dates."
        - "Changing fixture_hash, proof_class, probe_hash or read_only_verified."
        - "Treating an old-host probe as valid on the new host."
        - "Using VER-TTL-005 as an input registry or source of truth."
    
    acceptance_criteria:
      - id: AC-001
        title: "Controller consumes the canonical registry directly"
        given: "VER-TTL-001 is deployed and contains the canonical Git YAML verification registry."
        when: "VER-TTL-003 processes a host-move request."
        then: "It reads the affected verification entries from VER-TTL-001 and uses their registered composite identities."
        measurable_assertions:
          - "Affected entries are derived from the canonical registry."
          - "The controller uses (target_host, probe_hash, expected_fixture_or_endpoint) to identify proof scope."
          - "The controller does not use a shadow registry or board status as its evidence source."
          - "VER-TTL-005 is not read as a source of registry truth."
        evidence: "Registry read receipt, affected-entry calculation, composite identity values, controller request result."
        failure_condition: "The controller uses a separate registry, infers currentness from the board, or consumes VER-TTL-005 as its source."
      - id: AC-002
        title: "Host-move request identifies old host, new host and affected entry set"
        given: "A host-move request is submitted."
        when: "The controller validates and processes the request against the canonical registry."
        then: "It records the entry identity, old host, proposed new host and the affected verification entries."
        measurable_assertions:
          - "The request identifies an entry or explicit affected set."
          - "The old host is recorded."
          - "The proposed new host is recorded."
          - "Every affected registry entry is identified from the registry's pinned identity."
          - "Each affected entry retains its probe hash and expected fixture/endpoint reference."
          - "The controller reports any requested identity that does not match the registry rather than silently substituting it."
        evidence: "Submitted request, request validation result, registry-derived affected-entry manifest and resulting request record."
        failure_condition: "The request omits an essential host/entry value, affected entries are incomplete, or identities are guessed or substituted."
      - id: AC-003
        title: "Old-host proof is invalidated for the new host at read time"
        given: "A host-move request is accepted for an entry or affected entry set."
        when: "The controller evaluates those entries for currentness against the proposed new host."
        then: "Verification evidence pinned to the old host does not count for the new host until a fresh probe passes on the new host."
        measurable_assertions:
          - "An old-host entry cannot count as proof for the new host."
          - "This remains true even if the entry's stored status is VERIFIED_CURRENT, read_only_verified == true, and now ≤ next_due."
          - "The controller preserves the original old-host identity rather than relabelling it as a new-host pass."
          - "New-host countability requires an entry bound to the new host and fresh successful probe evidence."
        evidence: "Before/after host binding, read-time count evaluation for the proposed destination and proof identity."
        failure_condition: "An old-host entry counts as current on the new host without a fresh new-host probe, or the controller relabels old-host proof as new-host proof."
    
    NORMALIZATION 6 — TASK-VER-TTL-003 (part 3: remaining acceptance criteria and dependencies)
    
    acceptance_criteria:
      - id: AC-004
        title: "Request package is handed to the separate signed cutover executor"
        given: "The host-move request is complete and the controller has identified the affected entries."
        when: "VER-TTL-003 finishes request control."
        then: "It provides a complete request package for VER-TTL-005 without performing the signed mutation itself."
        measurable_assertions:
          - "The package contains the entry/affected set, old host, new host and per-entry identity data."
          - "The package preserves the registry-derived evidence scope."
          - "VER-TTL-003 does not mutate registry host values."
          - "VER-TTL-003 does not perform the actual signed cutover."
          - "The downstream handoff is explicitly to VER-TTL-005, which depends on VER-TTL-003 PASS."
        evidence: "Controlled request receipt, package read-back, registry before/after comparison and handoff evidence."
        failure_condition: "The controller changes a registry host itself, performs cutover, omits affected entries, or claims the cutover as its own work."
      - id: AC-005
        title: "New-host verification is required after cutover"
        given: "VER-TTL-005 has completed the signed host cutover using the request package from VER-TTL-003."
        when: "The registry is evaluated for the new host."
        then: "The affected entries cannot count as current until fresh probes pass on that host."
        measurable_assertions:
          - "The old-host evidence remains non-countable for the new host."
          - "A fresh new-host probe is required."
          - "The fresh probe must use the registered new-host identity and expected fixture/endpoint."
          - "Only a passing, read-only-verified result under the registry predicate can count."
          - "VER-TTL-003 does not mark the entries current or write read_only_verified."
        evidence: "Cutover handoff, registry host read-back from VER-TTL-005, fresh new-host probe reference, post-probe count evaluation."
        failure_condition: "Old-host evidence is reused, the new host is counted before a fresh probe, or VER-TTL-003 writes a currentness or read-only value."
      - id: AC-006
        title: "Request-controller proof preserves service and registry boundaries"
        given: "A controlled host-move request is exercised against the deployed controller."
        when: "The controller prepares the request and computes affected verification entries."
        then: "It changes no registry host values and leaves actual signed mutation to VER-TTL-005."
        measurable_assertions:
          - "The canonical registry is read through VER-TTL-001."
          - "The request/impact result is recorded."
          - "Registry host values are unchanged by VER-TTL-003."
          - "No probe status, proof date, fixture hash, proof class or read-only flag is changed by VER-TTL-003."
          - "The handoff is available to VER-TTL-005 only after VER-TTL-003's own acceptance criteria pass."
        evidence: "Registry snapshots before and after, controlled request receipt, field-level mutation comparison and handoff record."
        failure_condition: "VER-TTL-003 writes registry state, changes proof metadata, performs cutover, or fails to preserve the controller/executor boundary."
    
    dependencies:
      direct_prerequisite:
        - task_id: TASK-PRB-001
          lane: PLATFORM
          component: "Shared probe runner"
          resource: "probes/lib/probe-runner.sh"
          required_state: "Merged and deployed."
        - task_id: TASK-VER-TTL-001
          lane: PLATFORM
          component: "Git YAML registry and CLI"
          required_state: "PASS, merged and deployed — this is VER-TTL-003's canonical registry source."
        - task_id: TASK-VER-TTL-000
          lane: PLATFORM
          component: "One-time bootstrap"
          required_state: "PASS, initial registry records established."
        - task_id: TASK-VER-TTL-002
          lane: PLATFORM
          component: "Scheduler and result-state enforcement"
          required_state: "PASS and enforcing currentness/demotion."
        - task_id: TASK-VER-TTL-004
          lane: PLATFORM
          component: "Regression-issue creator"
          required_state: "PASS before VER-TTL-003 begins, preserving the suite order."
      downstream_consumers:
        - task_id: TASK-VER-TTL-005
          lane: PLATFORM
          component: "Signed cutover executor"
          required_state: "Requires VER-TTL-003 PASS before signed mutation/cutover work; consumes the request package and performs the signed mutation."
      consumer_claim_gate: "VER-TTL-005 requires VER-TTL-003 PASS before signed mutation/cutover work."
    
    build_order:
      - TASK-PRB-001
      - TASK-VER-TTL-001
      - TASK-VER-TTL-000
      - TASK-VER-TTL-002
      - TASK-VER-TTL-004
      - TASK-VER-TTL-003
      - TASK-VER-TTL-005
    
    The request-controller integration boundary is preserved in lineage.dependency_boundary, not as an extra dependencies child:
    
    lineage:
      dependency_boundary: "The request controller's integration is independent of the signed mutation executor: it must be proven without executing a real cutover."
    
    NORMALIZATION 7 — TASK-VER-TTL-003 (part 4: proof, evidence, blocker, sizing and completion)
    
    proof_route:
      proof_route_id: PR-VER-TTL-003-LIVE-01
      proof_mode: CONTROLLED_REPLAY
      target_server: "BLOCKED_SOURCE — production registry host/service identity"
      target_service: "Deployed host-move request controller consuming the production VER-TTL-001 registry"
      target_environment: "Production controller and registry, using a controlled host-move request that is not executed as a cutover"
      entrypoint: "The actual deployed request-controller intake/control operation, using the deployed interface discovered at execution time"
      trigger: "A controlled replay of a host-move request naming the entry/affected set, old host and proposed new host"
      input_fixture: "Canonical registry snapshot/entries from VER-TTL-001 and the controlled host-move request"
      expected_observable_result: >
        The controller derives the affected set from the actual registry; it
        preserves each entry's composite identity; it marks old-host proof
        non-countable for the proposed new host at read time; it produces a
        request package for VER-TTL-005; it performs no host mutation and
        changes no registry proof fields.
      verification_method: >
        Read the affected entries from VER-TTL-001; submit the controlled
        request through the deployed controller; compare the controller's
        affected-entry manifest with the registry's composite identities;
        evaluate old-host entries against the proposed new host and verify
        they do not count; inspect the request package; compare registry
        state before and after to prove there was no host/proof-field mutation;
        verify that the request package is available to VER-TTL-005 and that
        the controller did not call or consume VER-TTL-005 as a source.
      evidence_destination: "Production task evidence pack, request-controller receipt and registry read-back"
      safety_constraints: "Controlled request only; no actual host move; no signed mutation execution; no registry host update; no probe-status or proof-field change"
      cleanup_procedure: "Withdraw/close the controlled request through the controller's supported operation after capture, preserving the registry's prior state"
    
    evidence:
      required_five_piece_contract:
        merged_commit_sha:
          requirement: "Actual merged commit for the request controller and read-time invalidation behavior."
          reference: REQUIRED
          timestamp: REQUIRED
          result: REQUIRED
        ci_run_url:
          requirement: "Real CI run URL tied to the merged commit and controller checks."
          reference: REQUIRED
          timestamp: REQUIRED
          result: REQUIRED
        deploy_proof:
          requirement: "Deployed controller revision and actual production registry identity."
          reference: REQUIRED
          timestamp: REQUIRED
          result: REQUIRED
        live_behavioral_probe:
          requirement: "Controlled replay receipt, affected-entry manifest, destination count evaluation, unchanged registry read-back and request package."
          reference: REQUIRED
          timestamp: REQUIRED
          result: REQUIRED
        independent_verdict:
          requirement: "Non-author reviewer verifies registry consumption, read-time invalidation and separation from the cutover executor."
          verifier_must_be_non_author: true
          reference: REQUIRED
          timestamp: REQUIRED
          result: REQUIRED
      merge_or_local_test_alone_sufficient: false
      evidence_limit: "A local mock request package is not sufficient proof."
    
    blocked_source_register:
      - blocker_id: VER-TTL-003-BS-001
        category: PRODUCTION_REGISTRY_HOST_SERVICE_IDENTITY
        status: BLOCKED_SOURCE
        resolution: "Retrieve the exact production registry host and deployed service identity from the live host/deployment record and bind it to the TASK-STANDARD-v1 target-host enum."
        additional_source_note: "The pinned board is not a substitute for the production registry; VER-TTL-003 must consume the deployed VER-TTL-001 registry."
    
    sizing_breakdown:
      items:
        - work_item: "Registry integration and composite-identity-based affected-entry discovery"
          estimate: 1.5h
        - work_item: "Host-move request intake, completeness and old/new host validation"
          estimate: 1.25h
        - work_item: "Read-time old-host evidence invalidation for the proposed destination"
          estimate: 1.5h
        - work_item: "Request-package construction and VER-TTL-005 handoff boundary"
          estimate: 1.0h
        - work_item: "Controlled production replay, registry non-mutation checks and evidence"
          estimate: 1.75h
      total_hours: 7.0h
      excluded_work: "No time is allocated to actual host mutation, signature execution, registry host updates, or fresh probing on the new host."
    
    completion_decision: >
      NOT COMPLETE AT FILING. VER-TTL-003 is complete only when: it consumes
      VER-TTL-001's production registry as its sole registry source; the request
      identifies the affected entry/set, old host and new host; the controller
      derives the affected-entry manifest from the registry's composite
      identities; old-host proof is non-countable for the new host at read time
      until fresh new-host probing passes; a complete request package is handed
      to VER-TTL-005; VER-TTL-003 itself does not mutate registry host values,
      execute the signed cutover, or change proof fields; the controlled
      production replay and registry non-mutation checks pass; all five evidence
      pieces and a non-author verdict are present. The confirmation gate is
      closed, but implementation and production proof are incomplete;
      VER-TTL-005 depends on VER-TTL-003 PASS.
    
    gaps: "NOT OBTAINED — the recovered VER-TTL-003 RECORD 4 text contains no separate GAPS section. No additional GAPS wording is reconstructed."
    
    The following exact block completes the normalized 003 entry. It is also repeated in the 004 and 005 entries, unchanged.
    
    gate_adopted_validation_rules:
      rejected_entry_status: STALE_UNVERIFIED
      rejected_entry_status_applies: "Every rejected registry entry, everywhere."
      deterministic_reject_reason:
        MISSING_REQUIRED_FIELD: "A required evidence field is missing."
        MALFORMED_REQUIRED_FIELD: "A required evidence field is malformed or fails its declared value constraint."
        FIXTURE_UNREADABLE_OR_HASH_MISMATCH: "The required fixture file is unavailable, unreadable, or its SHA-256 does not match the evidence pack."
        INVALID_SIGNATURE: "The required evidence-pack signature is missing or does not validate."
        SIGNER_NOT_INDEPENDENT: "The evidence-pack signer and probe author are the same person or agent."
      reject_reason_precedence:
        - MISSING_REQUIRED_FIELD
        - MALFORMED_REQUIRED_FIELD
        - FIXTURE_UNREADABLE_OR_HASH_MISMATCH
        - INVALID_SIGNATURE
        - SIGNER_NOT_INDEPENDENT
      one_reject_reason_per_rejected_pack: true
      pack_signer_independence:
        required: true
        rule: "The evidence-pack signer must be a different person or agent from the probe author."
        validation_timing: "Before pack acceptance."
        same_signer_rejection_reason: SIGNER_NOT_INDEPENDENT
      fixture_validation_rejection:
        response: "REJECTED: INVALID_FIXTURE_HASH"
        registry_entry_status: STALE_UNVERIFIED
    
    NORMALIZATION 8 — Complete normalized YAML: TASK-VER-TTL-004 (part 1: identity, lineage, claim, problem and scope)
    
    task_id: TASK-VER-TTL-004
    task_name: "Regression Issue Creation and Restoration Closure"
    standard: TASK-STANDARD-v1
    task_class: live_service
    lane: PLATFORM
    component: "Verification regression-issue lifecycle and demotion-event consumer"
    priority: P0
    target_host: "BLOCKED_SOURCE — production registry host/service identity, sole remaining source blocker, do not substitute"
    scoreboard_tier: P0_SCOREBOARD
    estimated_size: 8h
    size_band: L
    status: NOT COMPLETE
    design_gate_status: OPEN
    build_order_position: 5
    current_state_evidence: false
    
    lineage:
      description: "VER-TTL-004 is the regression-issue creator in the production verification TTL suite. It consumes the committed demotion and immutable audit evidence produced by VER-TTL-002 through the canonical Git YAML registry and mutation/read interface provided by VER-TTL-001."
      ownership_split: >
        VER-TTL-002 retains sole ownership of scheduled probe orchestration,
        runner-result enforcement, CONTRACT_FAIL enforcement, demotion,
        read_only_verified updates and immutable audit-entry creation.
        VER-TTL-004 owns the downstream regression-issue lifecycle: one issue
        for each qualifying demotion event, idempotent creation, evidence
        linkage and issue closure after verified restoration.
      prohibited_ownership_transfer: >
        VER-TTL-002 must create zero regression issues. VER-TTL-004 must not
        duplicate probe execution, make probe-result decisions independently,
        or change registry status on its own authority.
      consumers:
        - TASK-VER-TTL-003
        - TASK-VER-TTL-005
      source_provenance:
        board_source:
          repository: surendra2304/FRIDAY-Universe
          file: docs/collaboration/WORK_BOARD.yaml
          pinned_revision: "main @ 0d3e7a4e4"
          qualification: "Source reference only, never current-state evidence."
    
    canonical_claim: >
      When VER-TTL-002 commits a qualifying demotion event through VER-TTL-001,
      VER-TTL-004 must create exactly one regression issue for that event,
      link the issue to the immutable audit evidence and failing assertions,
      suppress duplicate creation on retries, and close the issue only after
      the same verification entry is demonstrably restored to valid current
      status, without creating issues for BLOCKED outcomes, duplicating
      VER-TTL-002's enforcement responsibilities or altering the canonical
      registry independently.
    
    problem_statement: >
      The scheduler and enforcement controller can correctly demote an entry
      and record the reason, but the operational failure still needs a traceable
      issue that can be assigned and followed until restoration.
    
      The responsibility is deliberately split:
    
      - The shared runner detects probe behaviour and state mutation.
      - VER-TTL-002 interprets the outcome, enforces the state transition and
        commits the immutable audit event through VER-TTL-001.
      - VER-TTL-004 consumes that committed event and manages its corresponding
        regression issue.
      - VER-TTL-001 remains the canonical registry and supported mutation
        interface.
    
      Without a dedicated issue creator, a qualifying demotion can remain only
      in registry audit history without a corresponding regression-work item.
      Conversely, retries or duplicate event deliveries can create multiple
      issues for one failure unless the event-to-issue relationship is
      idempotent.
    
      The issue must retain enough evidence for an independent reviewer to
      trace the failure back to the exact verification entry, probe version,
      outcome, failing assertions, before/after state and immutable audit
      reference.
    
      An issue must not be closed merely because a later status field says
      VERIFIED_CURRENT. Restoration must satisfy the suite's actual signed-proof,
      identity and read-time currentness requirements.
    
    scope:
      demotion_event_consumption: >
        Consume committed VER-TTL-002 enforcement and audit evidence through
        VER-TTL-001. Do not use an independent or competing registry.
    
        The qualifying event must identify:
          - The affected verification entry.
          - The applicable probe_hash.
          - The actual outcome.
          - The failing assertions.
          - The before state.
          - The after state.
          - The immutable audit_reference.
    
        The evidence must demonstrate the actual enforcement result, not merely
        a probe assertion or an uncommitted notification.
      qualifying_event_rule: >
        Create a regression issue only for a qualifying demotion:
    
        - The recorded before state is VERIFIED_CURRENT.
        - VER-TTL-002 records the demotion to STALE_UNVERIFIED.
        - The actual outcome is FAIL or CONTRACT_FAIL.
        - The immutable event and audit evidence are available through
          VER-TTL-001.
        - The event has not already been associated with an issue.
    
        For CONTRACT_FAIL, preserve the runner's exit-code-3 classification.
        A behaviorally passing probe that produces a prohibited state mutation
        is not a normal PASS.
    
        A BLOCKED outcome is not a demotion. It creates no regression issue.
    
        An event that does not satisfy the qualifying-event rule must not be
        converted into an issue simply because its entry is missing, expired,
        rejected or unavailable.
      exactly_one_issue_and_idempotency: >
        The issue identity must be associated with the immutable audit_reference
        for its qualifying demotion event.
    
        The creator must:
          1. Check whether an issue is already associated with that event.
          2. Create an issue only when no issue exists.
          3. Persist or otherwise durably establish the event-to-issue association.
          4. Return the existing issue association on repeated delivery.
          5. Prevent concurrent workers from creating two issues for the same event.
          6. Recover safely when issue creation succeeds but the acknowledgement
             is lost.
    
        The idempotency boundary is the demotion event, not merely the task or
        verification-entry ID. A later distinct qualifying demotion event for
        the same entry requires its own issue.
    
        No duplicate may be created by replaying an event, retrying an operation,
        restarting the consumer or processing the same event concurrently.
    
    NORMALIZATION 9 — TASK-VER-TTL-004 (part 2: scope continuation and dependencies)
    
    scope:
      required_issue_contents_and_evidence_linkage: >
        Every created issue must contain or link to all of the following:
    
        | Required content | Source |
        |---|---|
        | Verification entry identity | VER-TTL-002 event and registry |
        | probe_hash | Immutable event and registry |
        | Outcome | Actual runner/enforcement result |
        | Failing assertions | VER-TTL-002 audit evidence |
        | Before state | Immutable event |
        | After state | Immutable event |
        | audit_reference | VER-TTL-001 immutable registry audit |
        | Related evidence | Runner result, enforcement evidence and relevant signed proof references |
    
        For a rejected verification entry, the status displayed across
        registry-facing and issue-facing surfaces must be STALE_UNVERIFIED.
        Its reject_reason must come from the one deterministic suite-wide
        reject-reason list. VER-TTL-004 must not invent local reason strings
        or introduce a separate rejection vocabulary.
    
        The issue must preserve the original evidence linkage. It must not
        rewrite an immutable audit event to make its description easier to read.
      restoration_and_issue_closure: >
        VER-TTL-004 may close an issue only after restoration is independently
        established from the canonical registry state.
    
        Restoration requires:
          - The same verification entry.
          - The same pinned composite identity
            (target_host, probe_hash, expected_fixture_or_endpoint), unless a
            properly approved new probe version has been independently verified.
          - Registry state VERIFIED_CURRENT.
          - read_only_verified == true, written exclusively by VER-TTL-002
            from the shared runner's pre/post fingerprint comparison.
          - now ≤ next_due.
          - Valid independent sign-off for the current probe hash.
          - proof_date derived from the signed verifier/CI artifact timestamp.
    
        The exact read-time count rule is:
    
        status == VERIFIED_CURRENT AND read_only_verified == true AND now ≤ next_due
    
        A closure attempt must fail when any condition is false.
    
        For STR-094, if VER-TTL-002 is not live by the first due date
        (re-probe date + 7 days), the entry lapses to STALE_UNVERIFIED at
        read time. There is no grace period, and the corresponding regression
        issue must not be closed on the basis of an expired proof.
    
        Closure must preserve the issue's history and its original audit
        reference. It must not delete or rewrite the original demotion evidence.
      ownership_and_prohibited_actions: >
        VER-TTL-004 is the sole regression-issue creator for the suite.
    
        It must not:
          - Allow VER-TTL-002 to create or manage regression issues.
          - Create issues for BLOCKED results.
          - Create an issue without a qualifying committed demotion event.
          - Set or promote read_only_verified = true.
          - Perform probe execution or independently reinterpret runner results.
          - Directly edit the canonical Git YAML registry.
          - Treat an issue closure as proof of registry restoration.
          - Modify the global reject_reason list.
    
        VER-TTL-001 is the registry mutation authority. VER-TTL-002 is the
        enforcement authority. VER-TTL-004 is the issue-lifecycle authority.
      tombstone_and_fixture_safeguards: >
        VYR-034 is a non-probe tombstone and is excluded from probing and
        regression-issue generation.
    
        For every active entry with a declared fixture, fixture_hash must be
        the SHA-256 of that entry's committed fixture and must never be null.
        VER-TTL-004 must preserve the existing hash and evidence references;
        it must not replace or fabricate them.
    
    dependencies:
      direct_prerequisite:
        - task_id: TASK-PRB-001
          lane: PLATFORM
          component: "Shared probe runner"
          resource: "probes/lib/probe-runner.sh"
          required_state: "PASS, merged and deployed"
        - task_id: TASK-VER-TTL-001
          lane: PLATFORM
          component: "Canonical Git YAML registry and CLI"
          required_state: "PASS, merged and deployed, including field ACLs"
        - task_id: TASK-VER-TTL-000
          lane: PLATFORM
          component: "One-time registry bootstrap"
          required_state: "PASS; all six entries evaluated and initial state recorded"
        - task_id: TASK-VER-TTL-002
          lane: PLATFORM
          component: "Scheduled probe orchestration and result-state enforcement"
          required_state: "PASS, merged and deployed; committed demotion/audit evidence consumable through VER-TTL-001"
      downstream_consumers:
        - task_id: TASK-VER-TTL-003
          lane: PLATFORM
          component: "Host-move request controller"
          required_state: "Requires VER-TTL-004 PASS."
        - task_id: TASK-VER-TTL-005
          lane: PLATFORM
          component: "Signed cutover executor"
          required_state: "Requires VER-TTL-004 PASS and follows VER-TTL-003 PASS."
      consumer_claim_gate: "TASK-VER-TTL-003 — PLATFORM / host-move request controller — requires VER-TTL-004 PASS. TASK-VER-TTL-005 follows VER-TTL-003 PASS."
    
    lineage:
      dependency_boundary: "VER-TTL-002 produces the qualifying demotion and immutable audit evidence. VER-TTL-004 consumes it through VER-TTL-001. VER-TTL-004 does not implement or duplicate VER-TTL-002's runner, scheduler, demotion or audit authority."
    
    build_order:
      - TASK-PRB-001
      - TASK-VER-TTL-001
      - TASK-VER-TTL-000
      - TASK-VER-TTL-002
      - TASK-VER-TTL-004
      - TASK-VER-TTL-003
      - TASK-VER-TTL-005
    
    No prerequisite_detail is present in the 004 dependency rows; it is deliberately omitted rather than filled with inferred wording.
    
    NORMALIZATION 10 — TASK-VER-TTL-004 (part 3: AC-001 through AC-003)
    
    acceptance_criteria:
      - id: AC-001
        title: "Committed demotion evidence is consumed correctly"
        given: "VER-TTL-002 has processed an actual probe outcome and committed its enforcement/audit evidence through VER-TTL-001."
        when: "VER-TTL-004 receives or discovers that event."
        then: "It must consume the committed evidence and establish the event's identity and qualifying outcome before creating an issue."
        measurable_assertions:
          - "The registry and immutable audit evidence can be read back through VER-TTL-001."
          - "The event identifies the entry, probe_hash, outcome, failing assertions, before state, after state and audit_reference."
          - "A qualifying event represents VERIFIED_CURRENT → STALE_UNVERIFIED."
          - "No issue is created from an uncommitted, incomplete or unresolvable event."
        evidence: "Registry read receipt, immutable audit entry, event payload, consumer receipt and event-to-issue correlation record."
        failure_condition: "An issue is created without committed demotion evidence, or the required event fields cannot be established."
      - id: AC-002
        title: "Exactly one issue is created for each qualifying demotion"
        given: "A qualifying FAIL or CONTRACT_FAIL demotion event with no existing associated issue."
        when: "VER-TTL-004 processes that event."
        then: "It creates exactly one regression issue associated with that immutable event."
        measurable_assertions:
          - "One unique event-to-issue association exists."
          - "The issue references the exact audit_reference."
          - "Repeated event delivery does not create another issue."
          - "A new, distinct qualifying demotion event receives its own issue, even if it affects the same verification entry."
          - "No issue is created for a non-qualifying state change."
        evidence: "Issue-system read-back, event reference, issue identity, creation receipt and duplicate-delivery test results."
        failure_condition: "A qualifying event has zero issues, more than one issue, or an issue associated with the wrong event."
      - id: AC-003
        title: "Idempotency survives retries and concurrent processing"
        given: "A qualifying event is being processed and the consumer may retry, restart or receive duplicate deliveries."
        when: "The same audit_reference is processed again, including after an uncertain creation acknowledgement."
        then: "VER-TTL-004 must find and reuse the existing issue association rather than create another issue."
        measurable_assertions:
          - "The same immutable event reference resolves to the same issue."
          - "Concurrent processing cannot produce duplicate issue creation."
          - "A successful create followed by a lost acknowledgement is recoverable without creating another issue."
          - "The event-to-issue association survives consumer restart."
          - "Idempotency is keyed to the event, not just the entry or task ID."
        evidence: "Duplicate-delivery receipts, concurrent-processing results, restart/retry results and durable association read-back."
        failure_condition: "A retry or concurrent delivery produces a second issue for the same event, or the original association cannot be recovered."
    
    NORMALIZATION 11 — TASK-VER-TTL-004 (part 4: AC-004 through AC-007)
    
    acceptance_criteria:
      - id: AC-004
        title: "Issue content and evidence linkage are complete"
        given: "A qualifying demotion event with immutable audit evidence."
        when: "VER-TTL-004 creates its regression issue."
        then: "The issue contains the required event details and links to the originating evidence."
        measurable_assertions:
          - "Entry identity is present."
          - "probe_hash is present and matches the event."
          - "Outcome is preserved as FAIL or CONTRACT_FAIL without reclassification."
          - "Failing assertions are preserved."
          - "Before and after states are accurately represented."
          - "The immutable audit_reference is present."
          - "Runner and enforcement evidence can be followed to their source."
          - "Any reject_reason comes from the single authoritative deterministic list."
        evidence: "Created issue read-back, linked registry audit entry, runner result, failing-assertion evidence and issue-to-event reconciliation."
        failure_condition: "Any required issue content or evidence link is missing, altered, incorrectly associated or fabricated."
      - id: AC-005
        title: "BLOCKED and non-qualifying events create no issue"
        given: "A due probe returns BLOCKED, or VER-TTL-004 receives an event that does not represent a qualifying demotion."
        when: "VER-TTL-004 evaluates the event."
        then: "It must not create a regression issue."
        measurable_assertions:
          - "A BLOCKED result remains distinct from FAIL and CONTRACT_FAIL."
          - "BLOCKED creates no demotion event and no issue."
          - "An entry that was not demoted from VERIFIED_CURRENT to STALE_UNVERIFIED does not qualify."
          - "Replaying an invalid or non-qualifying event cannot create an issue."
          - "VER-TTL-002 creates zero regression issues."
          - "VYR-034 remains excluded from probing and issue creation."
        evidence: "Controlled runner outcomes, before/after registry read-back, audit-event inventory, issue-system query and VYR-034 exclusion result."
        failure_condition: "A BLOCKED or non-qualifying event creates an issue, or VER-TTL-002 creates or manages regression issues."
      - id: AC-006
        title: "Issue closes only after independently verified restoration"
        given: "A regression issue remains open for an earlier qualifying demotion event."
        when: "The affected verification entry is restored and VER-TTL-004 evaluates the canonical registry state."
        then: "VER-TTL-004 closes the issue only if the exact read-time currentness predicate and the applicable signed-proof requirements pass."
        measurable_assertions:
          - "Registry status is VERIFIED_CURRENT."
          - "read_only_verified == true is supported by the VER-TTL-002 runner pre/post fingerprint comparison."
          - "now ≤ next_due."
          - "The current (target_host, probe_hash, expected_fixture_or_endpoint) identity is verified."
          - "The independent sign-off applies to the current probe_hash."
          - "proof_date matches the signed verifier/CI artifact timestamp."
          - "A changed probe hash without fresh independent sign-off cannot restore the entry."
          - "STR-094 receives no grace after its first due date."
          - "Issue closure is recorded without modifying or deleting the original demotion audit event."
        evidence: "VER-TTL-001 registry read-back, VER-TTL-002 enforcement receipt, fingerprint comparison, current signed verifier evidence, issue closure receipt and before/after issue history."
        failure_condition: "The issue closes while any currentness or signed-proof condition is false, or closure destroys the original audit/evidence history."
      - id: AC-007
        title: "Exclusive authority and deterministic rejection behaviour are preserved"
        given: "VER-TTL-002 produces enforcement events and the suite handles rejected or failed verification entries."
        when: "The registry, issue creator and downstream consumers process those outcomes."
        then: "All surfaces must consistently use STALE_UNVERIFIED for rejected entries and use the single deterministic suite-wide reject_reason list, while preserving the established task ownership boundaries."
        measurable_assertions:
          - "STALE_UNVERIFIED is used consistently; no separate REJECTED state is introduced."
          - "No task-local or issue-local alternative reject_reason vocabulary is created."
          - "VER-TTL-002 remains the sole enforcement and demotion owner."
          - "VER-TTL-004 remains the sole regression-issue creator."
          - "VER-TTL-001 remains the canonical registry interface."
          - "No actor other than VER-TTL-002 writes read_only_verified = true."
          - "Issue closure does not independently promote an entry."
        evidence: "Cross-component status/reason read-back, permitted/denied writer tests, VER-TTL-002 issue-creation count, VER-TTL-004 issue-creation receipts and registry audit history."
        failure_condition: "A rejected entry receives a different status label or locally invented reason, authority is duplicated, or a non-VER-TTL-002 writer sets read_only_verified = true."
    
    NORMALIZATION 12 — TASK-VER-TTL-004 (part 5: dependencies and live proof route)
    
    dependencies:
      direct_prerequisite:
        - task_id: TASK-PRB-001
          lane: PLATFORM
          component: "Shared probe runner"
          resource: "probes/lib/probe-runner.sh"
          required_state: "PASS, merged and deployed"
        - task_id: TASK-VER-TTL-001
          lane: PLATFORM
          component: "Canonical Git YAML registry and CLI"
          required_state: "PASS, merged and deployed, including field ACLs"
        - task_id: TASK-VER-TTL-000
          lane: PLATFORM
          component: "One-time registry bootstrap"
          required_state: "PASS; all six entries evaluated and initial state recorded"
        - task_id: TASK-VER-TTL-002
          lane: PLATFORM
          component: "Scheduled probe orchestration and result-state enforcement"
          required_state: "PASS, merged and deployed; committed demotion/audit evidence consumable through VER-TTL-001"
      downstream_consumers:
        - task_id: TASK-VER-TTL-003
          lane: PLATFORM
          component: "Host-move request controller"
          required_state: "Requires VER-TTL-004 PASS."
        - task_id: TASK-VER-TTL-005
          lane: PLATFORM
          component: "Signed cutover executor"
          required_state: "Follows VER-TTL-003 PASS."
      consumer_claim_gate: "TASK-VER-TTL-003 — PLATFORM / host-move request controller — requires VER-TTL-004 PASS. TASK-VER-TTL-005 follows VER-TTL-003 PASS."
    
    lineage:
      dependency_boundary: "VER-TTL-002 produces the qualifying demotion and immutable audit evidence. VER-TTL-004 consumes it through VER-TTL-001. VER-TTL-004 does not implement or duplicate VER-TTL-002's runner, scheduler, demotion or audit authority."
    
    build_order:
      - TASK-PRB-001
      - TASK-VER-TTL-001
      - TASK-VER-TTL-000
      - TASK-VER-TTL-002
      - TASK-VER-TTL-004
      - TASK-VER-TTL-003
      - TASK-VER-TTL-005
    
    proof_route:
      proof_route_id: PR-VER-TTL-004-LIVE-01
      proof_mode: PRODUCTION_LIVE
      target_server: "BLOCKED_SOURCE — production registry host/service identity"
      target_service: "Deployed VER-TTL-004 regression-issue creator consuming committed VER-TTL-002 demotion/audit evidence through VER-TTL-001."
      target_environment: Production
      entrypoint: "Actual deployed VER-TTL-004 event-consumption and issue-lifecycle entrypoint, including its supported integration with the production issue system. Exact runtime route is unrecovered; see GAPS."
      trigger: "Actual committed production demotion events for FAIL and CONTRACT_FAIL, with controlled redelivery, duplicate delivery, concurrent processing, BLOCKED and restoration cases."
      input_fixture: "Real VER-TTL-002 event and registry audit evidence, tied to the affected entry's committed fixture and fixture_hash where a fixture is declared. A fixture-bearing entry must never have a null fixture_hash."
      expected_observable_result: "Exactly one regression issue per qualifying event; complete event and evidence linkage; no duplicate issue on retry; zero issues for BLOCKED; issue closure only after independently verified restoration; no issue creation by VER-TTL-002."
      verification_method: >
        Inspect the deployed event consumer and its actual event source; trace
        a committed VER-TTL-002 demotion through VER-TTL-001 into the issue-system
        record; exercise delivery retry and concurrency; read back the immutable
        audit reference and issue correlation; test BLOCKED and non-qualifying
        outcomes; restore an entry through VER-TTL-002 and VER-TTL-001; verify
        closure against the exact count predicate and current signed evidence;
        verify VYR-034 exclusion; reconcile issue counts with unique qualifying
        audit references.
      evidence_destination: "Production issue record and issue history; canonical Git YAML registry/audit evidence; event-consumer receipts; production task evidence pack."
      safety_constraints: "No manual registry edits; no direct writes bypassing VER-TTL-001; no probe execution or outcome enforcement by VER-TTL-004; no duplicate issue creation; no issue on BLOCKED; no manual status promotion; no read_only_verified = true outside VER-TTL-002; preserve immutable audit history; do not expose credentials in issue descriptions or evidence."
      cleanup_procedure: >
        Use controlled, non-destructive production test entries where approved;
        close controlled test issues through the supported issue lifecycle;
        restore any controlled registry entry through VER-TTL-002 and VER-TTL-001;
        preserve original audit entries, issue history and correlation evidence.
        Never delete audit history or directly edit the registry to clean up a test.
    
    NORMALIZATION 13 — TASK-VER-TTL-004 (part 6: evidence, blockers, sizing and completion)
    
    evidence:
      required_five_piece_contract:
        merged_commit_sha:
          requirement: "Actual merged commit for the VER-TTL-004 implementation; include reference, timestamp and result."
          reference: REQUIRED
          timestamp: REQUIRED
          result: REQUIRED
        ci_run_url:
          requirement: "Actual CI run URL for the merged implementation and idempotency/issue-lifecycle tests; include reference, timestamp and result."
          reference: REQUIRED
          timestamp: REQUIRED
          result: REQUIRED
        deploy_proof:
          requirement: "Actual deployed VER-TTL-004 revision and resolved production service identity; include reference, timestamp and result."
          reference: REQUIRED
          timestamp: REQUIRED
          result: REQUIRED
        live_behavioral_probe:
          requirement: "Actual event-to-issue creation, duplicate-delivery suppression, BLOCKED no-issue and restoration closure evidence; include reference, timestamp and result."
          reference: REQUIRED
          timestamp: REQUIRED
          result: REQUIRED
        independent_verdict:
          requirement: "Non-author reviewer verifies the production event-to-issue lifecycle, evidence linkage and closure behaviour. The evidence-pack signer must be independent of the original probe author. Include reference, timestamp and result."
          verifier_must_be_non_author: true
          reference: REQUIRED
          timestamp: REQUIRED
          result: REQUIRED
      merge_or_local_test_alone_sufficient: false
      evidence_limit: "A local mock issue, successful API response without a persisted issue read-back, or a merge alone is not production proof."
    
    blocked_source_register:
      - blocker_id: VER-TTL-004-BS-001
        category: PRODUCTION_REGISTRY_HOST_SERVICE_IDENTITY
        status: BLOCKED_SOURCE
        resolution: "Retrieve the exact production registry host and deployed service identity from the live host/deployment record and bind it to the TASK-STANDARD-v1 target-host value. Do not substitute a host, IP address or service unit."
      - blocker_id: VER-TTL-004-BS-002
        category: REGRESSION_ISSUE_TRACKER_AND_PROJECT
        status: BLOCKED_SOURCE
        resolution: "The production issue-tracker identity, project/workspace, supported integration interface and deployed service identity are not supplied. Retrieve the actual values before implementation or live proof. Do not invent an issue-tracker name, URL, project, API endpoint or integration credential."
      - blocker_id: VER-TTL-004-BS-003
        category: DETERMINISTIC_REJECT_REASON_REGISTER
        status: BLOCKED_SOURCE
        resolution: "The governing ruling requires one deterministic suite-wide reject_reason list, but its actual members and authoritative source location are not present in the available record material. Retrieve the existing list verbatim. Do not create a replacement list, add local values or translate reasons into another vocabulary."
    
    sizing_breakdown:
      items:
        - work_item: "VER-TTL-002 event contract and VER-TTL-001 evidence consumption"
          estimate: 1.0h
        - work_item: "Qualifying demotion and non-qualifying outcome enforcement"
          estimate: 0.75h
        - work_item: "Event-to-issue idempotency, retry and concurrency controls"
          estimate: 1.25h
        - work_item: "Required issue content and evidence linkage"
          estimate: 1.0h
        - work_item: "Restoration evaluation and issue closure"
          estimate: 1.25h
        - work_item: "Negative, duplicate-delivery, BLOCKED and lifecycle regression tests"
          estimate: 1.25h
        - work_item: "Production integration, live behavioural proof and evidence handoff"
          estimate: 1.5h
      total_hours: 8.0h
      excluded_work: "The estimate excludes building the shared probe runner, changing VER-TTL-002 enforcement, implementing the canonical registry or inventing a separate registry store."
    
    completion_decision: >
      NOT COMPLETE AT FILING.
    
      VER-TTL-004 is complete only when:
    
      - It consumes committed VER-TTL-002 demotion/audit evidence through
        VER-TTL-001.
      - Every qualifying demotion event creates exactly one regression issue.
      - Event retries, concurrent deliveries and uncertain acknowledgements
        cannot create duplicate issues.
      - Each issue contains the complete required event information and
        evidence linkage.
      - FAIL and CONTRACT_FAIL are handled as qualifying outcomes when the
        required demotion is recorded.
      - BLOCKED creates no issue.
      - VER-TTL-002 creates zero regression issues.
      - No issue is created outside a qualifying demotion event.
      - Rejected entries consistently use STALE_UNVERIFIED and the authoritative
        deterministic reject_reason list.
      - Issue closure occurs only after the same entry is independently proven
        restored under the exact read-time count rule and the applicable
        signed-proof rules.
      - VYR-034 remains excluded.
      - The five-piece evidence contract is complete, including an independent
        non-author verdict and an evidence-pack signer independent of the
        probe author.
      - The implementation is deployed on the resolved production service and
        passes its live behavioural proof.
    
      Design-gate status remains OPEN until Gemini confirms the record gate-clean.
      Implementation approval and production verification remain separate decisions.
    
    NORMALIZATION 14 — TASK-VER-TTL-004 (part 7: GAPS and adopted rules)
    
    gaps:
      - "The actual issue-tracker name, URL, project/workspace, integration endpoint, authentication mechanism and deployed service identity are UNRECOVERED."
      - "The exact durable storage mechanism for the event-to-issue idempotency association is UNRECOVERED. The required behaviour is fixed; the implementation must not invent a competing authoritative registry."
      - "The exact suite-wide deterministic reject_reason members and their authoritative source are UNRECOVERED."
      - "The deployed runtime event-consumer entrypoint and integration configuration are UNRECOVERED."
      - "The production registry host/service identity is BLOCKED_SOURCE."
      - "created_at, named author, worker queue, assigned worker, source-record URL, recreation batch, legacy source IDs and original source-board state are not supplied for this newly created task."
      - "affected_agents and any additional task-type or worker-assignment fields required by the eventual filing schema must be populated from the programme's authoritative task record, not invented here."
      - "TASK-STANDARD-v1.1 lists a strict target_host enum that does not include BLOCKED_SOURCE. The user-mandated BLOCKED_SOURCE value is retained unchanged; the target-host gate must remain unresolved rather than substituting an enum member."
    
    gate_adopted_validation_rules:
      rejected_entry_status: STALE_UNVERIFIED
      rejected_entry_status_applies: "Every rejected registry entry, everywhere."
      deterministic_reject_reason:
        MISSING_REQUIRED_FIELD: "A required evidence field is missing."
        MALFORMED_REQUIRED_FIELD: "A required evidence field is malformed or fails its declared value constraint."
        FIXTURE_UNREADABLE_OR_HASH_MISMATCH: "The required fixture file is unavailable, unreadable, or its SHA-256 does not match the evidence pack."
        INVALID_SIGNATURE: "The required evidence-pack signature is missing or does not validate."
        SIGNER_NOT_INDEPENDENT: "The evidence-pack signer and probe author are the same person or agent."
      reject_reason_precedence:
        - MISSING_REQUIRED_FIELD
        - MALFORMED_REQUIRED_FIELD
        - FIXTURE_UNREADABLE_OR_HASH_MISMATCH
        - INVALID_SIGNATURE
        - SIGNER_NOT_INDEPENDENT
      one_reject_reason_per_rejected_pack: true
      pack_signer_independence:
        required: true
        rule: "The evidence-pack signer must be a different person or agent from the probe author."
        validation_timing: "Before pack acceptance."
        same_signer_rejection_reason: SIGNER_NOT_INDEPENDENT
      fixture_validation_rejection:
        response: "REJECTED: INVALID_FIXTURE_HASH"
        registry_entry_status: STALE_UNVERIFIED
    
    The 004 entry is now complete in normalized order. The pinned board source is held under lineage.source_provenance.board_source; it is not live-state evidence. Its three blockers remain VER-TTL-004-BS-001, VER-TTL-004-BS-002, and VER-TTL-004-BS-003.
    
    NORMALIZATION 15 — Complete normalized YAML: TASK-VER-TTL-005 (part 1: identity, lineage, claim and problem)
    
    task_id: TASK-VER-TTL-005
    task_name: "Signed Production Cutover Executor"
    standard: TASK-STANDARD-v1
    task_class: live_service
    lane: PLATFORM
    component: "Signed production verification-registry cutover executor"
    priority: P0
    target_host: "BLOCKED_SOURCE — production registry host/service identity, sole remaining source blocker, do not substitute"
    scoreboard_tier: P0_SCOREBOARD
    estimated_size: 8h
    size_band: L
    status: NOT COMPLETE
    design_gate_status: OPEN
    build_order_position: 7
    current_state_evidence: false
    
    lineage:
      description: >
        VER-TTL-005 is the final member of the production verification TTL
        suite. It executes the signed production cutover only after the prior
        suite members have passed and the upstream VER-TTL-003 host-move request
        controller has returned PASS.
      authority_boundary: >
        - VER-TTL-001 owns the canonical Git YAML registry and supported
          mutation interface.
        - VER-TTL-002 owns scheduled probe execution, result enforcement,
          demotion, immutable audit events and read_only_verified = true.
        - VER-TTL-004 owns regression-issue creation, idempotency and
          restoration closure.
        - VER-TTL-003 owns the host-move request controller and its defined
          upstream request/PASS contract.
        - VER-TTL-005 owns execution of the separately authorized signed
          cutover using the registry mutation path provided by VER-TTL-001.
    
        VER-TTL-005 must not bypass VER-TTL-003, independently invent a
        host-move request, or directly edit the canonical registry.
      consumers: []
      source_provenance:
        board_source:
          repository: surendra2304/FRIDAY-Universe
          file: docs/collaboration/WORK_BOARD.yaml
          pinned_revision: "main @ 0d3e7a4e4"
          qualification: "Source reference only, never current-state evidence."
    
    canonical_claim: >
      When VER-TTL-003 has passed and produced its approved host-move request,
      and every earlier member of the VER-TTL suite has independently achieved
      its required PASS state, VER-TTL-005 must verify the request's signed
      authorization and approval evidence, obtain independent non-author
      verification, and execute only the authorized production registry
      mutation through VER-TTL-001's supported mutation path, recording the
      complete five-piece evidence contract, without bypassing the registry,
      weakening proof rules, changing unrelated registry data or proceeding
      when any required suite state or authorization is missing.
    
    problem_statement: >
      The registry and verification services can be built, deployed and
      individually verified, but a production cutover is a separate
      consequential operation. A host-move request being prepared or accepted
      is not itself authorization to perform the final mutation.
    
      The final suite member must ensure that:
    
      1. The complete upstream suite has passed.
      2. VER-TTL-003 has passed and its approved request is the request being
         executed.
      3. The cutover has valid signature and approval evidence bound to the
         exact request.
      4. The signer and evidence-pack verifier satisfy the independence
         requirements.
      5. The production registry is changed only through VER-TTL-001's
         supported mutation path.
      6. The resulting registry state is read back and independently verified.
      7. The final execution evidence is retained as the terminal suite proof.
    
      A cutover executed without the complete suite PASS states, a valid signed
      approval or a reliable registry read-back would bypass the programme's
      verification controls. Therefore, the executor must fail closed and must
      not treat a successful merge, deployment, signature file or API response
      alone as proof that cutover succeeded.
    
      The terminal task is complete only when the approved cutover has actually
      been executed and the final five-piece evidence contract and independent
      verdict are present.
    
    NORMALIZATION 16 — TASK-VER-TTL-005 (part 2: scope §§4.1–4.4)
    
    scope:
      complete_suite_preflight_gate: >
        Before any production mutation, VER-TTL-005 must verify PASS for every
        prior member in the settled build order:
    
        1. TASK-PRB-001 — shared probe runner.
        2. TASK-VER-TTL-001 — production verification registry and CLI.
        3. TASK-VER-TTL-000 — one-time registry bootstrap.
        4. TASK-VER-TTL-002 — scheduled probe orchestration and result-state
           enforcement.
        5. TASK-VER-TTL-004 — regression-issue creator.
        6. TASK-VER-TTL-003 — host-move request controller.
    
        The gate must inspect each prerequisite's actual completion state and
        required evidence. A task record's insertion into UNIVERSAL_TASKS.yaml,
        a YAML file hash, a merge, an implementation claim or a local test is
        not a substitute for the required PASS state.
    
        The executor must fail closed if any prerequisite:
    
        - Is missing.
        - Is not PASS.
        - Has incomplete required evidence.
        - Has stale or invalid production proof.
        - Has an unresolved dependency or authorization condition.
    
        VER-TTL-005 itself becomes PASS only after its own cutover execution and
        independent verification succeed. It must not treat its future PASS as
        a precondition.
      ver_ttl_003_request_consumption: >
        VER-TTL-005 consumes the approved host-move request and PASS outcome
        from the existing VER-TTL-003 host-move request controller.
    
        The existing VER-TTL-003 RECORD 4 remains authoritative for that
        controller's request fields, validation behaviour, approval flow and
        output contract.
    
        VER-TTL-005 must:
    
        - Verify that the request comes from the passed VER-TTL-003 path.
        - Consume the approved request without silently modifying its intended
          scope.
        - Confirm that the signature and approval evidence apply to that exact
          request.
        - Execute only the authorized mutation described by that request.
        - Retain the original request and its verification evidence.
    
        VER-TTL-005 must not create a second host-move request controller or
        redefine the contents of RECORD 4.
      signed_cutover_and_approval_verification: >
        Before cutover, verify all of the following:
    
        - A signed cutover authorization exists.
        - The signature is verifiable against the approved signing authority
          and trusted verification material.
        - The signature is bound to the exact request being executed, not merely
          to a general authorization or an earlier request.
        - The required approval evidence exists and applies to the same request.
        - The approving authority is authorized under the governing programme
          process.
        - The evidence package is complete.
        - The evidence-pack signer is independent of the original probe author.
        - The independent verdict is supplied by a non-author reviewer, not the
          cutover implementer or the person whose probe is being relied upon.
    
        A signature file without a verified signature-to-request binding is
        insufficient. A general approval without a reference to the actual
        request is insufficient. An implementer's self-verdict is insufficient.
    
        No signing key, signing algorithm, approver identity or approval URL is
        presumed by this record.
      registry_mutation_boundary: >
        The final production registry mutation must use VER-TTL-001's supported
        registry mutation path.
    
        VER-TTL-005 is the cutover executor; it is not a second registry
        implementation.
    
        It must:
    
        - Submit only the mutation authorized by the verified VER-TTL-003 request.
        - Use the canonical Git YAML registry and its supported mutation
          interface.
        - Confirm the mutation result through an authoritative registry
          read-back.
        - Preserve existing registry audit history.
        - Record the actual before/after state and the request/audit references.
        - Refuse direct edits to the Git YAML store or any alternate state store.
    
        It must not:
    
        - Directly rewrite registry files.
        - Bypass the VER-TTL-001 interface or field ACLs.
        - Create another registry or shadow store.
        - Change unrelated entries or fields.
        - Manually promote an entry to VERIFIED_CURRENT.
        - Write or promote read_only_verified = true.
        - Change fixture_hash, probe_hash or proof_class outside the governing
          approved probe-version or owner-signed process.
    
        read_only_verified = true remains exclusively owned by VER-TTL-002 and
        must originate from the shared runner's pre/post fingerprint comparison.
    
    NORMALIZATION 17 — TASK-VER-TTL-005 (part 3: scope continuation §§4.5–4.8)
    
    scope:
      suite_policy_preservation: >
        The cutover executor must preserve the suite's settled verification rules:
    
        Status and rejection
    
        - Rejected entries are labelled STALE_UNVERIFIED everywhere.
        - reject_reason comes from one deterministic suite-wide list.
        - VER-TTL-005 must not introduce another rejection status or its own
          reason vocabulary.
    
        Currentness
    
        The exact read-time count rule remains:
    
        status == VERIFIED_CURRENT AND read_only_verified == true AND now ≤ next_due
    
        Cutover does not bypass this predicate or restore an expired entry.
    
        Proof classes
    
        - LEDGER_FINANCIAL: 7-day TTL, including STR-094.
        - STANDARD_PRODUCTION: 30-day TTL, including FRG-037, FUT-033, P12-03
          and P14-10.
    
        Financial entries must not silently receive the standard 30-day
        treatment.
    
        First-due boundary
    
        If VER-TTL-002 is not live by STR-094's first due date (re-probe date
        + 7 days), STR-094 becomes STALE_UNVERIFIED at read time. No grace
        period is permitted.
    
        Composite identity
    
        The executor must preserve the identity tuple:
    
        (target_host, probe_hash, expected_fixture_or_endpoint)
    
        A cutover must not transfer proof between different hosts, probe hashes,
        expected fixtures or endpoints without the required new proof.
    
        Fixture identity
    
        Where a committed fixture is declared, fixture_hash must equal its
        SHA-256 and must never be null.
    
        Tombstone
    
        VYR-034 remains a tombstone excluded from probing and normal verification
        count. The cutover must not turn it into an active probe or countable
        entry.
      fail_closed_execution_and_idempotency: >
        The same approved request must not be executed more than once as a
        new cutover.
    
        VER-TTL-005 must retain a durable association between the approved
        request and its execution result, so a restart or retry can identify an
        already completed execution and return its original result rather than
        repeat the mutation.
    
        If the request, signature, approval, suite state, registry state or
        target identity cannot be verified, no mutation may begin.
    
        If execution produces an uncertain or partial result:
    
        - Stop further mutation attempts.
        - Preserve the request, execution and registry read-back evidence.
        - Record the outcome as unresolved rather than PASS.
        - Do not issue a second mutation to guess the intended state.
        - Resolve the state through the supported, authorized registry mutation
          path.
      rollback_and_safety_boundary: >
        A failed preflight requires no production mutation.
    
        If an execution failure occurs after mutation begins, VER-TTL-005 must
        preserve the before/after evidence and stop. Any rollback must be
        explicitly authorized and performed through the supported VER-TTL-001
        mutation path, using the applicable signed approval.
    
        No manual registry rewrite, direct Git edit or unapproved reverse
        mutation is permitted.
    
        The task must retain sufficient evidence to reconstruct what request
        was authorized, what mutation was attempted, what registry state was
        observed and whether restoration was independently verified.
      scope_exclusions:
        - "Implement the shared runner."
        - "Run scheduled probes."
        - "Enforce probe outcomes or create demotion events."
        - "Create or close regression issues."
        - "Recreate or replace VER-TTL-003's host-move request controller."
        - "Change the registry schema or introduce another registry."
        - "Relax proof-class, currentness, signature or identity requirements."
        - "Treat a merge, deployment or successful API response as proof of cutover."
    
    NORMALIZATION 18 — TASK-VER-TTL-005 (part 4: AC-001 through AC-003)
    
    acceptance_criteria:
      - id: AC-001
        title: "Every prior suite member must PASS before cutover"
        given: "A production cutover request is ready for execution."
        when: "VER-TTL-005 evaluates the suite preflight gate."
        then: "It must confirm PASS for every prior suite member in the exact build order before permitting any production mutation."
        measurable_assertions:
          - "TASK-PRB-001 is PASS."
          - "TASK-VER-TTL-001 is PASS."
          - "TASK-VER-TTL-000 is PASS."
          - "TASK-VER-TTL-002 is PASS."
          - "TASK-VER-TTL-004 is PASS."
          - "TASK-VER-TTL-003 is PASS."
          - "Each prerequisite's required production evidence is available and independently checkable."
          - "Missing, stale, incomplete or non-PASS prerequisite evidence prevents execution."
          - "Insertion or verification of the UNIVERSAL_TASKS.yaml file does not substitute for a task's production PASS."
        evidence: "Authoritative suite state read-back, each prerequisite's task/evidence reference, preflight result and cutover refusal tests."
        failure_condition: "Any cutover mutation is attempted while a prior suite member is not PASS or its required evidence is incomplete."
      - id: AC-002
        title: "Only the approved VER-TTL-003 request can be executed"
        given: "VER-TTL-003 has returned PASS and produced its approved host-move request."
        when: "VER-TTL-005 prepares the cutover."
        then: "It must consume and execute that approved request without changing its authorized scope."
        measurable_assertions:
          - "The request is traceable to VER-TTL-003."
          - "VER-TTL-003's PASS is verified."
          - "The request's original content and approval references are preserved."
          - "The executed mutation matches the approved request."
          - "A missing, rejected, modified or unverifiable request is refused."
          - "No substitute request or independently invented host-move operation is accepted."
        evidence: "VER-TTL-003 PASS record, original approved request, request read-back, validation result and executor correlation receipt."
        failure_condition: "VER-TTL-005 executes a request that did not originate from the passed VER-TTL-003 contract, or mutates beyond the approved request."
      - id: AC-003
        title: "Signature and approval evidence are valid and independent"
        given: "A VER-TTL-003 request is ready for signed cutover."
        when: "VER-TTL-005 validates the signature and approval package."
        then: "It must establish that the required authorization applies to the exact request and that the independent evidence requirements are met."
        measurable_assertions:
          - "The signed request is available for verification."
          - "The signature is cryptographically verified against the approved trusted verification material."
          - "The signature is bound to the exact request being executed."
          - "Required approval evidence references the same request."
          - "The approver is authorized under the governing programme process."
          - "The evidence-pack signer is independent of the probe author."
          - "independent_verdict is supplied by a non-author reviewer."
          - "A missing, invalid, mismatched or untrusted signature or approval prevents cutover."
        evidence: "Original signed request, signature-verification receipt, approval reference, signer identity/authorization evidence and independent-verdict receipt."
        failure_condition: "Cutover proceeds without verifiable request-bound authorization, valid approval or the required independent verification."
    
    NORMALIZATION 19 — TASK-VER-TTL-005 (part 5: AC-004 through AC-007)
    
    acceptance_criteria:
      - id: AC-004
        title: "Registry mutation uses only VER-TTL-001"
        given: "All preflight and signature checks have passed."
        when: "VER-TTL-005 executes the approved cutover."
        then: "It must perform the mutation exclusively through VER-TTL-001's supported registry mutation path and verify the result by authoritative read-back."
        measurable_assertions:
          - "The mutation is submitted through VER-TTL-001."
          - "The actual request and mutation match."
          - "The production registry read-back confirms the approved result."
          - "No direct Git YAML edit or alternate registry is used."
          - "No unrelated registry record is altered."
          - "No unauthorized fixture_hash, probe_hash or proof_class change occurs."
          - "No actor other than VER-TTL-002 writes read_only_verified = true."
        evidence: "VER-TTL-001 mutation receipt, authenticated writer identity, registry before/after read-back, Git YAML change history and audit evidence."
        failure_condition: "Any mutation bypasses VER-TTL-001, changes an unrelated field or cannot be confirmed from the canonical registry."
      - id: AC-005
        title: "Cutover fails closed and cannot execute twice"
        given: "A request is missing a prerequisite, its authorization is invalid, or the executor is retrying an earlier execution."
        when: "VER-TTL-005 evaluates or retries that operation."
        then: "It must refuse an unauthorized execution or return the original completed result without repeating an already completed mutation."
        measurable_assertions:
          - "Incomplete suite PASS states prevent mutation."
          - "Missing or invalid signature/approval prevents mutation."
          - "A duplicate execution of the same approved request produces no second cutover."
          - "An uncertain/partial result is recorded as unresolved, not PASS."
          - "The executor does not guess the intended state or issue an unapproved corrective mutation."
          - "Any rollback follows the separately authorized signature and VER-TTL-001 mutation path."
        evidence: "Preflight and signature rejection results, duplicate-request/restart tests, execution receipts, registry read-backs and rollback authorization evidence where exercised."
        failure_condition: "An invalid request mutates production, a completed request executes twice, or an uncertain execution is reported as successful."
      - id: AC-006
        title: "Existing registry verification rules remain unchanged"
        given: "The production registry is being cut over."
        when: "VER-TTL-005 applies the approved mutation and verifies the resulting state."
        then: "The suite's status, rejection, identity, fixture, proof-class and currentness rules remain enforced."
        measurable_assertions:
          - "Rejected entries use STALE_UNVERIFIED everywhere."
          - "reject_reason comes from the single deterministic suite-wide list."
          - "The exact read-time currentness predicate remains unchanged."
          - "LEDGER_FINANCIAL retains the 7-day TTL and STANDARD_PRODUCTION retains the 30-day TTL."
          - "STR-094's first-due zero-grace rule remains enforced."
          - "Composite identity (target_host, probe_hash, expected_fixture_or_endpoint) remains bound."
          - "A declared committed fixture has its correct SHA-256 fixture_hash; it is never null."
          - "VYR-034 remains excluded from probing and the verified count."
          - "VER-TTL-005 never writes read_only_verified = true."
        evidence: "Pre/post registry comparisons, currentness and proof-class read-back, rejection/status checks, fixture-hash verification, STR-094 due-boundary result and VYR-034 exclusion result."
        failure_condition: "Cutover weakens any existing suite rule, transfers proof to a different identity, modifies an unauthorized field, or promotes an entry outside VER-TTL-002."
      - id: AC-007
        title: "Final suite closure has complete production evidence"
        given: "The approved cutover has been executed through VER-TTL-001."
        when: "VER-TTL-005 evaluates final completion."
        then: "It may report PASS only after the production mutation, authoritative read-back, five-piece evidence contract and independent verdict are all complete."
        measurable_assertions:
          - "All prior suite members remain PASS."
          - "The cutover request and approval are traceable."
          - "The deployed result matches the approved request."
          - "The canonical registry read-back confirms the executed result."
          - "The full five-piece evidence contract is present."
          - "Each piece contains its actual reference, timestamp and result."
          - "independent_verdict is a non-author result."
          - "The evidence-pack signer is independent of the probe author."
          - "VER-TTL-005's own terminal PASS is not recorded before its live behavioural proof passes."
        evidence: "Complete suite PASS ledger, signed request, VER-TTL-001 mutation/read-back receipt, cutover execution record, five-piece evidence pack and independent verdict."
        failure_condition: "The suite is declared complete without a verified cutover, a missing evidence piece, an author self-verdict or an incomplete upstream PASS state."
    
    NORMALIZATION 20 — TASK-VER-TTL-005 (part 6: dependencies and live proof route)
    
    dependencies:
      direct_prerequisite:
        - task_id: TASK-PRB-001
          lane: PLATFORM
          component: "Shared probe runner"
          required_state: "PASS, merged and deployed"
        - task_id: TASK-VER-TTL-001
          lane: PLATFORM
          component: "Canonical Git YAML registry and CLI"
          required_state: "PASS, merged and deployed, including field ACLs"
        - task_id: TASK-VER-TTL-000
          lane: PLATFORM
          component: "One-time registry bootstrap"
          required_state: "PASS; all six entries evaluated and initial state recorded"
        - task_id: TASK-VER-TTL-002
          lane: PLATFORM
          component: "Scheduled probe orchestration and result-state enforcement"
          required_state: "PASS, merged and deployed"
        - task_id: TASK-VER-TTL-004
          lane: PLATFORM
          component: "Regression-issue creator"
          required_state: "PASS, merged and deployed; event-to-issue and restoration lifecycle proven"
        - task_id: TASK-VER-TTL-003
          lane: PLATFORM
          component: "Host-move request controller"
          required_state: "PASS; its approved request and output contract are the sole upstream request source"
      downstream_consumers: []
      consumer_claim_gate: "No downstream consumer exists in the suite; VER-TTL-005 is the terminal suite member."
    
    lineage:
      dependency_boundary: >
        VER-TTL-005 requires both VER-TTL-004 PASS and VER-TTL-003 PASS.
        It also rechecks every earlier suite member's PASS and evidence before
        mutation. VER-TTL-001 is the sole supported registry mutation path
        used by the executor.
      ver_ttl_003_boundary: >
        The existing RECORD 4 is the authoritative definition of the host-move
        request controller. VER-TTL-005 consumes its PASS and approved request;
        it does not recreate or alter RECORD 4's internal contract.
      final_sequence_rule: >
        VER-TTL-005 is the terminal suite member. The suite is complete only
        after every prior member has PASS and VER-TTL-005 itself achieves PASS
        following signed execution and independent production verification.
    
    build_order:
      - TASK-PRB-001
      - TASK-VER-TTL-001
      - TASK-VER-TTL-000
      - TASK-VER-TTL-002
      - TASK-VER-TTL-004
      - TASK-VER-TTL-003
      - TASK-VER-TTL-005
    
    proof_route:
      proof_route_id: PR-VER-TTL-005-LIVE-01
      proof_mode: PRODUCTION_LIVE
      target_server: "BLOCKED_SOURCE — production registry host/service identity"
      target_service: "Deployed VER-TTL-005 signed cutover executor using the VER-TTL-001 canonical registry mutation path"
      target_environment: Production
      entrypoint: "Actual deployed signed-request acceptance, authorization-verification and cutover-execution entrypoint, invoking the supported VER-TTL-001 mutation interface. Exact deployed runtime path is unrecovered; see GAPS."
      trigger: "A real approved VER-TTL-003 host-move request after all six prior suite prerequisites have achieved PASS with complete evidence."
      input_fixture: "The actual approved VER-TTL-003 request; request-bound signature and approval evidence; all prior suite PASS records; canonical registry before-state; required committed fixtures and their recorded hashes. No invented target, host or request payload may be substituted."
      expected_observable_result: >
        The executor verifies every prerequisite and signed authorization,
        performs exactly the approved production registry mutation through
        VER-TTL-001, reads back the canonical registry state, preserves existing
        verification invariants and audit history, and produces the complete
        five-piece evidence package with an independent verdict. No unauthorized
        or duplicate cutover occurs.
      verification_method: >
        Inspect deployed VER-TTL-005 revision and actual entrypoint; verify all
        prior suite PASS records and evidence; inspect the original VER-TTL-003
        request and its PASS; verify the signature and approval binding to that
        exact request; verify signer and reviewer independence; trace the
        executor's mutation through VER-TTL-001; compare request, mutation
        receipt and canonical registry before/after read-back; run
        duplicate-request and fail-closed cases; verify the preserved
        currentness, proof-class, identity and tombstone rules; reconcile all
        five evidence pieces; obtain a non-author independent verdict.
      evidence_destination: "Canonical Git YAML registry and its audit/change history; signed cutover approval/request record; actual executor and mutation receipts; complete production task evidence pack; independent-verdict record."
      safety_constraints: "No cutover without all required prior suite PASS states; no unsigned or unapproved request; no unverified signer; no self-verdict; no direct registry edits; no mutation bypassing VER-TTL-001; no additional registry; no manual status promotion; no read_only_verified = true outside VER-TTL-002; no relaxed proof-class or identity rules; no fixture-hash substitution; no secret material in evidence."
      cleanup_procedure: >
        Before mutation, an unsuccessful preflight results in no production
        write. After a mutation begins, preserve the exact request, authorization,
        execution receipt, registry read-back and audit evidence. For an uncertain
        or partial result, stop and do not retry blindly. Any required rollback
        must have separate valid authorization and use the supported
        VER-TTL-001 mutation path. Never manually rewrite the registry or erase
        cutover/audit history.
    
    The 005 direct_prerequisite list contains all six §6 prerequisite rows. downstream_consumers is explicitly empty: no seventh task consumes 005 in this suite.
    
    NORMALIZATION 21 — TASK-VER-TTL-005 (part 7: evidence, blockers and sizing)
    
    evidence:
      required_five_piece_contract:
        merged_commit_sha:
          requirement: "Actual merged commit for VER-TTL-005 and the cutover implementation; reference, timestamp and result required."
          reference: REQUIRED
          timestamp: REQUIRED
          result: REQUIRED
        ci_run_url:
          requirement: "Real CI run tied to the merged implementation, including authorization, suite-gate, mutation and failure-safety tests; reference, timestamp and result required."
          reference: REQUIRED
          timestamp: REQUIRED
          result: REQUIRED
        deploy_proof:
          requirement: "Actual deployed VER-TTL-005 revision and resolved production service identity; reference, timestamp and result required."
          reference: REQUIRED
          timestamp: REQUIRED
          result: REQUIRED
        live_behavioral_probe:
          requirement: "Real signed request, complete-suite preflight, actual VER-TTL-001 mutation receipt, canonical registry read-back and final state; reference, timestamp and result required."
          reference: REQUIRED
          timestamp: REQUIRED
          result: REQUIRED
        independent_verdict:
          requirement: "A non-author reviewer verifies the signature/approval boundary, all prior PASS states, actual production mutation and registry read-back. The evidence-pack signer must be independent of the probe author. Reference, timestamp and result required."
          verifier_must_be_non_author: true
          reference: REQUIRED
          timestamp: REQUIRED
          result: REQUIRED
      merge_or_local_test_alone_sufficient: false
      evidence_limit: "A signed document without verified execution is insufficient. A successful mutation without canonical registry read-back is insufficient. A local test or merged commit alone is insufficient."
    
    blocked_source_register:
      - blocker_id: VER-TTL-005-BS-001
        category: PRODUCTION_REGISTRY_HOST_SERVICE_IDENTITY
        status: BLOCKED_SOURCE
        resolution: "Retrieve the exact production registry host and deployed service identity from the live host/deployment record and bind it to the TASK-STANDARD-v1 target-host value. Do not substitute a host, IP address or service unit."
      - blocker_id: VER-TTL-005-BS-002
        category: CUTOVER_SIGNING_AUTHORITY_AND_TRUSTED_VERIFICATION_KEY
        status: BLOCKED_SOURCE
        resolution: "Retrieve the approved signing authority, trusted signature-verification material and exact verification procedure. Do not invent a signing key, key identifier, cryptographic algorithm, trust root or signature-verification endpoint."
      - blocker_id: VER-TTL-005-BS-003
        category: CUTOVER_APPROVER_IDENTITY_AND_AUTHORITY
        status: BLOCKED_SOURCE
        resolution: "Retrieve the authorized cutover approver identity and the governing approval evidence/authority. The record requires signed approval, but no named approver identity is supplied. Do not invent one."
      - blocker_id: VER-TTL-005-BS-004
        category: DETERMINISTIC_REJECT_REASON_REGISTER
        status: BLOCKED_SOURCE
        resolution: "Retrieve the existing suite-wide deterministic reject_reason list and its authoritative source. All rejected entries must use STALE_UNVERIFIED everywhere and reasons from that single list. VER-TTL-005 must not add or substitute reason values."
    
    sizing_breakdown:
      items:
        - work_item: "Complete-suite PASS preflight and evidence validation"
          estimate: 1.0h
        - work_item: "VER-TTL-003 request ingestion and approved-scope validation"
          estimate: 1.0h
        - work_item: "Signature, approval and independent-signer verification"
          estimate: 1.0h
        - work_item: "VER-TTL-001 mutation-path integration"
          estimate: 1.5h
        - work_item: "Fail-closed, idempotency, recovery and rollback controls"
          estimate: 1.0h
        - work_item: "Registry policy/invariant checks and authoritative read-back"
          estimate: 1.0h
        - work_item: "Production integration, live behavioural proof and five-piece evidence handoff"
          estimate: 1.5h
      total_hours: 8.0h
      excluded_work: "The estimate excludes the shared runner, registry implementation, scheduled probe enforcement, regression-issue creation and VER-TTL-003 request-controller implementation. Those belong to their respective suite members."
    
    NORMALIZATION 22 — TASK-VER-TTL-005 (part 8: completion, GAPS and adopted rules)
    
    completion_decision: >
      NOT COMPLETE AT FILING.
    
      VER-TTL-005 is complete only when:
    
      - Every preceding suite member has achieved PASS with its required evidence.
      - VER-TTL-003 has achieved PASS and supplied the approved host-move request.
      - The exact request's signature and approval are successfully verified.
      - The signature is bound to the exact request executed.
      - The evidence-pack signer is independent of the probe author.
      - An independent non-author verdict is present.
      - The approved production mutation is executed exclusively through VER-TTL-001.
      - The authoritative registry read-back matches the approved request.
      - No unrelated registry entry or field is modified.
      - All existing status, rejection, proof-class, TTL, identity, fixture-hash,
        zero-grace and tombstone rules remain unchanged.
      - The execution is idempotent and all uncertain/failed cases remain
        fail-closed.
      - The five-piece evidence contract is complete, with reference, timestamp
        and result for every piece.
      - The production service and live behavioural result are independently
        verified.
    
      Final suite closure: VER-TTL-005 is the terminal suite member. The suite
      is complete only when the entire settled build order has PASS and
      VER-TTL-005's own signed cutover, canonical read-back and independent
      verdict are accepted.
    
      Design-gate status remains OPEN until Gemini confirms the record
      gate-clean. Implementation approval and production verification remain
      separate decisions.
    
    gaps:
      - "Production registry host and deployed service identity are BLOCKED_SOURCE."
      - "Cutover signing authority, trusted verification key/material and signature-verification procedure are UNRECOVERED."
      - "Named cutover approver and its authority evidence are UNRECOVERED."
      - "The exact deterministic reject_reason list and authoritative source are UNRECOVERED."
      - "The exact deployed VER-TTL-005 runtime entrypoint and its service/deployment identity are UNRECOVERED."
      - "The exact VER-TTL-001 mutation command/interface invocation is not reproduced because its precise command was not supplied in the record material. The required boundary remains the supported VER-TTL-001 registry mutation path."
      - "The actual VER-TTL-003 request schema, host-move fields and approved-request output contract remain governed by its existing RECORD 4. This record deliberately does not invent or replace those contents."
      - "The exact production rollback/recovery procedure and approval reference remain to be bound to the authoritative operational process; no direct-edit or unapproved rollback path is permitted."
      - "created_at, named author, worker queue, assigned worker, source-record URL, source-board state, recreation batch and legacy source IDs are not supplied for this newly created task."
      - "affected_agents and any additional task-type or worker-assignment fields required by the eventual filing schema must be populated from the authoritative task record, not invented."
      - "TASK-STANDARD-v1.1 lists a strict target_host enum that does not include BLOCKED_SOURCE. The user-mandated BLOCKED_SOURCE value is retained unchanged; the target-host gate must remain unresolved rather than substituting an enum member."
    
    gate_adopted_validation_rules:
      rejected_entry_status: STALE_UNVERIFIED
      rejected_entry_status_applies: "Every rejected registry entry, everywhere."
      deterministic_reject_reason:
        MISSING_REQUIRED_FIELD: "A required evidence field is missing."
        MALFORMED_REQUIRED_FIELD: "A required evidence field is malformed or fails its declared value constraint."
        FIXTURE_UNREADABLE_OR_HASH_MISMATCH: "The required fixture file is unavailable, unreadable, or its SHA-256 does not match the evidence pack."
        INVALID_SIGNATURE: "The required evidence-pack signature is missing or does not validate."
        SIGNER_NOT_INDEPENDENT: "The evidence-pack signer and probe author are the same person or agent."
      reject_reason_precedence:
        - MISSING_REQUIRED_FIELD
        - MALFORMED_REQUIRED_FIELD
        - FIXTURE_UNREADABLE_OR_HASH_MISMATCH
        - INVALID_SIGNATURE
        - SIGNER_NOT_INDEPENDENT
      one_reject_reason_per_rejected_pack: true
      pack_signer_independence:
        required: true
        rule: "The evidence-pack signer must be a different person or agent from the probe author."
        validation_timing: "Before pack acceptance."
        same_signer_rejection_reason: SIGNER_NOT_INDEPENDENT
      fixture_validation_rejection:
        response: "REJECTED: INVALID_FIXTURE_HASH"
        registry_entry_status: STALE_UNVERIFIED
    
    The 005 entry retains all four blockers exactly by ID. The production host, signing authority/key material, approver identity, and authoritative reject-reason source remain unresolved.
    
    NORMALIZATION 23 — Updated filer instructions
    
    1. Baseline and mandatory backup
    
    The pre-edit baseline is the live UNIVERSAL_TASKS.yaml file:
    
    Baseline property | Required value
    File | UNIVERSAL_TASKS.yaml
    SHA-256 prefix | be805bb4
    Size | 1,994,222 bytes
    
    The full baseline SHA-256 was not supplied in this round. The filer must calculate and record the full digest from the live file; do not invent the remaining digest characters.
    
    Before editing anything:
    
    Resolve the actual live file path. Do not assume a path.
    
    Create a byte-for-byte backup at a new, unique destination. Do not overwrite an earlier backup.
    
    Verify that the live file and backup have identical bytes.
    
    Record the full SHA-256 and byte count of both.
    
    Confirm the live file is 1,994,222 bytes and its SHA-256 begins be805bb4.
    
    Stop if any baseline check fails. Do not proceed against a different version.
    
    Example procedure, using operator-resolved paths:
    
    cp -- "$LIVE_FILE" "$BACKUP_FILE"
    cmp -s "$LIVE_FILE" "$BACKUP_FILE"
    sha256sum "$LIVE_FILE" "$BACKUP_FILE"
    wc -c "$LIVE_FILE" "$BACKUP_FILE"
    
    2. Record locations and application order
    
    Update the existing records in place, in dependency order:
    
    TASK-VER-TTL-004
    
    TASK-VER-TTL-003
    
    TASK-VER-TTL-005
    
    Do not append duplicate records. Do not move records to make the file order match the dependency order.
    
    The suite-list order must remain exactly:
    
    - TASK-PRB-001
    - TASK-VER-TTL-000
    - TASK-VER-TTL-001
    - TASK-VER-TTL-002
    - TASK-VER-TTL-004
    - TASK-VER-TTL-003
    - TASK-VER-TTL-005
    
    The separate build_order value inside each suite record must remain exactly:
    
    - TASK-PRB-001
    - TASK-VER-TTL-001
    - TASK-VER-TTL-000
    - TASK-VER-TTL-002
    - TASK-VER-TTL-004
    - TASK-VER-TTL-003
    - TASK-VER-TTL-005
    
    These are intentionally different orders. Neither may be silently reordered.
    
    3. Per-record span-hash gates
    
    Before modifying each record, capture its exact original byte span and calculate its SHA-256. Record the span boundaries and hash in the filing log.
    
    For each record, in order 004 → 003 → 005:
    
    Identify the record boundaries from the parsed YAML structure and confirm the task ID is unique.
    
    Record the pre-edit byte span and SHA-256.
    
    Prepare the normalized replacement from the approved content in this decision document.
    
    Calculate and record the replacement span's SHA-256 before applying it.
    
    Replace only that record's span.
    
    Calculate and record the resulting post-edit span SHA-256.
    
    Verify the post-edit span matches the prepared replacement span exactly.
    
    Parse the complete YAML file successfully before moving to the next record.
    
    Record the pre-edit and post-edit hashes, byte ranges, result, and operator identity.
    
    The pre-edit and post-edit hashes are expected to differ when the record's bytes change. The gate is that the resulting bytes match the approved replacement, not that the new hash equals the old hash.
    
    After all three replacements, verify that no bytes or YAML values outside the three intended record spans have changed.
    
    4. Record-level invariants
    
    Record | status | Gate | Size | AC count | Blockers | Proof route | Build position
    TASK-VER-TTL-003 | NOT COMPLETE | CLOSED | 7.0h / L | 6 | VER-TTL-003-BS-001 | PR-VER-TTL-003-LIVE-01 | 6
    TASK-VER-TTL-004 | NOT COMPLETE | OPEN | 8.0h / L | 7 | VER-TTL-004-BS-001 through BS-003 | PR-VER-TTL-004-LIVE-01 | 5
    TASK-VER-TTL-005 | NOT COMPLETE | OPEN | 8.0h / L | 7 | VER-TTL-005-BS-001 through BS-004 | PR-VER-TTL-005-LIVE-01 | 7
    
    For every record, verify:
    
    The task identity and name are retained.
    
    status is NOT COMPLETE.
    
    design_gate_status is unchanged from the table.
    
    estimated_size, size_band, and sizing_breakdown.total_hours agree.
    
    Every acceptance criterion is present exactly once and retains its complete source wording.
    
    Every required proof-route field is present.
    
    Every five-piece evidence requirement is copied from that record's own §7.
    
    All blocker IDs and blocker wording are retained.
    
    The gate-adopted validation rules are identical to the canonical block.
    
    No unsupported current-state evidence or PASS claim is introduced.
    
    5. Post-edit shape checks
    
    The filer must verify the following for each of the three normalized records.
    
    Canonical top-level fields and nesting
    
    status exists; status_at_filing is not retained as the active status field.
    
    design_gate_status exists; no hyphenated alternative is used.
    
    current_state_evidence: false is present.
    
    build_order is a separate key.
    
    build_order_position is retained.
    
    dependencies is a mapping.
    
    dependencies contains exactly the three canonical child keys:
    
    direct_prerequisite
    
    downstream_consumers
    
    consumer_claim_gate
    
    evidence.required_five_piece_contract exists.
    
    evidence.merge_or_local_test_alone_sufficient is false.
    
    gate_adopted_validation_rules exists and matches the supplied canonical block exactly.
    
    Evidence checks
    
    Each of the five pieces contains its record-specific requirement, reference, timestamp, and result.
    
    independent_verdict.verifier_must_be_non_author is true.
    
    The five pieces are not copied from a different task's requirement wording.
    
    No top-level five_piece_evidence_contract is left behind.
    
    No separate runner-test flag key is added.
    
    Dependency checks
    
    Record | Direct prerequisite rows | Downstream consumers
    003 | 5 | 005
    004 | 4 | 003 and 005
    005 | 6 | Empty list
    
    Preserve the supplied required_state text for each prerequisite.
    
    Do not invent prerequisite_detail for 004. Its §6 does not supply that value.
    
    Do not add a downstream consumer for 005.
    
    The 003 request-controller integration boundary must be retained in lineage.dependency_boundary, not added as a fourth child of dependencies.
    
    Additional specific checks
    
    004 has exactly seven acceptance criteria, three blockers, and the 8.0h sizing total.
    
    005 has exactly seven acceptance criteria, four blockers, and the 8.0h sizing total.
    
    003 has exactly six acceptance criteria and the 7.0h sizing total.
    
    The pinned board reference appears under lineage/source provenance, not as current-state evidence.
    
    estimated_worker_hours is not added as a second estimate field.
    
    evidence_limit is under evidence.
    
    Excluded work remains under sizing_breakdown.
    
    Downstream dependency information remains under dependencies.downstream_consumers.
    
    Lineage consumer information remains under lineage.consumers.
    
    For 005, dependencies.downstream_consumers remains an empty list ([]); do not add a consumers_note field.
    
    Two integrated corrections
    
    The 003 entry has no dependencies.integration_boundary child. Its request-controller integration boundary sentence is retained only in lineage.dependency_boundary.
    
    The 005 entry retains dependencies.downstream_consumers: [] and has no consumers_note field.
    
    6. Header uniqueness and suite membership
    
    After all edits, parse the complete file and verify:
    
    Each of the seven suite IDs exists exactly once.
    
    No duplicate task header was introduced.
    
    There are exactly seven suite members.
    
    The suite-list order is unchanged.
    
    All three normalized records have the same seven-item build_order.
    
    The three normalized records occupy their original positions in the suite list.
    
    The exact seven suite IDs are:
    
    - TASK-PRB-001
    - TASK-VER-TTL-000
    - TASK-VER-TTL-001
    - TASK-VER-TTL-002
    - TASK-VER-TTL-004
    - TASK-VER-TTL-003
    - TASK-VER-TTL-005
    
    7. Reader regression checks
    
    Run the downstream reader checks against the edited file, not merely against isolated YAML fragments.
    
    At minimum verify that existing readers can successfully retrieve:
    
    .status
    .design_gate_status
    .current_state_evidence
    .evidence.required_five_piece_contract
    .evidence.merge_or_local_test_alone_sufficient
    .dependencies.direct_prerequisite
    .dependencies.downstream_consumers
    .dependencies.consumer_claim_gate
    .gate_adopted_validation_rules
    
    Verify that the readers receive the expected values and types:
    
    Status and gate values are strings with the specified values.
    
    current_state_evidence is boolean false.
    
    dependencies is a mapping, not a flat list.
    
    direct_prerequisite and downstream_consumers are sequences where the normalized record has multiple rows.
    
    required_five_piece_contract is a mapping containing the five required pieces.
    
    gate_adopted_validation_rules matches the canonical 001/002 data.
    
    The empty 005 downstream-consumer list is read as an empty sequence, not as a missing field or null value.
    
    Test that no reader still depends on the discarded top-level forms status_at_filing or five_piece_evidence_contract. Do not add compatibility aliases to the YAML merely to make a reader pass; fix or test the reader against the chosen canonical shape through the separately authorized reader change process.
    
    8. No-other-changes list
    
    The filing must not:
    
    Modify the existing 001 or 002 records.
    
    Modify TASK-PRB-001 or VER-TTL-000.
    
    Change any task's acceptance-criterion wording, evidence wording, blocker wording, proof-route field, sizing item, dependency state, or completion rule.
    
    Change any status, design-gate value, estimate, AC count, blocker ID, or proof-route ID specified in this decision.
    
    Change the settled build order.
    
    Reorder the suite list.
    
    Convert BLOCKED_SOURCE into a different target-host enum value.
    
    Invent a production host, IP address, service unit, issue tracker, signing key, cryptographic algorithm, approver, approval URL, reject reason, runtime endpoint, or mutation command.
    
    Invent an idempotency storage mechanism for 004 or a rollback procedure for 005.
    
    Replace the canonical reject-reason list with a local list.
    
    Add a runner-test flag.
    
    Add a seventh downstream consumer for 005.
    
    Treat the pinned board revision as current-state evidence.
    
    Mark any record PASS or COMPLETE.
    
    Add any unrelated formatting, schema, metadata, task, or registry changes.
    
    9. Values that remain NOT OBTAINED or unresolved
    
    The filer must leave these unresolved rather than guessing:
    
    Item | Required treatment
    Full baseline SHA-256 | Calculate from live baseline; only prefix be805bb4 was supplied here.
    Production registry host/service identity | Keep BLOCKED_SOURCE; retrieve from authoritative live host/deployment record.
    004 production issue-tracker identity, project and interface | Keep blocker VER-TTL-004-BS-002; retrieve authoritative values.
    Suite-wide reject-reason source | Keep 004-BS-003 and 005-BS-004; use the supplied canonical rules as the adopted validation block, but do not invent a different authoritative source location.
    005 signing authority and trusted verification material | Keep VER-TTL-005-BS-002; retrieve authoritative material and procedure.
    005 approver identity and authority | Keep VER-TTL-005-BS-003; retrieve authoritative approval evidence.
    004 event-to-issue durable storage mechanism | UNRECOVERED; implementation must meet idempotency requirements without inventing another authoritative registry.
    004 deployed event-consumer runtime route | UNRECOVERED; retrieve from deployment record.
    005 deployed runtime entrypoint | UNRECOVERED; retrieve from deployment record.
    005 precise VER-TTL-001 mutation invocation | UNRECOVERED; use only the supported VER-TTL-001 mutation path.
    005 rollback/recovery procedure and approval reference | UNRECOVERED; bind to the authoritative operational process.
    003 separate GAPS block | NOT OBTAINED; the recovered RECORD 4 supplied here has no separate GAPS section.
    Exact full top-level 001/002 field ordering | NOT OBTAINED from the canonical detail excerpts in this round; the field names and required nested shapes are resolved. The filer must retain the actual exemplar ordering rather than infer a new schema order.
    003 source task-ID spelling | The recovered RECORD 4 identifies task_id: VER-TTL-003, while the settled build order and dependent records use TASK-VER-TTL-003. Confirm the live filed identity before modifying the key; do not silently create a duplicate or change the identifier without resolving the existing record.
    
    10. Final acceptance gate for the filing
    
    The normalization filing is accepted only when all of the following are true:
    
    The backup was created and verified before editing.
    
    The live baseline matched the supplied SHA prefix and byte count.
    
    Only the three intended records were changed.
    
    The per-record span hashes and full-file post-edit SHA-256 are recorded.
    
    The complete YAML parses successfully.
    
    All three records pass the canonical shape checks.
    
    All acceptance criteria and evidence requirements are present.
    
    All blocker IDs and proof-route IDs match the invariants table.
    
    Build order and suite-list order remain independently correct.
    
    The downstream reader regression checks pass.
    
    Every unresolved source value remains unresolved rather than being replaced with a guess.
    
    The final diff contains no unapproved changes.
    
    Decision status: Option A is approved as the normalization design. This document does not claim that the filing has been executed, that the YAML has been edited, or that any of the three tasks has passed implementation or production verification.
    
    — END COMPLETE DOCUMENT —
