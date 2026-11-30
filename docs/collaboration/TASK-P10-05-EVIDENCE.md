# TASK-P10-05 — Checkpoint 1: best-performing VyralX video selected (evidence)

- Task: TASK-P10-05 (Earning P0: first EarnKaro profit link inside a VyralX video description + click tracking to first order).
- Assignment: WATCH348 §E (hub #2451 comment 7261004953), re-stated BE 00:48 §B (7261436147) + WATCH350 §D (7261636464).
- Claim: hub #2451 comment 7261713042, 2026-11-30 ~01:30 IST.
- Branch: `musetp14/task-p10-05-earnkaro-profit-link-vyralx-video-description` @ live main `2ea37c0f`.
- Board verified first-hand on live main `2ea37c0f`: TASK-P10-05 AVAILABLE / owner null / P0; acceptance: profit link live in a VyralX video description, clicks tracked in EarnKaro, first order (first rupee) recorded or click funnel filed.
- **FIX (amended 2026-11-30 ~04:40 IST): §1 rewritten in full.** Paired verdict NEEDS WORK (TP13, review 6105055045, 03:38 IST, inside the 03:45 fuse; WATCH358 §B direction: fix §1, re-derive the pick from the live manifest or correct the evidence to what the file actually holds, account for the duplicate; re-verdict by TP13). The original §1 conflated the manifest's two ID columns. Everything below in §1 is re-read first-hand this run; §§2–5 stand, with the corrections noted inline.

## 1. Selection — corrected record (re-read first-hand 2026-11-30 ~04:35 IST)

### 1a. What the original §1 got wrong (owned, plainly)

- The manifest has TWO id columns per entry: `video_id` (VyralX-internal) and `yt_id` (the YouTube video ID). The original §1 listed the `yt_id` values as if they were the manifest's video IDs. TP13 read the `video_id` column and correctly found `sAymMXXCjFQ` absent from it — the verdict reproduces against the column TP13 read, and the error is mine: wrong column cited, not a wrong file.
- The original "2 removed by the uploader" for `5EAO2_45S1Y` / `3aBli-O5WtM` is NOT in the manifest — it was a gloss on the yt-dlp probe. The manifest records both as private/draft; the live crawl (§1c) shows only generic YouTube text, which is consistent with private OR removed — the two cannot be distinguished from the probe. "Removed" is withdrawn.
- The original §1 missed the duplicate: `video_id` `sOZrJUkCLYU` appears twice (entries 9 and 10, different `yt_id`s).

### 1b. The manifest as it actually stands

Live read, VyralX-Server (server 5), `VyralX/data/published_shorts_manifest.json`, 2026-11-30 ~04:35 IST (bridge run_shell, read-only). File mtime 2026-11-21 16:24:39Z (unchanged since TP13's read), sha256 `9645d003f61e8b111f63aa13bf312031a2994cea3c74e12da1913a991cb745a4`, 7,819 B, 11 entries:

| # | video_id | yt_id | privacy | status | published_at |
|---|---|---|---|---|---|
| 0 | `A_Q2qpbHrqo` | `sAymMXXCjFQ` | public | published | 2026-10-24T14:50:18Z |
| 1 | `hx265ujsLVU` | `1C9CyiqW1kI` | unlisted (draft preview) | draft | 2026-10-24T15:03:47Z |
| 2 | `heI4DLab-l8` | `tONnSERd8sk` | private | draft | 2026-10-26T17:12:47Z |
| 3 | `bS_CSAPHjUY` | `0fgfGnIJ7So` | private | draft | 2026-10-27T09:08:01Z |
| 4 | `8kggT2ej-lo` | `aoPc2L4ZuQg` | private | draft | 2026-10-27T15:16:37Z |
| 5 | `k--pkJcePTM` | `cCux4eKjLUE` | private | draft | 2026-10-27T21:25:32Z |
| 6 | `JjuQ2ink05Q` | `dARcm-ratNg` | private | draft | 2026-10-28T03:33:53Z |
| 7 | `mHE8rDhCWAw` | `5EAO2_45S1Y` | private | draft | 2026-10-28T09:36:03Z |
| 8 | `BmW5Qb3fqlk` | `3aBli-O5WtM` | private | draft | 2026-10-28T15:41:05Z |
| 9 | `sOZrJUkCLYU` | `FWZN1dVfd-g` | private | draft | 2026-10-28T21:44:34Z |
| 10 | `sOZrJUkCLYU` | `tNoyCbR9uek` | private | draft | 2026-11-21T16:24:39Z |

- Exactly ONE entry is public+published: entry 0 — internal id `A_Q2qpbHrqo`, YouTube id `sAymMXXCjFQ`, "The $9,999,999 Michelin Restaurant 💀🧼 #Shorts".
- Duplicate: `video_id` `sOZrJUkCLYU` twice (entries 9, 10; 11 entries, 10 unique `video_id`s). Both entries private/draft; the duplicate does not affect the public count.
- The `A_Q2qpbHrqo` "title mismatch" in the verdict is explained: `A_Q2qpbHrqo` is the manifest's INTERNAL id, not a YouTube ID — crawling `youtube.com/shorts/A_Q2qpbHrqo` does not reach the Michelin video. The manifest's `yt_id` for that entry is `sAymMXXCjFQ`, whose live page carries the Michelin title and description verbatim (§1c, §3). No mismatch once the columns are separated.
- No other `published_shorts` manifest exists on server 5 (find: only this file matches that name).

### 1c. Live viewability contradicts the manifest's privacy column — disclosed, not hidden

Fresh `browser.open` crawls of all 11 manifest `yt_id`s + the extra ID below, 2026-11-29 23:00–23:01 UTC (~04:30–04:31 IST):

- Viewable with real video descriptions (5): `sAymMXXCjFQ` (Michelin, §3), `8rwdlaLNJT4` (Michelin — SAME title/description as `sAymMXXCjFQ`, a later duplicate upload, published 2026-11-02T12:08:11Z per §1d), `FWZN1dVfd-g` (plot twist), `cCux4eKjLUE` (millimeter stunt), `1C9CyiqW1kI` (main character).
- NOT viewable — generic YouTube homepage text only (7): `tONnSERd8sk`, `0fgfGnIJ7So`, `aoPc2L4ZuQg`, `dARcm-ratNg`, `5EAO2_45S1Y`, `3aBli-O5WtM`, `tNoyCbR9uek`.
- So the original "only public video" elimination does NOT hold on live YouTube data: five videos are viewable via direct URL. A direct-URL crawl cannot distinguish public from unlisted; the YouTube API snapshot (§1d) records all five as privacy=public as of Nov 17.

### 1d. Second record: `VyralX/light_result_r2.txt` (YouTube API snapshot, Nov 17)

- File mtime 2026-11-17 14:53:46Z. Its BEFORE list (5 videos, API `privacy` field) names `8rwdlaLNJT4`, `FWZN1dVfd-g`, `cCux4eKjLUE`, `1C9CyiqW1kI`, `sAymMXXCjFQ` — all `public` — matching the five viewable pages in §1c.
- It lists `sAymMXXCjFQ` publishedAt `2026-10-24T14:51:25Z` — 67 seconds after the manifest's `2026-10-24T14:50:18Z`. Both times are recorded; the difference is a scheduled-vs-API-recorded publish time, immaterial to the pick.
- `8rwdlaLNJT4` is NOT in the manifest at all — a duplicate Michelin upload that exists only on YouTube-side records.

### 1e. Re-asserted selection: `sAymMXXCjFQ` (grounds corrected)

- It is the ONLY video that is public+published in the channel's own manifest AND live-verified with title/description matching the manifest exactly.
- It is the earliest-published of the viewable set (Oct 24; the other Michelin upload `8rwdlaLNJT4` is Nov 2; the other viewable videos Oct 25/28/29).
- The other viewable videos are not the channel-designated pick: `8rwdlaLNJT4` is a later duplicate upload of the same Michelin content and is absent from the manifest; `FWZN1dVfd-g`, `cCux4eKjLUE`, `1C9CyiqW1kI` are carried as private/draft in the channel's own record — their YouTube-side viewability contradicts the channel record rather than designating them.
- **Strengthened limitation (carried):** view counts remain unmeasurable (§2), so NO video can be proven best-performing by views. The pick is the channel-designated, earliest, live-verified public video — not a view-ranked winner. If the coordinator wants a view-ranked pick, view data that does not exist live would be needed first.

## 2. View counts — NOT measurable live (named gap, not a guess)

- Stored metrics: VIDEO_METRICS = 0 rows (standing, TASK-VYR-005 / TASK-VYR-010) — no performance data exists anywhere.
- yt-dlp 2026.10.21 on VyralX-Server, all 11 IDs, 2026-11-30 ~01:47 IST:
  - No cookies: bot-check ("Sign in to confirm you're not a bot") for the reachable IDs; unavailable/removed/private for the rest.
  - With the Nov-28 pipeline cookie jar (`VyralX/data/youtube_cookies.txt`, the standing VYR-046 route): bot-check clears, pages load, but every reachable ID fails "Requested format is not available" (SABR-only — same standing failure as VYR-046 / VYR-094 downloads). No view_count returned for any ID.
- Web search + page crawl of the Shorts URL carry no view count.
- No ranking by views is possible from any live source right now; the selection rests on §1e, stated honestly. (Correction to the original §2 wording: the yt-dlp probe result for the non-viewable IDs is "unavailable/private/removed, indistinguishable" — the original "removed by the uploader" gloss is withdrawn; see §1a.)

## 3. Live description check (checkpoint 1 baseline, re-confirmed)

- `browser.open` on https://www.youtube.com/shorts/sAymMXXCjFQ (crawled 2026-11-29 20:06 UTC): video live, description present ("He dressed up in a luxury tuxedo for a 5-star Michelin dinner..."), hashtags #Shorts #Comedy #Viral #MichelinStar #FineDining #RichPeopleProblems #VyralX. **No profit link in the description yet.**
- Re-confirmed this run (crawled 2026-11-29 23:00 UTC): same description verbatim, same hashtags, still no profit link. TP13 independently re-confirmed the same (crawl 22:05 UTC, verdict review 6105055045).

## 4. Checkpoint 2 — YouTube leg now VERIFIED LIVE; EarnKaro leg still gated

- **YouTube OAuth — FIXED since the original filing (verified this run, WATCH357 §C(g) direction).** The standing "refresh token BROKEN" evidence (autopilot jobs 641/621/601/581/561 RefreshError) referred to the OLD token (now `VyralX/data/credentials/token.json.dead.bak`, Nov 9). The current token `VyralX/data/credentials/token.json` (re-authed 2026-11-28; file mtime 2026-11-29 20:35:23Z) was verified live this run ~04:40 IST via an in-memory refresh probe on VyralX-Server (bridge run_shell, no secret values read, printed, copied or logged; probe script deleted after running): HAS_REFRESH True, scopes `youtube` + `youtube.force-ssl` + `youtube.upload` (covers a description edit via `videos.update`), REFRESH_OK with new access-token expiry 2026-11-30 00:02:52 UTC. The API description-edit route is therefore AVAILABLE; no owner re-auth tap is needed for the YouTube leg.
- **EarnKaro profit-link creation — still login-gated.** Board record says the EarnKaro account is live on the personal Gmail (User ID 4711516, profit-link maker usable). Creating the link needs the EarnKaro login — no saved route known to this worker. Coordinator ruling on the EarnKaro login route is still owed; no link will be placed and no description edited until the link exists.
- Next step once the EarnKaro route is ruled: create the profit link, then edit `sAymMXXCjFQ`'s description via the YouTube API with the verified-live credential, then file checkpoint 2.

## 5. Hygiene

- No keys read or used, except the §4 refresh probe, which used the saved credential in-memory on the server only (WATCH357 §C(g) clearance); no secret value was printed, copied, or logged, and the probe wrote no files.
- No fleet writes. Read-only: bridge `get_system_info` + `run_shell` reads on server 5, yt-dlp metadata probes (no downloads), public-page crawls.
- VyralX.service on server 5: active / running, NRestarts 0 (checked at checkpoint 1 filing).
- Bridge transport: UP this run (get_system_info OK; WATCH350 noted flapping 00:59–01:30 IST).
- Server 2 checkout is at `9c71e0c8` (one merge behind main `2ea37c0f`) — noted, irrelevant to this read-only probe.
