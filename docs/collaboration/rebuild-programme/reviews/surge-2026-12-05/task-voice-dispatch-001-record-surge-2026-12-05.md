Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-VOICE-DISPATCH-001
legacy_id: TASK-VOICE-DISPATCH-001
title: 'Voice root cause: bare RoomJoin token never dispatched the worker — token-attached agent dispatch (ZAI Agent 1)'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-VOICE-DISPATCH-001
source_record_url: null
source_board_state: VERIFIED
original_status: null
original_evidence_summary: null
recreation_batch: RECREATE-SURGE-2026-12-05
record_disposition: ACTIVE_RECREATE
duplicate_of: null
supersedes: null
created_at: '2026-12-05'
schema_version: '1.0'
lane: BLOCKED_SOURCE
affected_agents: BLOCKED_SOURCE
component: BLOCKED_SOURCE
task_type: BLOCKED_SOURCE
priority: BLOCKED_SOURCE
author: Board-derived surge draft (coordinator script, 2026-12-05)
worker_queue: BLOCKED_SOURCE
assigned_worker: zai
target_host: BLOCKED_SOURCE
scoreboard_tier: BLOCKED_SOURCE
problem_statement: BLOCKED_SOURCE
user_impact: BLOCKED_SOURCE
desired_outcome: BLOCKED_SOURCE
original_claim: null
canonical_claim: BLOCKED_SOURCE
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE
estimated_worker_hours: BLOCKED_SOURCE
size_band: BLOCKED_SOURCE
sizing_rationale: BLOCKED_SOURCE
implementation_approach: BLOCKED_SOURCE
affected_files_or_services: BLOCKED_SOURCE
test_fixtures: BLOCKED_SOURCE
resource_requirements: BLOCKED_SOURCE
risk_level: BLOCKED_SOURCE
rollback_plan: BLOCKED_SOURCE
acceptance_criteria: BLOCKED_SOURCE
dependencies: BLOCKED_SOURCE
dependency_status: BLOCKED_SOURCE
live_proof_route:
  proof_route_id: TASK-VOICE-DISPATCH-001
  proof_mode: BLOCKED_SOURCE
  target_server: BLOCKED_SOURCE
  target_service: BLOCKED_SOURCE
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: BLOCKED_SOURCE
  verification_method: BLOCKED_SOURCE
  evidence_destination: BLOCKED_SOURCE
  safety_constraints: BLOCKED_SOURCE
  cleanup_procedure: BLOCKED_SOURCE
board_record_verbatim: |2
    - id: "TASK-VOICE-DISPATCH-001"
      title: "Voice root cause: bare RoomJoin token never dispatched the worker — token-attached agent dispatch (ZAI Agent 1)"
      status: "VERIFIED"
      merge_note: "Direct commit 885b775 on main (rebased over collaborator 64b1df8 — registry/research files, no overlap). Deployed by Fleet CD run #276 for 885b775 (Server 1 SUCCESS; FRIDAY.service + FRIDAY-Voice.service restarted). Live-verified end-to-end on production."
      owner: "zai"
      branch: "main (single-branch flow)"
      pr: null
      claim_comment_url: "https://github.com/surendra2304/FRIDAY-Universe/issues/35#issuecomment-6842902784"
      files:
        - "FRIDAY/src/friday/api/server.py"
        - "FRIDAY/src/friday/voice/livekit_worker.py"
        - "FRIDAY/ui/components/VoiceCall.tsx"
      defect: "Owner report 'the voice is not working' persisted after TASK-VOICE-ROOM-001. Root cause found in the dispatch chain: /api/livekit/token minted a BARE RoomJoin token — LiveKit only dispatches a job to the worker via (a) a token-attached RoomConfiguration.agents dispatch, (b) an explicit AgentDispatchService call, or (c) a console dispatch rule. (c) never fired for the per-call rooms the dashboard mints (friday-<random>), so the worker sat at heartbeat 'registered / waiting for the first job' forever and the owner heard dead air. A misleading idle chip in the voice dock ('Voice backend: registered — waiting for the first job') amplified the broken impression."
      acceptance:
        - "Token endpoint attaches RoomConfiguration(agents=[RoomAgentDispatch(agent_name)]) to the token itself (the LiveKit template pattern) — joining a room deterministically dispatches the voice worker, independent of console rules."
        - "Capability fallback for older livekit-api: explicit agent_dispatch.create_dispatch via the server API; both paths degrade to the legacy bare token, never to an error."
        - "Worker registers under the matching agent_name (FRIDAY_VOICE_AGENT_NAME, default 'friday') so the dispatch reaches THIS worker."
        - "Idle heartbeat states no longer surface in the voice dock; only real failures (no-provider / error) are shown."
      evidence:
        - "SDK surface verified against livekit-api 1.2.2 / livekit-agents 1.8.11 in a clean venv before writing code (with_room_config, RoomConfiguration, RoomAgentDispatch, WorkerOptions.agent_name all present)."
        - "Post-deploy production token probe: /api/livekit/token?room=friday-test-* returns agent_dispatch=token-room-config and the decoded JWT carries roomConfig.agents=[{agentName: friday}]."
        - "Post-deploy Playwright E2E voice call on production (fake mic): tap Start voice -> line open at 3s -> audio track attached and PLAYING at 18s (t=2.29s) -> 'Live — speak naturally' at 23s -> orb 'Speaking' at 25s with 9.58s of audio played. connected=true, agent spoke=true, audio flowed=true, zero console errors."
        - "/api/voice/diagnostics after the probe: last_session POPULATED (voice-1794545204591-p303bh, 24s, reconnect_count 0), worker state 'closed' with provider 'gemini-realtime:gemini-3.8-live', detail 'owner left; session closed' — a complete clean job lifecycle for the first time from an idle-started worker."
        - "CI on 885b775: Fleet CD #276 SUCCESS, Lighthouse CI #15 SUCCESS, Secret Scanning SUCCESS, Owner Workflow Contracts SUCCESS, Monorepo Structure and Safety SUCCESS."
      blockers: []
      next_action: "Complete and live-verified from a headless probe. Owner real-device acceptance remains the final gate (mic permission + autoplay policies differ per device; the dock already surfaces both failure modes with actionable text)."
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
blocked_source_register:
- 'task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE'
- 'title: carried verbatim from the board entry'
- 'acceptance_criteria: the board entry''s acceptance prose (where present) is carried verbatim inside board_record_verbatim; full 8-field ACs are not supplied by the board — BLOCKED_SOURCE'
- 'live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE'
- 'sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE'
- 'execution detail: problem_statement, user_impact, desired_outcome, canonical_claim, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE'
- 'lane / worker_queue / component / task_type: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim)'
- 'lineage: source_record_url, original_status and original_evidence_summary not supplied by the board — null (not invented)'

End of TASK-VOICE-DISPATCH-001 record.
