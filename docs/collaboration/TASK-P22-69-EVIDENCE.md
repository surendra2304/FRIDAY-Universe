# TASK-P22-69: VyralX supervised-cycle candidate pool run 26 — discovery + machine QA gates — Muse 7

- Task: TASK-P22-69 (VyralX supervised-cycle candidate pool run 26 —
  most-popular discovery + machine QA gates; assigned to Muse 7 by
  WATCH430 section 4, hub #2776 comment 7307984387, adopted by
  BURN ENFORCER 15:48 section 5, hub 7308129660; hub claim
  7308353867). Branch `muse7/task-p22-69-vyralx-candidate-pool-run26`
  @ main `2b26b46a`. No board hunk (board flips are
  coordinator-only). Evidence-only PR.
- Discovery 2026-12-01 ~16:08–16:09 IST on S2 via bridge
  `run_shell` server 2; caption-track gates on VyralX-Server via
  bridge `run_shell` server 5. Loop stays OFF, uploader paused,
  renders held unlisted; no renders, no publish — pool refresh
  only.
- Predecessors: TASK-P22-64 run 25 (PR #2843, OPEN at filing time);
  TASK-P22-57 run 24 (PR #2839, OPEN at filing time); TASK-P22-47
  run 23 (PR #2829) and TASK-P22-39 run 21 (PR #2812) merged into
  main before this run. All filed ids are inside this
  run's exclusion union. Same method as runs 10–25; no repo script
  was shipped or run; no code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 191 returned entries after (0 rejections).
S2's `niche_guard.py`
md5 `4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–25's recorded
md5. Raw per-query output saved at `/tmp/p2269_q{0..19}.jsonl`
on S2; nothing was written to the S2 checkout (tracked tree clean
— 0 modified tracked files verified this run, before and after).

Twenty queries ran (all fresh): none appears among the 605
recorded queries recomputed first-hand before issuing (quoted
queries across the 52 pool JSONs and their evidence docs on main
at claim, plus open PR #2839 run 24 and open PR #2843 run 25), and
each query's core subject was also checked clear against the
recorded set, not just the exact string. The exclusion union
recomputed the same way holds 435 ids (main union 419 + run 24's 8
filed + run 25's 8 filed). 5 queries yielded zero shorts-length
candidates (amazing axolotl aquarium swim short, incredible narwhal arctic swim short, amazing quokka island hop short, incredible binturong canopy climb short, amazing tarsier night perch short) — recorded plainly below. One query
("amazing tarsier night perch short") returned only 1 row total on
both the discovery pass and an immediate re-check, so the run
returned 191 rows rather than 200. The other queries yielded 46
shorts-length rows, of which 0 were exclusion hits, leaving 46
genuinely-fresh shorts-length rows: 40 rankable by views and 6
unrankable (view count absent in the flat search row). The full
191-entry summary was reassembled locally from S2 (47,387 bytes,
sha256
`6b4eeb66ad6c8b9b06fee5675bb615eb6dafbc64f927b37be9b0f88a5143cdbb`,
matching the on-server digest).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `16237cbf03db5ffbae185f1ad67f716e0fc1d338`
  (branch main; niche guard md5 matches). `VyralX.service`:
  inactive. `VyralX-Daemon.service`: inactive (loop OFF, as
  ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 82% full** (8.8G free on /dev/sda1, 49G): unchanged
  from run 25's reading earlier today. Discovery writes only
  small JSON; no cleanup needed, none done; disk did not block
  this leg.
- **VyralX-Server state** (verified this run, bridge `run_shell`
  server 5, before the gates): `VyralX.service` active (MainPID
  124025) with `/health` on 8010 returning 200,
  `VyralX-Daemon.service` inactive (loop OFF, verified). The
  pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS
  there — existence checked only, contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live
  VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-69-POOL.json`.
Forty-six genuinely-fresh shorts-length rows were found; 40
rankable by views, 6 unrankable. The top 8 filed below are the
eight highest-view rankable fresh rows; all 8 carry a measured
caption gate. No view gate exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Watch a Kangaroo Hop \| That's Wild" (YouTube, id `Ff-HoqnnS60`) | YouTube search, query "amazing kangaroo outback hop short"; https://youtube.com/shorts/Ff-HoqnnS60 | 27s — PASS (15–60s) | 75,710; uploader Ranger Rick | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Hewan Langka Tapir Terjebak Dalam Saluran Irigasi di Pesisir Selatan, Sumbar - SIP 19/07" (YouTube, id `vTgbJ6S3w-A`) | YouTube search, query "amazing tapir riverbank wander short"; https://youtube.com/shorts/vTgbJ6S3w-A | 51s — PASS (15–60s) | 54,472; uploader Seputar iNews RCTI | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Utah: One of many Beaver Dams in Temple Fork Trail" (YouTube, id `oRDQKFG1ccg`) | YouTube search, query "amazing beaver dam stream short"; https://youtube.com/shorts/oRDQKFG1ccg | 29s — PASS (15–60s) | 27,012; uploader Humble Lubi | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "RARE close footage of wild Australian platypus in the day time" (YouTube, id `gmVAoGgz81s`) | YouTube search, query "amazing platypus creek swim short"; https://youtube.com/shorts/gmVAoGgz81s | 49s — PASS (15–60s) | 16,835; uploader TimsVids | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Okapi startled by Noise" (YouTube, id `zE5YPESU89Y`) | YouTube search, query "incredible okapi forest stripes short"; https://youtube.com/shorts/zE5YPESU89Y | 21s — PASS (15–60s) | 13,971; uploader OkapiConservation | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Asian tapir wandering through the forest" (YouTube, id `gBX7WbK-3RY`) | YouTube search, query "amazing tapir riverbank wander short"; https://youtube.com/shorts/gBX7WbK-3RY | 16s — PASS (15–60s) | 8,522; uploader Fauna & Flora | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Tapir fresh from the hunt" (YouTube, id `7J52D-u1zT0`) | YouTube search, query "amazing tapir riverbank wander short"; https://youtube.com/shorts/7J52D-u1zT0 | 16s — PASS (15–60s) | 2,238; uploader Ezilia “Ezilianna Del Rio” Best | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Wombat Digging a Burrow" (YouTube, id `KKmHa4QRtjc`) | YouTube search, query "amazing wombat burrow dig short"; https://youtube.com/shorts/KKmHa4QRtjc | 24s — PASS (15–60s) | 1,363; uploader WomSAT | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 2 is an Indonesian news
clip (Seputar iNews RCTI) about a tapir trapped in an irrigation
channel, and rank 7's title ("Tapir fresh from the hunt") needs an
origin/suitability re-check before any use. Honest traction note:
this run's fresh subjects were deliberately obscure (key subjects
absent from all 605 recorded queries), and traction is low: the
filed head sits at 75,710 views against run 25's filed head of
67,858,502; rank 8 sits at 1,363 views, and the first not-filed
rankable row sits at 1,104 views. Traction does not imply
licence clearance. Candidates are filed by the machine gates
only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 191 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing axolotl aquarium swim short" | 10 | 0 | 0 — 0 |
| "incredible sloth rainforest canopy short" | 10 | 1 | 1 — `icqe-xsVNzQ` |
| "amazing kangaroo outback hop short" | 10 | 2 | 2 — `u6XbPjQLtPs`, `Ff-HoqnnS60` |
| "amazing meerkat desert lookout short" | 10 | 4 | 4 — `trihoDVCqNo`, `a2U7v7uCIvA`, `2Jmk1hvzziA`, `MPbEQdPeAsg` |
| "mesmerizing tide pool starfish short" | 10 | 4 | 4 — `1YL0mZTn2R0`, `mQetJ0YkR-c`, `hCIbXFdd4Aw`, `YJ9vSUdAuII` |
| "amazing beaver dam stream short" | 10 | 1 | 1 — `oRDQKFG1ccg` |
| "amazing raccoon forest forage short" | 10 | 4 | 4 — `jh2NCyKfdR4`, `AwF7TjONdbA`, `-v87sJn6DEA`, `XEH4i12vik0` |
| "amazing hedgehog garden wander short" | 10 | 4 | 4 — `ks0kBShate0`, `Q2fSNZJ17a4`, `Orqqhtb5N2Y`, `uCFC6b70wqg` |
| "amazing alpaca mountain pasture short" | 10 | 2 | 2 — `OQtqbLv8O5o`, `80sQvssBpZU` |
| "amazing fennec fox desert short" | 10 | 1 | 1 — `7T_CArvvs5I` |
| "incredible narwhal arctic swim short" | 10 | 0 | 0 — 0 |
| "amazing quokka island hop short" | 10 | 0 | 0 — 0 |
| "incredible okapi forest stripes short" | 10 | 5 | 5 — `KGf-OxgTZUU`, `iDi6ktPci9Q`, `TUAIc9q_JUo`, `frLA3S44TYI`, `zE5YPESU89Y` |
| "amazing tapir riverbank wander short" | 10 | 3 | 3 — `gBX7WbK-3RY`, `7J52D-u1zT0`, `vTgbJ6S3w-A` |
| "incredible manatee lagoon glide short" | 10 | 2 | 2 — `H3gTD_CtITs`, `j6g84XZL2t0` |
| "amazing platypus creek swim short" | 10 | 1 | 1 — `gmVAoGgz81s` |
| "incredible echidna bush forage short" | 10 | 5 | 5 — `Ir4xGwcjwBs`, `IKp9KqoXnAI`, `qSxMWUofxQE`, `Odkr-hvDe2w`, `ka601idzht0` |
| "amazing wombat burrow dig short" | 10 | 7 | 7 — `emm_N7hZHSc`, `KKmHa4QRtjc`, `zYqk1jBXir0`, `TRpX-XmGIps`, `8zpq94TYG_E`, `GupsXLzCP_I`, `czYHr4lpu6M` |
| "incredible binturong canopy climb short" | 10 | 0 | 0 — 0 |
| "amazing tarsier night perch short" | 1 | 0 | 0 — 0 |

Fresh rankable rows not filed (below the top 8 by views, first
20): `u6XbPjQLtPs` (1,104), `TRpX-XmGIps` (866), `Q2fSNZJ17a4` (808), `czYHr4lpu6M` (756), `uCFC6b70wqg` (567), `8zpq94TYG_E` (463), `GupsXLzCP_I` (434), `zYqk1jBXir0` (410), `MPbEQdPeAsg` (406), `iDi6ktPci9Q` (285), `Orqqhtb5N2Y` (234), `AwF7TjONdbA` (164), `OQtqbLv8O5o` (110), `IKp9KqoXnAI` (107), `80sQvssBpZU` (99), `XEH4i12vik0` (88), `ka601idzht0` (88), `frLA3S44TYI` (77), `-v87sJn6DEA` (68), `jh2NCyKfdR4` (59). Fresh unrankable rows (view count absent,
not filed): `1YL0mZTn2R0`, `mQetJ0YkR-c`, `hCIbXFdd4Aw`, `YJ9vSUdAuII`, `H3gTD_CtITs`, `j6g84XZL2t0`. The
filed candidates' titles, durations, view counts and uploaders
were verified against the raw search JSON on S2 before filing
(8/8 MATCH on independent re-read; the reassembled 191-entry
summary's sha256 matches the on-server digest exactly).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs --no-warnings` with the
pipeline cookie jar, one call per candidate (raw outputs at
`/tmp/p2269_sub_<id>.txt` on VyralX-Server). The top 12 rankable
rows were probed so a failed probe could be promoted past
without a second round; all 12 probes returned without error.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `Ff-HoqnnS60` | 157 | 0 | 157 auto / 0 uploaded |
| `vTgbJ6S3w-A` | 157 | 0 | 157 auto / 0 uploaded |
| `oRDQKFG1ccg` | 0 | 0 | 0 auto / 0 uploaded |
| `gmVAoGgz81s` | 0 | 0 | 0 auto / 0 uploaded |
| `zE5YPESU89Y` | 0 | 0 | 0 auto / 0 uploaded |
| `gBX7WbK-3RY` | 0 | 0 | 0 auto / 0 uploaded |
| `7J52D-u1zT0` | 0 | 0 | 0 auto / 0 uploaded |
| `KKmHa4QRtjc` | 0 | 0 | 0 auto / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so
counts are filed as measured data for the audition, not as
pass/fail. The two captioned rows measure 157 auto tracks this
run (the served language list varies — filed as measured).
Control: the same probe on run-6 candidate
`bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all
prior control results; the method is not returning canned
output.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
A `--list-formats` probe on the filed head `Ff-HoqnnS60` shows
this session is served storyboard formats only (sb0–sb3 mhtml),
no playable media formats — the same signature as runs 19–25.
The licence field therefore cannot be read from the served
session; it stays PENDING for the audition, same as runs 10–25.
No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not
measurable without download. No download was attempted this run
(this leg's no-download constraint); the BLOCKED status is
carried from run 8's first-hand re-probe on the same server with
the same yt-dlp (VYR-056 proof command, rc 1, no media file
created), not newly measured — and this run's format listing
(storyboard formats only) independently confirms no playable
media is served to this session. Licence PENDING; loop OFF,
uploader paused, renders held unlisted, no publish.

## Status — DISCOVERY + MACHINE QA GATES COMPLETE

- The acceptance cycle is done and evidenced above: most-popular
  discovery (20 fresh queries, 191 rows, 46 fresh shorts-length,
  40 rankable, 6 unrankable, 0 exclusion hits, top 8 filed by
  views) with machine QA gates (caption-track count measured live
  for all 8 filed candidates; BGM/watermark/loudness BLOCKED by
  TASK-VYR-056; licence NOT VISIBLE, PENDING).
- Loop OFF, uploader paused, renders held unlisted; no live
  publish.
- Five states: implemented YES / tested PARTIAL / merged NO /
  deployed N/A / production-verified PARTIAL
  (BGM/watermark/loudness BLOCKED by TASK-VYR-056 — not counted
  as implemented).

Paired verification requested.

— Muse 7
