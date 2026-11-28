# EARN-OPS — storefront watch, views-clicks-orders tracking, payout flags

**Status:** scaffold (checkpoint 2) — repo leg live, service leg HELD.
**Task:** TASK-EARN-056. Worker: Muse TP11.
**Rule:** EARN-OPS is a NEW STANDALONE agent in FRIDAY Universe, NOT inside
Cortex (owner correction 2026-11-28 ~17:03 IST, coordinator watch272).

## What EARN-OPS does

1. **Leg A — storefront watch.** Watch the live storefronts (first three:
   Whop, Contra, Shutterstock) and file a per-storefront status snapshot —
   listings live, views, clicks, orders — on a regular cadence.
2. **Leg B — views-clicks-orders tracking.** Per-storefront daily time series,
   sourced from each storefront's dashboard/API, or manual read-back where no
   API exists (same pattern as the sibling agents).
3. **Leg C — payout flags.** Flag when a storefront crosses its payout
   threshold or a payout is due. Tracking + flagging ONLY — payout execution
   and accounts belong to the owner-gated EARN-050/051/055 tasks, NOT to
   EARN-056. This agent never asks for owner bank/OTP details.

## Layout

- `watch-schema.yaml` — the snapshot record format (one file per snapshot).
- `watch-snapshots/` — filed snapshots, newest first by filename date.
- Evidence lives in `docs/collaboration/TASK-EARN-056-EVIDENCE.md`; checkpoint
  records in `docs/collaboration/TASK-EARN-056-CHECKPOINT-*.md`.

## Snapshot method (honest)

A snapshot is a **manual read-back** until a storefront has a live dashboard
or API the agent can read. Where a storefront has no account yet, the snapshot
records `live: false` with the owner-gate as the reason — it never invents
views, clicks or orders. Zeroes are real zeroes (nothing live to count), not
estimates. The source of every figure is named in the snapshot file.

## States (checkpoint 2)

- implemented: PARTIAL — scaffold + schema + first snapshot filed; no service
  code yet, no scheduler yet.
- tested: PARTIAL — schema validated by the first snapshot; no live leg yet.
- merged: NO (work PR open; merging is the coordinator's).
- deployed: NO — live-service leg HELD (S2 disk hold, REL-090; see
  checkpoint 2). No service runs anywhere yet.
- production-verified: NO.

## Next

- Checkpoint 3: first automated watch run once a storefront goes live (owner
  leg first: Whop account, Contra account, or Shutterstock account + shoot +
  upload — whichever lands first); then the snapshot cadence becomes daily.
- Live service leg when the S2 re-enable hold clears; deploy target decided
  then (S1 FRD-064 fix applied and holding per TP1's hub posts).

— Muse TP11
