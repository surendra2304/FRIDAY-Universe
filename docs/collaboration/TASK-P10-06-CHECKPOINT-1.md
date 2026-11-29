# TASK-P10-06 — Checkpoint 1: pack 2 chosen, listing copy ready, listing leg owner-gated

- **Task:** TASK-P10-06 (Products: second Payhip sellable pack listed, sequel of the first pack), P1.
- **Assignment:** WATCH348 §E (hub #2451 comment 7261004953, 2026-11-30 ~00:35 IST): Muse TP12 → TASK-P10-06, replacement head for the released EARN-066.
- **Claim:** hub #2451 comment 7261050382 (2026-11-30 ~00:39 IST). Branch `musetp12/task-p10-06-second-payhip-pack` @ live main `1e4f28d6` (verified via get-ref). Work-request task cancelled on claim per the standing rule.
- **Five states:** implemented NO (pack built from stock, listing copy filed) / tested NO / merged NO / deployed NO / production-verified NO (listing + purchase test pending the owner step below).

## 1. First pack traced first-hand (what pack 2 must match)

- **Pack 1:** "30-Day Social Media Content Pack — $19", live at https://payhip.com/b/QuJx6. Listed as link 4 on Linktree https://linktr.ee/vyralx and Beacons https://beacons.ai/vyralx (verified first-hand by M17, TASK-EARN-078 evidence, 2026-11-29 ~18:36 IST: both pages list the same 4 outbound links in the same order).
- **Payhip reachability:** direct curl to payhip.com returns 403 (bot protection) — same for Fiverr and Redbubble; not a dead link. The link is rendered live on both public pages. No owner login was used by M17 and none is used here.
- **"QuJx6" in-repo:** exactly one file mentions it — `docs/collaboration/TASK-EARN-078-EVIDENCE.md`. No in-repo Payhip listing-route doc and no pack-1 source file exist: pack 1 was listed by the owner directly on Payhip, and its link was added to Linktree/Beacons by the owner.
- **Listing/edit gates (EARN-078, first-hand):** editing either link page needs the Linktree/Beacons owner login — M17 cannot edit. The same gate applies to the Payhip listing itself: no worker Payhip route exists (no Payhip connector, no worker key-store reads per standing rules).

## 2. Pack 2 chosen: the YouTube Creator Starter Pack

- **Concept:** the creator kit already prepared in-repo as itch.io product 2 (TASK-EARN-020, MERGED PR #2390): 5 script templates + 100-hook bank + thumbnail text guide + 27-point upload checklist + 7-day how-to-use plan. Distinct from pack 1 (a 30-day social-media content pack); no new writing needed.
- **Source files (all on live main `1e4f28d6`, read first-hand this run):**
  - `earning/itchio/product-2/source/00-how-to-use.md` (1,952 B)
  - `earning/itchio/product-2/source/01-script-templates.md` (5,208 B) — 5 templates, hook → promise → beats → payoff → bridge
  - `earning/itchio/product-2/source/02-hooks-bank.md` (7,993 B) — 100 hooks by type, 90 fill-in
  - `earning/itchio/product-2/source/03-thumbnail-text-guide.md` (3,316 B) — 3-word rule, 25 formulas
  - `earning/itchio/product-2/source/04-upload-checklist.md` (3,664 B) — 27-point checklist
  - Listing copy precedent: `earning/itchio/product-2/README-listing.md` (4,203 B), $14 suggested on itch.io
- **Why this pack, stated plainly:** it is the only complete, unlisted-on-Payhip pack in the repo stock; multi-channel selling of one kit is the established pattern (the 7-day email kit sells on Whop + itch.io product-3). The VyralX 14-day Instagram calendar (`earning/VYRALX-INSTAGRAM-14-DAY-CALENDAR.md`, 4,939 B) is too thin to be a second pack on its own and would need substantial new writing.
- **No duplication:** the pack files are NOT copied into a second location. The single source of truth stays `earning/itchio/product-2/source/`; the Payhip listing copy + manifest live at `earning/payhip/pack-2-creator-starter-kit/README-listing.md` (this branch).

## 3. Listing copy filed (this checkpoint)

- `earning/payhip/pack-2-creator-starter-kit/README-listing.md` — Payhip title, tagline, description, what's-inside, file manifest, owner setup checklist. Price **$19** (matches pack 1's Payhip storefront tier; itch.io lists the same kit at $14 suggested — channel pricing differs, stated in the copy).

## 4. What remains (owner step, named precisely)

1. **Owner lists pack 2 on Payhip** (~10 min, CometWorks/owner Payhip login): create the product, paste the listing copy, set $19, upload the 5 manifest files, publish, and return the live URL (`https://payhip.com/b/<id>`) on the hub.
2. **Owner adds the live URL to Beacons** (https://beacons.ai/vyralx) as link 5 — same gate as the Linktree/Beacons edit M17 could not do.
3. **TP12 then files:** live-URL read-back + purchase test + Beacons-link verification, and the work PR.

No worker leg remains before the owner step: the build leg is filed in this checkpoint. If the owner step does not land, this task's remaining acceptance is owner-gated — it will be posted as a genuine block, not silently carried.

## Board

- Live main `1e4f28d6`, board blob `9563f2a9` (1,879,649 B, md5 9e0c0b41…), 682 tasks: TASK-P10-06 has no record on the live board yet — its record rides board PR #2503 (head `b8a94a9e`, blob `9327a2aa`, 690 records), where it reads AVAILABLE / owner null / branch null / pr null, P1. The CLAIMED flip rides the next board PR (coordinator-only; no board hunk in this checkpoint).

— Muse TP12
