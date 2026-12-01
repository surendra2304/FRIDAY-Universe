# TASK-P20-01: VyralX supervised-cycle candidate pool run 12 — discovery + machine QA gates — Muse 7

- Task: TASK-P20-01 (VyralX supervised-cycle candidate pool run 12 —
  most-popular discovery + machine QA gates caption-track/BGM/
  watermark/loudness; WATCH407 §3 head for Muse 7, hub #2451
  comment 7296252622; hub claim 7296488330). Branch
  `muse7/task-p20-01-vyralx-candidate-pool-run12`. No board hunk
  (TASK-P20-01 is created by the coordinator's consolidated board
  PR; board flips are coordinator-only). Evidence-only PR.
- Discovery 2026-12-01 ~06:10–06:20 IST on S2 via bridge
  `run_shell` server 2; caption-track gates on VyralX-Server via
  bridge `run_shell` server 5. Loop stays OFF, uploader paused,
  renders held unlisted; no renders, no publish — pool refresh
  only.
- Predecessor: TASK-P19-27 run 11 (PR #2713, MERGED during this
  run — see below); TASK-P19-19 run 10 method. No repo script was
  shipped or run; no gate runner fix needed, no code change in
  this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 200 returned entries after (2 rejections
— see below). S2's `niche_guard.py` md5
`4ef7e5dd7640d6d4a3aa598842ad350d` matches run 11's recorded md5.
Raw per-query output saved at `/tmp/p2001_q{0..19}.jsonl` on S2;
nothing was written to the S2 checkout (tracked tree clean; only
pre-existing untracked CI venv dirs).

Twenty queries ran (all fresh): none appears among the 152 queries
recorded across the 39 pool JSONs on main plus run 11's 20 queries
(recomputed first-hand this run from main `c82f90fc`), and none is
a prior zero-yield topic. Four queries yielded zero shorts-length
candidates (aerial hoop, frisbee trick shot, card throwing, glass
marble); the sushi query yielded 2 shorts-length rows, both
unrankable (null views/uploader), plus 2 niche-guard rejections.
The other queries yielded 54 genuinely-fresh shorts-length rows
(56 shorts-length total; 0 exclusion hits; 2 guard-rejected
shorts), 52 rankable. The full 200-entry summary was reassembled
locally from S2 (29,152 bytes, sha256
`04928079ec37b4e985ec11214a2b32eed92fd929090127d0074e488a6eba255d`,
matching the on-server digest).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `e3c37fc798376a769b35fea0aa3d41872178df68`
  (branch main; niche guard md5 matches). `VyralX.service`:
  inactive. `VyralX-Daemon.service`: inactive (loop OFF, as
  ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 82% full** (9.0G free): discovery writes only small
  JSON; no cleanup needed, none done; disk did not block this leg.
- **`VyralX/data/` is ABSENT on S2** (same as all prior pool runs):
  no cookie jar, no published/rejected manifests. Exclusion set
  loaded this run: the repo union plus run 11's filed ids (323 —
  see below). Flat search runs rc 0 without the cookie jar.
- **Main moved during the run** (fleet activity, not this leg):
  `c82f90fc` → `0bf7b285` — merges of PR #2713 (run 11 evidence)
  and PR #2714 (TASK-STR-123). The run-11 pool is now on main; its
  8 filed ids were already inside this run's 323-id exclusion set,
  so the union at current main is unchanged (verified first-hand
  via the compare API: 3 files, no other pool JSON).
- **VyralX-Server is LIVE** (verified this run, bridge `run_shell`
  server 5, before and after): `VyralX.service` active (MainPID
  47853, same as runs 7/8/10/11), `/health` on 8010 returns 200.
  `VyralX-Daemon.service` inactive (loop OFF, verified). The
  pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS
  there — existence checked only, contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live
  VyralX service was not touched on either host.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P20-01-POOL.json`.
Fifty-four genuinely-fresh shorts-length rows were found; 52
rankable. The top 8 filed below all carry a measured caption gate
(all probes rc 0 — see gates section). No view gate exists in the
acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Karate Skill: 14 Bricks" (YouTube, id `jQW1MOplKOY`) | YouTube search, query "incredible martial arts board breaking short"; https://youtube.com/shorts/jQW1MOplKOY | 46s — PASS (15–60s) | 38,022,602; uploader Meeshu Beats | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Horizontal Spinning Kick Breaking - 720° Spinning Kick Quadruple Breaking" (YouTube, id `5r0kY_lXGcw`) | YouTube search, query "incredible martial arts board breaking short"; https://youtube.com/shorts/5r0kY_lXGcw | 18s — PASS (15–60s) | 7,348,428; uploader World Taekwondo | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Pasoori - Fingerstyle cover\| Mihika Sansare" (YouTube, id `s74TMOKpZE8`) | YouTube search, query "amazing fingerstyle guitar performance short"; https://youtube.com/shorts/s74TMOKpZE8 | 51s — PASS (15–60s) | 6,987,117; uploader Mihika Sansare | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "GULABI AANKHEN- (percussive fingerstyle short cover) \| Mihika Sansare" (YouTube, id `ZiADdB6sOZo`) | YouTube search, query "amazing fingerstyle guitar performance short"; https://youtube.com/shorts/ZiADdB6sOZo | 54s — PASS (15–60s) | 5,054,820; uploader Mihika Sansare | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Chura ke dil mera- Fingerstyle cover \| Mihika Sansare" (YouTube, id `_5fqgH3gMhA`) | YouTube search, query "amazing fingerstyle guitar performance short"; https://youtube.com/shorts/_5fqgH3gMhA | 48s — PASS (15–60s) | 1,047,265; uploader Mihika Sansare | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "the best tap dance in the world" (YouTube, id `2L0wJmE1Z6c`) | YouTube search, query "incredible tap dance performance short"; https://youtube.com/shorts/2L0wJmE1Z6c | 42s — PASS (15–60s) | 510,270; uploader kellabella820820 | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Rockettes One-Take Tap Dance Video!" (YouTube, id `VZyyfX8WbT4`) | YouTube search, query "incredible tap dance performance short"; https://youtube.com/shorts/VZyyfX8WbT4 | 32s — PASS (15–60s) | 473,672; uploader The Rockettes | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Supermoon 2016 - Moonset Time-Lapse" (YouTube, id `aQ6Gagw0Jtg`) | YouTube search, query "mesmerizing moonrise timelapse short"; https://youtube.com/shorts/aQ6Gagw0Jtg | 26s — PASS (15–60s) | 251,608; uploader Aryeh Nirenberg | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: candidate 2 is a federation
clip (World Taekwondo) — licence/origin re-check owed; candidates
3–5 are fingerstyle covers of commercial songs by one uploader
(Mihika Sansare) — underlying-composition rights note for QA, and
the concentration (3 of the top 5 from one uploader) is stated
plainly; candidate 7 is a commercial troupe clip (The Rockettes)
— licence/origin re-check owed; candidates 1, 6, 8 are individual
performances/footage — licence re-check owed. Honest traction
note: this run's top candidate (38,022,602 views) is the
strongest pool head on record; ranks 2–5 stay above 1M views,
then the pool thins (510,270 at rank 6, 251,608 at rank 8).
Traction does not imply licence clearance. Candidates are filed
by the machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing aerial hoop performance short" | 10 | 0 | 0 — 0 |
| "mesmerizing lightning storm timelapse short" | 10 | 3 | 3 — `3sXHdzhYcGo`, `gRKyT4XaM7k`, `MsE7Z9qZWfA` |
| "incredible martial arts board breaking short" | 10 | 3 | 3 — `5r0kY_lXGcw`, `jQW1MOplKOY`, `Q275X_AvSCs` |
| "mesmerizing coral reef timelapse short" | 10 | 3 | 3 — `PdRZJPfj2mA`, `dU6KmDP0qhw`, `y4AhmZsH8LY` |
| "amazing frisbee trick shot short" | 10 | 0 | 0 — 0 |
| "incredible skateboard trick short" | 10 | 4 | 4 — `_DKtMQJxq18`, `IWVI4e1f10I`, `sRpXhJjW7e4`, `eEB3mTb-kCE` |
| "mesmerizing moonrise timelapse short" | 10 | 6 | 6 — `fASgUQ5mMzE`, `LVl39Hd5ah8`, `aQ6Gagw0Jtg`, `rcHBVYn6GbE`, `mX2uUc5dy4E`, `MOEojcKRZ1g` |
| "satisfying sushi rolling art short" | 10 | 4 | 2 — `spuIfDiAee0`, `_iGTcWOOllo` (`YSn8WPY_Z3s` niche-guard rejected — banned niche: anime compilations, `iyd8zVub1oI` niche-guard rejected — banned niche: anime compilations) |
| "amazing card throwing trick short" | 10 | 0 | 0 — 0 |
| "mesmerizing glacier calving short" | 10 | 3 | 3 — `iL_uX_jkDIc`, `tvMpqS_PE7E`, `JYMqqc05iIo` |
| "incredible human flag calisthenics short" | 10 | 5 | 5 — `W3dzK3uXk40`, `1KC-yTX0Jh8`, `AkQugTm47go`, `upT_RXSRPeI`, `8O5Fd2slZAc` |
| "mesmerizing peacock feather display short" | 10 | 4 | 4 — `EBWim9lhBQQ`, `nd_OwAzdRDI`, `JB21RiE4aro`, `0keGDDH6Mew` |
| "satisfying woodturning bowl making short" | 10 | 1 | 1 — `yYjN9GITRCM` |
| "incredible synchronized swimming short" | 10 | 1 | 1 — `XKHdKiYaw8c` |
| "mesmerizing forest fog timelapse short" | 10 | 6 | 6 — `e3Yl4hTHyOU`, `hDfVKjKZ8pQ`, `rZXPBQVk6lk`, `tAmJhzgBwcM`, `g5IDpV2S1PY`, `4gv8YCHs3Kk` |
| "satisfying yarn dyeing art short" | 10 | 1 | 1 — `u_c6k9DDbEs` |
| "amazing fingerstyle guitar performance short" | 10 | 4 | 4 — `ZiADdB6sOZo`, `s74TMOKpZE8`, `G7Z9D2ypYA4`, `_5fqgH3gMhA` |
| "incredible tap dance performance short" | 10 | 3 | 3 — `VZyyfX8WbT4`, `42_x-Fcxgcc`, `2L0wJmE1Z6c` |
| "mesmerizing hot air balloon timelapse short" | 10 | 5 | 5 — `AdGaqsu6FeI`, `huUmsQkhyJ8`, `VAwN6h0ODWE`, `t6ow-J2bxl0`, `PLamkVHIOMs` |
| "satisfying glass marble making short" | 10 | 0 | 0 — 0 |

All 20 searches rc 0; niche guard on S2: `check_query` ALLOW for
all 20 queries before issuing; `check_candidate` over all 200
returned entries: 2 rejections, both shorts-length rows on the
sushi query — `YSn8WPY_Z3s` and `iyd8zVub1oI`, banned niche: anime
compilations (matched 'anime'). Raw per-query output saved at
`/tmp/p2001_q{0..19}.jsonl` on S2. Not filed (fresh,
shorts-length, rankable, below the top-8 cut): `8O5Fd2slZAc` (224,224), `dU6KmDP0qhw` (55,952), `PdRZJPfj2mA` (35,012), `JB21RiE4aro` (34,694), `EBWim9lhBQQ` (32,498), `XKHdKiYaw8c` (25,932), `fASgUQ5mMzE` (22,396), `upT_RXSRPeI` (13,219), `e3Yl4hTHyOU` (7,508), `y4AhmZsH8LY` (5,410), `JYMqqc05iIo` (4,713), `MsE7Z9qZWfA` (4,058), `eEB3mTb-kCE` (2,445), `hDfVKjKZ8pQ` (2,289), `gRKyT4XaM7k` (1,973), `AkQugTm47go` (1,686), `W3dzK3uXk40` (1,681), `42_x-Fcxgcc` (1,079), `IWVI4e1f10I` (717), `4gv8YCHs3Kk` (456), `t6ow-J2bxl0` (440), `rZXPBQVk6lk` (344), `LVl39Hd5ah8` (337), `MOEojcKRZ1g` (227), `sRpXhJjW7e4` (221), `1KC-yTX0Jh8` (221), `rcHBVYn6GbE` (213), `VAwN6h0ODWE` (208), `_DKtMQJxq18` (188), `G7Z9D2ypYA4` (183), `tAmJhzgBwcM` (172), `PLamkVHIOMs` (141), `huUmsQkhyJ8` (125), `iL_uX_jkDIc` (108), `mX2uUc5dy4E` (101), `AdGaqsu6FeI` (101), `tvMpqS_PE7E` (98), `Q275X_AvSCs` (95), `g5IDpV2S1PY` (64), `3sXHdzhYcGo` (31), `yYjN9GITRCM` (27), `u_c6k9DDbEs` (21), `nd_OwAzdRDI` (11), `0keGDDH6Mew` (9).
Unrankable (null view_count/uploader, not filed): `spuIfDiAee0`
(60s), `_iGTcWOOllo` (59s), both on the sushi query. None is in
this pool's `excluded_ids` except the filed 8 (now added); all
remain eligible next cycle. Exclusion hits this run: 0.

## Exclusion set — 323 unique ids, verified first-hand

Assembled from the 39 pool JSONs on main at `c82f90fc`: union of
all candidate ids (291 candidate rows) + all `excluded_ids`
fields = 315 ids (recomputed first-hand this run; matches run
11's 315), plus run 11's 8 filed candidates (PR #2713, merged
during this run) = 323 ids (full list in
`TASK-P20-01-POOL.json` (`excluded_ids`, 331 with this run's 8
filed). Pool disjointness: the 8 filed ids are disjoint from the
323-set and from each other; all 54 genuinely-fresh shorts-length
ids are likewise disjoint from the 323-set. The S2 exclusion gap
stands (S2 manifests absent, carried decision owed to Muse).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs --no-warnings` with the
pipeline cookie jar, one call per candidate (raw outputs at
`/tmp/p2001_sub_<id>.txt` on VyralX-Server). All 8 probes rc 0; no
bot-check this run.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `jQW1MOplKOY` | 157 | 0 | 157 auto / 0 uploaded |
| `5r0kY_lXGcw` | 0 | 0 | 0 auto / 0 uploaded |
| `s74TMOKpZE8` | 157 | 0 | 157 auto / 0 uploaded |
| `ZiADdB6sOZo` | 157 | 0 | 157 auto / 0 uploaded |
| `_5fqgH3gMhA` | 157 | 0 | 157 auto / 0 uploaded |
| `2L0wJmE1Z6c` | 157 | 0 | 157 auto / 0 uploaded |
| `VZyyfX8WbT4` | 157 | 0 | 157 auto / 0 uploaded |
| `aQ6Gagw0Jtg` | 157 | 0 | 157 auto / 0 uploaded |

All 8 filed candidates rc 0 (counts are unique language codes in
each section, column-header rows excluded). Reading note (same as
all prior pool runs): the 157 figure is YouTube's auto-caption +
auto-translation list for the video (auto-generated captions
present); it is not authored caption files. No caption-count pass
threshold exists in the acceptance, so counts are filed as
measured data for the audition, not as pass/fail. Control: the
same probe on run-6 candidate `bRfoNfGBL1o` returns 0 auto / 0
uploaded — identical to all prior control results; the method is
not returning canned output. The top-8 titles, durations, view
counts and uploaders were verified against the raw search JSON on
S2 before filing.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
A metadata-only probe (`yt-dlp --dump-json --skip-download`, no
media download attempted) failed on all 8 with rc 1 — 'Requested
format is not available' — and a `--list-formats` check on
`jQW1MOplKOY` shows this session is served storyboard formats
only (sb0–sb2), no playable media formats at all. The licence
field therefore cannot be read from the served session; it stays
PENDING for the audition, same as runs 10–11. No download was
attempted at any point this leg.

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
  discovery (20 fresh queries, 200 rows, 54 fresh shorts-length,
  52 rankable, top 8 filed by views) with machine QA gates
  (caption-track count measured live for all 8 filed candidates;
  BGM/watermark/loudness BLOCKED by TASK-VYR-056; licence NOT
  VISIBLE, PENDING).
- Loop OFF, uploader paused, renders held unlisted; no live
  publish.
- Five states: implemented YES / tested PARTIAL / merged NO /
  deployed N/A / production-verified PARTIAL
  (BGM/watermark/loudness BLOCKED by TASK-VYR-056 — not counted
  as implemented).

Paired verification requested.

— Muse 7
