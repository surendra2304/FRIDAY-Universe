Surge filing 2026-12-05. Source: FUTURIS_DESIGNS.md + design date 2026-12-03 (Set 33). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY — BLOCKED_SOURCE (per source: all 3 Futuris designs are BLOCKED_SOURCE)
# STRICT ENUM CHECK: task_class live_service — valid; target_host IntelX-Server — valid strict enum; scoreboard_tier P1_UNIVERSE — valid.

task_id: TASK-FUT-063
legacy_id: TASK-REL-172
title: "Futuris/IntelX: verify functional host endpoints and restore Cortex peer routing"
task_class: live_service
legacy_source_ids:
  - TASK-REL-172
source_record_url: null
source_board_state: BLOCKED_SOURCE — see problem/lineage notes in source (value as given in design body)
original_status: BLOCKED_SOURCE
original_evidence_summary: BLOCKED_SOURCE — historical evidence as described in source problem statement; no separate summary supplied
recreation_batch: RECREATE-SURGE-2026-12-05
record_disposition: ACTIVE_RECREATE
duplicate_of: null
supersedes: null
created_at: "2026-12-05"
schema_version: "1.0"
lane: FUTURIS
affected_agents:
  - Futuris
  - IntelX
  - Cortex
component: Futuris/IntelX service ingress and Cortex private peer routing
task_type: cross_service_reachability_and_peer_routing
priority: P2
author: ChatGPT — Systems & Evidence Architect
worker_queue: FUTURIS
assigned_worker: ""
target_host: IntelX-Server
scoreboard_tier: P1_UNIVERSE
problem_statement: >-
  The legacy claim combines three things to verify separately: Futuris functional response on :8004, IntelX functional response on :8005, and Cortex routing to correct peer URLs. Public gateway probes return functional JSON, but host-local ports were not directly verified. Repository contains conflicting port declarations, and inspected Server 1 systemd state does not establish requested host runtime. Cortex docs require internal Docker DNS, not public URLs. OpenAPI exposes a general FRIDAY command route but does not prove which deployed read-only command exercises both peers. BLOCKED_SOURCE: exact TASK-REL-172 board record, merge SHA, CI record not found; source state kept as MERGED per Set 33 brief.
user_impact: >-
  A service may appear reachable via public gateway while another service or internal peer route remains unavailable or points at a stale destination, breaking downstream forecasts and agent workflows despite superficial HTTP availability.
desired_outcome: >-
  A single host-verified production proof demonstrates: (1) Futuris domain behavior on approved host port, (2) IntelX domain behavior on its approved host port, and (3) a non-mutating Cortex request that demonstrably invokes both services using private mesh URLs and returns actual downstream payloads.
original_claim: >-
  Futuris on IntelX-Server:8004 and IntelX on IntelX-Server:8005 serve real functional responses rather than failing/404/unreachable states, and Cortex peer-URL routing reaches IntelX-Server:8004 cleanly without relying on a bare health check.
canonical_claim: >-
  When the operator deploys Futuris and IntelX on the verified IntelX-Server host and Cortex performs an approved read-only peer operation under private mesh configuration, the system must return valid domain payloads from Futuris and IntelX and a Cortex trace proving both calls used canonical private service destinations, satisfying direct host-port response and peer-destination assertions, without relying on health-only responses, stale URLs, public URLs inside the mesh, mock data, or side-effecting peer commands.
scope_in:
  - Resolve authoritative IntelX-Server identity
  - Reconcile Futuris 8003/8004 and IntelX 8005/proxy conflicts
  - Verify host listeners and container bindings
  - Perform direct host-local functional GETs
  - Confirm domain-specific valid responses
  - Inspect deployed Cortex peer configuration and identify safe read-only peer operation invoking both peers
  - Verify Cortex uses internal mesh destinations
  - Capture downstream payloads and trace evidence
  - Record P22-105 cp2 status only after ACs pass
scope_out:
  - Rebuilding/redesigning entire Cortex cognitive loop
  - Adding external IntelX OSINT connectors or fabricating findings
  - Treating empty-but-valid IntelX data as evidence of external collection
  - Using /health, /ready, /openapi.json, process-up, or port-open as final proof
  - Modifying unrelated Caddy routes unless owner-approved fix necessary
  - Executing destructive/state-mutating Cortex actions
expected_deliverables:
  - Host identity and deployment/port mapping reconciliation
  - Futuris direct functional response capture from :8004
  - IntelX direct functional response capture from :8005
  - Cortex peer configuration diff and safe read-only call trace
  - Raw behavioral probe pack and independent verdict
  - Explicit downstream status for P22-105 cp2
estimated_worker_hours: 7.5
size_band: L
sizing_rationale: >-
  Summary table: FUT-063 L 7.5h. Three bounded production paths: two service ports plus a Cortex peer call, including configuration reconciliation, functional probes, and trace inspection, excluding architectural rewrite.
implementation_approach: >-
  Resolve host and binding truth first; correct only approved deployment/configuration mismatch; restart/deploy under normal authorization; test both services directly using domain operations; then invoke approved read-only Cortex peer operation and inspect trace for exact private destinations and returned payloads.
affected_files_or_services:
  - Futuris/README.md, Futuris/SYSTEM_MANIFEST.md, Futuris/docker-compose.yml
  - IntelX/SYSTEM_MANIFEST.md, IntelX/docker-compose.production.yml
  - Deployed Futuris/IntelX containers
  - Cortex deployed peer configuration and peer-call implementation
test_fixtures:
  - Futuris GET /trends
  - IntelX GET /api/v1/intelex/threat/risk
  - IntelX GET /api/v1/intelex/osint/sources
  - CORTEX OpenAPI FridayCommand contract and pre-approved read-only peer fixture
resource_requirements:
  - Access to verified IntelX-Server host, Docker/runtime inspection, permission for controlled deployment if required, application credentials, private mesh connectivity, request trace/log access
risk_level: High
rollback_plan: >-
  Save current compose/config snapshots and service state before changes. Apply only approved binding correction. If either domain probe or Cortex peer trace fails, revert changed configuration to captured prior state and restore previous deployment. Do not leave mixed port declarations or public URLs in peer config.
acceptance_criteria:
  - ac_id: AC-FUT-063-01
    description: >-
      Host and binding truth.
    given: >-
      Given the deployment is reported to reside on IntelX-Server
    when: >-
      When the worker inspects host identity, compose mappings, container ports, and actual listeners
    then: >-
      Then the evidence identifies one authoritative host and reconciles the Futuris and IntelX runtime bindings.
    measurable_assertion: >-
      the effective Futuris listener resolves to the approved :8004 service and the effective IntelX listener resolves to the approved :8005 service; the container-to-host mappings and deployed manifests agree.
    evidence_to_capture:
      - host identity output
      - compose/config snapshots
      - container metadata
      - listener output
      - port mapping report
    failure_condition: >-
      host identity is ambiguous; Futuris still has unresolved 8003/8004 disagreement; IntelX has no approved direct 8005 binding; or observed mapping differs from the approved manifest.
  - ac_id: AC-FUT-063-02
    description: >-
      Futuris direct functional behavior.
    given: >-
      Given the approved Futuris host listener is available
    when: >-
      When the worker issues a direct host-local GET /trends request to Futuris :8004
    then: >-
      Then Futuris returns a valid forecast-domain payload rather than a process or health response.
    measurable_assertion: >-
      HTTP request completes within the 60-second probe window; response parses as JSON; the payload contains its documented forecast/trend structure and provenance fields for each returned record.
    evidence_to_capture:
      - exact request URL
      - timestamp
      - elapsed time
      - HTTP response
      - payload schema/field assertions
      - evidence class values
    failure_condition: >-
      request cannot reach :8004; only health/readiness is demonstrated; payload is malformed; or synthetic/unverified records are represented as live.
  - ac_id: AC-FUT-063-03
    description: >-
      IntelX direct functional behavior.
    given: >-
      Given the approved IntelX host listener is available
    when: >-
      When the worker issues a direct host-local GET /api/v1/intelex/threat/risk request to IntelX :8005
    then: >-
      Then IntelX returns the documented structured risk response with explicit source/basis metadata.
    measurable_assertion: >-
      request completes within the 60-second probe window; response parses as JSON and contains data_source, basis, risk_score, and the indicator/actor/correlation counts.
    evidence_to_capture:
      - exact request URL
      - timestamp
      - elapsed time
      - raw response
      - schema assertions
    failure_condition: >-
      request cannot reach :8005; a health-only response is used; source/basis fields are missing; or the result is presented as real threat findings when the response says operator-supplied records only.
  - ac_id: AC-FUT-063-04
    description: >-
      Cortex private peer routing. Gate: current route/fixture is BLOCKED_SOURCE until the worker identifies the exact deployed action and a safe request fixture. Do not invent requested_action values.
    given: >-
      Given both direct service probes pass and the CORTEX implementation exposes a pre-approved non-mutating peer operation
    when: >-
      When the worker invokes that operation through the deployed Cortex entrypoint
    then: >-
      Then the CORTEX trace shows successful downstream requests to both canonical private peer destinations and includes the corresponding downstream response payloads.
    measurable_assertion: >-
      trace contains one successful Futuris peer result and one successful IntelX peer result; destination names resolve to the approved private mesh service identities; no public gateway URL is used inside the mesh; no mutation is recorded.
    evidence_to_capture:
      - exact CORTEX route and request fixture
      - auth method without credential disclosure
      - correlation/idempotency key
      - complete trace
      - resolved peer destinations
      - downstream payloads
    failure_condition: >-
      no supported read-only operation exists; either peer call is missing/failed; the trace uses stale/public URLs; payloads are fabricated or mocked; or the request produces a mutation.
  - ac_id: AC-FUT-063-05
    description: >-
      Downstream unblock and evidence closure.
    given: >-
      Given the direct service probes and Cortex peer trace have passed
    when: >-
      When the worker reports the result to the owning coordinator
    then: >-
      Then P22-105 cp2 is marked unblocked only if its exact prerequisite is thereby satisfied and the independent reviewer confirms the evidence.
    measurable_assertion: >-
      all three behavioral legs have references and timestamps; the independent verdict is non-author; the downstream consumer is explicitly linked to this proof.
    evidence_to_capture:
      - three-leg probe pack
      - independent verdict
      - downstream dependency note
    failure_condition: >-
      any proof leg is missing; only generic HTTP success or process-up evidence exists; reviewer is the task author; or the downstream task is marked unblocked without proof of its actual prerequisite.
dependencies:
  - id: RESOURCE-INTELX-SERVER-IDENTITY
    owning_lane: Infrastructure / Oracle operations
    service_resource: IntelX-Server S6
    required_state: BLOCKED_SOURCE
    exact_prerequisite: Host identity and mapping to Server 1/Server 2 labels must be confirmed
    independence: Must be settled before interpreting any host-local result
  - id: RESOURCE-FUTURIS-8004
    owning_lane: FUTURIS
    service_resource: Futuris container and host listener
    required_state: BLOCKED_SOURCE
    exact_prerequisite: Authoritative manifest, compose mapping, container state, and direct host-local :8004 request must agree; README/manifest/compose conflict
    independence: Futuris response can be tested independently from IntelX, but both needed for completion
  - id: RESOURCE-INTELX-8005
    owning_lane: INTELX
    service_resource: IntelX API containers and host listener
    required_state: BLOCKED_SOURCE
    exact_prerequisite: Authoritative mapping must prove host :8005 reaches intended IntelX API, or owner approves different canonical binding; production compose exposes Nginx 80/443, not direct 8005
    independence: IntelX response can be tested independently from Futuris
  - id: RESOURCE-CORTEX-READONLY-PEER-PROBE
    owning_lane: CORTEX
    service_resource: Cortex peer-call operation
    required_state: BLOCKED_SOURCE
    exact_prerequisite: Identify supported non-mutating request path whose trace proves requests to both Futuris and IntelX; safe action mapping not verified
    independence: Required to prove routing via Cortex rather than two unrelated direct requests
dependency_status: >-
  BLOCKED_SOURCE — exact gaps: authoritative host identity, actual Futuris and IntelX bindings, current private peer URLs, and a deployed safe read-only Cortex operation that demonstrably calls both services.
live_proof_route:
  proof_route_id: PROOF-FUT-063-FUTURIS-INTELX-CORTEX-PEER
  # proof_mode source value is non-enum prose — kept as given; enum mapping is a gate item, do not silently rewrite
  proof_mode: "Production multi-service functional HTTP + Cortex trace behavioral probe"
  target_server: IntelX-Server — exact host identity still requires verification
  target_service: "Futuris :8004; IntelX :8005; Cortex peer-routing path over private mesh"
  target_environment: Production
  entrypoint: "On the verified IntelX-Server host, issue GET http://127.0.0.1:8004/trends and GET http://127.0.0.1:8005/api/v1/intelex/threat/risk. Then invoke the exact deployed, approved read-only Cortex operation identified from its implementation/OpenAPI contract (known surface POST /v1/friday/command; safe action mapping must be identified before use)"
  trigger: Operator-controlled after host identity and port mappings are reconciled and the Cortex read-only operation is approved
  input_fixture: "Futuris trend read request; IntelX risk read request; exact CORTEX request fixture selected from a supported non-mutating deployed action. Do not invent an unsupported requested_action value"
  expected_observable_result: Functional Futuris forecast payload; structured IntelX risk payload with honest source/basis metadata; Cortex trace containing actual downstream results from both peers via private DNS
  verification_method: Compare effective port configuration to direct host-local requests; validate domain response structures and provenance; inspect CORTEX trace destination identities and downstream payloads; verify no side effect
  evidence_destination: docs/collaboration/TASK-FUT-063-EVIDENCE.md plus raw request/response and Cortex trace artifacts
  safety_constraints: Never use /health as proof; never route peer traffic through public URLs; do not use a destructive or state-mutating CORTEX action; do not expose service keys; do not fabricate non-empty threat results; do not declare host-port success from a public gateway response
  cleanup_procedure: Remove only temporary read-only probe files and test correlation artifacts after their hashes/references are preserved. Revert any temporary config only if explicitly introduced for the test.
status: DRAFT
claimable: false
implemented: false
tested: false
merged: false
deployed: false
production_verified: false
evidence:
  merged_commit_sha: EVIDENCE-PENDING
  ci_run_url: EVIDENCE-PENDING
  deploy_proof: EVIDENCE-PENDING
  live_behavioral_probe: EVIDENCE-PENDING
  independent_verdict: EVIDENCE-PENDING

End of TASK-FUT-063 record.
