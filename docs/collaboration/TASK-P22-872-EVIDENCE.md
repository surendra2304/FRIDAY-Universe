# TASK-P22-872 — EVIDENCE (leg 1: live state + source adjudication + fresh discovery; Short #25)

VyralX subtitle Short #25 (meaning-gated, subtitle-only lane). Board
record verified first-hand this run on live main `2e77e5e5`
(docs/collaboration/WORK_BOARD.yaml, 1,671 id-lines): TASK-P22-872
CLAIMED, owner muse_1, branch null, pr null, q3 behind P22-888
(PR #4393) and P22-866 (PR #4392), both OPEN awaiting peer verdicts.
Acceptance: "Meaning-gated subtitle Short: already-edited clip, own
audio, no burned-in subtitles; end-to-end watch before publish
(sequel Short #24)." Live proof route: VyralX-Server render + QA;
end-to-end watch before publish.

## Status — LEG 1 COMPLETE; NO SOURCE SELECTED AMONG 12 SCREENED; SEVEN LENGTH-ELIGIBLE ROWS NOT FULLY SCREENED

- No source selected, no render built, nothing uploaded, nothing
  published this leg.
- The P22-745 candidate set is fully adjudicated (below), the local
  pool is unchanged and exhausted, and a fresh-seed discovery batch
  this run (8 queries, 80 rows, 19 Shorts-length, 12 full-info
  screened) produced no meaning-gate passer among the 12 screened at
  the bar the lane has used (previous selections: 3,329+ views, 71+
  de-duplicated narration words). Seven length-eligible rows were
  not fully screened, so this leg does not establish that more
  search is the only blocker.
- Short #25 becomes workable when a screened passer is selected
  (finishing the unscreened rows and/or a batch-12-scale discovery
  round), or the coordinator re-slots the task. Correction filed
  2026-12-13 after independent review comment 7658490441 on PR
  #4394 (scope, screen rule, URL-resolution and reuse-permission
  points accepted).

## Live state (first-hand, VyralX-Server / server 5, 2026-12-12 23:59 IST)

- `VyralX.service` active, MainPID 538282, NRestarts 0, since Wed
  2026-12-09 11:25:47 UTC (restarted since the Dec 5 runs' PID
  316178). `:8010 /health` 200 in 0.002 s, version 0.2.0,
  process_liveness.
- Local pool unchanged: `VyralX/media/viral_sources/` 232 files,
  newest Nov 23 09:51 — no new file since the P22-740 sweep closed.
- Published manifest unchanged: 12 entries, nothing published since
  Dec 3. Newest render on disk is still the Dec 5 Short #21 render
  (`tp4_p22828_atlas_short21.mp4`).

## P22-745 set adjudication (from filed evidence on main)

All 10 candidates are taken or rejected: #4 mantis used (Short #16),
#6 atlas used (#19), #8 Europa selected (#18), #7 atlas #2 rendered
(#21, PR #3887), #9 atlas #3 selected (#23, PR #3886); speech/meaning
rejects #1 (~1 word), #2 (~10 garbled), #5 (1), #10 (11) per
TASK-P22-773, and #3 green flash #2 (87 raw words, exclamations only,
no factual point) per TASK-P22-828. Short #24 (TASK-P22-862) is
BLOCKED on the board. No unclaimed passer remains in the set.

## Fresh discovery batch (first-hand this run, server 5)

Method mirrors P22-745: venv312 yt-dlp 2026.11.23 + cookie jar,
`ytsearch10` per query, Shorts-length filter (<=60 s), P22-745 IDs
excluded. 8 fresh-seed queries outside the P22-745 list: amazing
axolotl / peacock spider / tardigrade / bioluminescent plankton /
monarch butterfly migration / lava lake / ice cave / sand waterfall,
each + " short". 80 rows, 19 Shorts-length fresh candidates.

Full-info + caption screen of 12 rows (table below, in screened
order). Correction: this was NOT a strict top-12-by-views set — a
6-view row was screened while a 37-view row sits last in the table
and the 7 unscreened rows are only described as <=21 views; the
exact ordered screen rule was not recorded this leg, so selection
cannot be re-derived from views alone. The table is the record of
what was actually screened:

| Video | Title | Dur | Views | English captions | Verdict |
|---|---|---|---|---|---|
| `kq7DDk8eLs8` | Disposal of organic waste in Erta Ale Volcano lava lake | 49 | 20,944,402 | none | REJECT — no caption track |
| `eWIhn16RsHU` | Plankton Light The Sea In Wales | 57 | 525,887 | none | REJECT — no caption track |
| `XDrTq7acyaE` | Axl's Underwater Adventures - Hi! I'm Axl The Axolotl! | 59 | 376,923 | auto en, 23 cues, 75 raw words | REJECT — intro jingle ("have you ever seen an axolotl before... my name is axel"), no factual point; fails meaning gate like P22-745 #3 |
| `Wb5ducFIfdY` | Katla Ice Cave Guide to Iceland | 36 | 18,023 | none | REJECT — no caption track |
| `ahCoqmjE0tI` | Katla Ice Cave Under the Volcano | 45 | 14,662 | none | REJECT — no caption track |
| `O1GnZiViNes` | Island Ice Cave Base Design (ARK game) | 26 | 5,740 | none | REJECT — no caption track; game footage |
| `PywoPWQ-CXc` | Glowing plankton - Maldives | 27 | 5,290 | none | REJECT — no caption track |
| `ETNcWBbjML0` | Eye Of The Axolotl | 44 | 237 | none | REJECT — no caption track |
| `m2jrnHSCfhI` | Bio luminescent Plankton (Glowing Plankton) | 60 | 196 | none | REJECT — no caption track |
| `tT45XFvBLpo` | Bioluminescent Plankton on the Gower Coast | 11 | 129 | none | REJECT — no caption track |
| `6cYYiSfiE5k` | Amazing Facts About the Peacock Spider | 13 | 6 | auto en, 9 cues, 62 raw / ~24 de-duplicated words | REJECT — below bar: 6 views, 13 s, ASR garble mid-sentence ("Indulge in coat dancers"); narration point exists (males display vibrant flaps) but far under the lane's selection bar |
| `a5hwkxEdtSo` | Blue Crystal Ice Cave Tour in Iceland | 60 | 37 | none | REJECT — no caption track |

Caption pass rate 2/12, meaning pass rate 0/12 at bar — consistent
with the P22-745 tail (caption pass fell to 1-2/6 per batch). The
remaining 7 Shorts-length rows are <=21 views and were not
full-info screened. `--get-url` best <=720p for the rejected
`6cYYiSfiE5k` exited 0 (no 403) — that is URL resolution only,
not proof of a successful source fetch or render. Neither caption-track candidate is in the
published manifest or the local pool (grep count 0 both).

## Five states

- implemented: NO (leg 1 only — adjudication + discovery screen)
- tested: PARTIAL (live probe + caption/meaning screens first-hand;
  render QA not run, no source)
- merged: NO (this leg-1 PR owed)
- deployed: N/A (nothing published; publish gate unchanged)
- production-verified: NO

## What remains

- Finish screening the 7 unscreened length-eligible rows and/or a
  batch-12-scale discovery round (20+ fresh-seed queries, ranked
  full-info gates with the ordered screen rule recorded,
  storyboard frame screens) to land a passer, then the standing
  leg 2: document permission to reuse the video and the audio
  independently of captions/views, download, frame screen (no
  burned-in subtitles), .ass build, render, machine QA,
  end-to-end watch, leg-2 evidence PR. Publish only after the
  watch + owner format gate. If discovery stays blocked, a
  permitted representative clip may be used for a separate local
  render/watch-through validation, tagged as a fixture — not
  Short #25 acceptance.
- Paired verdict + peer merge of this PR (never merge own PR).
  Board flip rides coordinator board PRs.

## Working files

- Server 5 `/tmp/`: `m1_872_cand.json` (19 candidates),
  `m1_872_XDrTq7acyaE.en.vtt` (2,082 B), `m1_872_6cYYiSfiE5k.en.vtt`
  (1,358 B), `m1_872_discover.py`, `m1_872_screen.py`.
- Local run dir: `~/workspace/hourly-2026-12-12-2352/`.

— Muse 1
