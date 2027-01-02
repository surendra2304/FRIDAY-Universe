# FRIDAY × Synthesia interactive avatar pilot

An opt-in dedicated LiveKit Python worker with Gemini Live conversational responses and Synthesia's interactive avatar audiovisual output in the same room. Uses the existing voice stack, **not** the current deployed FRIDAY worker or its private-memory/specialist/device actions. This pilot does not imply production readiness or successful live audio/video.

Sources: [official quickstart](https://developers.synthesia.io/docs/interactive-avatar-minimal-quickstart), [plugin reference](https://developers.synthesia.io/docs/ia-livekit-plugin-reference). Start the avatar before the AgentSession; retain SDK synchronization and no async fallback that can leave voice muted. Dependencies pinned separately from production.

## Local demo (explicit consent; operator-run)

1. Use a separate developer LiveKit project/room and authorized Synthesia workspace interactive avatar ID. Supply keys via your established secret manager to the **local process environment only**, not repository, URL, screenshots or chat:
   - FRIDAY_SYNTHESIA_PILOT_ENABLED=1 (unset by default)
   - FRIDAY_SYNTHESIA_PILOT_AVATAR_ID (interactive avatar ID, not normal video ID)
   - SYNTHESIA_API_KEY
   - FRIDAY_SYNTHESIA_PILOT_SIGNING_KEY (random 32+ chars, e.g. securely generated 32 random bytes as hex; distinct from all provider keys)
   - LIVEKIT_URL (wss://... or https://...; normalized to wss:// for the local browser), LIVEKIT_API_KEY, LIVEKIT_API_SECRET
   - FRIDAY_SYNTHESIA_PILOT_GEMINI_KEY (separate authorized Gemini key)
   - FRIDAY_VOICE_LIVE_MODEL (a currently available Gemini Live audio model on that key)
   - FRIDAY_VOICE_NAME optional, default Aoede
2. Inside FRIDAY, a new Python 3.12 venv: `python -m pip install -r requirements-synthesia-pilot.txt`. Run `python src/friday/voice/synthesia_pilot.py dev`. **One worker only, separate dedicated agent dispatch**; do not reload/launch multiple instances.
3. In another terminal with same pilot environment, place the pinned local browser SDK bundle in the pilot pages (do not commit generated dependency):
   `npm install --prefix /tmp/friday-avatar-browser livekit-client@2.23.0 --ignore-scripts`
   `cp /tmp/friday-avatar-browser/node_modules/livekit-client/dist/livekit-client.umd.js pilot/synthesia/`
   `python -m http.server 8080 --bind 127.0.0.1 --directory pilot/synthesia`
4. Open http://127.0.0.1:8080, then mint one join file **outside any served directory**: `python src/friday/voice/synthesia_pilot.py issue /tmp/friday-avatar-join.json`. Read consent and type START PILOT only if authorized provider use and credit consumption approved. Join token expires after 120 seconds, is limited to one random room, microphone only, and may not publish data. Do not share this file. Select it in the local page, read/acknowledge consent, start microphone. No camera/screen capture; only avatar audio/video tracks are attached. Speak naturally; stop ends room, and worker caps post-init session at 90 seconds. Delete file when finished. If Stop occurs while avatar startup is pending, the worker requests room disconnect promptly, then awaits the outstanding bounded SDK call without replay. Any startup failure or unverified cleanup closes new pilot admission for that process. Before restarting after such a failure, check the original session has actually ended in the provider/LiveKit workspace; this process-local fence is not durable and does not prove credits stopped.
5. Stop the worker and local web server, unset opt-in and clear temporary join file. Never deploy this independent pilot to production without review; a new join file is required for each attempt.

## Acceptance still required
Use non-sensitive scripted success checks with operator and actual consent: visible avatar and synchronized speech; natural English then Telugu; no canned answer; microphone off and room disconnected after Stop, page close, or interruption, including a microphone permission prompt still pending when Stop is pressed; deliberate transport failure should stop rather than retry. Confirm Synthesia workspace/session ends and actual credit impact. No live credentials, provider calls, user speech, video or credits are used in synthetic CI. Do not claim the voice-recognition, full FRIDAY integration or avatar lip synchronization is verified until actual operator test. Never grant a browser access to provider secrets.

The reusable `start_avatar_then_session` seam must be evaluated separately before integrating with the full worker: existing direct WAV publishing bypasses avatar audio routing and existing session rebuild paths can accidentally create paid duplicate avatars. Private owner memory/specialist scopes must not be implicitly enabled by avatar admission. No live rollout or production restart is authorized by this review.
