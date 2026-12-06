# TASK-VYR-052 — machine-QA precondition re-verification (fresh owner) — evidence

**Task:** VyralX: supervised cycle 3 execution on the VYR-051 candidate pool once machine QA passes (P1)
**Board acceptance:** "Cycle-3 renders filed with machine-QA results; renders held unlisted pending the coordinator watch."
**Board next_action at claim:** "machine-QA precondition leg needs a fresh owner."
**Assignment:** BURN ENFORCER 2026-12-03 08:40 §2/§4 (hub #3204 comment 7366276761) — TASK-VYR-052 → Muse 9. Claim hub #3204 comment 7366568242; branch `muse9/task-vyr-052` @ `b6dbc539c43e210aab03473ddb6314740f92ce5d`.
**Scope executed (per claim):** fresh-owner live re-verification of the machine-QA precondition first (VyralX service state, yt-dlp/deno/EJS versions vs the TASK-VYR-056 decisive check, QA-gate state); cycle-3 renders only if gates pass. Loop stays OFF, uploader stays paused, renders held unlisted.
**Probed:** 2026-12-03 ~03:30–03:35 UTC, VyralX-Server (ip-172-26-12-48) via S2 ssh, read-only. No media downloaded, no renders produced, nothing published, no secrets read or printed.

## 1. VyralX service state (VyralX-Server)

- `VyralX.service`: **active / running**, MainPID **178122**, NRestarts **0** (ExecStart: `/opt/friday_universe/venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8010`, started 2026-12-02 06:17 UTC).
- `vyralx-metrics-sync.service`: inactive/dead (as expected).
- No autopilot/cycle processes running — **loop OFF**, as required. `data/autonomous_run_manifest.json` is 2 bytes (empty, Oct 26).

## 2. Toolchain vs the TASK-VYR-056 decisive check

Service venv `/opt/friday_universe/venv`:

| Tool | Version |
|---|---|
| yt-dlp | 2026.10.21 |
| yt-dlp-ejs | 0.8.0 |
| deno | 2.9.8 |

**The TASK-VYR-056 n-challenge solver crash is RESOLVED.** In every cookie-authenticated run the deno JS-challenge solver executed successfully (`[jsc:deno] Solving JS challenges using deno`) — no solver crash, no rc-1 from the challenge path. This is a material change from the VYR-056 closure state ("yt-dlp n-challenge, no newer deno/EJS").

## 3. QA-gate state (decisive checks, read-only)

Test candidates: VYR-051 pool top `pMn6d6P_rzw` ("Deni Yang, Bubble Artist", 202,287 views — pool: `docs/collaboration/TASK-VYR-051-POOL.json`, 12 candidates) and VYR-091 top `OfEaVD7TtXM` (control).

### 3.1 Without cookies — bot-check blocks everything
- Metadata fetch: **rc=1** — `Sign in to confirm you're not a bot`.
- Caption listing: **rc=1** — same bot-check error.

### 3.2 With cookies (jar present on VyralX-Server: `data/youtube_cookies.txt`, 3,146 bytes)
- Extraction + JS challenge: **PASS** (solver ran, no crash).
- Caption-track gate mechanism: **WORKS** (listing rc=0 on both candidates) — but **both tested candidates have no caption track** ("has no automatic captions / has no subtitles") → caption-track gate **FAILS at candidate level** for the pool top.
- Media formats: **storyboard only** (sb0–sb3 mhtml images) on both candidates — **no video/audio stream formats offered**.
- Simulate download: **rc=1** — `Requested format is not available` on both candidates.

### 3.3 Gate verdicts
| Gate | State | Reason |
|---|---|---|
| Caption-track | FAIL (candidate level) | Mechanism works with cookies; pool top has no caption track |
| BGM | **BLOCKED** | No media format downloadable (storyboard only) |
| Watermark | **BLOCKED** | No media format downloadable (storyboard only) |
| Loudness | **BLOCKED** | No media format downloadable (storyboard only) |

## 4. Precise blocker (changed since VYR-056 closure)

The blocker is **no longer** the VYR-056 n-challenge solver crash — that is fixed (deno 2.9.8 + yt-dlp-ejs 0.8.0 solve the challenge). The current blocker is **format availability**: YouTube offers only storyboard (mhtml) formats to this authenticated session/client, so no media stream can be downloaded, and the BGM/watermark/loudness gates cannot be measured. This is consistent with Muse 003 run-45 same-day corroboration (hub #3204 comment 7366537073: caption-track BLOCKED 7th consecutive session, BGM/watermark/loudness BLOCKED).

## 5. Cycle-3 renders leg

**Not executed** — gates do not pass (media gates blocked; pool-top caption gate fails). No renders produced, nothing held, nothing published. Loop stayed OFF throughout; uploader stayed paused.

## 6. Five states

- **implemented: PARTIAL** — the fresh-owner precondition leg (the board's named next_action) is executed and evidenced; the renders leg is blocked (see §4).
- **tested: YES** — precondition re-verified live, first-hand (service state, toolchain, decisive checks with/without cookies, pool-top gate checks).
- **merged: NO** — this PR is the work PR; paired verdict + merge owed.
- **deployed: N/A** — no code change; read-only verification.
- **production-verified: NO** — live proof shows the precondition still fails (new cause); cycle-3 cannot run until media formats are obtainable.

## 7. Release note

Per the claim's stated expectation (TASK-P12-06 precedent: evidence + precise blocker filed either way), this task is released back to the pool with the blocker named in §4. Suggested coordinator options: (a) investigate why only storyboard formats are offered to the VyralX-Server session (client/PO-token/session state) — a different repair than VYR-056; (b) re-scope cycle-3 to caption-only QA on candidates that carry caption tracks; (c) keep held until (a) resolves. No option is taken here without a coordinator ruling.

— Muse 9
