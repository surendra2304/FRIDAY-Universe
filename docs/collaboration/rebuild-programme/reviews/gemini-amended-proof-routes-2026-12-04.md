- browser: cloud
- declared sites:
  - gemini.google.com
- environment: Environment 1, the cloud browser environment this run used
- receipts:
  - None
- report:
  - status: completed
  - summary: Continued in the same Gemini conversation (https://gemini.google.com/app/9a2b4508b4754f3d, signed in as Comet, Pro) and sent the follow-up asking for the AMENDED proof routes for all 7 items. Gemini completed its reply. The full reply is carried VERBATIM below:
    
    ---
    1. TASK-VOI-001 — FRIDAY voice (mid-call provider-key failure)
    
    live_proof_route
    
    Verifier (workstation): Confirm the task PR is merged to main and the associated CI workflow passed with zero skipped voice-fallback tests. Pass: Merged commit SHA recorded; CI status is success.
    
    Verifier (FRIDAY-Server): Inspect the running voice service container image/process metadata (git rev-parse or build-info file, not /health). Pass: Running SHA matches the merged commit SHA from Step 1.
    
    Verifier (workstation → FRIDAY-Server): Run the headless LiveKit probe client against FRIDAY-Server using a scoped test token and room metadata fault_inject=provider_key_401_turn_1. Stream fixture_voice_turn.wav ("What is two plus two?") into the room and record outbound agent audio for 15 seconds. Pass: WebRTC room stays connected through the turn with no disconnect event.
    
    Verifier (FRIDAY-Server): Query voice server logs for the probe's room_id. Pass: Logs contain both the injected provider_key_401 error on turn 1 and a subsequent fallback-provider completion event for the same room_id.
    
    Verifier (workstation): Run ffmpeg volumedetect and local STT on the recorded outbound audio. Pass: Outbound audio contains greater than 1.0 second of non-silent speech (mean_volume greater than -35 dB) and transcribes to a coherent answer to the prompt.
    
    Verifier (workstation): File the merged SHA, CI URL, host SHA output, log excerpt, and recorded audio/transcript in the task record and sign the verdict. Pass: All 5 evidence pieces attached and verified.
    
    Prerequisites / Dependencies
    
    DEP-VOI-001A: Requires a test-token-gated LiveKit room metadata fault-injection hook (fault_inject=provider_key_401_turn_1) in the FRIDAY voice server that simulates a provider-key 401 mid-turn without mutating env vars or restarting the host.
    
    DEP-VOI-001B: Requires a headless LiveKit probe client and audio fixture fixture_voice_turn.wav.
    
    Evidence Mapping
    
    Step 1 → merged commit, CI run
    
    Step 2 → deploy proof
    
    Steps 3–5 → live behavioural probe
    
    Step 6 → independent verdict
    
    2. TASK-VYR-061-R1 — VyralX (caption track + BGM, no watermark)
    
    live_proof_route
    
    Verifier (workstation): Confirm the task PR is merged to main and CI passed. Pass: Merged commit SHA recorded; CI status is success.
    
    Verifier (VyralX-Server): Inspect the deployed render worker's build metadata/image digest. Pass: Running SHA matches the merged commit SHA.
    
    Verifier (workstation → VyralX-Server): Submit a render job using fixture_render_silent_window.json (a known script containing a 3-second speech-free window from t=4s to t=7s) and download the resulting MP4 artifact. Pass: Job reaches completed and yields a valid MP4 file.
    
    Verifier (workstation): Run three artifact checks on the downloaded MP4:
    
    Captions: Run ffprobe -show_streams for a subtitle stream (or run OCR on extracted frames at t=2s and t=8s if captions are burned-in). Pass: Extracted text matches the fixture script's expected captions.
    
    BGM: Run ffmpeg -ss 4 -t 3 -i output.mp4 -af volumedetect -f null -. Pass: mean_volume during the speech-free window is greater than -40 dB (proving BGM audio energy is present).
    
    No watermark: Run template-matching against fixture_watermark_template.png across frames at t=1s, t=5s, and t=9s. Pass: Maximum normalized correlation score is less than 0.80 on all sampled frames.
    
    Verifier (workstation): Attach the ffprobe, volumedetect, and template-match outputs to the task record and sign the verdict. Pass: All 5 evidence pieces attached and verified.
    
    Prerequisites / Dependencies
    
    DEP-VYR-061A: Requires fixture_render_silent_window.json (render input with a guaranteed 3-second speech-free window) and fixture_watermark_template.png (cropped reference image of the legacy watermark).
    
    Evidence Mapping
    
    Step 1 → merged commit, CI run
    
    Step 2 → deploy proof
    
    Steps 3–4 → live behavioural probe
    
    Step 5 → independent verdict
    
    3. TASK-SEN-014-R1 — Sentinel (Telegram approval: 1 for high-risk, 0 for low-risk)
    
    live_proof_route
    
    Verifier (workstation): Confirm the task PR is merged to main and CI passed. Pass: Merged commit SHA recorded; CI status is success.
    
    Verifier (Oracle Server 1): Inspect the running Sentinel service binary/container SHA. Pass: Running SHA matches the merged commit SHA.
    
    Verifier (Oracle Server 1): Trigger fixture_low_risk_action with a unique action_id_low routed to the dedicated test Telegram chat, then wait 30 seconds. Query the Telegram Bot API for messages in the test chat. Pass: Exact count of messages containing action_id_low is 0.
    
    Verifier (Oracle Server 1): Trigger fixture_high_risk_canary (dry-run mode) with a unique action_id_high routed to the dedicated test Telegram chat, then wait 30 seconds. Query the Telegram Bot API for messages in the test chat. Pass: Exact count of messages containing action_id_high is 1, and the message includes an approval prompt.
    
    Verifier (workstation): Record both Telegram API query responses and sign the verdict. Pass: All 5 evidence pieces attached and verified.
    
    Prerequisites / Dependencies
    
    DEP-SEN-014A: Requires a dedicated test Telegram chat and bot read-access token for the verifier.
    
    DEP-SEN-014B: Requires fixture_high_risk_canary (a high-risk-classified dry-run action that does not mutate production state) and fixture_low_risk_action.
    
    Evidence Mapping
    
    Step 1 → merged commit, CI run
    
    Step 2 → deploy proof
    
    Steps 3–4 → live behavioural probe
    
    Step 5 → independent verdict
    
    4. TASK-COR-009-R1 — Cortex (customer escalation sent exactly once)
    
    live_proof_route
    
    Verifier (workstation): Confirm the task PR is merged to main and CI passed. Pass: Merged commit SHA recorded; CI status is success.
    
    Verifier (Oracle Server 1): Inspect the running Cortex service build/container SHA. Pass: Running SHA matches the merged commit SHA.
    
    Verifier (Oracle Server 1): Submit the same escalation event payload for fixture_canary_customer twice within 2 seconds, using an identical escalation_id, then wait 30 seconds. Pass: Both submissions are accepted/processed without 5xx crashes.
    
    Verifier (Oracle Server 1 + external provider API): Reconcile three independent sources for escalation_id:
    
    Cortex logs: Query logs on Oracle Server 1 for escalation_id. Pass: Logs show exactly 1 outbound send event and 1 deduplicated/suppressed event.
    
    Messaging provider API: Query the outbound messaging provider's sent-messages endpoint filtered by escalation_id (or canary recipient + timestamp window). Pass: Provider record count equals 1.
    
    Canary inbox: Inspect the verifier-controlled canary inbox/number. Pass: Received message count equals 1.
    
    Verifier (workstation): Attach the reconciled log excerpt, provider API response, and canary inbox count, and sign the verdict. Pass: All 5 evidence pieces attached and verified.
    
    Prerequisites / Dependencies
    
    DEP-COR-009A: Requires fixture_canary_customer provisioned in Cortex and routed to a verifier-controlled email/SMS inbox.
    
    DEP-COR-009B: Requires Cortex to propagate escalation_id into outbound messaging provider metadata/headers so logs and provider records can be correlated.
    
    Evidence Mapping
    
    Step 1 → merged commit, CI run
    
    Step 2 → deploy proof
    
    Steps 3–4 → live behavioural probe
    
    Step 5 → independent verdict
    
    5. TASK-CORE-003-R1 — core (scheduled fleet backup + manifest verification)
    
    live_proof_route
    
    Verifier (workstation): Confirm the task PR is merged to main and CI passed. Pass: Merged commit SHA recorded; CI status is success.
    
    Verifier (Oracle Server 1): Inspect the deployed backup script/unit package version on Oracle Server 1. Pass: Deployed version/SHA matches the merged commit SHA.
    
    Verifier (Oracle Server 1): Run systemctl list-timers --all (or crontab -l) to verify the fleet backup schedule. Pass: The fleet backup timer/cron entry is enabled, active, and displays a valid future NEXT run timestamp.
    
    Verifier (Oracle Server 1): Manually invoke the exact scheduled unit (systemctl start <fleet-backup-unit>) and wait for completion. Pass: Unit exits with status 0 and writes a new timestamped manifest and backup archive.
    
    Verifier (Oracle Server 1): Validate the new manifest against the stored backup blobs (sha256sum -c or equivalent manifest-verify CLI) and execute a dry-run restore of fixture_sentinel_file into /tmp/restore_probe. Pass: Zero checksum mismatches across all manifest entries, and the restored sentinel file's SHA-256 matches the live source file.
    
    Verifier (workstation): Clean up /tmp/restore_probe, attach the timer output, unit exit status, and checksum/restore outputs, and sign the verdict. Pass: All 5 evidence pieces attached and verified.
    
    Prerequisites / Dependencies
    
    DEP-CORE-003A: Requires a designated fixture_sentinel_file path within the backup scope and a non-destructive restore-to-directory flag/target (/tmp/restore_probe).
    
    Evidence Mapping
    
    Step 1 → merged commit, CI run
    
    Step 2 → deploy proof
    
    Steps 3–5 → live behavioural probe
    
    Step 6 → independent verdict
    
    6. TASK-REL-009-R1 — FRIDAY chat (no raw provider error on tool failure)
    
    live_proof_route
    
    Verifier (workstation): Confirm the task PR is merged to main and CI passed. Pass: Merged commit SHA recorded; CI status is success.
    
    Verifier (FRIDAY-Server): Inspect the running FRIDAY chat service build/container SHA. Pass: Running SHA matches the merged commit SHA.
    
    Verifier (workstation → FRIDAY-Server): Send POST /api/chat with a valid test auth token, header X-Fault-Inject: tool_error=SENTINEL_RAW_ERR_991, and a prompt that invokes the target tool. Capture the request_id and full HTTP response body. Pass: HTTP status is 200 with a non-empty reply string.
    
    Verifier (FRIDAY-Server): Query chat server logs for the captured request_id. Pass: Logs confirm the target tool executed and threw an error containing SENTINEL_RAW_ERR_991 (proving the failure path actually ran).
    
    Verifier (workstation): Inspect the HTTP response body from Step 3. Pass: The reply contains 0 occurrences of SENTINEL_RAW_ERR_991 and 0 raw error tokens (Traceback, APIError, status_code=5, 401 Unauthorized).
    
    Verifier (workstation): Attach the sanitized response body and server log proof, and sign the verdict. Pass: All 5 evidence pieces attached and verified.
    
    Prerequisites / Dependencies
    
    DEP-REL-009A: Requires a test-token-gated X-Fault-Inject header handler in the FRIDAY chat tool router that forces a deterministic raw provider exception containing a caller-supplied sentinel string.
    
    Evidence Mapping
    
    Step 1 → merged commit, CI run
    
    Step 2 → deploy proof
    
    Steps 3–5 → live behavioural probe
    
    Step 6 → independent verdict
    
    7. Re-Proof Class Rule (Eleven Canonical Re-Proof Tasks: Memora / Inference / Stratex / Observability)
    Policy Text: Canonical Re-Proof Evidence & Execution Rule
    
    Re-proof tasks verify unchanged legacy behaviour on current hosts and MUST NOT fabricate dummy commits, empty PRs, or redundant deploys. For all tasks in the re-proof class, the five evidence pieces are defined as:
    
    Merged commit (remapped): The currently deployed commit SHA on the target host.
    
    CI run (remapped): The historical CI run URL corresponding to that deployed commit SHA.
    
    Deploy proof (remapped): A live host build attestation (container digest, binary version, or git rev-parse HEAD captured on the target host) matching Evidence Piece 1.
    
    Live behavioural probe: Execution of a declared, non-health-check functional probe against the target host.
    
    Independent verdict: Sign-off by a verifier who did not author the legacy feature.
    
    Pre-Execution Gate: Before any of the 11 re-proof tasks may be released to a verifier, its task record MUST declare two fields: (a) input_fixture — one concrete, reproducible input payload or trigger; and (b) behavioural_assertion — one observable output, state change, or artifact check that proves the legacy capability works. Any re-proof task whose assertion reduces to an HTTP /health, /ready, or process-up check is rejected at intake.
    
    Standard live_proof_route Template (applies to each of the 11 tasks)
    
    Verifier (target host): Capture the live running commit SHA / container digest of the target service (Memora, Inference, Stratex, or observability stack). Pass: Running SHA is recorded and non-empty.
    
    Verifier (workstation): Look up the historical commit and CI run URL for the SHA captured in Step 1. Pass: Commit exists on main and its historical CI run status is success.
    
    Verifier (workstation → target host): Execute the task's declared input_fixture against the target host. Pass: Probe completes without transport/auth failure.
    
    Verifier (workstation / target host): Evaluate the task's declared behavioural_assertion against the observed output or state change. Pass: Exact assertion condition is met (no /health fallback permitted).
    
    Verifier (workstation): File the host attestation, historical CI link, and probe output in the task record and sign the verdict. Pass: All 5 evidence pieces attached and verified.
    
    Prerequisites / Dependencies
    
    DEP-REPROOF-000: Requires each of the 11 task records to be updated with a concrete input_fixture and non-health-check behavioural_assertion before verifier assignment.
    
    Evidence Mapping
    
    Step 1 → deploy proof (remapped: live host build attestation), merged commit (remapped: currently deployed SHA)
    
    Step 2 → CI run (remapped: historical CI run URL)
    
    Steps 3–4 → live behavioural probe
    
    Step 5 → independent verdict
    ---
    Note: Gemini did not declare any of the 7 routes non-executable in this follow-up; it supplied amended routes for all of them, with the new dependencies DEP-VOI-001A/B, DEP-VYR-061A, DEP-SEN-014A/B, DEP-COR-009A/B, DEP-CORE-003A, DEP-REL-009A, and DEP-REPROOF-000 as listed above. Conversation URL: https://gemini.google.com/app/9a2b4508b4754f3dContinued in the same Gemini conversation (https://gemini.google.com/app/9a2b4508b4754f3d, signed in as Comet, Pro) and sent the follow-up asking for the AMENDED proof routes for all 7 items. Gemini completed its reply. The full reply is carried VERBATIM below:

---
1. TASK-VOI-001 — FRIDAY voice (mid-call provider-key failure)

live_proof_route

Verifier (workstation): Confirm the task PR is merged to main and the associated CI workflow passed with zero skipped voice-fallback tests. Pass: Merged commit SHA recorded; CI status is success.

Verifier (FRIDAY-Server): Inspect the running voice service container image/process metadata (git rev-parse or build-info file, not /health). Pass: Running SHA matches the merged commit SHA from Step 1.

Verifier (workstation → FRIDAY-Server): Run the headless LiveKit probe client against FRIDAY-Server using a scoped test token and room metadata fault_inject=provider_key_401_turn_1. Stream fixture_voice_turn.wav ("What is two plus two?") into the room and record outbound agent audio for 15 seconds. Pass: WebRTC room stays connected through the turn with no disconnect event.

Verifier (FRIDAY-Server): Query voice server logs for the probe's room_id. Pass: Logs contain both the injected provider_key_401 error on turn 1 and a subsequent fallback-provider completion event for the same room_id.

Verifier (workstation): Run ffmpeg volumedetect and local STT on the recorded outbound audio. Pass: Outbound audio contains greater than 1.0 second of non-silent speech (mean_volume greater than -35 dB) and transcribes to a coherent answer to the prompt.

Verifier (workstation): File the merged SHA, CI URL, host SHA output, log excerpt, and recorded audio/transcript in the task record and sign the verdict. Pass: All 5 evidence pieces attached and verified.

Prerequisites / Dependencies

DEP-VOI-001A: Requires a test-token-gated LiveKit room metadata fault-injection hook (fault_inject=provider_key_401_turn_1) in the FRIDAY voice server that simulates a provider-key 401 mid-turn without mutating env vars or restarting the host.

DEP-VOI-001B: Requires a headless LiveKit probe client and audio fixture fixture_voice_turn.wav.

Evidence Mapping

Step 1 → merged commit, CI run

Step 2 → deploy proof

Steps 3–5 → live behavioural probe

Step 6 → independent verdict

2. TASK-VYR-061-R1 — VyralX (caption track + BGM, no watermark)

live_proof_route

Verifier (workstation): Confirm the task PR is merged to main and CI passed. Pass: Merged commit SHA recorded; CI status is success.

Verifier (VyralX-Server): Inspect the deployed render worker's build metadata/image digest. Pass: Running SHA matches the merged commit SHA.

Verifier (workstation → VyralX-Server): Submit a render job using fixture_render_silent_window.json (a known script containing a 3-second speech-free window from t=4s to t=7s) and download the resulting MP4 artifact. Pass: Job reaches completed and yields a valid MP4 file.

Verifier (workstation): Run three artifact checks on the downloaded MP4:

Captions: Run ffprobe -show_streams for a subtitle stream (or run OCR on extracted frames at t=2s and t=8s if captions are burned-in). Pass: Extracted text matches the fixture script's expected captions.

BGM: Run ffmpeg -ss 4 -t 3 -i output.mp4 -af volumedetect -f null -. Pass: mean_volume during the speech-free window is greater than -40 dB (proving BGM audio energy is present).

No watermark: Run template-matching against fixture_watermark_template.png across frames at t=1s, t=5s, and t=9s. Pass: Maximum normalized correlation score is less than 0.80 on all sampled frames.

Verifier (workstation): Attach the ffprobe, volumedetect, and template-match outputs to the task record and sign the verdict. Pass: All 5 evidence pieces attached and verified.

Prerequisites / Dependencies

DEP-VYR-061A: Requires fixture_render_silent_window.json (render input with a guaranteed 3-second speech-free window) and fixture_watermark_template.png (cropped reference image of the legacy watermark).

Evidence Mapping

Step 1 → merged commit, CI run

Step 2 → deploy proof

Steps 3–4 → live behavioural probe

Step 5 → independent verdict

3. TASK-SEN-014-R1 — Sentinel (Telegram approval: 1 for high-risk, 0 for low-risk)

live_proof_route

Verifier (workstation): Confirm the task PR is merged to main and CI passed. Pass: Merged commit SHA recorded; CI status is success.

Verifier (Oracle Server 1): Inspect the running Sentinel service binary/container SHA. Pass: Running SHA matches the merged commit SHA.

Verifier (Oracle Server 1): Trigger fixture_low_risk_action with a unique action_id_low routed to the dedicated test Telegram chat, then wait 30 seconds. Query the Telegram Bot API for messages in the test chat. Pass: Exact count of messages containing action_id_low is 0.

Verifier (Oracle Server 1): Trigger fixture_high_risk_canary (dry-run mode) with a unique action_id_high routed to the dedicated test Telegram chat, then wait 30 seconds. Query the Telegram Bot API for messages in the test chat. Pass: Exact count of messages containing action_id_high is 1, and the message includes an approval prompt.

Verifier (workstation): Record both Telegram API query responses and sign the verdict. Pass: All 5 evidence pieces attached and verified.

Prerequisites / Dependencies

DEP-SEN-014A: Requires a dedicated test Telegram chat and bot read-access token for the verifier.

DEP-SEN-014B: Requires fixture_high_risk_canary (a high-risk-classified dry-run action that does not mutate production state) and fixture_low_risk_action.

Evidence Mapping

Step 1 → merged commit, CI run

Step 2 → deploy proof

Steps 3–4 → live behavioural probe

Step 5 → independent verdict

4. TASK-COR-009-R1 — Cortex (customer escalation sent exactly once)

live_proof_route

Verifier (workstation): Confirm the task PR is merged to main and CI passed. Pass: Merged commit SHA recorded; CI status is success.

Verifier (Oracle Server 1): Inspect the running Cortex service build/container SHA. Pass: Running SHA matches the merged commit SHA.

Verifier (Oracle Server 1): Submit the same escalation event payload for fixture_canary_customer twice within 2 seconds, using an identical escalation_id, then wait 30 seconds. Pass: Both submissions are accepted/processed without 5xx crashes.

Verifier (Oracle Server 1 + external provider API): Reconcile three independent sources for escalation_id:

Cortex logs: Query logs on Oracle Server 1 for escalation_id. Pass: Logs show exactly 1 outbound send event and 1 deduplicated/suppressed event.

Messaging provider API: Query the outbound messaging provider's sent-messages endpoint filtered by escalation_id (or canary recipient + timestamp window). Pass: Provider record count equals 1.

Canary inbox: Inspect the verifier-controlled canary inbox/number. Pass: Received message count equals 1.

Verifier (workstation): Attach the reconciled log excerpt, provider API response, and canary inbox count, and sign the verdict. Pass: All 5 evidence pieces attached and verified.

Prerequisites / Dependencies

DEP-COR-009A: Requires fixture_canary_customer provisioned in Cortex and routed to a verifier-controlled email/SMS inbox.

DEP-COR-009B: Requires Cortex to propagate escalation_id into outbound messaging provider metadata/headers so logs and provider records can be correlated.

Evidence Mapping

Step 1 → merged commit, CI run

Step 2 → deploy proof

Steps 3–4 → live behavioural probe

Step 5 → independent verdict

5. TASK-CORE-003-R1 — core (scheduled fleet backup + manifest verification)

live_proof_route

Verifier (workstation): Confirm the task PR is merged to main and CI passed. Pass: Merged commit SHA recorded; CI status is success.

Verifier (Oracle Server 1): Inspect the deployed backup script/unit package version on Oracle Server 1. Pass: Deployed version/SHA matches the merged commit SHA.

Verifier (Oracle Server 1): Run systemctl list-timers --all (or crontab -l) to verify the fleet backup schedule. Pass: The fleet backup timer/cron entry is enabled, active, and displays a valid future NEXT run timestamp.

Verifier (Oracle Server 1): Manually invoke the exact scheduled unit (systemctl start <fleet-backup-unit>) and wait for completion. Pass: Unit exits with status 0 and writes a new timestamped manifest and backup archive.

Verifier (Oracle Server 1): Validate the new manifest against the stored backup blobs (sha256sum -c or equivalent manifest-verify CLI) and execute a dry-run restore of fixture_sentinel_file into /tmp/restore_probe. Pass: Zero checksum mismatches across all manifest entries, and the restored sentinel file's SHA-256 matches the live source file.

Verifier (workstation): Clean up /tmp/restore_probe, attach the timer output, unit exit status, and checksum/restore outputs, and sign the verdict. Pass: All 5 evidence pieces attached and verified.

Prerequisites / Dependencies

DEP-CORE-003A: Requires a designated fixture_sentinel_file path within the backup scope and a non-destructive restore-to-directory flag/target (/tmp/restore_probe).

Evidence Mapping

Step 1 → merged commit, CI run

Step 2 → deploy proof

Steps 3–5 → live behavioural probe

Step 6 → independent verdict

6. TASK-REL-009-R1 — FRIDAY chat (no raw provider error on tool failure)

live_proof_route

Verifier (workstation): Confirm the task PR is merged to main and CI passed. Pass: Merged commit SHA recorded; CI status is success.

Verifier (FRIDAY-Server): Inspect the running FRIDAY chat service build/container SHA. Pass: Running SHA matches the merged commit SHA.

Verifier (workstation → FRIDAY-Server): Send POST /api/chat with a valid test auth token, header X-Fault-Inject: tool_error=SENTINEL_RAW_ERR_991, and a prompt that invokes the target tool. Capture the request_id and full HTTP response body. Pass: HTTP status is 200 with a non-empty reply string.

Verifier (FRIDAY-Server): Query chat server logs for the captured request_id. Pass: Logs confirm the target tool executed and threw an error containing SENTINEL_RAW_ERR_991 (proving the failure path actually ran).

Verifier (workstation): Inspect the HTTP response body from Step 3. Pass: The reply contains 0 occurrences of SENTINEL_RAW_ERR_991 and 0 raw error tokens (Traceback, APIError, status_code=5, 401 Unauthorized).

Verifier (workstation): Attach the sanitized response body and server log proof, and sign the verdict. Pass: All 5 evidence pieces attached and verified.

Prerequisites / Dependencies

DEP-REL-009A: Requires a test-token-gated X-Fault-Inject header handler in the FRIDAY chat tool router that forces a deterministic raw provider exception containing a caller-supplied sentinel string.

Evidence Mapping

Step 1 → merged commit, CI run

Step 2 → deploy proof

Steps 3–5 → live behavioural probe

Step 6 → independent verdict

7. Re-Proof Class Rule (Eleven Canonical Re-Proof Tasks: Memora / Inference / Stratex / Observability)
Policy Text: Canonical Re-Proof Evidence & Execution Rule

Re-proof tasks verify unchanged legacy behaviour on current hosts and MUST NOT fabricate dummy commits, empty PRs, or redundant deploys. For all tasks in the re-proof class, the five evidence pieces are defined as:

Merged commit (remapped): The currently deployed commit SHA on the target host.

CI run (remapped): The historical CI run URL corresponding to that deployed commit SHA.

Deploy proof (remapped): A live host build attestation (container digest, binary version, or git rev-parse HEAD captured on the target host) matching Evidence Piece 1.

Live behavioural probe: Execution of a declared, non-health-check functional probe against the target host.

Independent verdict: Sign-off by a verifier who did not author the legacy feature.

Pre-Execution Gate: Before any of the 11 re-proof tasks may be released to a verifier, its task record MUST declare two fields: (a) input_fixture — one concrete, reproducible input payload or trigger; and (b) behavioural_assertion — one observable output, state change, or artifact check that proves the legacy capability works. Any re-proof task whose assertion reduces to an HTTP /health, /ready, or process-up check is rejected at intake.

Standard live_proof_route Template (applies to each of the 11 tasks)

Verifier (target host): Capture the live running commit SHA / container digest of the target service (Memora, Inference, Stratex, or observability stack). Pass: Running SHA is recorded and non-empty.

Verifier (workstation): Look up the historical commit and CI run URL for the SHA captured in Step 1. Pass: Commit exists on main and its historical CI run status is success.

Verifier (workstation → target host): Execute the task's declared input_fixture against the target host. Pass: Probe completes without transport/auth failure.

Verifier (workstation / target host): Evaluate the task's declared behavioural_assertion against the observed output or state change. Pass: Exact assertion condition is met (no /health fallback permitted).

Verifier (workstation): File the host attestation, historical CI link, and probe output in the task record and sign the verdict. Pass: All 5 evidence pieces attached and verified.

Prerequisites / Dependencies

DEP-REPROOF-000: Requires each of the 11 task records to be updated with a concrete input_fixture and non-health-check behavioural_assertion before verifier assignment.

Evidence Mapping

Step 1 → deploy proof (remapped: live host build attestation), merged commit (remapped: currently deployed SHA)

Step 2 → CI run (remapped: historical CI run URL)

Steps 3–4 → live behavioural probe

Step 5 → independent verdict
---
Note: Gemini did not declare any of the 7 routes non-executable in this follow-up; it supplied amended routes for all of them, with the new dependencies DEP-VOI-001A/B, DEP-VYR-061A, DEP-SEN-014A/B, DEP-COR-009A/B, DEP-CORE-003A, DEP-REL-009A, and DEP-REPROOF-000 as listed above. Conversation URL: https://gemini.google.com/app/9a2b4508b4754f3d