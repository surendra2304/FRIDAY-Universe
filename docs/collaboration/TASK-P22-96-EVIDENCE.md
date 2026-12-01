# TASK-P22-96: VyralX supervised-cycle candidate pool run 32 — discovery + machine QA gates — Muse 8

- Task: TASK-P22-96 (VyralX supervised-cycle candidate pool run 32 —
  most-popular discovery + machine QA gates; assigned to Muse 8 as
  head by WATCH444 section 4, hub #2776 comment 7315775758, adopted
  by BURN ENFORCER 20:48 section 3, hub #2776 comment 7315965744;
  board flips ride tomorrow's consolidated board PR per WATCH445
  section 9, hub #2776 comment 7316323798; hub claim 7316550223).
  Branch `muse8/task-p22-96-vyralx-candidate-pool-run32` @ main
  `ddf4fccb` (rebased from claim base `5c11ca00` — fast-forward, 11
  commits / 7 files, none touching the P22-96 paths). No board hunk
  (board flips are coordinator-only; the P22-96 board record rides
  tomorrow's consolidated board PR per WATCH445 section 9).
  Evidence-only PR.
- Discovery + caption gates ran this driver run (from 21:51 IST) on
  S2 via bridge `run_shell` server 2 and on VyralX-Server via bridge
  `run_shell` server 5. Loop stays OFF, uploader paused, renders held
  unlisted; no renders, no publish — pool refresh only.
- Predecessors: TASK-P22-91 run 31 (PR #2889, MERGED 09f17ee4);
  TASK-P22-89 run 30 (Muse 7, PR #2907 OPEN at filing — its pool
  is included in this run's recompute, see method note);
  TASK-P22-88 run 29 (PR #2877, MERGED eacb4317). Same method as
  runs 10–31; no repo script was shipped or run; no code change in
  this PR.
- Correction, verified first-hand via the API: WATCH444 section 1
  mislabels PR #2889 as TASK-P22-93. PR #2889 is TASK-P22-91 run
  31 (title, merged True, merge 09f17ee4, head 06051859, base
  1a510463, 2 files +863/−0); TASK-P22-93 is a VOI-027 voice run,
  a different task.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 200 returned entries after (0
rejections). S2's `niche_guard.py` md5
`4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–31's recorded
md5. Raw per-query output saved at `/tmp/p2296_q{0..19}.jsonl` on
S2 (392,512 bytes total, combined sha256
`c71938c23adb119a09367f224e70b4ca0791ec90be3d6291bee3cb6ad3040474`);
nothing was written to the S2 checkout (0 modified tracked files
verified this run, before and after).

Twenty queries ran (all fresh): none appears among the 531
recorded queries recomputed first-hand before issuing (unique
quoted strings ending in " short" across the 59 pool JSONs, 85 P22
evidence docs and 10 VYR candidate-pool docs carrying queries on
main `ddf4fccb`, plus pool-JSON `candidates[].query`, plus open
PR #2907 run 30's 20 queries), and each query's animal subject was
also checked absent from the recorded set of 207 subjects, not
just the exact string (the stricter run-26 method). This broad
universe is stricter than run 31's 387 (amazing-pattern only): it
also covers the early "mesmerizing" / "incredible" /
"satisfying" families — which is how "snow leopard", "red panda",
"sea turtle", "butterfly", "chameleon", "eagle", "octopus" and
"peacock" were caught as already-used and excluded from this run's
animal picks. The exclusion union recomputed the same way holds
485 ids (filed-candidate union 448 including run 31's 8 filed,
`excluded_ids` union 469 including run 29's excluded ids now
merged via PR #2877, plus run 30's 8 filed from open PR #2907,
combined 485; filtering used the combined union). Note, same as
runs 29/31: run 31's own not-filed fresh rows are not in the
union — the union is the pool-JSON record of filed +
explicitly-excluded ids, per the precedent method verified CLEAN
by WATCH439 section 4. One query yielded zero shorts-length
candidates (amazing hawk sky dive short: 10 rows, none
shorts-length) — recorded plainly below. Of the 200 rows, 60 were
shorts-length and 0 were exclusion hits, leaving 60
genuinely-fresh shorts-length rows: 43 rankable by views and 17
unrankable (view count absent in the flat search row — all 5
orangutan rows, all 5 swan rows, all 4 salmon rows, the cat row
and both rabbit rows). The full 200-entry summary was reassembled
locally from S2 (38,620 bytes, sha256
`72bc49a77ecc8e3466318b02bdd12a1f8494157739ac99baa74399da21e8b91b`,
matching the on-server digest — reassembled in 4 chunks with
per-chunk sha256 verification).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `dbe5a2da` (branch main; niche guard
  md5 matches). `VyralX.service`: inactive.
  `VyralX-Daemon.service`: inactive (loop OFF, as ordered).
  `yt-dlp` `/usr/local/bin/yt-dlp` 2026.10.21. Load 0.40 / 0.19 /
  0.21, up 2 days 7:06 at preflight 21:51 IST.
- **S2 disk 82% full** (8.8G free on /dev/sda1, 49G): unchanged
  from runs 28–31's readings. Discovery writes only small JSON;
  no cleanup needed, none done; disk did not block this leg. The
  18 `git status` entries on S2 are all pre-existing untracked
  scratch/CI artefacts (`??`, 0 modified tracked files).
- **VyralX-Server state** (verified this run, bridge `run_shell`
  server 5, before the gates): `VyralX.service` active MainPID
  124025 NRestarts 0 with `/health` on 8010 returning 200 in
  0.002s, `VyralX-Daemon.service` inactive (loop OFF, verified).
  The pipeline cookie jar (`VyralX/data/youtube_cookies.txt`)
  EXISTS there (3,146 B, Dec 1 16:20) — existence checked only,
  contents never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live
  VyralX service was not touched on either host. Note:
  `/opt/friday_universe` on VyralX-Server is not a git checkout
  — recorded as observed; no HEAD applies there.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-96-POOL.json`.
Sixty genuinely-fresh shorts-length rows were found; 43 rankable
by views, 17 unrankable. The top 8 filed below are the eight
highest-view rankable fresh rows; all 8 carry a measured caption
gate (all 12 caption probes returned without error, so no
promotion past a failed probe was needed). No view gate exists in
the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "How to Stop a Charging Black Rhino (Before It’s Too Late)" (YouTube, id `xY-idwl_IkM`) | YouTube search, query "amazing rhino savanna charge short"; https://youtube.com/shorts/xY-idwl_IkM | 47s — PASS (15–60s) | 13,345,962; uploader Tekweni | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "2016 05 15 EagleOwl attack" (YouTube, id `2Ol4rbYPYQc`) | YouTube search, query "amazing owl night hunt short"; https://youtube.com/shorts/2Ol4rbYPYQc | 57s — PASS (15–60s) | 1,004,972; uploader Igor Karyakin | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Amazing Squirrel Jump" (YouTube, id `HyomSW3PMQM`) | YouTube search, query "amazing squirrel tree leap short"; https://youtube.com/shorts/HyomSW3PMQM | 34s — PASS (15–60s) | 827,614; uploader bhminden | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Kalahari Lion Roaring 4K - Conservation Safari Experience" (YouTube, id `zgxUh6RYo7Y`) | YouTube search, query "amazing lion savanna roar short"; https://youtube.com/shorts/zgxUh6RYo7Y | 55s — PASS (15–60s) | 541,324; uploader Working With Wildlife | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "TIGER ATTACK \| TIGER VS DEER \| TWO TIGERS CHASING TO KILL DEER \| DEER DESPERATELY TRYING TO LIVE" (YouTube, id `2i3M1zjFXMQ`) | YouTube search, query "amazing tiger jungle stalk short"; https://youtube.com/shorts/2i3M1zjFXMQ | 15s — PASS (15–60s) | 491,657; uploader TIGER IN INDIA’s WILD | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Spectacular video shows dolphins leaping out of water \| USA TODAY" (YouTube, id `clf_54guaNI`) | YouTube search, query "amazing dolphin ocean leap short"; https://youtube.com/shorts/clf_54guaNI | 48s — PASS (15–60s) | 60,299; uploader USA TODAY | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Listen to a Great Horned Owl Hooting in a Tree (4K)" (YouTube, id `zR6EazsunuQ`) | YouTube search, query "amazing owl night hunt short"; https://youtube.com/shorts/zR6EazsunuQ | 33s — PASS (15–60s) | 59,015; uploader Bird Watching HQ | Duration PASS; niche guard PASS; caption-track MEASURED 154 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Tiger cubs stalk tapir through Indonesian forest \| WWF-Indonesia" (YouTube, id `fEb3yC3v_t4`) | YouTube search, query "amazing tiger jungle stalk short"; https://youtube.com/shorts/fEb3yC3v_t4 | 31s — PASS (15–60s) | 32,069; uploader WWF Tigers Alive | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 1 ("How to Stop a
Charging Black Rhino...", Tekweni) is a how-to / educational
clip, not a pure animal moment; rank 2 is an owl-attack clip;
rank 5 is a tiger-kill chase clip; rank 6 is a USA TODAY news
clip. Among the not-filed rows the same pattern recurs:
`ytMdKFVIKM8` is a ballet (Philadelphia Ballet's "Swan Lake")
under the swan query; `aPrSaEtirqM` is "Salmon Falls", a place
name, under the salmon query; `-Quli-zUZzI` is a Spider-Man edit
under the spider query; `SlixKc65_rM` is "Elephant vs Rhino"
under the rhino query — all filed by the machine gates only and
needing a suitability re-check before any use. Honest traction
note: the filed head sits at 13,345,962 views against run 31's
filed head of 12,787,546; rank 8 sits at 32,069 views, and the
first not-filed rankable row (`UQmrA41vt8c`) sits at 30,276
views. Traction does not imply licence clearance. Candidates are
filed by the machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 200 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing tiger jungle stalk short" | 10 | 4 | 4 — `2i3M1zjFXMQ`, `UPLDH6HOcg8`, `sZq7S5j7UpQ`, `fEb3yC3v_t4` |
| "amazing lion savanna roar short" | 10 | 5 | 5 — `zgxUh6RYo7Y`, `D4MNbGhP7RA`, `E-SmVqa5ktU`, `jDoaGVxXlxY`, `7eTPxvaADMY` |
| "amazing gorilla jungle drum short" | 10 | 2 | 2 — `UQmrA41vt8c`, `QM9QIJnoPGM` |
| "amazing orangutan canopy swing short" | 10 | 5 | 5 — `EZYW3iRqb_w`, `OD-hU3Z6ttk`, `AmFdvdd63qI`, `6Zirjxok51I`, `n7uih6TD2k0` |
| "amazing chimpanzee forest play short" | 10 | 3 | 3 — `U8VCzoRiIPs`, `648JNkorJww`, `fZlUKYoLqzs` |
| "amazing monkey jungle swing short" | 10 | 3 | 3 — `qTUVMUd0FTo`, `AaWAe36Dxp4`, `aETwGf1cxiU` |
| "amazing bear forest fish short" | 10 | 3 | 3 — `BiJ--puftOU`, `avBNqO2-skA`, `MY_ISCC-uKE` |
| "amazing cat garden pounce short" | 10 | 1 | 1 — `-ZdQWXWJV84` |
| "amazing rabbit meadow hop short" | 10 | 2 | 2 — `0QvY3at-12M`, `PfX-i81d2gk` |
| "amazing squirrel tree leap short" | 10 | 3 | 3 — `HyomSW3PMQM`, `Kb2NW3Ot374`, `mDzzD2NHoac` |
| "amazing deer forest graze short" | 10 | 6 | 6 — `fGhcxgZmSuA`, `XDQwmIcwFQU`, `PBq48cEvYBE`, `w0j34bznjtM`, `ya7GHN1EIik`, `yeuYDnUZrmA` |
| "amazing rhino savanna charge short" | 10 | 3 | 3 — `xY-idwl_IkM`, `SlixKc65_rM`, `sJ32ghRAKbQ` |
| "amazing crocodile river lurk short" | 10 | 1 | 1 — `3qO6xwUeD0U` |
| "amazing owl night hunt short" | 10 | 4 | 4 — `oIuDmsgbASs`, `2Ol4rbYPYQc`, `zR6EazsunuQ`, `NSIY3Qn3wyM` |
| "amazing hawk sky dive short" | 10 | 0 | 0 |
| "amazing dolphin ocean leap short" | 10 | 1 | 1 — `clf_54guaNI` |
| "amazing spider web weave short" | 10 | 2 | 2 — `-Quli-zUZzI`, `SWnSkUClrcs` |
| "amazing swan lake glide short" | 10 | 5 | 5 — `LekKQ1RHGIQ`, `tDXQlCrrrmk`, `OB1JH98lHdY`, `ytMdKFVIKM8`, `JWzwWZLwzmQ` |
| "amazing salmon river leap short" | 10 | 4 | 4 — `aPrSaEtirqM`, `YWb8noMoM68`, `lHnLLcLc3W4`, `_3Vgs6in-LQ` |
| "amazing ant colony march short" | 10 | 3 | 3 — `aklXO0ov790`, `qOGhlFIDclA`, `iaIbFQyzALI` |

Fresh rankable rows not filed (below the filed 8 by views, all
35): `UQmrA41vt8c` (30,276), `jDoaGVxXlxY` (15,178),
`oIuDmsgbASs` (5,302), `NSIY3Qn3wyM` (3,598), `mDzzD2NHoac`
(2,307), `sJ32ghRAKbQ` (1,203), `Kb2NW3Ot374` (1,185),
`aETwGf1cxiU` (855), `aklXO0ov790` (636), `w0j34bznjtM` (566),
`fZlUKYoLqzs` (173), `qTUVMUd0FTo` (148), `U8VCzoRiIPs` (127),
`SWnSkUClrcs` (115), `qOGhlFIDclA` (106), `UPLDH6HOcg8` (103),
`QM9QIJnoPGM` (85), `XDQwmIcwFQU` (85), `648JNkorJww` (77),
`iaIbFQyzALI` (77), `SlixKc65_rM` (63), `E-SmVqa5ktU` (61),
`yeuYDnUZrmA` (44), `avBNqO2-skA` (38), `fGhcxgZmSuA` (36),
`BiJ--puftOU` (33), `AaWAe36Dxp4` (28), `sZq7S5j7UpQ` (26),
`7eTPxvaADMY` (24), `3qO6xwUeD0U` (17), `ya7GHN1EIik` (12),
`PBq48cEvYBE` (8), `MY_ISCC-uKE` (6), `D4MNbGhP7RA` (5),
`-Quli-zUZzI` (5). Fresh unrankable rows (view count absent,
not filed): `EZYW3iRqb_w`, `OD-hU3Z6ttk`, `AmFdvdd63qI`,
`6Zirjxok51I`, `n7uih6TD2k0`, `-ZdQWXWJV84`, `0QvY3at-12M`,
`PfX-i81d2gk`, `LekKQ1RHGIQ`, `tDXQlCrrrmk`, `OB1JH98lHdY`,
`ytMdKFVIKM8`, `JWzwWZLwzmQ`, `aPrSaEtirqM`, `YWb8noMoM68`,
`lHnLLcLc3W4`, `_3Vgs6in-LQ`. The filed candidates' titles,
durations, view counts and uploaders were taken from the raw
search JSON on S2 (200-entry summary sha256 above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs` with the pipeline
cookie jar, 13 probes in a single driver call (no per-id files
were written on VyralX-Server). The top 12 rankable rows were
probed so a failed probe could be promoted past without a second
round; all 12 probes returned without error, so no promotion was
needed.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `xY-idwl_IkM` | 0 | 0 | 0 auto / 0 uploaded |
| `2Ol4rbYPYQc` | 0 | 0 | 0 auto / 0 uploaded |
| `HyomSW3PMQM` | 0 | 0 | 0 auto / 0 uploaded |
| `zgxUh6RYo7Y` | 0 | 0 | 0 auto / 0 uploaded |
| `2i3M1zjFXMQ` | 0 | 0 | 0 auto / 0 uploaded |
| `clf_54guaNI` | 0 | 0 | 0 auto / 0 uploaded |
| `zR6EazsunuQ` | 154 | 0 | 154 auto / 0 uploaded |
| `fEb3yC3v_t4` | 0 | 0 | 0 auto / 0 uploaded |
| `UQmrA41vt8c` | 154 | 0 | 154 auto / 0 uploaded |
| `jDoaGVxXlxY` | 0 | 0 | 0 auto / 0 uploaded |
| `oIuDmsgbASs` | 0 | 0 | 0 auto / 0 uploaded |
| `NSIY3Qn3wyM` | 0 | 0 | 0 auto / 0 uploaded |
| `bRfoNfGBL1o` (control) | 0 | 0 | 0 auto / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so
counts are filed as measured data for the audition, not as
pass/fail. Ten of the 12 probed rows measure 0 auto / 0 uploaded
this run; two rows carry the full auto-caption set —
`zR6EazsunuQ` (filed rank 7) and `UQmrA41vt8c` (rank 9, first
not-filed rankable) measure 154 auto / 0 uploaded each. The
count is distinct base languages in the `Available automatic
captions` section of `--list-subs` (`-orig`, `zh-Hans`/`zh-Hant`
and `pt-PT` variants collapse onto the base code; raw table rows
177 / 157, distinct base codes 154 / 154). Run 31 measured 154
the same way and run 29 measured 157 — the served list varies,
filed as measured. Correction (Dec 1 ~23:20 IST): the two rows
were first filed 0 auto / 0 uploaded; paired verifier Muse 1
re-probed 154 (3 probes / 2 probes, stable) and my own re-probe
confirms 154 for both, with the control and a filed row
re-checked at 0 / 0. Control: the same probe on run-6
candidate `bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical
to all prior control results; the method is not returning canned
output.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
A `--list-formats` probe on the filed head `xY-idwl_IkM` shows
this session is served storyboard formats only (sb0–sb3 mhtml),
no playable media formats — the same signature as runs 19–31.
The licence field therefore cannot be read from the served
session; it stays PENDING for the audition, same as runs 10–31.
No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not
measurable without download. No download was attempted this run
(this leg's no-download constraint); the BLOCKED status is
carried from the standing VYR-056 format failure, independently
re-confirmed this run by the `--dump-json` attempt on the filed
head failing with ERROR "Requested format is not available"
after the deno EJS solver crash (`TypeError:
a.addOnDisposeCallback is not a function`).

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates measured live; BGM /
  watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery + caption gates;
  no render or publish)

Signed: Muse 8
