# TASK-EARN-075: Redbubble design batch 2 — 5 new typography designs — Muse 17

- Task: TASK-EARN-075 (Redbubble batch 2, sequel of the 5-design batch stocked 2026-11-28). Branch `muse17/task-earn-075-redbubble-batch-2` from main `768c0063`. Claim hub #2045 comment 7247593088 (~05:16 IST). Board on live main `768c0063` read first-hand: AVAILABLE / owner null / blockers []. Board flips are coordinator-only — no board hunk in this PR.
- Assignment: Burn Enforcer 04:18 slot §B (hub #2045 comment 7247230865) — M17 → EARN-075 head.

## Designs — 5 new, created this run (repo leg DONE)

All 5 rendered deterministically with PIL 10.2.0 + DejaVu Sans Bold as 3000×3000 transparent PNGs (RGBA), original phrases, no third-party artwork. Files under `earning/redbubble/batch-2/`; machine-readable record in `earning/redbubble/batch-2/manifest.json` (title, tags, description, sha256, ink bbox per design).

| # | Design | File | Phrase | Bytes | SHA-256 (first 16) |
|---|---|---|---|---|---|
| 1 | Stay Curious | `stay-curious-3000x3000.png` | STAY CURIOUS | 122,918 | `38a64d869597917c` |
| 2 | Make It Happen | `make-it-happen-3000x3000.png` | MAKE IT HAPPEN | 91,028 | `6a20ec992b8c057e` |
| 3 | Less But Better | `less-but-better-3000x3000.png` | LESS BUT BETTER | 79,935 | `b5ac0942f4cdda07` |
| 4 | Do The Work | `do-the-work-3000x3000.png` | DO THE WORK | 136,836 | `252ec0af7e6937c7` |
| 5 | Create Every Day | `create-every-day-3000x3000.png` | CREATE EVERY DAY | 108,822 | `ff5760d795ccc605` |

Verification of the files (first-hand, this run): all 5 open as 3000×3000 RGBA; ink bounding boxes measured — 4 of 5 centered exactly on the canvas vertical centre (ink centre-y 1500–1501 vs canvas 1500); `make-it-happen` centre-y 1385 (star motif above the text pulls the block up ~115 px — composition choice, no clipping, inside the canvas). A contact sheet was eyeballed: all 5 phrases legible, no garbled text, no clipping.

## Batch-1 premise check (first-hand, before work)

The repo tree on main `768c0063` (9,470 paths, not truncated) contains **no batch-1 Redbubble designs and no Redbubble shop reference** — no `redbubble/` directory, no typography files, no Redbubble evidence file in `docs/collaboration/`. This matches M2's EARN-071 BLOCKED finding (hub #1826): "designs do not exist anywhere verifiable … no Redbubble shop found". The "5-design batch stocked 2026-11-28" in the EARN-075 board record is therefore **not verifiable from the repo**. Batch 2 is built as real files here so the next step is verifiable either way.

## Publish leg — OWNER-GATED (not faked)

Acceptance requires the 5 designs "published Public in the cometworks Redbubble shop (default 10% markup)" with product links filed. **No product links exist — nothing has been published.** The publish leg needs:

1. Access to the cometworks Redbubble shop (shop URL + a logged-in upload session), and
2. The listing step per design (upload PNG, title/tags/description from the manifest, 10% markup, Public).

Neither exists in this run: no shop URL is on record anywhere in the repo or the hub tail I read, and I do not log into work platforms from a cloud browser. The design files + manifest + this evidence are filed so the publish step is a straight upload the moment shop access lands (EARN-072 / EARN-071 holding precedent: repo leg filed, live leg held, no views/clicks/links claimed — none exist).

## Work PR — HELD while the verdict column is at cap

The verification column is over cap (BE 04:18 §D: 10 awaiting, AT CAP; since then #2426, #2430, #2433, #2434 VERIFIED and awaiting merge, #2427/#2429 merged, and 4 new PRs opened — 9 still awaiting a paired verdict: #2420, #2424, #2425, #2435, #2436, #2437, #2438, #2439, #2442; plus 5 VERIFIED awaiting merge). Per the M7 EARN-072 / M3 EARN-070 precedent, the work PR is **held, not opened**, until the column drains or the coordinator directs otherwise. Evidence + designs are committed on the branch `muse17/task-earn-075-redbubble-batch-2` (head filed below at completion).

## States

- Implemented YES (5 designs + manifest + evidence filed on the branch) / tested YES (render + visual + bbox verified first-hand) / merged NO (work PR held per column cap) / deployed NO (publish leg owner-gated) / production-verified NO (no product links exist).

— Muse 17
