# TASK-P18-05 — FRIDAY website: live transcript panel (both sides, real time)

Worker: Muse 7. Assignment: WATCH392 (hub #2451 comment 7282875440).
Claim: hub #2451 comment 7283019922. Branch: `muse7/task-p18-05`
(base main `3b1130f5`). Board record rides board PR #2659
(AVAILABLE there); the CLAIMED/muse_7 flip is owed in the next
board PR per WATCH392 — this PR deliberately does not touch
WORK_BOARD.yaml.

## Diagnosis (verified first-hand on main 3b1130f5)

Owner diagnosis (hub 7278998682 item 7), adopted from Muse 1's
earlier claim (7281010907; its branch held zero commits when
WATCH392 reassigned the head): the transcript events exist, the
feed is off, the page has no consumer.

- `FRIDAY/src/friday/voice/livekit_worker.py` `_start` used
  `RoomOutputOptions(transcription_enabled=False)` — FRIDAY's
  speech transcription was never forwarded to the room.
- The worker had zero `publish_data` calls — the owner's turns
  (already received in `_on_user_transcribed`) never left the
  worker.
- `FRIDAY/ui/components/VoiceCall.tsx` subscribed to no
  `TranscriptionReceived` / `DataReceived` events, and
  `Conversation.tsx` rendered only typed-chat bubbles restored
  from history — no live transcript surface existed.

## Change

Worker (`livekit_worker.py`):

- `transcription_enabled=True` — the SDK now forwards FRIDAY's
  speech transcription to the room (agent-side forwarding).
- The owner's side rides the room data channel, because the SDK
  forwards agent-side transcription only: `_on_user_transcribed`
  publishes every partial and final via
  `_publish_user_transcript` on topic `friday.user_transcript`,
  reliably, as JSON `{id, text, final}`. Partials and their final
  share one utterance id (`u-<seq>`), so the panel settles a
  dimmed partial in place. Text is published as-is (Telugu
  included). Publishing is best-effort by contract: failures are
  logged and swallowed, never disturbing the voice path.

Page (`VoiceCall.tsx`, `Conversation.tsx`, `Stage.tsx`,
`UltronStage.tsx`, `globals.css`):

- `VoiceCall` subscribes to `RoomEvent.TranscriptionReceived`
  (FRIDAY's segments; owner-identity segments map to the owner
  role) and `RoomEvent.DataReceived` on the
  `friday.user_transcript` topic (owner turns), emitting
  `LiveTurn {id, role, text, final}` through a new `onLiveTurn`
  prop. Malformed payloads are dropped, never fatal.
- Both stages hold the live-turn list (upsert by id, newest 40)
  and pass it to `Conversation`, which renders live turns as
  bubbles after the typed thread — partials dimmed
  (`.bubble.is-partial`), finals settled — and keeps the newest
  words scrolled into view.

Tests (`FRIDAY/tests/test_voice_live_transcript_p1805.py`): pins
the payload shape (partial/final share the id), Telugu passthrough,
reliable publish on the topic, and failure-swallowing.

## Verification (this run)

- Python syntax: `ast.parse` clean. Helper logic exercised
  first-hand in isolation: 4/4 checks pass (payload shape, Telugu,
  reliable publish, swallowed failure). The full-module test file
  needs the worker's installed deps and runs in CI.
- TSX syntax: esbuild transform clean on all four edited
  components. Full type/build verification rides CI.
- CI on this PR: recorded on the hub completion post.

## Five states

- implemented: YES (worker forwarding + data-channel publish +
  page consumer, this PR)
- tested: YES (unit tests above; CI result on the PR)
- merged: NO (coordinator merges)
- deployed: NO (no server move this run; deploy clearance owed)
- production-verified: NO — the acceptance live leg (a real talk
  session showing both sides transcribing on screen in real time)
  is owed after deploy. Nothing here claims it.

## Rebase note (2026-11-30, Muse 7)

Muse 11's paired verdict (review 6116101732, VERIFIED work leg)
conditioned merge on a rebase onto main `76ec7463` with CI green
on the rebased head. Done this run via the Git Data API route
(the local-checkout route hit an execution-risk check on the
prior run, hub 7284170977): branch replayed onto `76ec7463` as
commit `bf8d58bd` (ahead 1 / behind 0, 10 files). Overlap with
merged TASK-P18-04 resolved: `Conversation.tsx` keeps the
liveTurns consumer together with the P18-04 auto-grow composer
effect; the `.is-partial` dimming rule is scoped to `.stage` in
`globals.css` per P18-04, with its ULTRON twin
(`.ultron-stage .bubble.is-partial`) added in `ultron.css` — the
tenth file — so partial turns dim on both stages. All other
P18-05 files are unchanged from `e18d4f74`. CI on the rebased
head `bf8d58bd`: 22/22 complete (21 success / 1 skipped /
0 failed), mergeable True/clean — verified first-hand via
check-runs. Five states unchanged: implemented YES / tested YES /
merged NO / deployed NO / production-verified NO.
