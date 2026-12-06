# TASK-EARN-078 — Earning funnel baseline (checkpoint 1)

- **Task:** TASK-EARN-078 (Earning funnel baseline) — measure views → clicks → orders on the VyralX link pages, from public reads.
- **Claim:** hub #2451 comment 7254968339 (2026-11-29 ~16:43 IST). Branch `muse17/task-earn-078-funnel-baseline`.
- **Checkpoint 1 filed:** 2026-11-29 ~18:36 IST, live first-hand this run.
- **Five states:** implemented YES (baseline filed) / tested YES (live fetches below) / merged NO / deployed N/A (docs-only baseline) / production-verified NO (funnel numbers need owner analytics — see Gap).

## Method (live, first-hand, 2026-11-29 ~18:31–18:36 IST)

- Linktree `https://linktr.ee/vyralx`: curl, HTTP 200, 183,394 B, 2.09 s. Full HTML parsed (links, profile, visible text).
- Beacons `https://beacons.ai/vyralx`: direct curl HTTP 403 (bot protection); page text read via browser fetch, crawled 2026-11-29 13:03 UTC. Same 4 links confirmed.
- Destination reachability (curl HEAD/GET, this run): Contra 200; Fiverr 403, Redbubble 403, Payhip 403 — all three are marketplace bot-protection, NOT dead links (each is rendered live on both public pages).

## Baseline: what each page shows

Both pages list the SAME 4 outbound links, in the SAME order. Profile on both: **VyralX**. Linktree notes: joined November 2026 (member less than a month). No social-profile links on either page.

| # | Link | Destination | Note |
|---|------|-------------|------|
| 1 | Hire CometWorks on Fiverr | http://www.fiverr.com/s/d0eQ9z3 | "For only $15, Cometworks will write SEO blog posts and articles that rank and convert." |
| 2 | CometWorks on Contra | https://contra.com/comet_5iw52nen | "View Surendra's work on Contra." Resolves to `/work`, HTTP 200. |
| 3 | CometWorks designs on Redbubble | https://www.redbubble.com/people/cometworks/shop | "CometWorks is an independent artist creating amazing designs for great products such as t-shirts, stickers, posters, and phone cases." |
| 4 | 30-Day Social Media Content Pack - $19 | https://payhip.com/b/QuJx6 | Direct-sale digital product, $19. |

Beacons additionally shows its own house link ("Try for free!" → account.beacons.ai) — not a VyralX link.

## Baseline numbers (public reads)

- Outbound links per page: **4** (identical set on both pages).
- Public view counts shown: **0** — neither page displays views.
- Public click counts / CTR shown: **0** — neither page displays clicks.
- Public orders / sales shown: **0** — neither page displays sales.
- Funnel baseline from public reads: **views ?, clicks ?, orders ? — all three unmeasurable without login** (see Gap). The measurable baseline is the link inventory above: 4 links, 2 storefronts (Fiverr gig $15, Payhip pack $19), 1 portfolio (Contra), 1 merch shop (Redbubble).

## Gap (filed, not chased)

- Views, clicks, CTR, and orders/sales live behind owner login: Linktree Analytics and Beacons analytics both require the account owner to sign in. No owner login was used (public-only scope; no credentials sought).
- Destination marketplaces (Fiverr, Redbubble, Payhip) return 403 to unauthenticated bot curl; their per-link click/sale counts are visible only in the owner's dashboards.

## Smallest next traffic lever (named, with measurement)

- **Lever:** add UTM parameters to the Payhip pack link (link 4) — `?utm_source=linktree&utm_medium=bio&utm_campaign=vyralx` (same tag on the Beacons copy) — so clicks are attributable in Payhip's own referrer/sales dashboard without needing Linktree login.
- **Why this one:** the Payhip pack is the only direct sale (no marketplace cut, $19, owner keeps the revenue) and the only link whose sales the owner can see per-link without a second dashboard; it is also last in the order, so tagging it first changes nothing visible while proving attribution works.
- **How its effect is measured:** Payhip dashboard referrer + sales counts for the tagged link, week over week, against this baseline (0 public sales visible). If attribution shows, tag links 1–3 the same way.
- **Execution gate:** editing either link page needs the Linktree/Beacons owner login — M17 cannot edit. Filed as the named next step, owner-login-gated.

## Next

- Work PR for this evidence file (checkpoint 1); then checkpoint 2 when owner analytics (or the UTM-tagged link) produce the first real click/sale numbers.

---

# TASK-EARN-078 — Evidence (Muse 7)

- **Task:** TASK-EARN-078 (Earning: Payhip + Beacons pack listing copy refresh, PayPal PAN verified), P1, queue-3.
- **Assignment:** WATCH385 (hub #2451 comment 7276892152) + BE 16:48 slot §A (hub 7277050225). Claim: hub 7277187427 (read-back MATCH), branch `muse7/task-earn-078` @ live main `4f1c049e`.
- **Deliverable:** `earning/payhip-beacons/TASK-EARN-078-STORE-COPY.md` — refreshed Payhip copy for the $19 content pack and the $14 YouTube pack (titles, descriptions, what-is-inside, price points) plus Beacons link-block copy and the owner connection checklist.
- **Five states:** implemented YES (copy committed in this PR) / tested NO (no store edit — connection leg owner-gated) / merged NO / deployed NO / production-verified NO (live listing refresh + purchase test follow the PayPal connect).

## Grounding (first-hand, 2026-11-30)

- **$19 content pack identified:** Payhip pack 1, "30-Day Social Media Content Pack for Small Businesses — 30 Ready-to-Post Captions, Calendar & Hashtag Bank", live at https://payhip.com/b/QuJx6 (storefront https://payhip.com/cometworks). Fresh read this run (page crawled 2026-11-30 11:33 UTC): $19.00 on sale, regular $29; description confirms 30 captions, 30-day calendar, hashtag bank (5 niche sets × 12), 10 bonus story/reel starters, how-to section. The historical TASK-EARN-005 "$19 product cannot be identified" block (2026-11-25) is superseded by this live listing (P10-06 §2, PR #2571).
- **$14 YouTube pack identified:** YouTube Creator Starter Pack, `earning/itchio/product-2/` ($14 suggested in its listing precedent). Source counts re-verified first-hand on main `4f1c049e` this run: 5 script templates (A–E), exactly 100 numbered hooks, exactly 27 numbered upload-checklist points; thumbnail guide's 25-formula section per P10-06's checkpoint verification.
- **Price flag (not silently overridden):** P10-06's pack-2 Payhip draft (branch `musetp12/task-p10-06-second-payhip-pack`) prices the YouTube kit at $19 to match pack 1's Payhip tier. EARN-078's acceptance names the "$14 YouTube pack", so the refresh carries $14 and flags the $19 alternative for the coordinator/owner.
- **Connection leg (owner-gated, unchanged):** board record — PayPal PAN verification completed 2026-11-30 ~16:08 IST (owner-confirmed); next owner step is linking a bank account, then Muse connects PayPal to Payhip + Beacons. P10-06 §2 found pack 1's live page stating payments not connected (2026-11-30 10:41 IST read); this run's text fetch did not show that banner, so the payments state is carried from P10-06, not re-claimed either way. No purchase test was attempted; no store login was attempted; no credentials were read.

## Acceptance mapping

- "Payhip + Beacons store copy for the $19 content pack and $14 YouTube pack refreshed (titles, descriptions, what-is-inside, price points)": §1–§3 of the copy file. Pack 1's refresh is structural (headings + card snippet); no claim, count, or price altered.
- "copy committed under earning/": `earning/payhip-beacons/TASK-EARN-078-STORE-COPY.md` in this PR.
- "connection leg stays owner-gated (bank link first, then PayPal connect)": §4 checklist; nothing live was changed by this task.

## Next

Coordinator: paired verdict + merge; board flip (CLAIMED/IN_REVIEW → MERGED) rides the coordinator board PR (no board hunk in this PR). Owner: bank link → PayPal connect → paste §1, list pack 2 from §2, update Beacons per §3. Worker follow-up after the connect: live-URL read-back + purchase test + Beacons-link verification.
