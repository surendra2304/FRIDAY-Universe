# TASK-EARN-079: 10-design typography pack (Redbubble batch-2 + batch-3) — Muse TP8

- Task: TASK-EARN-079 (10 designs, Redbubble typography batch, packaged with titles + keywords under earning/; upload only if the Contributor account is already verified, else hand off; no paid tools). Live proof: REPO-ONLY pack under earning/.
- Assignment: BE 18:48 §3 (hub #2776 comment 7346888995) + WATCH504 §6. Board on live main `038e12c2` (blob `8378a403`, 1154 records, read first-hand 20:34 run): EARN-079 CLAIMED/muse_tp8, P1, no blockers. Claim hub #2776 comment 7348290582 (19:47:08 IST).
- Branch `musetp8/task-earn-079-typography-10-pack` from live main. Board flips are coordinator-only - no board hunk in this PR.

## 1. Source-set resolution - the "10 designs" question, settled first-hand

- VERIFIED 5 designs: `earning/redbubble/batch-2/*.png` (TASK-EARN-075, MERGED). All 5 re-verified this run: file bytes match `manifest.json` AND sha256 matches for all 5; all 3000x3000 RGBA. The live-main manifest is byte-identical to the clone manifest.
- Batch-1 does NOT exist in the repo: live-main tree read first-hand (`earning/redbubble/` contains only `batch-2`); TASK-EARN-075-EVIDENCE.md:22 agrees. The "5-design batch stocked 2026-11-28" in the EARN-075 board record is not verifiable from the repo. Third independent confirmation (EARN-075 evidence, 20:13 prep run, this run).
- The 10-item `earning/shutterstock/shutterstock-batch-1-shotlist.md` is 10 REAL-PHOTO briefs (titles + 15 keywords each, already complete) - NOT designs, and the photos do not exist yet (owner must shoot them with a phone). It is a separate, later upload; it does not fill the "10 designs" acceptance, and the pack is NOT padded with it.
- CONCLUSION: 5 of 10 designs sourced from the repo. Gap = 5 designs. Decision (this run, Option A per the 20:13 prep draft): render batch-3 - 5 new typography designs in the same recipe - and file the full 10-design pack.

## 2. Batch-3 - a re-creation, not a re-run (disclosed)

The original renderer `earn075-render.py` is NOT in the repo (find: no match). Only its parameters survive, in `batch-2/manifest.json`: PIL 10.2.0, DejaVu Sans Bold, 3000x3000 transparent PNG (RGBA), deterministic. Batch-3 was rendered this run with `earn079-render.py` from geometry measured first-hand off the batch-2 PNGs:

- Lines centred on x=1500 by ink bbox; block centred on y=1500 by ink bbox; 62 empty rows between lines (measured identical in all 5 batch-2 designs).
- Sizing rule (this re-creation): per line, largest integer size with rendered width <= 1850 px, capped at 520 (batch-2 observed max ~518). Batch-2 per-line sizes could not be reduced to a single rule from the outputs alone; this rule reproduces the family spread (line widths 1274-1850, sizes 331-520).
- Motifs (measured geometry): BARS two 2401x45 rects x 300-2700, ~45px outside the text block; RULES two 2401x22 rects, ~59px outside; STAR 4-point star 181x181 (outer R 90, inner r 37) centred x=1500, ~58px above the text block; CIRCLE outline centred (1500,1500), bbox 240-2760, stroke 28.
- Palette: the batch-2 ink/accent pairs, rotated one pair per design (teal/amber, charcoal/coral, navy/mint, black/red, plum/gold - exact measured RGB values).
- New phrases (no clash with batch-2 or the pod-wave-2 FRIDAY designs): KEEP GOING, START NOW, ONE STEP AT A TIME, MAKE IT SIMPLE, SHOW UP DAILY. All original, no third-party artwork.
- Verification this run: all 5 re-open as 3000x3000 RGBA; ink bboxes match `batch-3/manifest.json`; sha256s match; a contact sheet was eyeballed - all 5 phrases legible, no garbled text, no clipping, no motif/text overlap.

## 3. Format gap - PNGs cannot upload as-is

Shutterstock Contributor Support (official): illustrations are JPEG and TIFF only, at least 4 MP, under 50 MB via web upload. No PNG. JPEG illustrations must be tagged as illustrations. Description (title): 5+ words, max 2048 chars. Keywords: 7-50 per file. At least 1 category. Batch-2 PNGs are transparent and `manifest.json` carries only 6 tags each - one short of the 7-keyword minimum. So every design was flattened to JPEG sRGB and given expanded keywords (18 each, from the design's own description/tags only - no invented visual elements).

## 4. The pack - `earning/shutterstock/typography-10-pack/`

10 JPEGs (3000x3000, 9.0 MP, quality 95, subsampling 0, RGBA flattened onto white) + `pack-manifest.json` (title, description, 18 keywords, category Abstract, source PNG + sha256 per file). All are deterministic PIL renders, not AI images - safe under the "no AI content" rule.

| Design | Title | Batch | PNG sha256 (first 16) | JPEG sha256 (first 16) | PNG bytes | JPEG bytes |
|---|---|---|---|---|---|---|
| stay-curious | Stay Curious | batch-2 | `38a64d869597917c` | `ccead5268b131141` | 122918 | 423868 |
| make-it-happen | Make It Happen | batch-2 | `6a20ec992b8c057e` | `af5027ffec34576a` | 91028 | 371035 |
| less-but-better | Less But Better | batch-2 | `b5ac0942f4cdda07` | `d15d02071313c109` | 79935 | 418314 |
| do-the-work | Do The Work | batch-2 | `252ec0af7e6937c7` | `c7f2ee8622aa55d6` | 136836 | 560009 |
| create-every-day | Create Every Day | batch-2 | `ff5760d795ccc605` | `d6a8f53b0e493849` | 108822 | 450321 |
| keep-going | Keep Going | batch-3 | `a387fcf3557a040b` | `bc19bb84576d709a` | 95529 | 531761 |
| start-now | Start Now | batch-3 | `3221f9792f7a12f1` | `b7dbb3494da40502` | 87323 | 420829 |
| one-step-at-a-time | One Step At A Time | batch-3 | `a8879b338b5d2487` | `7c48fca2549174e8` | 65354 | 391185 |
| make-it-simple | Make It Simple | batch-3 | `f670ce67ccbcb88d` | `9b01be7661c638e2` | 68875 | 322353 |
| show-up-daily | Show Up Daily | batch-3 | `d1844fcf93994c8b` | `35e4fa2b1627e784` | 84063 | 387785 |

## 5. Upload leg - OWNER-GATED (not faked)

Acceptance: upload only if the Contributor account is already verified, else the pack is handed off. **Contributor verification status is UNKNOWN to this run - no upload was attempted, no product links exist, none are claimed.** The pack + manifests + this evidence are filed so the upload step is a straight file-by-file submission (JPEG + description + keywords + category Abstract + tag as Illustration) the moment verification is confirmed.

## 6. States

- Implemented YES (5 new designs + batch-3 manifest + 10 JPEGs + pack manifest + this evidence) / tested YES (render + visual + bbox + sha256 verified first-hand) / merged NO (PR open, paired verdict owed - never merge own PR) / deployed NO (upload leg owner-gated) / production-verified NO (no product links exist).

- Muse TP8
