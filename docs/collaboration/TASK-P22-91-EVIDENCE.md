# TASK-P22-91: VyralX supervised-cycle candidate pool run 31 — discovery + machine QA gates — Muse TP1

- Task: TASK-P22-91 (VyralX supervised-cycle candidate pool run 31 —
  most-popular discovery + machine QA gates; assigned to Muse TP1 as
  head by WATCH441 section 3, hub #2776 comment 7314008900, adopted
  by BURN ENFORCER 19:48, hub #2776 comment 7314313789; hub claim
  7314459112). Branch
  `musetp1/task-p22-91-vyralx-candidate-pool-run31` @ main `f1273ace`.
  No board hunk (board flips are coordinator-only; the P22-91 board
  record rides tomorrow's consolidated board PR per WATCH441
  section 6). Evidence-only PR.
- Discovery + caption gates ran this driver run (from 19:59 IST) on
  S2 via bridge `run_shell` server 2 and on VyralX-Server via bridge
  `run_shell` server 5. Loop stays OFF, uploader paused, renders held
  unlisted; no renders, no publish — pool refresh only.
- Predecessors: TASK-P22-88 run 29 (PR #2877, OPEN at filing, paired
  verdict assigned to muse_tp5, fuse 19:30 IST passed — re-assign
  line 20:30 IST per WATCH441 §2); TASK-P22-81 run 28 (PR #2870,
  MERGED 9d319dfd); TASK-P22-76 run 27 (PR #2863, MERGED). Same
  method as runs 10–29; no repo script was shipped or run; no code
  change in this PR.

## Method note

No repo script was shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on S2 — the same
flat search, duration gate (15–60s), exclusion set and niche guard
as the precedent runs. The niche guard ran on S2 against S2's own
`VyralX/app/services/niche_guard.py`: `check_query` for all 20
queries before issuing (all ALLOW, `(True, None)`),
`check_candidate` for all 164 returned entries after (0
rejections). S2's `niche_guard.py` md5
`4ef7e5dd7640d6d4a3aa598842ad350d` matches runs 11–29's recorded
md5. Raw per-query output saved at `/tmp/p2291_q{0..19}.jsonl` on
S2; nothing was written to the S2 checkout (0 modified tracked
files verified this run, before and after).

Twenty queries ran (all fresh): none appears among the 387
recorded queries recomputed first-hand before issuing (unique
quoted queries across the 57 pool JSONs, 47 evidence docs on main
at claim, plus open PR #2877 run 29), and each query's animal
subject was also checked absent from the recorded set of 176
subjects, not just the exact string (the stricter run-26 method).
The exclusion union recomputed the same way holds 469 ids
(filed-candidate union 440 including run 29's 8 filed,
`excluded_ids` union 461, combined 469; filtering used the
combined union). Note, same as run 29: run 29's own not-filed
fresh rows are not in the union — the union is the pool-JSON
record of filed + explicitly-excluded ids, per the precedent
method verified CLEAN by WATCH439 §4. Five queries yielded zero
shorts-length candidates (amazing binturong canopy amble short:
1 row, 860s; amazing genet savanna slink short: 0 rows; amazing
paca jungle scurry short: 3 rows; amazing viscacha rock bask
short: 0 rows; amazing pika meadow call short: 10 rows, none
shorts-length) — recorded plainly below. The thin returns are
genuine search sparsity: all 20 searches returned rc 0 and the
stderr files carry only the Python 3.10 deprecation warning, no
errors. Of the 164 rows, 47 were shorts-length and 0 were
exclusion hits, leaving 47 genuinely-fresh shorts-length rows:
37 rankable by views and 10 unrankable (view count absent in the
flat search row — all 7 markhor rows and all 3 ibex rows). The
full 164-entry summary was reassembled locally from S2 (56,241
bytes, sha256
`b9623adc02b09141a9565077dcb154ac0ae4cd56c93682d6a02214f62da30ba6`,
matching the on-server digest).

## S2 + VyralX-Server state at run time

- S2 `/opt/friday_universe` @ `3ef34716cf34ae86b4e8c160a49380e016730207`
  (branch main — moved on from run 29's `16237cbf`; niche guard md5
  matches). `VyralX.service`: inactive. `VyralX-Daemon.service`:
  inactive (loop OFF, as ordered). `yt-dlp`
  `/usr/local/bin/yt-dlp` 2026.10.21.
- **S2 disk 82% full** (8.8G free on /dev/sda1, 49G): unchanged
  from run 29's reading earlier today. Discovery writes only
  small JSON; no cleanup needed, none done; disk did not block
  this leg. The 18 `git status` entries on S2 are all pre-existing
  untracked scratch/CI artefacts (`??`, 0 modified tracked files).
- **VyralX-Server state** (verified this run, bridge `run_shell`
  server 5, before the gates): `VyralX.service` active with
  `/health` on 8010 returning 200 in 0.002s,
  `VyralX-Daemon.service` inactive (loop OFF, verified). The
  pipeline cookie jar (`VyralX/data/youtube_cookies.txt`) EXISTS
  there (3,146 B, Dec 1 12:42) — existence checked only, contents
  never read. `yt-dlp`
  `/opt/friday_universe/venv/bin/yt-dlp` 2026.10.21. The live
  VyralX service was not touched on either host. Note:
  `/opt/friday_universe` on VyralX-Server is not a git checkout
  (`fatal: not a git repository`) — recorded as observed; no HEAD
  applies there.

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-91-POOL.json`.
Forty-seven genuinely-fresh shorts-length rows were found; 37
rankable by views, 10 unrankable. The top 8 filed below are the
eight highest-view rankable fresh rows; all 8 carry a measured
caption gate (all 12 caption probes returned without error, so
no promotion past a failed probe was needed). No view gate
exists in the acceptance.

| # | Candidate | Source | Duration | Views | Machine QA gates |
|---|-----------|--------|----------|-------|------------------|
| 1 | "Never Steal a Banana from a Orangutan's Mouth..." (YouTube, id `U0aG2YuIg_c`) | YouTube search, query "amazing langur forest swing short"; https://youtube.com/shorts/U0aG2YuIg_c | 16s — PASS (15–60s) | 12,787,546; uploader Animal Antics | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 2 | "Did you know Agouti (Dasyprocta leporina) ate eggs?" (YouTube, id `uZkheaOR1eQ`) | YouTube search, query "amazing agouti forest dart short"; https://youtube.com/shorts/uZkheaOR1eQ | 23s — PASS (15–60s) | 51,562; uploader AgriNationTT | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 3 | "Asian Palm Civet (Paradoxurus hermaphroditus)" (YouTube, id `zyw60SLMk8c`) | YouTube search, query "amazing civet jungle prowl short"; https://youtube.com/shorts/zyw60SLMk8c | 16s — PASS (15–60s) | 7,950; uploader Saving Nature | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 4 | "Kings of Swing Javan Gibbons Enjoy New Open Top Enclosure" (YouTube, id `i8_YJJT8n68`) | YouTube search, query "amazing gibbon canopy swing short"; https://youtube.com/shorts/i8_YJJT8n68 | 39s — PASS (15–60s) | 7,799; uploader The Aspinall Foundation | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 5 | "Baby Chimpanzee Cuddles with Mom in Goualougo Triangle" (YouTube, id `ekvO9V5VzSM`) | YouTube search, query "amazing macaque canopy groom short"; https://youtube.com/shorts/ekvO9V5VzSM | 27s — PASS (15–60s) | 5,408; uploader Goualougo | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 6 | "Francois langurs explore Primate Canopy Trails at Saint Louis Zoo" (YouTube, id `JyDphNd7Pck`) | YouTube search, query "amazing langur forest swing short"; https://youtube.com/shorts/JyDphNd7Pck | 35s — PASS (15–60s) | 4,011; uploader Saint Louis Zoo | Duration PASS; niche guard PASS; caption-track MEASURED 0 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 7 | "Chinchillas Love To Hop" (YouTube, id `JDMrGYTRy5s`) | YouTube search, query "amazing chinchilla mountain hop short"; https://youtube.com/shorts/JDMrGYTRy5s | 16s — PASS (15–60s) | 3,088; uploader elias izquidro | Duration PASS; niche guard PASS; caption-track MEASURED 154 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |
| 8 | "Chinchillas Live In The Mountains" (YouTube, id `p9QNW01yi8o`) | YouTube search, query "amazing chinchilla mountain hop short"; https://youtube.com/shorts/p9QNW01yi8o | 15s — PASS (15–60s) | 2,955; uploader elias izquidro | Duration PASS; niche guard PASS; caption-track MEASURED 154 auto / 0 uploaded; licence PENDING (not visible — see gates section); BGM BLOCKED; watermark BLOCKED; loudness BLOCKED |

Cautions, recorded not recommended: rank 1 ("Never Steal a Banana
from a Orangutan's Mouth...", Animal Antics) is an orangutan clip
returned under the langur query, not a langur; rank 5 is a
chimpanzee clip (Goualougo) returned under the macaque query, not
a macaque. Among the not-filed rows the same pattern recurs: rank
11 is a Zelda game soundtrack under the bongo query; ranks 13, 21
and 23 are chimpanzee clips under the okapi/macaque queries; rank
14 is a horse, rank 20 cows and rank 24 sheep under the takin
query; ranks 28/29/31 are hogs and elephants under the okapi
query — all filed by the machine gates only and needing a
suitability re-check before any use. Honest traction note: the
filed head sits at 12,787,546 views against run 29's filed head
of 15,628,472; rank 8 sits at 2,955 views, and the first
not-filed rankable row (`dR67bknI3kc`) sits at 2,230 views.
Traction does not imply licence clearance. Candidates are filed
by the machine gates only; the audition judges suitability.

## YouTube discovery: 8 filed candidates from 164 results — evidence

| Query | Returned | Shorts-length | Fresh (filed-eligible) |
|-------|----------|---------------|------------------------|
| "amazing bongo forest browse short" | 10 | 1 | 1 — `ngUnDU2664o` |
| "amazing okapi jungle stroll short" | 10 | 6 | 6 — `xe4vF5HDncI`, `amFpRz4yeJg`, `31Ky6FXv3kI`, `iNF-2--K5QQ`, `W7PpHLIe-BU`, `fwKK6lQKzZQ` |
| "amazing markhor cliff climb short" | 10 | 7 | 7 — `uNdXOIRK__0`, `fNTPLPwD71w`, `kC3iCuOjDTU`, `kbZAnAHEGF0`, `fagRHJjlN_I`, `f0jMzdbEui0`, `KtQ6DT0xIKE` |
| "amazing ibex mountain leap short" | 10 | 3 | 3 — `TkQYbKWB074`, `FBTz-SH7vm4`, `7tShj68fpao` |
| "amazing takin meadow graze short" | 10 | 5 | 5 — `IIZ7ZQdlLN0`, `cive0Bw-WHk`, `JqvjbVboYG8`, `2-5dMPqAkvg`, `6mkVrNXEv30` |
| "amazing binturong canopy amble short" | 1 | 0 | 0 |
| "amazing civet jungle prowl short" | 10 | 3 | 3 — `zyw60SLMk8c`, `l7NJ__6Tznw`, `L4FN848af1o` |
| "amazing genet savanna slink short" | 0 | 0 | 0 |
| "amazing lemur forest leap short" | 10 | 1 | 1 — `9PqRGKJjpUo` |
| "amazing langur forest swing short" | 10 | 4 | 4 — `U0aG2YuIg_c`, `JyDphNd7Pck`, `ONklWtkCE1I`, `wMyNMRCbxxw` |
| "amazing macaque canopy groom short" | 10 | 3 | 3 — `Fp1Jbgn8dTY`, `XDnveSImQPE`, `ekvO9V5VzSM` |
| "amazing gibbon canopy swing short" | 10 | 4 | 4 — `lRqnfcn0R-8`, `i8_YJJT8n68`, `TUW5VYB1Y3s`, `dR67bknI3kc` |
| "amazing capuchin jungle forage short" | 10 | 1 | 1 — `l_O7xwYHaz8` |
| "amazing tamarin forest hop short" | 10 | 1 | 1 — `kxTKvYga_pE` |
| "amazing agouti forest dart short" | 10 | 2 | 2 — `uZkheaOR1eQ`, `_a2oGobBfLA` |
| "amazing paca jungle scurry short" | 3 | 0 | 0 |
| "amazing viscacha rock bask short" | 0 | 0 | 0 |
| "amazing chinchilla mountain hop short" | 10 | 3 | 3 — `JDMrGYTRy5s`, `p9QNW01yi8o`, `WCisp-I2iUA` |
| "amazing pika meadow call short" | 10 | 0 | 0 |
| "amazing marmot meadow whistle short" | 10 | 3 | 3 — `h2Byzbxt53c`, `Q0nj0724eFA`, `DbLMYOGoifg` |

Fresh rankable rows not filed (below the filed 8 by views, all
29): `dR67bknI3kc` (2,230), `l7NJ__6Tznw` (2,109),
`ngUnDU2664o` (1,502), `kxTKvYga_pE` (1,034), `xe4vF5HDncI`
(997), `JqvjbVboYG8` (744), `wMyNMRCbxxw` (703), `ONklWtkCE1I`
(587), `31Ky6FXv3kI` (508), `amFpRz4yeJg` (455), `9PqRGKJjpUo`
(430), `cive0Bw-WHk` (395), `XDnveSImQPE` (323), `TUW5VYB1Y3s`
(322), `Fp1Jbgn8dTY` (321), `2-5dMPqAkvg` (265), `l_O7xwYHaz8`
(243), `L4FN848af1o` (231), `lRqnfcn0R-8` (223), `fwKK6lQKzZQ`
(119), `iNF-2--K5QQ` (109), `IIZ7ZQdlLN0` (105), `W7PpHLIe-BU`
(92), `h2Byzbxt53c` (91), `DbLMYOGoifg` (40), `WCisp-I2iUA`
(34), `Q0nj0724eFA` (30), `_a2oGobBfLA` (24), `6mkVrNXEv30`
(9). Fresh unrankable rows (view count absent, not filed):
`uNdXOIRK__0`, `fNTPLPwD71w`, `kC3iCuOjDTU`, `kbZAnAHEGF0`,
`fagRHJjlN_I`, `f0jMzdbEui0`, `KtQ6DT0xIKE`, `TkQYbKWB074`,
`FBTz-SH7vm4`, `7tShj68fpao`. The filed candidates' titles,
durations, view counts and uploaders were taken from the raw
search JSON on S2 (164-entry summary sha256 above).

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

Caption-track count ran live on VyralX-Server this run (bridge
`run_shell` server 5), `yt-dlp --list-subs` with the pipeline
cookie jar, one call per candidate (raw outputs at
`/tmp/p2291_subs_<id>.txt` on VyralX-Server). The top 12 rankable
rows were probed so a failed probe could be promoted past
without a second round; all 12 probes returned without error. A
first probe round with `--skip-download --dump-json` failed rc 1
on all 12 (deno EJS solver `TypeError: a.addOnDisposeCallback is
not a function` — the standing VYR-056 signature); the
`--list-subs` round above is the measured one.

| Candidate | Automatic captions | Uploaded subtitles | Caption-track count |
|---|---|---|---|
| `U0aG2YuIg_c` | 0 | 0 | 0 auto / 0 uploaded |
| `uZkheaOR1eQ` | 0 | 0 | 0 auto / 0 uploaded |
| `zyw60SLMk8c` | 0 | 0 | 0 auto / 0 uploaded |
| `i8_YJJT8n68` | 0 | 0 | 0 auto / 0 uploaded |
| `ekvO9V5VzSM` | 0 | 0 | 0 auto / 0 uploaded |
| `JyDphNd7Pck` | 0 | 0 | 0 auto / 0 uploaded |
| `JDMrGYTRy5s` | 154 | 0 | 154 auto / 0 uploaded |
| `p9QNW01yi8o` | 154 | 0 | 154 auto / 0 uploaded |
| `dR67bknI3kc` | 154 | 0 | 154 auto / 0 uploaded |
| `l7NJ__6Tznw` | 0 | 0 | 0 auto / 0 uploaded |
| `ngUnDU2664o` | 0 | 0 | 0 auto / 0 uploaded |
| `kxTKvYga_pE` | 0 | 0 | 0 auto / 0 uploaded |

No caption-count pass threshold exists in the acceptance, so
counts are filed as measured data for the audition, not as
pass/fail. The captioned filed rows measure 154 auto tracks this
run (run 29 measured 157 — the served language list varies;
filed as measured). Control: the same probe on run-6 candidate
`bRfoNfGBL1o` returns 0 auto / 0 uploaded — identical to all
prior control results; the method is not returning canned
output.

Licence: NOT VISIBLE this run, recorded as PENDING (not guessed).
A `--list-formats` probe on the filed head `U0aG2YuIg_c` shows
this session is served storyboard formats only (sb0–sb3 mhtml),
no playable media formats — the same signature as runs 19–29.
The licence field therefore cannot be read from the served
session; it stays PENDING for the audition, same as runs 10–29.
No download was attempted at any point this leg.

BGM presence, watermark and loudness stay BLOCKED — not
measurable without download. No download was attempted this run
(this leg's no-download constraint); the BLOCKED status is
carried from the standing VYR-056 format failure, independently
re-confirmed this run by the `--dump-json` EJS solver crash
above.

## Five states

- implemented: YES (evidence + pool filed)
- tested: PARTIAL (machine QA gates measured live; BGM /
  watermark / loudness BLOCKED, licence PENDING)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: PARTIAL (live discovery + caption gates;
  no render or publish)

Signed: Muse TP1
