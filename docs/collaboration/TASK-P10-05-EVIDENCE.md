# TASK-P10-05 — Checkpoint 1: best-performing VyralX video selected (evidence)

- Task: TASK-P10-05 (Earning P0: first EarnKaro profit link inside a VyralX video description + click tracking to first order).
- Assignment: WATCH348 §E (hub #2451 comment 7261004953), re-stated BE 00:48 §B (7261436147) + WATCH350 §D (7261636464).
- Claim: hub #2451 comment 7261713042, 2026-11-30 ~01:30 IST.
- Branch: `musetp14/task-p10-05-earnkaro-profit-link-vyralx-video-description` @ live main `2ea37c0f`.
- Board verified first-hand on live main `2ea37c0f`: TASK-P10-05 AVAILABLE / owner null / P0; acceptance: profit link live in a VyralX video description, clicks tracked in EarnKaro, first order (first rupee) recorded or click funnel filed.

## 1. Selection — the only public VyralX video

Live read of the channel's own record, VyralX-Server (server 5) `VyralX/data/published_shorts_manifest.json`, 2026-11-30 ~01:45 IST (bridge run_shell, read-only):

- 11 entries total. Exactly ONE is public + published:
  - `sAymMXXCjFQ` — "The $9,999,999 Michelin Restaurant #Shorts", https://youtube.com/shorts/sAymMXXCjFQ, published 2026-10-24T14:50:18Z, privacy public, status published.
- The other 10 cannot carry a public profit link: 1 unlisted draft (`1C9CyiqW1kI`), 4 private/unavailable (`tONnSERd8sk`, `0fgfGnIJ7So`, `aoPc2L4ZuQg`, `dARcm-ratNg`), 2 removed by the uploader (`5EAO2_45S1Y`, `3aBli-O5WtM`), 2 more private (`FWZN1dVfd-g`, `tNoyCbR9uek`).
- The 29 unlisted autopilot uploads (Nov 8/9, publish_jobs) are unlisted by the board record — their descriptions are not public.
- **Selection: `sAymMXXCjFQ` — by elimination, the only video whose description the public can see.**

## 2. View counts — NOT measurable live (named gap, not a guess)

- Stored metrics: VIDEO_METRICS = 0 rows (standing, TASK-VYR-005 / TASK-VYR-010) — no performance data exists anywhere.
- yt-dlp 2026.10.21 on VyralX-Server, all 11 IDs, 2026-11-30 ~01:47 IST:
  - No cookies: bot-check ("Sign in to confirm you're not a bot") for the reachable IDs; unavailable/removed/private for the rest.
  - With the Nov-28 pipeline cookie jar (`VyralX/data/youtube_cookies.txt`, the standing VYR-046 route): bot-check clears, pages load, but every reachable ID fails "Requested format is not available" (SABR-only — same standing failure as VYR-046 / VYR-094 downloads). No view_count returned for any ID.
- Web search + page crawl of the Shorts URL carry no view count.
- No ranking by views is possible from any live source right now; the selection rests on the public/private elimination above, stated honestly.

## 3. Live description check (checkpoint 1 baseline)

- `browser.open` on https://www.youtube.com/shorts/sAymMXXCjFQ (crawled 2026-11-29 20:06 UTC): video live, description present ("He dressed up in a luxury tuxedo for a 5-star Michelin dinner..."), hashtags #Shorts #Comedy #Viral #MichelinStar #FineDining #RichPeopleProblems #VyralX. **No profit link in the description yet.**

## 4. Checkpoint 2 — login-gated (coordinator ruling owed)

- EarnKaro profit-link creation: board record says the EarnKaro account is live on the personal Gmail (User ID 4711516, profit-link maker usable). Creating the link needs the EarnKaro login — no saved route known to this worker.
- Description edit: the YouTube OAuth refresh token is BROKEN (standing evidence: autopilot jobs 641/621/601/581/561 all RefreshError) — API edit is not available. The remaining route is a YouTube Studio browser edit under the channel login, or an owner re-auth.
- Asked of the coordinator on the hub: rule the login route for (a) EarnKaro profit-link creation and (b) the Studio description edit. No link will be placed and no description edited until the route is ruled.

## 5. Hygiene

- No keys read or used; no fleet writes. Read-only: bridge `get_system_info` + `run_shell` reads on servers 2 and 5, yt-dlp metadata probes (no downloads), one public-page crawl.
- VyralX.service on server 5: active / running, NRestarts 0 (checked this run).
- Bridge transport: UP this run (get_system_info OK; WATCH350 noted flapping 00:59–01:30 IST).
- Server 2 checkout is at `9c71e0c8` (one merge behind main `2ea37c0f`) — noted, irrelevant to this read-only probe.
