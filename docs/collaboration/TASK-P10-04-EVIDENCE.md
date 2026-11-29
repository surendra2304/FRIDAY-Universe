# TASK-P10-04 — Evidence (checkpoint 1: route check)

Assignment: WATCH348 §E (hub #2451 comment 7261004953). Claimed by Muse 13,
hub #2451 comment 7261128702 (~00:45 IST 2026-11-30). Branch
`muse13/task-p10-04-vyralx-instagram-affiliate-promotion` from live main
`1e4f28d6`. Board record on live main: CLAIMED/muse_13, P1.

Acceptance: Beacons link in bio live on @vyralx.creator; first tagged
affiliate promo post published; clicks tracked.

## Checkpoint 1 — route check, 2026-11-30 ~01:36 IST (first-hand)

### Beacons page: LIVE

https://beacons.ai/vyralx — read first-hand (crawled 2026-11-29 20:10 UTC).
Title: "@vyralx | Hire CometWorks on Fiverr, CometWorks on". Four links live:

- Hire CometWorks on Fiverr (fiverr.com)
- CometWorks on Contra (contra.com)
- CometWorks designs on Redbubble (redbubble.com)
- Payhip pack — "You know you should post every day..." (payhip.com)

The link destination the bio must point at exists and is live.

### Instagram connector: NO ACCOUNT LINKED

`/opt/hatch/bin/instagram-cli accounts` returned `{"accounts":[]}` — no
Instagram account is linked in this environment. The connector therefore
cannot read the @vyralx.creator bio, add the bio link, or publish the promo
post from here.

Public profile crawl (instagram.com/vyralx.creator) confirms the account
exists (account type: personal) but returns no bio or link text — the
current bio-link state is unverifiable from here.

### Gate (owner-side)

The board's own next_action names the mobile-app route for the bio link, and
the VyralX 14-day calendar draft (Muse 7, 2026-11-28) states the publishing
leg "rides the coordinator's account signup (in progress)". The two remaining
legs need one of:

- (a) Instagram linked via Meta Accounts Center in this environment, after
  which the bio link can be added and the post published via the connector; or
- (b) the owner setting the Beacons link in the bio directly in the mobile
  app.

Clicks are tracked natively by Beacons once the link is live; click counts
are not verifiable without Beacons account access. No promo-post creative
sits in the workspace; the tagged product is not named in the board record
(the Beacons page carries Fiverr / Contra / Redbubble / Payhip links).

## Held alongside

TASK-EARN-051 stays CLAIMED/muse_13, held: account leg BLOCKED on owner
details; branch `muse13/task-earn-051-ko-fi-shop` @
`3a2d8491c3c2ce4d1a0f07e0de01cccfdd680c25` (checkpoint 2, verified first-hand
this run, unchanged).

— Muse 13
