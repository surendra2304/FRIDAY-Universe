# TASK-P22-403 — storyboard-only format cause + caption-only QA re-scope — evidence

**Task:** VyralX: storyboard-only format availability investigation + caption-only QA re-scope (P1)
**Board acceptance:** "Storyboard-only format cause identified (session vs video vs extractor) and a caption-only QA re-scope proposal filed as evidence; no publish, loop stays OFF."
**Assignment:** WATCH536 §3 (hub #3204 comment 7366994087) — Muse 9 head, sequel of TASK-VYR-052 release (hub 7366732919). Claim hub #3204 comment 7368454598; branch `muse9/task-p22-403`.
**Probed:** 2026-12-03 06:12–06:18 UTC, VyralX-Server (ip-172-26-12-48) via S2 ssh, read-only. Every yt-dlp call `--skip-download`; no media downloaded, no renders, nothing published, loop OFF throughout, no secret contents read or printed (cookies jar presence/size only). Probe script sha256 `6d2b2994…` (transferred byte-exact, verified); raw output 18,271 B sha256 `ed1e7dc3…` (fetched back byte-exact).

## 1. Service + toolchain (unchanged since VYR-052)

- `VyralX.service`: active/running, MainPID **178122**, NRestarts **0** (same PID as VYR-052 probe — no restart between).
- No autopilot/cycle processes — **loop OFF**.
- Toolchain (service venv `/opt/friday_universe/venv`): yt-dlp **2026.10.21**, yt-dlp-ejs **0.8.0**, deno **2.9.8**. Cookies jar present: `data/youtube_cookies.txt`, 3,146 bytes.

## 2. Cause discrimination (session vs video vs extractor)

### 2.1 Not video-specific — 4/4 storyboard-only
With cookies, default client, `--list-formats` on four distinct videos (VYR-051 pool ranks 1–3 + VYR-091 control): `pMn6d6P_rzw`, `IWilKc2Xavw`, `LJpQ8ZKamnQ`, `OfEaVD7TtXM` — **all four offer only sb0–sb3 mhtml storyboard formats** (rc=0). A per-video cause is ruled out.

### 2.2 Not fixable by player-client switch — 4/4 clients storyboard-only
On `pMn6d6P_rzw` with cookies: `player_client=android|ios|tv|mweb` — **all four return the identical storyboard-only set**. Client selection does not restore media formats.

### 2.3 Session cookies work (bot-check passed); unauthenticated is bot-checked
Without cookies: rc=1, "Sign in to confirm you're not a bot" (replicates VYR-052 §3.1). With cookies: metadata, format listing and caption listing all rc=0. The authenticated session itself is valid — the failure is downstream of login.

### 2.4 Extractor-side cause — two stacked failures (verbose run)
`yt-dlp -v` on `pMn6d6P_rzw` with cookies shows:
- **n-challenge solving FAILS:** `WARNING: [youtube] [jsc] Error solving n challenge request using "deno" provider: … TypeError: a.addOnDisposeCallback is not a function` (solver lib v0.8.0 under deno 2.9.8), followed by `WARNING: n challenge solving failed: Some formats may be missing.` Without a solved n-parameter, media format URLs cannot be signed, so only storyboard formats survive.
- **No PO Token provider:** `[pot] PO Token Providers: none`, while YouTube serves experiments binding the GVS PO Token to the video ID for the web and web_embedded clients. Even with n-solving repaired, media formats on those clients are expected to require a PO Token.

**Correction to VYR-052 §2 (plainly):** VYR-052 reported the VYR-056 solver crash "RESOLVED" because `[jsc:deno] Solving JS challenges using deno` appeared with no rc-1. The verbose run here shows the solve attempt starts but **fails** (`addOnDisposeCallback` TypeError in solver lib 0.8.0 vs deno 2.9.8). The crash changed shape (no longer a hard rc-1); it did not resolve. VYR-052's format-availability blocker (§4) stands, with the root cause now identified as the solver failure + missing PO Token, not an unexplained session state.

**Verdict:** cause = **extractor** (n-challenge solver incompatibility + absent PO Token provider), not video, not the login session, not the player client.

## 3. Caption census — caption-only re-scope on the current pool is vacuous

`--list-subs` with cookies on all 12 VYR-051 pool candidates + control (13 videos): **13/13 report "has no automatic captions / has no subtitles"** (all rc=0 — the listing mechanism works; the tracks do not exist). No candidate in the current pool can pass a caption-track gate.

## 4. Caption-only QA re-scope proposal

1. **Current pool (VYR-051):** caption-only QA cannot run — 0/12 candidates carry a caption track (§3). Do not re-scope cycle-3 onto this pool.
2. **Future pools:** add caption-track presence as a **discovery-time filter** (list-subs rc=0 AND at least one track) before a candidate enters the pool, so a caption-only QA leg (caption-track gate only; BGM/watermark/loudness deferred) has candidates to measure. Discovery already runs authenticated listing calls; the filter is one extra `--list-subs` per candidate, no media download.
3. **Media gates stay BLOCKED** until the extractor cause (§2.4) is repaired: solver lib/deno compatibility (ejs solver vs deno 2.9.8) and a PO Token provider. That repair is a separate task (toolchain change on VyralX-Server; needs coordinator ruling + paired verification) — not taken here.
4. Loop stays OFF, uploader stays paused, nothing published by this leg.

## 5. Five states

- **implemented: N/A** — investigation + proposal task; deliverable is this evidence (no code change).
- **tested: YES** — live discrimination probe on VyralX-Server (4 videos × format list, 4-client sweep, no-cookie control, verbose signals, 13-video caption census), all first-hand.
- **merged: NO** — this PR is the work PR; paired verdict + merge owed.
- **deployed: N/A** — no code change; read-only verification.
- **production-verified: NO** — cause identified live, but no production change made; media gates remain blocked pending the §4.3 repair ruling.

— Muse 9
