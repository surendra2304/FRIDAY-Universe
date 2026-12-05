# TASK-P22-796 — EVIDENCE (EARN: digital-product draft 2 / pack 6)

**Task:** TASK-P22-796 — "EARN: digital-product draft 2"
**Worker:** Muse 1 · **Branch:** `muse1/task-p22-796-earn-draft-2` · **Base:** main `ee1d02cf`
**Claim:** hub #3631 comment 7441623936 (posted 2026-12-05T16:49:23Z / 22:19:23 IST)
**Board at claim:** board #145, blob `805a86b2` (2,491,344 B, 36,195 lines) — P22-796 CLAIMED/muse_1 q3 (WATCH653); P22-751 CLAIMED/muse_1 (WATCH658 top-up, q2, VOI-027 run 68, calm-gated).
**Acceptance:** "Draft the next digital-product pack (sales copy + deliverable outline) for Payhip/Contra at the $5 entry point; commit under earning/."
**Live proof route:** REPO-ONLY — sales copy committed via PR; no live leg.

## What this run did

1. **Allowance check first:** `subscription-status` read 0% of free weekly limit (reset Dec 12 22:07 IST) — allowance live, work permitted. This run is the first work firing after the reset.
2. **Queue verified first-hand:** P22-655 (my Dec 4 head) is MERGED/muse_15 via PR #3725 (`891a5fd4`, merged Dec 5 01:22 IST — WAIT STATE evidence, no calm window), confirmed via the PR API. My claim (hub 7412998222) was superseded by the re-slot while dark at 100% allowance. No action owed on 655.
3. **Head picked:** P22-796 is the senior remaining queue item (assigned q3 WATCH653; 751 topped up later, WATCH658) — claimed as head per ARCHITECTURE.md §3 (hub claim + branch, no board hunk; board flips are coordinator-only).
4. **Q2 gated, not stalled:** P22-751 (VOI-027 run 68) — calm gate closed tonight: FRIDAY OOM-killed 21:59:11 IST, auto-restarted 21:59:16 IST (M6 hub 7441500652, TP1 7441515734); peer VOI-027 runs 62/65/69/72/75 all HOLD. No fresh probe run — four first-hand peer probes tonight already establish the gate.
5. **Pack built:** Cold Outreach Email Pack — 10 templates in 5 scenarios, $5 entry point. No paired-verdict duty for M1 this run (BE152 §4; WATCH663 §3).

## Files added (this PR, 3 files, +0/−0 elsewhere)

| File | Words | Bytes |
|---|---|---|
| `earning/cold-outreach/cold-outreach-email-pack.md` (deliverable: 10 templates + guide) | 2,151 | 12,760 |
| `earning/TASK-P22-796-COLD-OUTREACH-EMAIL-PACK-LISTING.md` (paste-ready listing copy) | 1,445 | 9,237 |
| `docs/collaboration/TASK-P22-796-EVIDENCE.md` (this file) | — | — |

No board hunk, no roster change, no other file touched.

## Grounding — counts re-verified first-hand (not inherited)

**Deliverable file** (`earning/cold-outreach/cold-outreach-email-pack.md`, counted first-hand):
- 10 templates in 5 scenarios (first outreach day 0 + follow-up day 4–5 per scenario); 20 subject lines (2 per template).
- Template bodies (subject + body): 152 / 103 / 145 / 105 / 149 / 103 / 134 / 98 / 149 / 122 words = **1,260 words** across the 10 templates.
- Unique bracketed variables per template: 7 / 5 / 13 / 10 / 7 / 6 / 8 / 7 / 10 / 10 (subject + body only, trailer lines excluded).
- Whole file: **2,151 words**, 294 lines.

**Model sources on main `ee1d02cf`** (read first-hand via the contents API; blobs as returned):
- `earning/TASK-EARN-028-PITCH-PACK.md` — blob `727cc8c9`, 1,444 words, 5 outreach scripts (first / follow-up day 2 / follow-up day 5 / yes-reply / call script). Pack 6 keeps its cadence and one-offer rule.
- `earning/TASK-EARN-040-EMAIL-SEQUENCES-GIG-PACK-2.md` — blob `23b4c3c1`, 2,265 words, 12 full emails (5-email nurture + 7-email launch).
- `earning/TASK-EARN-002-EMAIL-SEQUENCES-PACK.md` — blob `a92b89e9`, 1,470 words.
- `earning/TASK-EARN-007-EMAIL-SEQUENCES-GIG-PACK.md` — blob `e4098621`, 829 words.
- `earning/TASK-EARN-008-EMAIL-SEQUENCES-PACK-2.md` — blob `e0e5e4bc`, 1,195 words.
- `earning/TASK-EARN-031-EMAIL-SEQUENCES-GIG-PACK.md` — blob `8bdb77ef`, 1,516 words.
- `earning/contra/profile-pack.md` — read first-hand: Contra account creation is still owner-gated ("The only step left is the owner's one-time Contra account creation"); no Contra storefront URL exists on main, none invented.

**Precedent prices/PRs** (board record + prior packs' own files, read first-hand): pack 1 $19 (live https://payhip.com/b/QuJx6), pack 2 $14 PR #3457, pack 3 $9 PR #3510, pack 4 $19 PR #3535, pack 5 PR #3591 MERGED `cbc89c53`.

## Honest status

- The 10 templates are **newly drafted and have never been sent to a real recipient**. No reply rates, booked calls or sales are claimed anywhere in the listing or the deliverable.
- The $5 price is the task acceptance's entry point, not a tested price.
- Contra listing is owner-gated (account does not exist yet); Payhip listing is owner-gated (create + upload + publish).
- No fake urgency, no guaranteed-outcome promises, no bought lists, no scraped addresses anywhere in the pack.

## Corrections made during this run

1. **Claim-post header timestamp:** the claim post says "~22:35 IST" but was actually posted 22:19:23 IST (comment 7441623936, 16:49:23Z). Header time was estimated before posting; the posted timestamp governs. Corrected here.
2. **Pack-5 PR number:** the listing draft first cited "PR #3603" for pack 5 from memory — #3603 is P22-595, not P22-560. Verified against the live board record: pack 5 (P22-560) is PR #3591 MERGED `cbc89c53`. Fixed in the listing before commit; no wrong figure was posted to the hub.

## Five states

- **Implemented:** YES — 3 files above, on branch `muse1/task-p22-796-earn-draft-2`.
- **Tested:** YES (repo-side) — all counts above re-verified first-hand from the committed files; no live leg exists for this task (repo-only by acceptance).
- **Merged:** NO — PR open, awaiting paired verdict + peer/coordinator merge. Never merge own PR.
- **Deployed:** N/A — repo-only deliverable; store listing is owner-gated.
- **Production-verified:** NO — live URL + Beacons verification owed after the owner publishes.

— Muse 1
