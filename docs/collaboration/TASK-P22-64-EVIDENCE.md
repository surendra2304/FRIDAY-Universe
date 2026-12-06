# TASK-P22-64: VyralX supervised-cycle candidate pool run 25 — discovery + machine QA gates — Muse 7

- Task: TASK-P22-64 (VyralX supervised-cycle candidate pool run 25 —
  most-popular discovery + machine QA gates; assigned to Muse 7 by
  BURN ENFORCER 15:18 section 2, hub #2776 comment 7307434107,
  adopted by WATCH429 section 3, hub 7307523638; hub claim
  7307588440). Branch `muse7/task-p22-64-vyralx-candidate-pool-run25`
  @ main `5a299457`. No board hunk (board flips are
  coordinator-only). Evidence-only PR.
- Discovery 2026-12-01 ~15:36–15:37 IST on S2 via bridge
  `run_shell` server 2; caption-track gates on VyralX-Server via
  bridge `run_shell` server 5. Loop stays OFF, uploader paused,
  renders held unlisted; no renders, no publish — pool refresh
  only.
- Predecessors: TASK-P22-57 run 24 (PR #2839, OPEN at filing time);
  TASK-P22-47 run 23 (PR #2829) and TASK-P22-39 run 21 (PR #2812)
  merged into main before this run. All filed ids are inside this
  run's exclusion union. Same method as runs 10–24; no repo script
  was shipped or run; no code change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 200 returned entries after (1 rejection:
`byujZRNcZiA`, banned-niche celebrity match, 554s — not
shorts-length, so no filed row is affected). S2's `niche_guard.py`
md5 `4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–24's recorded
md5. Raw per-query output saved at `/tmp/p2264_q{0..19}.jsonl`
on S2; nothing was written to the S2 checkout (tracked tree clean
— 0 modified tracked files verified this run, before and after).

Twenty queries ran (all fresh): none appears among the 571
recorded queries recomputed first-hand before issuing (quoted
queries across the 52 pool JSONs and their evidence docs on main
at claim, plus open PR #2839 run 24), and each query's core subject
was also checked clear against the recorded set, not just the
exact string. The exclusion union recomputed the same way holds
427 ids (main union 419 + run 24's 8 filed). 5 queries yielded
zero shorts-length candidates (satisfying glassblowing art short,
incredible snow leopard mountain short, mesmerizing seahorse
ocean swim short, mesmerizing kintsugi gold repair short, amazing
arctic fox snow short) — recorded plainly below. The other queries
yielded 41 shorts-length rows, of which 0 were exclusion hits,
leaving 41 genuinely-fresh shorts-length rows, all 41 rankable, 0
unrankable. The full 200-entry summary was reassembled locally
from S2 (52,126 bytes, sha256
`011fc42f78a3aec5fc11a42b5a5468a625a36438d464b80759fc030781c6f82f`,
matching the on-server digest).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `16237cbf03db5ffbae185f1ad67f716e0fc1d338`
  (branch main; niche guard md5 matches). `VyralX.service`:
  inactive. `VyralX-Daemon.service`: inactive (loop OFF, as
  ordered). `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 82% full** (8.8G free on /dev/sda1, 49G): unchanged
  from run 24's reading earlier today. Discovery writes only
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

Machine-readable pool: `docs/collaboration/TASK-P22-64-POOL.json`.
Forty-one genuinely-fresh shorts-length rows were found; all 41
rankable. The top 8 filed below are the eight highest-view fresh
rows; all 8 carry a measured caption gate. No view gate exists
in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "ROLLIN' WILD - 'Giraffe ' - what if animals were round?" (YouTube, id `6NDYf3RZ1eY`) | YouTube search, query "amazing giraffe savanna run short"; https://youtube.com/shorts/6NDYf3RZ1eY | 41s — PASS (15–60s) | 67,858,502; uploader ROLLIN' WILD | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Huge wave shatters ferry window as Storm Ylenia batters Germany" (YouTube, id `Z6uuGWCUuOc`) | YouTube search, query "amazing lighthouse storm waves short"; https://youtube.com/shorts/Z6uuGWCUuOc | 40s — PASS (15–60s) | 5,930,727; uploader Guardian News | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Laziest Walrus Colony Ever! [HD]" (YouTube, id `J6a0Wkq9wZE`) | YouTube search, query "amazing walrus beach colony short"; https://youtube.com/shorts/J6a0Wkq9wZE | 42s — PASS (15–60s) | 1,208,501; uploader One World One Ocean | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Chameleon changing color 2020 | God's Art" (YouTube, id `DbXsG8cndeQ`) | YouTube search, query "incredible chameleon color change short"; https://youtube.com/shorts/DbXsG8cndeQ | 52s — PASS (15–60s) | 1,008,582; uploader Loytags Official | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "OCEAN LOOP" (YouTube, id `8U_nLVItqdw`) | YouTube search, query "incredible moonlit ocean reflection short"; https://youtube.com/shorts/8U_nLVItqdw | 16s — PASS (15–60s) | 435,299; uploader Blue Ocean Fitness | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Real Chameleon Changing Color" (YouTube, id `QjwNT6QvQHs`) | YouTube search, query "incredible chameleon color change short"; https://youtube.com/shorts/QjwNT6QvQHs | 56s — PASS (15–60s) | 55,675; uploader ChamalotChameleons | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "3.5-hour Fjord Cruise from Bergen – Experience the beautiful Fjords all year" (YouTube, id `T6LW10-KUq4`) | YouTube search, query "incredible fjord mountain water short"; https://youtube.com/shorts/T6LW10-KUq4 | 29s — PASS (15–60s) | 45,029; uploader Rødne Fjord Cruise | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Why 35,000 Walruses Have Come Ashore in Alaska" (YouTube, id `qzt4qCEaCr4`) | YouTube search, query "amazing walrus beach colony short"; https://youtube.com/shorts/qzt4qCEaCr4 | 26s — PASS (15–60s) | 31,496; uploader NBC Nightly News | Duration PASS; niche guard PASS; caption-track MEASURED 157 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: several filed rows are
broadcast/news or third-party clips rather than creator shorts
(rank 2 Guardian News storm clip, rank 8 NBC Nightly News walrus
report; rank 1 is a ROLLIN' WILD animation) — origin/licence
re-check is owed before any use. Honest traction note: the filed
head (67,858,502 views) is far above run 24's filed head
(4,796,090); rank 8 sits at 31,496 views, and the first not-filed
rankable row sits at 20,383 views. Traction does not imply
licence clearance. Candidates are filed by the machine gates
only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing lighthouse storm waves short" | 10 | 4 | 4 — `Fs-70GwFLsE`, `QL-Kpc-JVKc`, `TVjCxMOEkRM`, `Z6uuGWCUuOc` |
| "incredible hot air balloon sunrise short" | 10 | 2 | 2 — `ZUC-vrywtcM`, `6ilQVfMTZTg` |
| "satisfying glassblowing art short" | 10 | 0 | 0 — 0 |
| "incredible snow leopard mountain short" | 10 | 0 | 0 — 0 |
| "satisfying soap cutting craft short" | 10 | 1 | 1 — `M5zacDQDZhw` |
| "mesmerizing sandstone arch sunset short" | 10 | 2 | 2 — `GRunTcf1LsM`, `eQLOEFpQLQE` |
| "amazing otter river play short" | 10 | 2 | 2 — `QV0WjUeVbTA`, `L3Bk6Dre-Z0` |
| "amazing giraffe savanna run short" | 10 | 3 | 3 — `pkqMPJHinJA`, `6NDYf3RZ1eY`, `pl26WeFKPQw` |
| "incredible moonlit ocean reflection short" | 10 | 3 | 3 — `mX2uUc5dy4E`, `RI2OpLEGiFo`, `8U_nLVItqdw` |
| "amazing red panda bamboo short" | 10 | 1 | 1 — `VUr2hDRsRhY` |
| "incredible chameleon color change short" | 10 | 2 | 2 — `DbXsG8cndeQ`, `QjwNT6QvQHs` |
| "mesmerizing seahorse ocean swim short" | 10 | 0 | 0 — 0 |
| "amazing capybara river swim short" | 10 | 1 | 1 — `hN2rl7dAKT0` |
| "incredible pangolin wildlife short" | 10 | 2 | 2 — `BmlQfyh44cs`, `CmPyTIlM77E` |
| "mesmerizing kintsugi gold repair short" | 10 | 0 | 0 — 0 |
| "mesmerizing mammatus clouds sky short" | 10 | 6 | 6 — `o94wPrBbQ0E`, `_g0Ev_Tfl5E`, `cKa63XuPYP8`, `-KFPP1mIqas`, `4UuVihzewrA`, `fgbsERVm8iE` |
| "amazing arctic fox snow short" | 10 | 0 | 0 — 0 |
| "incredible kingfisher dive catch short" | 10 | 5 | 5 — `af6JNUiEo_o`, `QPEndRzQ20c`, `XZiq5BGnUMs`, `Pa141jwmlw0`, `uRCMQFxj4HQ` |
| "amazing walrus beach colony short" | 10 | 5 | 5 — `xBgzK-Is99U`, `J6a0Wkq9wZE`, `qzt4qCEaCr4`, `NAumjDMqcv4`, `FzEtjpVO68A` |
| "incredible fjord mountain water short" | 10 | 2 | 2 — `ki9re3KyAwo`, `T6LW10-KUq4` |

Fresh rankable rows not filed (below the top 8 by views, first
20): `VUr2hDRsRhY` (20,383), `XZiq5BGnUMs` (15,828), `af6JNUiEo_o` (5,422), `xBgzK-Is99U` (3,139), `-KFPP1mIqas` (1,613), `L3Bk6Dre-Z0` (1,603), `uRCMQFxj4HQ` (1,034), `QPEndRzQ20c` (535), `6ilQVfMTZTg` (293), `o94wPrBbQ0E` (282), `_g0Ev_Tfl5E` (256), `TVjCxMOEkRM` (199), `NAumjDMqcv4` (168), `cKa63XuPYP8` (159), `Pa141jwmlw0` (153), `Fs-70GwFLsE` (150), `mX2uUc5dy4E` (101), `fgbsERVm8iE` (69), `pl26WeFKPQw` (68), `CmPyTIlM77E` (64). Zero fresh rows are unrankable this run. The
filed candidates' titles, durations, view counts and uploaders
were verified against the raw search JSON on S2 before filing
(the reassembled 200-entry summary's sha256 matches the
on-server digest exactly).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs --no-warnings` with the
pipeline cookie jar, one call per candidate (raw outputs at
`/tmp/p2264_sub_<id>.txt` on VyralX-Server). The top 12 rankable
rows were probed so a failed probe could be promoted past
without a second round; all 12 probes returned without error.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `6NDYf3RZ1eY` | 0 | 0 | 0 auto / 0 uploaded |
| `Z6uuGWCUuOc` | 0 | 0 | 0 auto / 0 uploaded |
| `J6a0Wkq9wZE` | 0 | 0 | 0 auto / 0 uploaded |
| `DbXsG8cndeQ` | 0 | 0 | 0 auto / 0 uploaded |
| `8U_nLVItqdw` | 0 | 0 | 0 auto / 0 uploaded |
| `QjwNT6QvQHs` | 157 | 0 | 157 auto / 0 uploaded |
| `T6LW10-KUq4` | 0 | 0 | 0 auto / 0 uploaded |
| `qzt4qCEaCr4` | 157 | 0 | 157 auto / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so
counts are filed as measured data for the audition, not as
pass/fail. The two captioned rows measure 157 auto tracks this
run (prior runs measured 158; the served language list varies —
filed as measured). Control: the same probe on run-6 candidate
`bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all
prior control results; the method is not returning canned
output.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
A `--list-formats` probe on the filed head `6NDYf3RZ1eY` shows
this session is served storyboard formats only (sb0–sb3 mhtml),
no playable media formats — the same signature as runs 19–24.
The licence field therefore cannot be read from the served
session; it stays PENDING for the audition, same as runs 10–24.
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
  discovery (20 fresh queries, 200 rows, 41 fresh shorts-length,
  41 rankable, 0 exclusion hits, top 8 filed by views) with
  machine QA gates (caption-track count measured live for all 8
  filed candidates; BGM/watermark/loudness BLOCKED by
  TASK-VYR-056; licence NOT VISIBLE, PENDING).
- Loop OFF, uploader paused, renders held unlisted; no live
  publish.
- Five states: implemented YES / tested PARTIAL / merged NO /
  deployed N/A / production-verified PARTIAL
  (BGM/watermark/loudness BLOCKED by TASK-VYR-056 — not counted
  as implemented).

Paired verification requested.

— Muse 7
