Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-VOICE-ROOM-001
legacy_id: TASK-VOICE-ROOM-001
title: 'Voice line reliability: per-call LiveKit rooms + concurrent provider resolution + fast audible greeting (ZAI Agent 1)'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-VOICE-ROOM-001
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
  proof_route_id: TASK-VOICE-ROOM-001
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
    - id: "TASK-VOICE-ROOM-001"
      title: "Voice line reliability: per-call LiveKit rooms + concurrent provider resolution + fast audible greeting (ZAI Agent 1)"
      status: "VERIFIED"
      merge_note: "Direct commits 908167e (worker) and 63f2108 (dashboard) on main, deployed by Fleet CD run for 63f2108 (Server 1 SUCCESS; FRIDAY.service + FRIDAY-Voice.service restarted — worker pid refreshed, heartbeat state reset). Live verification 2026-11-13 ~09:05 IST: Playwright E2E against production."
      owner: "zai"
      branch: "main (single-branch flow, rebased over collaborator 7a0e9a0)"
      pr: null
      claim_comment_url: "https://github.com/surendra2304/FRIDAY-Universe/issues/35#issuecomment-6842902784"
      files:
        - "FRIDAY/src/friday/voice/livekit_worker.py"
        - "FRIDAY/ui/components/VoiceCall.tsx"
      defect: "Owner report 'the voice is not working'. Live E2E probes (read-only, no fabricated states) measured: connect succeeds and an audio track flows, but time-to-first-audible-word was 20-75s and sometimes never; probe #2 found TWO agent participants in the shared room 'friday' — every call dispatched a new job while earlier agents never left (one streamed a dead track). Root causes: (1) serial entrypoint chain owner-memory recall (<=12s thread) then Gemini key probe (<=15s) then greeting sleeps (1.0s + 4.0s); (2) fixed shared room accumulating agents across calls; (3) jobs lingering after the owner left."
      acceptance:
        - "Dashboard opens a per-call room friday-<random> (token endpoint already accepted arbitrary room names — verified live before the change); reconnects within a call reuse the same room."
        - "Worker resolves owner-memory recall and the Gemini key probe CONCURRENTLY (asyncio.gather); session built with whatever resolves when both budgets return (max, not sum)."
        - "Fixed-line greeting fires the moment the session exists (1.0s pre-sleep -> 0.3s; warm realtime greeting layered at 2.5s, was 4.0s)."
        - "Session closes promptly when the last owner-* participant leaves (heartbeat 'closed'); no agent lingers into the next call."
        - "Call button disabled with reason when the worker heartbeat reports no-provider; progressive honest states 'Opening a private voice room' -> 'Line open — FRIDAY is waking up' -> 'Live — speak naturally' once the agent actually speaks."
      evidence:
        - "Pre-fix probes: run 1 — 'Speaking' label only at the 40s sample with the audio element at t=22s; run 2 — no speech within 75s, TWO audio elements (one paused, ready 0 — the dead-track agent), remote audio flowed 74s below the active-speaker threshold."
        - "Post-deploy probe (production, 2026-11-13 ~09:05 IST): tap -> line open at 3s ('Line open — FRIDAY is waking up') -> audio track attached and playing at ~5s (t=0.61) -> orb 'Speaking' + message auto-advanced to 'Live — speak naturally' by the 10s sample with 5.6s of audio played. Exactly ONE audio element (one agent per call)."
        - "CI on 63f2108: Deploy Core Fleet (Server 1) SUCCESS, Secret Scanning SUCCESS, test/docker/contracts SUCCESS, both monorepo validators SUCCESS, Lighthouse audit SUCCESS (non-blocking)."
        - "Follow-up 835fe0c (all CI green, deployed S1): intentional-end guard — the Disconnected handler used to auto-reconnect even after a deliberate End-call, resurrecting a connected-but-SILENT line (the agent session had already closed; the worker closes it when the last owner leaves) and consuming the diagnostics POST so last_session stayed empty forever (API confirmed single-worker; the report endpoint was fine). Verified live: post-fix probe — call, speak, End call: no resurrect, report posted, /api/voice/diagnostics last_session POPULATED for the first time ever (session voice-1794542304062-ikkc, 25s, honest quality 'degraded' with null rtt — never fabricated as 'good')."
      blockers: []
      next_action: "Complete and live-verified. If the owner still reports silent calls from a real device, next probe should capture browser autoplay-block events (the dock already surfaces 'Browser blocked playback — tap anywhere') and per-device mic-permission denials."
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

End of TASK-VOICE-ROOM-001 record.
