# Gemini Live 1 / Transcribe Live 1 migration preflight (not deployed)

This isolated review directory runs with the installed pinned google-genai 2.33.0.
No network, API key resolution, real audio, worker activation, or cost is needed:

    python -m unittest -v

## Why not switch the live model environment variable?

Google's current Gemini Live 1 Bidi specification rejects setup.history_config
and role:model client_content turns. The pinned LiveKit 1.8.10 Google plugin
can replay those turns and uses a model-role inline instruction by default for
a model not named 3.1/3.8. A runtime adapter must explicitly preserve the
existing system-instruction/tool authority, owner typing, resumption and
fail-closed stale context behavior. The fixture does not replace that adapter.

## Dedicated transcription design

The official Gemini Transcribe Live 1 model is recognition-only, with interim
and final fields, support for 16k PCM, and English/Telugu auto-detection.
The pinned LiveKit beta Gemini STT plugin converts pending interim to final on
a turn/generation-complete event; that behavior must not be used for action
dispatch. A strict gate accepts only dedicated input_transcription, never
interim/model-turn, and does not invent language tags. The gate is bound to one
room generation, connection epoch and utterance. It cannot be rearmed within
a connection: there is no reliable turn ID in the pinned event schema, so a
late provider final could otherwise be mistaken for the next utterance. An
exclusive source selector prevents processing both realtime and dedicated
ASR for the same turn. These are protocol constraints, not authentication.
Existing owner/guest scope and action confirmation remain authoritative.

Tradeoff: a one-utterance connection adds startup latency; it also needs
bounded endpointing, preserved onset, transport authorization, cleanup,
and actual measurement. Multiple conflicting finals before local EOS fail
closed rather than guessing. The reviewed prototype does not initiate
connections or retain audio. It is not an integrated voice fix.

## Rollout blockers

- Verify configured account entitlement and no-cost usage, with no new paid
  service activation.
- Free tiers permit provider product improvement; no owner/private audio or
  instructions should be sent without appropriate authorization and privacy
  scope. Only one bounded synthetic test after explicit review.
- Integrate owner typed and dedicated/realtime source selection without
  duplicate speech dispatch; preserve existing authentication and tool gates.
- Measure real provider final, response delivery, Telugu/English and call
  closure; native fixture results do not prove actual provider recognition.
- Maintain exact worker rollback, authoritative zero-room drain and separate
  API/UI service health.

References:
- https://aistudio.google.com/docs/models/gemini-live-1
- https://aistudio.google.com/docs/live-api/capabilities
- https://aistudio.google.com/docs/models/gemini-transcribe-live-1
- https://aistudio.google.com/docs/live-api/live-transcribe

## Injected integration exercise

The review lane and VAD source adapters are dependency-injected, not imported
by the deployed worker. Tests exercise the actual pinned Google AsyncSession
against a fake in-memory WebSocket to prove serialization, ordering, strict
provider final handling, cancellation, stale-room rejection, and one
observe-final / generate-reply callback. Pinned LiveKit VADEvent/RTC frames
exercise START onset preservation and new INFERENCE_DONE samples without
duplicate END whole-buffer replay. The supplied RTC participant, privacy
approval, client connection factory, and existing scoped authority callback
must be wired and reviewed before any real invocation.

The room bridge prototype requires a separate explicit authorization callback,
default denies even an owner-looking identity, checks sole actual RTC peer
SID/identity/metadata, exact microphone publication/track and current
AgentSession, and disables native audio while leaving native text enabled.
It monitors revocation while idle and reuses the worker's native cleanup.
A network-free actual LocalAudioTrack/AudioStream + installed Silero test
returns FFI subscribers to baseline. Run from this directory with the FRIDAY
source directory on PYTHONPATH (for the existing cleanup helper).
It is deliberately not wired to the production worker admission or watchdog:
those integrations require verified privacy scope and account entitlement.

Authority lifetime: each new local VAD-positive START synchronously clears
the prior speech authority before awaiting a new final, even if the new
speech times out. Revocation/track loss/reconnect/close also clears authority.
The worker callback must clear current-call control and owner read state
without granting identity or adding a fake SDK transcript event. The
currently separate device-action SDK listener must remain disabled on
dedicated rooms unless independently integrated with the verified capture
contract and explicitly reviewed/approved. Invalidation callback failure
must close the associated scoped worker session, not leave prior authority
usable. These constraints are integration requirements, not deployed claims.

## Privacy admission contract

The review receipt signer requires independently verified, explicit consent
for this model/purpose and verified cost-free entitlement; it must never
sign caller-supplied flags or infer either from owner login or public prices.
The verifier binds exact RTC room/generation, peer SID, microphone track SID,
model and short expiry; requires explicit revocation check and an **atomic
cross-worker** nonce claim supplied by the admission service, not an in-process
cache. Use a separate model-privacy signing key, never an existing owner/device
key, and do not put raw consent records or private audio in a token. The
fixture uses a synthetic key and mocks only; no real receipts or entitlement
were verified. The actual issuer, consent UX, cross-worker replay store,
revocation service and worker integration remain unimplemented.
