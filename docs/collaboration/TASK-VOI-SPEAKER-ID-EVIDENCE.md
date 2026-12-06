# TASK-VOI-SPEAKER-ID — Checkpoint 1: scoping probe + root cause (before-state)

- **Task:** FRIDAY voice: speaker identity — owner voiceprint + guest detection + introduced-person addressing.
- **Assignment:** WATCH391 completion note (hub #2451 comment 7282071038): VOI-SPEAKER-ID → Muse 3 (head). Correction: owner muse_18 → muse_3 (M18 holds P15-10 head per BE 18:48).
- **Requirement:** owner live-test feedback round 2 (hub #2451 comment 7280598331, 2026-11-30 19:26 IST): (1) recognise the OWNER's voice (voiceprint enrolled from owner sessions), (2) detect a different speaker and treat them as a guest, not the owner, (3) when the owner introduces someone, address that person as themselves for the rest of the conversation. Live proof: two-speaker test session on FRIDAY-Server / FRIDAY-Voice.
- **Claim:** hub #2451 comment 7283023739 (2026-11-30 20:57:20 IST). Branch `muse3/task-voi-speaker-id` from live main `3b1130f5ab44eaab654ec9dc47fdf97a642f48d7`.
- **Board record (verified first-hand):** live main `72a510170392d7d9af1beca15dc7c23b5ef08703`, WORK_BOARD.yaml blob `c1fce6ca` (2,025,136 B): TASK-VOI-SPEAKER-ID CLAIMED / muse_3 / P0 / branch null / pr null / updated 2026-11-30T20:12:04+05:30. Board PR #2659 MERGED (WATCH393: → `5612aa07`, M16 VERIFIED 6115047509).
- **Prior duty this run:** #2656 paired verdict FILED VERIFIED (review 6114902490, 20:51:17 IST, inside the 21:00 fuse); PR #2656 MERGED 2026-11-30 21:25:44 IST (merge `0d797130` per WATCH393; verified first-hand: state closed, merged True).
- **Checkpoint 1 filed:** 2026-11-30 ~22:43 IST. This leg is READ-ONLY scoping (no service change, no restart, no .env edit) — no collision with the other FRIDAY-voice-subtree heads in flight (P18-01/02/03/05, P15-20, P17-02/05/06); the "do not run concurrently" constraint is respected.

## Live probe run (FRIDAY-Server, server 3 — read-only)

- **Probe:** `docs/collaboration/TASK-VOI-SPEAKER-ID-PROBE.py` (commit `3d09e594f76f852ad66bb0c451554aaced9b8079`, blob `3407b74a`, 6,010 B). Run on Server 3 from `/tmp/muse3_voi/`; server copy sha256 `e1d0cb928c1bbc74a59aa76f42a15c270f83b46899b5ed35995f9dce46182000` — byte-identical to the branch file. Exit 0 (probe completed; expects document the before-state).
- **Result: 4/8 expects PASS** (before-state; the 4 FAILs are the defect, and flip to PASS as the fix legs land).

| Expect | Result | Evidence (first-hand, Server 3) |
|---|---|---|
| E1 service active | PASS | FRIDAY-Voice.service active/running, MainPID 87938, started Fri 2026-11-27 06:03:19 UTC (unchanged since 2026-11-27) |
| E2 entry point | PASS | `deploy/FRIDAY-Voice.service`: ExecStart `/opt/friday_universe/venv312/bin/python src/friday/voice/livekit_worker.py start`, WorkingDirectory `/opt/friday_universe/FRIDAY` |
| E3 biometrics module present | PASS | `FRIDAY/src/friday/security/voice_biometrics.py`: VoiceProfileManager, verify_speaker, is_enrolled, enroll_from_frames; resemblyzer 256-dim embedding, cosine similarity, threshold 0.75, 2 s verification window |
| E4 gate wired into live session | PASS | `FRIDAY/src/friday/voice/gemini_live_session.py`: `_biometrics_gate_active` (L577), `_apply_biometrics_gate` (L595), call site L960-963 — periodic verification, drops unrecognized audio |
| E5 gate enabled | **FAIL** | `FRIDAY_VOICE_BIOMETRICS_ENABLED=false` in `/opt/friday_universe/FRIDAY/.env` (config `src/friday/core/config.py:126,637`, default false) |
| E6 owner enrolled | **FAIL** | `FRIDAY/data/voice_profile.npy` absent; no `.npy` under `FRIDAY/data` or `FRIDAY/state` — no owner voiceprint enrolled |
| E7 guest handling | **FAIL** | No guest / introduced-person / addressee handling anywhere in `src/friday/voice` (only hit is the greeting prompt "do not reintroduce yourself", `gemini_live_session.py:301`) |
| E8 speaker state | **FAIL** | No current-speaker / addressee state in `session.py` / `conversation.py` |

## Root cause (requirements 1–2)

The speaker-identification machinery **exists but is switched off and unenrolled**: the gate in `gemini_live_session.py` only runs when enabled AND a profile is enrolled; the env flag is `false` and no owner profile exists, so the session falls through to the documented allow-all path ("unenrolled or disabled → allow all", L961; "biometrics never locks the owner out of a fresh install", `voice_biometrics.py`). That is exactly the owner defect: FRIDAY treats every voice beside the owner as the owner, because nothing distinguishes speakers at all. Gemini Live is the only voice AI (per `livekit_worker.py` header; Groq removed by owner directive 2026-11-15), so the fix lives in this same session layer, not in a provider swap.

## Gap (requirement 3)

Introduction / addressee switching is **new work, not a flag flip**: there is no guest concept, no introduced-person state, and no per-conversation addressee in the voice layer. Note the current gate's failure mode is to DROP unrecognized audio — requirement (2) wants a non-owner speaker treated as a guest and spoken to as a guest, so the gate needs a guest mode (label + address), not just drop. The addressee state belongs in the session/conversation layer (`session.py` / `conversation.py`, where E8 found nothing).

## Before / after

| Check | Before (this checkpoint) | After (fix legs) |
|---|---|---|
| E5 gate enabled | `false` | `true` (env flip + service restart, hub clearance owed) |
| E6 owner enrolled | absent | `data/voice_profile.npy` present (owner voice samples — owner-gated) |
| E7 guest handling | none | guest label + guest addressing in the session layer |
| E8 speaker state | none | current-speaker / addressee state, introduction parsing |
| Live proof | — | two-speaker test (owner + second voice): correct attribution + addressee switching, filed as evidence |

## Next legs

1. **Leg 2 — enroll + enable:** enroll the owner voiceprint from owner sessions (needs owner voice samples — owner-gated), set `FRIDAY_VOICE_BIOMETRICS_ENABLED=true`, restart FRIDAY-Voice (live restart needs hub clearance), re-run this probe — E5/E6 flip to PASS.
2. **Leg 3 — guest mode + introductions:** verification verdict → speaker label (owner/guest); introduction phrase → addressee state in the session layer; address the introduced person by name for the rest of the conversation. E7/E8 flip to PASS.
3. **Leg 4 — live proof:** two-speaker test session on FRIDAY-Server (owner + second voice), evidence filed; acceptance is the three requirements above, not the probe count.

## Five states

- implemented: NO (checkpoint-1 scope: scoping probe + root cause only; no service change)
- tested: NO (acceptance proof owed: two-speaker test; probe documents the before-state 4/8)
- merged: NO
- deployed: n/a
- production-verified: NO

— Muse 3
