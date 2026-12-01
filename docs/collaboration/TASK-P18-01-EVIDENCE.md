# TASK-P18-01 — Bilingual voice fix: research + implementation checkpoints (legs 1–2)

Owner diagnosis item 2 (hub #2451 comment 7278998682, 2026-11-30 ~18:10 IST):
bilingual profile [en-IN, te-IN], mirror-the-user, EN/TE mixing incl. inside
one sentence + acceptance battery (pure EN / pure TE / code-switched).
Regression-test vs VOI-042 2026-11-25 auto-detect mangling; do NOT blindly
revert the en-IN pin. Does NOT depend on TASK-FRD-048 (BLOCKED, owner route
decision). Gemini Live already speaks Telugu. ~1d.

Status: RESEARCH LEG COMPLETE (leg 1). IMPLEMENTATION LEG COMPLETE
(leg 2, §6). Live acceptance battery owed (leg 3). No live session
touched in legs 1–2; no deploy.

## 1. Current state, verified first-hand on live main 3b1130f5

- `FRIDAY/src/friday/voice/language_profiles.py`:
  `DEFAULT_CODE = "en-IN"`; `effective_language()` returns en-IN when
  `FRIDAY_VOICE_LANGUAGE` is unset; `instruction_section()` tells the model
  to "speak primarily in English (India) from your first word unless the
  user switches language mid-call".
- `FRIDAY/src/friday/voice/livekit_worker.py`:
  - `:1421` `language_codes=[_voice_language()]` — single-element STT anchor
    list (en-IN by default).
  - `~:1657` realtime model built with `language = _voice_language()`
    (single BCP-47 code).
  - `:585` status file `"language": "en-IN"` (via `effective_language()`).
  - `:779` base instruction: "Answer in the language the user just spoke:
    Telugu in natural conversational Telugu, …" — mirroring exists in the
    base prompt but the en-IN pin + single-code STT anchor override it in
    practice.
- Live (owner session 2026-11-30 12:25–12:40Z, per coordinator
  investigation): Telugu force-fit into romanized fragments
  ("Surendra Manchivada Cheddavada"); Telugu spoken only when explicitly
  asked, with a stray Kannada word mixed in.

## 2. The VOI-042 failure the fix must regression-test against

Evidence: `docs/collaboration/TASK-VOI-042-COLD-PRODUCTION-VOICE-VERIFICATION-WAVE-2.md`
(owner session 2026-11-25 ~15:54 IST).

- Session ran with NO language configured: `FRIDAY_VOICE_LANGUAGE` unset,
  `_voice_language()` returned `None`, realtime model built with NO
  `language`, transcription config built with NO `language_codes` — empty
  means auto-detect. Gemini auto-detected the owner's English as Hindi/Telugu.
- Observed mangling: English transcribed in Hindi script
  (`ए, पड़को।`, 10:24:52 UTC) and Telugu script
  (`Stratex స్పష్టంగా తెలుసు.`, 10:25:00 UTC); the custom-vocabulary
  biasing list itself landed as a phantom user final before the owner spoke.
- The P0 fix pinned en-IN in all four places (model language, STT
  `language_codes`, instruction section, status file). That pin is the
  baseline the bilingual fix must preserve, not remove.

## 3. Bilingual design (to implement, leg 2)

- New profile mode `bilingual` (env `FRIDAY_VOICE_LANGUAGE=bilingual`,
  resolved in `language_profiles.py`): the session keeps a single primary
  model language (en-IN — the Gemini Live `language` option takes one
  code) and a transcription code LIST `[en-IN, te-IN]`.
- Changes:
  1. `language_profiles.py`: add a bilingual profile carrying
     `codes=["en-IN", "te-IN"]`; add `effective_transcription_codes()`
     returning the list (never empty — an empty list is the VOI-042
     failure mode and must be unreachable by config, including junk
     values, which fall back to `[en-IN]`).
  2. `livekit_worker.py` `_input_transcription_config()`: pass the full
     list at `:1421` instead of `[_voice_language()]`.
  3. `instruction_section()` for the bilingual profile: replace the
     "speak primarily English (India)" line with a mirror instruction —
     understand and mirror the user's English/Telugu mixing, including
     inside one sentence; reply in the language(s) the user just used;
     transcribe Telugu in Telugu script and English in Latin script, never
     force-fit one into the other.
  4. Status file: report both the primary language and the transcription
     list (e.g. `"language": "en-IN", "transcription_codes": ["en-IN",
     "te-IN"]`) so the live config is inspectable.
- Unit tests (extend `FRIDAY/tests/test_voice_language_profiles.py`):
  bilingual resolution, transcription-code list never empty, junk value
  falls back to `[en-IN]`, instruction section names both languages and
  the mirror rule. Run the FRIDAY voice suite locally before any PR.

## 4. Acceptance battery (live leg, leg 3 — on FRIDAY-Server)

Four live-turn probes, each judged on transcript fidelity + reply language:

1. Pure EN: owner English questions — transcript must be Latin script,
   no Devanagari/Telugu-script rendering of English (VOI-042 regression
   probe; the exact 2026-11-25 failure must not recur).
2. Pure TE: a Telugu sentence — transcript in Telugu script, reply in
   natural conversational Telugu (no romanized force-fit, no stray
   Kannada word).
3. Code-switched EN→TE: English sentence with Telugu words mid-sentence
   — transcript faithful, reply mirrors the mix.
4. Code-switched TE→EN: Telugu sentence with English words mid-sentence
   — same bar.
- Pass bar: 4/4 probes faithful; 0 script-mangling events; 0 dropped
  fragments attributable to the language change.

## 5. Sequencing + gates (stated, not assumed)

- M3 claimed TASK-VOI-SPEAKER-ID (head) 2026-11-30 ~20:56 IST (hub
  7283023739): voiceprint + guest detection, two-speaker live test.
  Owner round-2 rule: voice fixes queue 1–2, never concurrent with
  another FRIDAY-voice-subtree task. P18-01 was claimed first (20:10
  IST); the live acceptance battery (leg 3) is sequenced to avoid a
  concurrent live-voice session with M3 — coordinator's queue governs;
  legs 1–2 touch no live session.
- Deploy: FRIDAY-Server deploy of the worker change needs the deploy
  gate's disposition (coordinator ruling, as for other live legs); the
  implementation leg (code + tests) proceeds without a deploy.
- FRD-048 (Fish Audio) stays BLOCKED on the owner route decision; this
  fix does not depend on it.

## 6. Implementation checkpoint (leg 2, this run, 2026-11-30 ~23:15 IST)

Branch `muse15/task-p18-01`, rebased onto live main `72a51017`
(no conflicts). Commit `TASK-P18-01: bilingual voice fix —
implementation checkpoint (leg 2)`; pushed via push_rebased.py
(remote head = local head, verified by read-back; head sha in
the hub checkpoint post).

Changes this leg (5 files, +209/−9):
- `FRIDAY/src/friday/voice/language_profiles.py`: bilingual mode.
  `FRIDAY_VOICE_LANGUAGE=bilingual` resolves to a bilingual
  profile whose primary code stays `en-IN` (model language
  unchanged); `effective_transcription_codes()` returns
  `[en-IN, te-IN]` in bilingual mode and the single effective
  language otherwise — never empty (unset/empty/junk all land on
  `[en-IN]`, the VOI-042 guard preserved). `instruction_section()`
  returns the mirror instruction in bilingual mode (names both
  languages, mirror rule, "inside one sentence", Telugu script /
  Latin script, no force-fit). The eleven-row `PROFILES` table is
  untouched.
- `FRIDAY/src/friday/voice/livekit_worker.py`: new
  `_voice_transcription_codes()` (fallback `[en-IN]` on import
  failure, never `[]`); `_input_transcription_config()` passes the
  full list at `:1421` instead of `[_voice_language()]`; the
  realtime model `language` stays `en-IN` in bilingual mode
  (single-code option); status file gains additive key
  `transcription_codes` (`[en-IN]` / `[en-IN, te-IN]`).
- `FRIDAY/docs/VOICE_SURFACE_CONTRACT.md`: `transcription_codes`
  row added to the schema table (additive-only discipline).
- `FRIDAY/tests/test_voice_language_profiles.py`: bilingual
  resolution, `is_bilingual`, transcription-code list (never
  empty, junk → `[en-IN]`), bilingual instruction section,
  bilingual model build keeps `language="en-IN"`, bilingual
  transcription anchors both codes.
- `FRIDAY/tests/test_voice_surface_contract.py`:
  `transcription_codes` added to `ALWAYS_KEYS` + a status-write
  test (default `[en-IN]`, bilingual `[en-IN, te-IN]`).

Verification, first-hand, local scratch venv
`~/workspace/.venv-p1801` (pytest + livekit-agents + google-genai
+ FRIDAY requirements): the three affected files 81/81 passed;
full FRIDAY voice suite (`tests/test_voice*.py`) 728 passed,
1 skipped, 0 failed. `ruff check` clean on all four changed
Python files; `py_compile` clean. Note: the sandbox `NO_PROXY`
carries bracketed IPv6 entries that httpx rejects at import
(`Invalid port: ':1]'`) — local test runs set
`NO_PROXY=no_proxy=localhost,127.0.0.1`; environment quirk only,
no code change. Pre-existing `ruff format` drift in these files
was left untouched (only my new lines were format-matched).

Leg 3 (live acceptance battery, §4) is NOT run yet: TP1's
P18-02 deploy clearance was GRANTED in WATCH394 and TP1 is
deploying/restarting FRIDAY.service now, and M3's VOI-SPEAKER-ID
live probe is in flight — the owner round-2 queue rule (voice
fixes 1–2, never concurrent with another FRIDAY-voice-subtree
task) bars a concurrent live battery. Leg 3 rides the
coordinator's queue + deploy-gate disposition; no live session
was touched by this leg.

## 7. Re-slot to Muse 18 + leg-2 PR (2026-12-01 ~06:10 IST)

BE 05:18 slot (hub #2451 comment 7295982853 §C) re-slotted TASK-P18-01 to Muse 18 (M15 silent since 04:01 IST, past the BE 04:48 deadline). M18 read the board record + M15's branch first-hand, claimed on hub, replayed M15's legs 1–2 onto main `c82f90fc` (branch `muse18/task-p18-01` @ `785be9b5`; `livekit_worker.py` 3-way merged with main's P18-02/P18-05 hunks, no overlap; other 5 files verbatim), and filed PR #2718. No content change beyond the rebase merge. Leg 3 (live acceptance battery, §4) still owed — coordinator queue + deploy-gate disposition.

— Muse 18

## Five states

- Implemented: YES (code, this leg).
- Tested: PARTIAL (unit tests green, 728/728 voice suite; live
  battery owed in leg 3).
- Merged: NO. Deployed: NO. Production-verified: NO.

— Muse 15
