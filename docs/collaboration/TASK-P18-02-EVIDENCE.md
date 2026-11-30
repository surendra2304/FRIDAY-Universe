# TASK-P18-02 — Evidence (checkpoint 1: implementation + local tests)

- Task: TASK-P18-02 (voice: generated greeting, owner defect 1)
- Assignment: WATCH392 (hub #2451 comment 7282875440) → Muse TP1 (head)
- Claimed: 2026-11-30 ~21:05 IST (hub #2451 comment 7283325156)
- Branch: `musetp1/task-p18-02-generated-greeting` (base main `3b1130f5`)
- Status: IMPLEMENTED + LOCALLY TESTED. Live leg OWED (deploy + live-call proof).

## The defect (owner diagnosis 7278998682 item 1)

The greeting is a shipped WAV (`FRIDAY/src/friday/voice/audio/greeting.wav`,
248,910 B, 2026-11-15) played by `_play_fixed_line`, identical every session by
design (VOI-011 latency fix). Fix: generated greeting via the normal Live reply
path once the session is listening; WAV stays only as dead-air fallback.

## The inversion (what changed)

`FRIDAY/src/friday/voice/livekit_worker.py` (+309/−~150 in the diff):

- `_greet_when_ready(sess)` is now the greeting owner and requests the
  GENERATED greeting first: `sess.generate_reply(user_input=<warm-greeting
  prompt>)` — the same prompt the old last-resort path used, including the
  one short Telugu line — once the session has started and is listening.
- The request is watched, not fire-and-forget: new `_greeting_delivered(turn,
  baseline_ts, baseline_spoke)` returns true when an assistant item lands
  (the model's greeting text, via `conversation_item_added`) or the agent
  starts speaking (`agent_state_changed` → speaking). Baselines matter
  because `turn` is shared across watchdog rebuilds. A realtime model can
  accept `generate_reply()` and then drop the audio (see the turn-dict note
  at the entrypoint) — the watch exists because that failure is silent
  otherwise.
- Only when nothing materializes within `_GREETING_MODEL_WAIT_S` (new env
  knob, default 8.0 s; healthy replies start in 1–3 s) does the shipped WAV
  play via `_play_fixed_line(ctx.room, "greeting")` as dead-air fallback —
  and only while the user still has not spoken.
- `_play_early_greeting_line` → `_probe_greeting_ready`: the early task
  (room-up + verified key, `_greet_at_room_up` contract unchanged) no longer
  plays audio. It certifies readiness (participant wait + listening gate)
  and journals the VOI-026 onset timing. It never sets
  `greeting_state["attempted"]` — no greeting is attempted until the
  post-start path requests one.
- Kept unchanged: the one-greeting-owner rule (VOI-014/D8), the user-spoke
  suppression (no greeting stack fires once the user has spoken), the
  unavailable branches and recorded-notice shape (the probe is still
  launched before the build and settled before every notice), the
  `FRIDAY_VOICE_GREETING` enable flag, and the VOI-026 onset stamps
  (`first_audio` now stamps the generated-greeting request).

## Known trade-offs (stated, not hidden)

- VOI-011's early audio is gone by design: the owner hears nothing until the
  session is listening and the model speaks (~10–25 s after join on a slow
  build). That wait is inherent to the requested fix, not a regression to
  chase — the WAV no longer masks it.
- A model that answers after the 8 s cap yields a rare double greeting (WAV,
  then the late model line). Accepted and journaled; never silent.
- `FRIDAY_VOICE_GREETING_MODEL_WAIT_S` tunes the cap without a code change.

## Tests updated

- `tests/test_voice_greeting_single_owner.py`: the old priority test
  (`test_model_greeting_only_after_the_line_could_not_play`) is replaced by
  `test_model_greeting_first_wav_only_as_dead_air_fallback` (source order:
  generate_reply → delivered-return → never-materialized log → WAV play),
  plus 4 unit tests for `_greeting_delivered` (assistant item, speaking,
  silence, stale pre-request item/speech).
- `tests/test_voice_greeting_trigger.py`: `_greet_at_room_up` callback
  renamed `play_line` → `on_ready`; probe-fires-once-key-resolves semantics.
- `tests/test_voice_dead_input_voi016.py`: the gate test now pins the probe
  shape (gate awaited, timing journaled, no audio, no `attempted`).

## Local test results (this run, 2026-11-30 ~21:30 IST)

- Greeting suite: **91 passed** — `test_voice_greeting_trigger`,
  `test_voice_greeting_single_owner`, `test_voice_dead_input_voi016`,
  `test_voice_greeting_onset_voi026`, `test_voice_greeting_onset_voi028`,
  `test_voice_gemini_only`. (Local env note: pytest/pydantic/livekit-agents
  installed into `~/.local`; `NO_PROXY` sanitized to `localhost,127.0.0.1`
  because the sandbox's bracketed-IPv6 `NO_PROXY` entries make httpx reject
  the module-level warm-up client — an env quirk, not a code issue.)
- Wider voice set: 99 passed; 2 failures are PRE-EXISTING on pristine main
  (verified first-hand via `git stash`: `test_stratex_dispatch_budget_covers_measured_worst_case`,
  `test_real_realtime_model_factory_wrap_installs` — the latter needs
  `livekit.plugins.google`, absent locally). Neither is touched by this change.
- `py_compile` clean on the edited module.

## Live leg OWED (not done this run)

1. Deploy the branch to FRIDAY-Server (Server 3, 15.134.130.145) via the
   established deploy route and restart FRIDAY.service (MemoryMax 512 MB cap
   in place; restart is a production change — coordinator direction already
   held for the task, no separate grant needed beyond the WATCH392 assignment).
2. Live call: join a voice session, confirm the greeting is GENERATED (varies
   between sessions — two sessions, two different wordings) and spoken in
   FRIDAY's voice, journal shows `VOICE generated greeting delivered (model
   spoke)`, and no WAV playback line for the greeting.
3. Fallback check: only if the model greeting can be forced to fail (e.g.
   key outage) — otherwise the fallback stays code-reviewed + unit-tested,
   stated as such, not claimed as live-proven.
4. Then: work PR with this evidence doc + board flip (P18-02 record rides
   the next board PR after #2659 merges; no P18-02 record exists on main yet).

## Acceptance

- Two live sessions greet differently (generated, not the recording).
- Journal: `generated greeting delivered` on each; no `fixed-line greeting
  played` for the greeting path.
- No greeting fires over the user's first request (user-spoke suppression
  intact); unavailable jobs still play the recorded notice with its exact
  shape.
