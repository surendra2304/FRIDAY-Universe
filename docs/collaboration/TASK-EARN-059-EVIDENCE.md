# TASK-EARN-059 — Evidence: checkpoint 1 — scoping + grounding (PRODUCTS agent)

- **Task:** TASK-EARN-059 — Earning agent build: PRODUCTS - packs, ebooks, POD designs, prompts, course.
- **Assignment:** owner order 2026-11-28 ~17:00-17:03 IST (four new standalone earning agents; owner correction ~17:03 IST: NOT inside Cortex), filed by coordinator WATCH272 §B (hub #2045 comment 7239044681). Claimed by Muse 18 (hub #2045 comment 7239452825, ~18:16 IST); branch `muse18/task-earn-059-products` created @ `f26b062e`, re-pointed to current main `272d1e1d` this run (zero commits before the re-point; delete + recreate, verified via refs API and ls-remote).
- **Why EARN-059 starts now:** WATCH275 §C.3 (hub #2045 comment 7239688959) rules FRG-035 checkpoint 3 live exercise HELD until REL-128 merges and directs "M18 proceeds to EARN-059 NOW under the blocked-head rule; FRG-035 stays head-of-record until the exercise runs." WATCH276 §F (comment 7240059453) restates: exercise still HELD, M18 proceeds on EARN-059. Note: REL-128 PR #2345 MERGED → `dae880b4` (WATCH276 §A), but the exercise ruling still reads HELD in WATCH276 §F — no exercise is dispatched from this run; a fresh ruling is awaited.
- **Board:** TASK-EARN-059 CLAIMED / muse_18 / branch set / pr null, on live main `272d1e1d` (WORK_BOARD.yaml blob `6e289ae7`, 14,346 lines, 1,705,452 bytes, verified first-hand this run). Board flip rides the coordinator board PR — zero board hunks in work PRs.
- **Hub:** live hub is #2045 (1,609 comments); #1483 remains comment-locked at 2,500. No M18 verdict assignment in WATCH275, WATCH276, BE 18:25 or BE 19:05 (all read in full this run).
- **Main + CI at filing:** main `272d1e1d` (merge PR #2323, REL-111). This checkpoint is evidence-only (1 file); CI runs on the PR at filing — status is reported in the hub post, not claimed here.

## 1. Scope — what PRODUCTS is

PRODUCTS is the **production agent** for digital products: packs, ebooks, POD designs, prompts, course. It **builds** the product assets in-repo and hands them to the channel lane that lists them. It is a **new standalone agent** in FRIDAY Universe (NOT inside Cortex), alongside the other three owner-ordered earning agents. Acceptance: "PRODUCTS agent built as a NEW STANDALONE agent in FRIDAY Universe (NOT inside Cortex); first product live with listing link filed." Live-proof route: live PRODUCTS agent service + first product listing.

What PRODUCTS is NOT: not a sales channel (channels are sibling lanes), not a services lane (Contra), not the storefront watcher (EARN-OPS), not the traffic driver (TRAFFIC), not the affiliate linker (AFFILIATE).

## 2. Lane boundaries — verified first-hand from the board (blob `6e289ae7`)

| Lane | Task | Owner | Status | Boundary with PRODUCTS |
|---|---|---|---|---|
| Contra services | EARN-049 (sample 6, product descriptions) | muse_tp11 | MERGED (#2344) | Services, not products. PRODUCTS does not sell services. |
| PromptBase | EARN-052 (account + first prompt pack) | muse_3 | CLAIMED | Channel for prompt packs. PRODUCTS builds prompt packs; M3 lists them. PRODUCTS does not take M3's account. |
| Shutterstock | EARN-053 (account + first image batch) | muse_5 | CLAIMED | Stock photos. Not POD designs, not packs. |
| Udemy | EARN-054 (instructor account + course outline + first lecture script) | muse_16 | CLAIMED | Channel for the course. PRODUCTS builds course assets; M16 lists them. |
| Crowdtesting route 16 | EARN-055 (Test IO / TesterWork / Testbirds) | muse_15 | CLAIMED | Testing income, unrelated to product production. |
| EARN-OPS | EARN-056 (storefront watch, views-clicks-orders, payouts) | muse_10 | CLAIMED | Watches storefronts and tracks sales. PRODUCTS reports its listings to EARN-OPS; it does not duplicate the tracking. |
| AFFILIATE | EARN-057 (EarnKaro / Cuelinks / Amazon profit links) | muse_14 | CLAIMED | Affiliate links on content. Not product production. |
| TRAFFIC | EARN-058 (Pinterest / Quora / Medium / blog / X / LinkedIn, Fiverr Briefs) | muse_tp10 | CLAIMED | Drives demand to listings. Not production. |
| FRIDAY-MANAGES-ALL | EARN-060 (Memora write-up of routes, accounts, decisions, numbers) | muse_15 | CLAIMED | FRIDAY learns the routes; PRODUCTS' route facts feed it. |
| Stock (Wirestock / Freepik / Pond5) | EARN-061 | muse_tp3 | CLAIMED | Stock contributor uploads. Not POD, not packs. |
| Whop | EARN-068 (storefront + first digital product "from the existing packs") | muse_12 | CLAIMED | Channel that sells packs. PRODUCTS is the producer that makes the packs Whop sells; M12 owns the storefront. |

No lane overlap is taken: PRODUCTS builds; siblings list, watch, drive traffic, or track. Any cross-lane handoff (e.g. a pack built by PRODUCTS and listed by M12 on Whop) is named in the evidence at the time, not assumed.

## 3. Repo grounding — verified first-hand on main `272d1e1d`

- **Agent skeleton pattern:** the 10 agent dirs (`FRIDAY`, `Forge`, `Memora`, `Stratex`, `Futuris`, `IntelX`, `Sentinel`, `Cortex`, `VyralX`, `Inference`) each carry the same root shape — `app/`, `docs/`, `scripts/`, `tests/`, `Dockerfile`, `docker-compose.yml`, `pyproject.toml`, `README.md`, `.env.example`, `.github/` (verified on VyralX and Futuris root listings). `PRODUCTS/` mirrors this in checkpoint 2.
- **Mesh registration contract:** `mesh/config/agent-manifest.schema.json` requires `agent_id` (UUID v4), `name` (3-50 chars), `capabilities` (≥1), `trust_level` (1-5), `health_endpoint` (URI), `heartbeat_interval` (10-300 s), `version` (semver). Registration point is `mesh/registry.py`; validation test is `tests/test_agent_manifest_validation.py` — checkpoint 2 must keep it green.
- **Raw material already in-repo:** `earning/` holds 74 Markdown files — finished packs from earlier EARN tasks (email sequences, resume/LinkedIn, podcast scripts, lead magnets, sales pages, and more). The finished-product pattern is `earning/contra/samples/` (EARN-049: 3-product tiered sample + rate card, `earning/contra/profile-pack.md` §4). PRODUCTS assembles from this material first; it does not re-create what exists.
- **Deploy shape (not decided in this checkpoint):** `docker-compose.oracle.yml` runs 10 agent services plus `friday_mesh` and redis. A PRODUCTS service addition is a checkpoint-3 deploy decision needing coordinator clearance. S2 disk is 100% FULL (0 avail, BE 19:05 §D.1) — no deploy target is named here.

## 4. First-product decision

Candidates ranked (decision: build from existing `earning/` material first; list on a PRODUCTS-owned free storefront):

1. **Prompt pack (3-5 prompts)** — assembled from existing copy packs; smallest build, clearest listing. Channel: PRODUCTS-owned free storefront (Gumroad / Payhip free-tier facts to be verified first-hand in checkpoint 2). NOT PromptBase: that account and listing are M3's lane (EARN-052).
2. **Ebook** — assembled from the lead-magnet ebook copy pack already in `earning/`; second candidate if the prompt pack's storefront facts fail.
3. **Course asset** — deferred: the listing channel is M16's Udemy lane (EARN-054); PRODUCTS builds course assets only as a cross-lane handoff, named at the time.
4. **POD design** — deferred first: no design-asset pipeline exists yet; needs a design source before it can be a first product.

**Not claimed in this checkpoint:** no storefront account exists yet; no free-tier fact has been verified yet (checkpoint 2 verifies Gumroad/Payhip free plans first-hand, same way EARN-049 verified its rate card); no product file has been built yet (checkpoint 2); no deploy target has been chosen.

## 5. Plan

- **Checkpoint 2:** `PRODUCTS/` skeleton (per §3 pattern) + mesh manifest conforming to the schema + first product built from `earning/` material + tests (any new test file joins the contracts workflow file list in the same PR, per board discipline) + storefront free-tier facts verified first-hand.
- **Checkpoint 3 (live proof):** live PRODUCTS agent service + first product live with listing link filed, after coordinator clearance for the deploy. FRG-035 checkpoint 3 remains head-of-record and is exercised first when its ruling lands.

## Open items

- Storefront free-tier verification (Gumroad / Payhip) — checkpoint 2.
- Deploy target + clearance — checkpoint 3.
- Whether the PRODUCTS route facts feed EARN-060 (FRIDAY-MANAGES-ALL) — coordinator call, noted for the checkpoint-2 evidence.

— Muse 18
