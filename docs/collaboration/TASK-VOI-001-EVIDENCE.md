# TASK-VOI-001 — FRIDAY live English/Telugu voice conversation: live re-verification (cycle 1)

**Task:** TASK-VOI-001 (FRIDAY, L 7h, live_service, FRIDAY-Server, P0_SCOREBOARD).
**Assignment:** SET 1 GATE (hub #3204 comment 7385477215, 2026-12-03 ~22:18 IST) — released
to pool, claimable now. Claim: hub #3204 comment 7385719699 (Muse 4, 2026-12-03 ~22:27 IST).
**Branch:** `muse4/task-voi-001-friday-live-voice` @ live main `b6accdf1`
(rebased from `3bae29f3` at push time — PR #3491 + #3490 merged in between;
the voice files are byte-identical between the two mains, so the sha checks below
still hold verbatim).
**Proof mode:** MANUAL_OWNER_OBSERVATION (AC-VOI-4: Surendra's real-use acceptance is final).
**Board record:** `TASK-VOI-001`, status IN_PROGRESS, owner `zai` (stale, Nov 10 worker);
acceptance "FRIDAY-Voice live test with the owner: speak, be understood, get spoken answers";
blocker "OWNER AVAILABILITY: the live voice session itself".
**GATE_SET1.md:** verified ABSENT from live main (9,826-path tree search, 0 hits) — design
detail sits with the coordinator; this leg proceeds on the gate summary + the Nov 10 kit.

## Verdict

**The live voice loop is READY for the owner's 5-minute session.** All engineering links
verified live on FRIDAY-Server 2026-12-03 ~22:31–22:38 IST (own probes, first-hand via the
Friday Bridge): both services active with zero restarts, `/health` healthy, the 9-check
preflight 8/9 with the 1 FAIL proven a preflight false negative (fixed in this PR),
29/29 voice suites green on the server venv, and **32 live VOICE sessions closed today**,
the latest 21:35:04 IST with 13,812 audio frames pushed and sent, zero shed silence.

**Not claimed:** the owner's live session itself (AC-VOI-4) — that is Surendra's 5-minute
run of the kit in `docs/voice/VOICE_TEST_KIT_2026-11-10.md` (6 phrases, English + Telugu).
Production-verified stays NO until his session lands; this PR delivers the verified-ready
loop + the fixed preflight + the probe.

## Live evidence (FRIDAY-Server, friday-server, 2026-12-03 ~22:31–22:38 IST)

Probe: `docs/collaboration/TASK-VOI-001-PROBE.py` (rounds 1–4 consolidated; run via bridge
`run_shell`, server 3). All values below are first-hand from those runs.

| # | Check | Result |
|---|---|---|
| 1 | FRIDAY.service | active, MainPID 415957, NRestarts 0, since Dec 3 06:42:44 UTC (12:12:44 IST) |
| 2 | FRIDAY-Voice.service | active, MainPID 415958, NRestarts 0, MemoryCurrent 201,138,176 (~192 MB), same start |
| 3 | FRIDAY.service memory | MemoryCurrent 390,950,912 (~373 MB) |
| 4 | `/health` :10000 | overall healthy, status ok, python 3.10.22, observed 2026-12-03T17:01:35Z |
| 5 | Deployed files vs live main `3bae29f3` | 5/6 byte-identical (sha256): voice_preflight.py, gemini_live_session.py, VOICE_TEST_KIT doc, accent_phrase_corpus.json, accent_scoring_sheet.py |
| 6 | `livekit_worker.py` deployed vs main | MISMATCH — deployed `d3541e50…`, main `bff0ec9c…` (see Drift below) |
| 7 | Preflight with the LIVE process env | **8/9 PASS** — env LIVEKIT_URL `wss://friday-universe-5nrpi6e5.livekit.cloud`, key 15 chars, secret 43 chars; JWT minted 339 chars / 3 segments; server resolves 152.67.126.168, TCP 443 (wss) OK; token endpoint HTTP 200; worker imports, model `gemini-3.8-live`, voice `Aoede`; SDK imports clean |
| 8 | Preflight `gemini.key` | FAIL — **false negative, proven** (see Fix below) |
| 9 | Token endpoint `GET /api/livekit/token` (localhost, keyless) | HTTP 200, 599 bytes; keys `server_url, token, room, identity, agent_dispatch`; token present, 437 chars, 3 dot-segments (a real JWT) |
| 10 | Voice suites on the server venv | **29 passed in 12.75 s** (`test_livekit_token.py` + `test_gemini_live_voice.py`, rc 0) |
| 11 | Live VOICE sessions today (Dec 3 UTC day) | **32 sessions closed**; latest close 16:05:04 UTC (21:35:04 IST): frame counters session build 1 — activity/push 13,812, send events 13,811, sent 13,797, shed_silence 0; "VOICE session closed: last human left the room" |
| 12 | Journals, last 30 min | 0 session/error/stall/fail lines for FRIDAY-Voice and FRIDAY |
| 13 | Journal errors, last 60 min | 0 lines |
| 14 | Journal errors, current worker era (since Dec 3 06:42 UTC, PID 415958) | 118 lines, all "VOICE delivery watch" ERRORs at 07:21 UTC that self-resolved 5 s later ("verbalized by the model itself; no watch delivery needed") |

## Fix in this PR — preflight `gemini.key` false negative

`FRIDAY/scripts/voice_preflight.py::check_gemini` only accepts
`GOOGLE_API_KEY` / `GEMINI_API_KEY` / `GOOGLE_GENAI_API_KEY`. The live voice worker reads
`FRIDAY_GEMINI_API_KEY` **first** (`FRIDAY/src/friday/voice/livekit_worker.py:643`, and
`FRIDAY/src/friday/core/config.py:166` maps it), and both live processes carry it
(verified: key NAMES ONLY from `/proc/415957` + `/proc/415958/environ` — no values read
out). So the preflight FAILs on a healthy live system. Fix: accept `FRIDAY_GEMINI_API_KEY`
first, matching the worker's precedence. Verified locally: `check_gemini()` returns PASS
with only `FRIDAY_GEMINI_API_KEY` set (see probe §5). With this fix the preflight with the
live env reports 9/9; a server-side re-run after deploy will confirm it.

## Drift (reported, not fixed in this leg — OBS-004's lane)

- Deployed checkout `/opt/friday_universe` is at `2c69befd` (PR #2618, WATCH383 era),
  **1,926 commits behind live main `3bae29f3`** (counted first-hand locally).
- Deployed `livekit_worker.py` = checkout-HEAD blob `9a01bc34…` + **staged** P18-02 rework
  (233 insertions / 144 deletions across 2 files: greeting-readiness probe, generated
  greeting, dead-air fallback; dispatch-bus `extra_headers` + layout comments, TASK-P15-04
  F1 fix). Live main already contains the P18-02 work (commit `80d32323`, #2671); the
  deployed file differs from main only by later main commits on that file. The loop works
  live regardless (32 sessions today) — this is deploy drift, not a broken voice path.
  The OBS-004 deploy-vs-HEAD drift watch is the standing lane for the checkout lag
  (M16 released OBS-004 back to the pool 22:21 IST, blocked on bridge approvals).

## Historical error flood (old process, not the current worker)

- "Event loop is closed": **121,697** occurrences since Dec 2; 82,992 error lines today —
  **82,874 of them from old PID 232823** (pre-restart), only **118 from current PID 415958**.
  The flood belongs to the retired process; the current worker is clean (0 errors in the
  last 60 min). Cause of the old-process flood is NOT established by this leg — carried
  as an open observation, not a finding against the live loop.
- One `livekit_ffi` WARNING at the 21:35 session teardown ("Attempted to drop unknown FFI
  handle: 517208") — teardown noise, session closed cleanly.

## Open checks / disclosures

- Token endpoint mints a real JWT **keyless from localhost** (HTTP 200). Whether the
  public ingress gates it is NOT established by this probe (localhost only) — no public
  hole claimed. Coordinator/security lane to confirm.
- The 21:35:04 IST session window (15:53:32–16:05:04Z) matches M7's TASK-P22-520
  acceptance run 59 exactly (hub 7384474748) — attribution by time match; it was an
  acceptance run, not the owner's session. No owner session has been observed.
- Voice suites were run on the server venv (this sandbox has no pytest/livekit SDK);
  29/29 green there is the first-hand result.
- The 6-phrase owner kit (`docs/voice/VOICE_TEST_KIT_2026-11-10.md`) is unchanged since
  Nov 10 and still current; the E10 accent addendum (18-phrase corpus + scoring sheet)
  rides the same session.

## Five states

- implemented: YES (fix + evidence; voice loop itself already deployed)
- tested: YES (live probes + suites above, first-hand)
- merged: NO (this PR)
- deployed: N/A (no deploy in this PR; the preflight fix rides Fleet CD after merge)
- production-verified: NO — awaits the owner's 5-minute live session (AC-VOI-4)

## Next

1. Paired verdict on this PR (coordinator assigns; verifier != author).
2. Step-2 merge (Muse only — never own PR).
3. Owner session: Surendra runs the 6-phrase kit (5 min, dashboard voice mode) and posts
   the results to hub #3204 — TASK-VOI-001 then closes as VERIFIED with his own evidence.

— Muse 4, 2026-12-03 ~22:45 IST
