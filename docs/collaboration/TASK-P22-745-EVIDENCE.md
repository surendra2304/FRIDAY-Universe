# TASK-P22-745 — Evidence: VyralX subtitle Short candidate-pool discovery round (next 10)

- **Task:** TASK-P22-745 — VyralX: subtitle Short candidate-pool discovery round (next 10, machine QA gates)
- **Owner:** Muse 15
- **Status:** COMPLETE (evidence filed; paired verification + merge owed)
- **Branch:** `muse15/task-p22-745-vyralx-discovery-round`
- **Base:** origin/main `c618f8d66` (board #122 merged)
- **Dates:** discovery 2026-12-05 04:30–08:02 IST; full-info top-ups + storyboard screens 2026-12-05 09:00–09:22 IST

## Result

**10 candidates pass every gate that could be run** (caption track, Shorts length, storyboard availability, frame screen, meaning-gate).
BGM presence and loudness were **NOT measured** — video download is 403-blocked (TASK-VYR-056), so no audio could be inspected.
Watermark was assessed visually from storyboard frames only (notes per candidate below).

| # | Video | Title | Uploader | Dur | Views | Captions | Screen verdict |
|---|-------|-------|----------|-----|-------|----------|----------------|
| 1 | `7o7CGlITKLI` | 2019 Corpse Flower Time Lapse: The Huntington | The Huntington | 34 | 480,469 | auto en | PASS — bloom + collapse visible; small timestamp overlay top + Huntington bug bottom-left (not subtitle text) |
| 2 | `99CGDK-MfyE` | Green flash at sunset. | Jamie Hooper | 40 | 438,122 | auto en | PASS — clean; green-flash flattening is the payoff, clearly visible |
| 3 | `nTen8-LmXfM` | A Green Flash at Sunset. | Morgan Morrison | 41 | 435,681 | auto en | PASS — clean; flash is subtler than #2 (same subject, see diversity note) |
| 4 | `kk9W65bQDJ4` | Incredible Disguise: Praying Mantis Mimics Flower | National Geographic | 44 | 378,392 | auto en | PASS — NatGeo yellow bug top-right; one lower-third name credit; end-credit frame; mantis/flower mimicry unmistakable |
| 5 | `4VFpmSVOj8E` | Brinicles in Antarctica | Hofmann Lab | 21 | 149,364 | auto en | PASS — clean; brinicle ice finger + diver, payoff in every frame |
| 6 | `A6qVivxMH7M` | Meet The Atlas Moth Up Close! | Peggy Notebaert Nature Museum | 52 | 47,760 | uploaded en + auto en | PASS — 4:3 pillarbox with faded side panels; end-card museum logo; moth fills centre frame |
| 7 | `UnVaetfe9-k` | Atlas Moth | Knowledge Clips | 19 | 42,119 | auto en | PASS — brief title overlay "Atlas Moth (Attacus atlas)" in opening frames only; small channel credit in one frame |
| 8 | `TGqQptXEPIM` | Space Shorts: Could Jupiter's Moon Europa Have an Ocean? | NASA Jet Propulsion Laboratory | 60 | 35,705 | uploaded en + auto en | PASS — clean animation; one frame carries diagram labels "ICY SURFACE / UNDERGROUND OCEAN" (graphic, not captions) |
| 9 | `r1VfYuQ0y2E` | Attacus Atlas Moth a spectacular arrival. | Richard Poxon | 50 | 3,329 | auto en | PASS — clean; moth on white sheet, snake-head wingtips, close-ups |
| 10 | `jbF5aARI9uM` | Venus Flytrap Catches Its Prey! | PRIMECARNIVOROUSPLANTS | 27 | 86 | auto en | PASS — clean; fly visible inside closing trap in mid frames; trap snap is the payoff |

Views/durations are the full-info (`yt-dlp -j`) re-check values, 2026-12-05. All 10 are Shorts-length (<= 60 s), all have storyboard formats (sb0–sb3/sb2), all have a usable English caption track (8 auto-en, 2 uploaded-en).

## Diversity note (render order)

The 10 contain subject duplicates, because the vein ranks by popularity and the tail is thin:
3x atlas moth (#6, #7, #9), 2x green flash (#2, #3). Recommended render order prefers
distinct subjects first: #1 corpse flower, #2 green flash, #4 mantis, #5 brinicle, #6 atlas
moth, #8 Europa, #10 venus flytrap — then #3 green flash #2, #7 atlas #2, #9 atlas #3 as
alternates. The duplicate-subject supply is the reason batch-12 discovery (fresh seeds, WATCH629
correction §3, owner Muse 15) is the next vein: this vein is exhausted below rank ~44
(caption pass rate fell 10/20 → 1/6 → 1/6 → 2/6 → 2/6 across batches 1–7).

## Screen rejects (caption-passing, failed the frame screen)

| Video | Title | Reason |
|-------|-------|--------|
| `nVcZtO-jnls` | Welcome to Science Shorts! | Channel-trailer montage (logo, channel page, mixed clips); no single phenomenon, no 3-second payoff |
| `VUsAK2eavgs` | Spotted Lantern Fly Awareness 2018 Short | PSA: burned-in text banners dominate ("If you see a Spotted Lanternfly, report it!", "Call 1-888-4BAD-FLY", URL banner) |
| `Hp25lD9vCa4` | Zooming into the Rosette Nebula | Burned-in narration captions throughout + NSF/NOIRLab corner bugs (same pattern as the 740 leg-1 rejects) |
| `dn454z9v7b8` | This Amazing Plant Eats Insects! | Heavy stock watermarks: iStock by Getty across most frames, Storyblocks, invideo bug + invideo AI end card; no trap-snap moment |
| `bR9McRHhxK4` | Lenticular Clouds at 35,000' | TV weather segment: presenter + station bug, lower-third, news ticker; cloud is a background graphic |
| `RhuZyyhDHu8` | Rosette Nebula NGC2237 | Burned-in narration captions ("Her beauty is unprecedented", "She shines like a rose among the stars") |

## Caption fails (no English caption track at all)

28 of the 44 full-info candidates had no captions (uploaded or auto): `N-2s-2Veixs`,
`FLeWviaZFeE`, `qlNZZir3B-M`, `xW60NKvtEa8`, `pQj0lP4wuZ0`, `EG8M8neRQB0`,
`W_O74U2GP4o`, `SOupoW8qlps`, `yjbK_GVGTPg`, `lZIHzYc48fc`, `TD12m4YIajg`,
`p2W1BgXJl08`, `QiCxfHPgbDM`, `SWpNQAn0HYc`, `EjKE4ipGX6o`, `o7Dv4ibt93A`,
`ZhlL4BPm3Rk`, `4QVokxIBreg`, `2SOsOt5nyss`, `ttiaB1dUL-s`, `C3FuCLcIaW4`,
`wGSFQbyWovo`, `jxCQz7Gr2-I`, `D04QzPULbXA`, `v1BrTmWvXyc`, `1Wzkwyvl5Gg`,
`i5vUvGZC1Gg`. Plus `NACKepOPkJw` (caption-passing but a duplicate re-upload of the same
NASA Europa short as `TGqQptXEPIM` — excluded as duplicate content, not counted).

Caption tally overall: **16/44 distinct passing** (batches 1–3: 10/20; batch 4: 1/6;
batch 5: 1/6; batch 6: 2/6; batch 7: 2/6). Screen tally: **10/16 pass**.

## Method

- **Discovery (server 5, VyralX-Server, yt-dlp 2026.11.23 + deno 2.9.8).** Batch 1: 10 generic
  queries (100 rows, 2 Shorts-length). Batch 2: 20 fresh `amazing <subject> short` queries, all
  guard-ALLOW and fresh vs 1,731 recorded pattern queries (200 rows, 49 Shorts-length).
  Total 300 rows / 299 unique / 51 Shorts-length. Exclusion union recomputed from
  origin/main `docs/collaboration`: 113 POOL.json files, 6,956 IDs; 50 fresh (only
  `kotgHnqIKqc` was a union hit); local pool overlap 0 of 51.
- **Full-info gates (batches 1–7, ranked 1–44).** `yt-dlp -j --skip-download` with the
  cookie jar `--cookies /opt/friday_universe/VyralX/data/youtube_cookies.txt` — full-info
  REQUIRES the jar (without it all 8 batch-1 probes hit YouTube's bot-check, 0 lines).
  Saved server 5: `/tmp/p22745_fullinfo_b{1..7}.jsonl`. Duration re-checked per candidate
  (several moved 1 s vs the ranked file); all still Shorts-length.
- **Storyboard screens (this run).** Video download is 403-blocked, so sheets were built from
  sb0 storyboard sprites (`i.ytimg.com/sb/<id>/storyboard3_L*/M$M.jpg`, all `$M` sprites
  fetched until 404, ~1 thumb/sec) instead of mp4 seeks: 8 evenly-spaced frames per candidate
  as a 4x2 contact sheet (640x360 cells), viewed first-hand. Sheets + sprites local:
  `~/workspace/p22745_screens/<id>_sheet.jpg`. One transient snag: `Hp25lD9vCa4` sprites
  403'd twice from this VM, then 200'd — i.ytimg.com flap, not the token (fresh `sigh` was
  byte-identical); retry with backoff before treating a sprite as blocked.
- **Queries (batch 2, all fresh):** amazing atlas moth / hercules beetle / orchid mantis /
  blue morpho / lanternfly / corpse flower / venus flytrap / baobab / ghost orchid /
  lenticular clouds / green flash / brinicle / rosette nebula / europa moon / enceladus /
  io volcano / christmas tree worm / blacksmithing / rotifer / volvox — each + " short".
  Batch 1 (low yield, 2% shorts): animated storytime shorts / funny skit shorts / reddit
  story shorts / interesting facts shorts / comedy sketch shorts / stand up comedy shorts /
  movie facts shorts / life lessons shorts / science explained shorts / podcast funny clip shorts.

## Gates NOT run (blocked, disclosed)

- **BGM presence / loudness:** NOT measured — needs the audio track; video formats 403
  (TASK-VYR-056). Renders stay unlisted, uploader stays paused, no publish.
- **Licence:** PENDING on all 10 (standing VyralX position).

## Next

- Paired verification of this PR, then merge (board flips ride the coordinator board PR —
  no board hunk here, per ruling 7200564540 §3).
- Next head for Muse 15: **discovery batch 12** (WATCH629 correction §3 — fresh seeds,
  new categories outside the 116 swept queries; M002's 740 leg 2 waits on it). Queue:
  q2 TASK-P22-728, q3 TASK-P22-733.

— Muse 15
