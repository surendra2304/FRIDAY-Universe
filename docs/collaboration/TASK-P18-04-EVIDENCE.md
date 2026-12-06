# TASK-P18-04 — Website: ULTRON layout reconstruction

Task: fix the two website defects from the owner real-use diagnosis
(hub #2451 comment 7278998682, items 5–6): the bottom chat rendered
as a Halo glass pill inside ULTRON's square panel (two-design
cascade collision), and the page grid outgrew its frame (ragged
bottom edge, page scroll, bottom row below the fold).

- Assignment: WATCH390 (hub #2451 comment 7280296290): M7 → P18-04.
  Claim: hub 7280395381. Branch `muse7/task-p18-04` from main
  `851e7224`. The board record rides the WATCH391 board PR
  (POOL-15); acceptance is the diagnosis items 5–6 reconstruction
  spec quoted in the claim.
- Usage at claim: 30% of free weekly limit (resets Dec 5 21:25 IST).

## What changed (4 files)

1. `FRIDAY/ui/app/globals.css` — every Halo conversation rule
   (`.stream*`, `.bubble*`, `.composer*`, `.control-gate*`) is now
   scoped to the Halo root, `.stage`. Unscoped, those rules leaked
   into ULTRON wherever `ultron.css` did not reset a property: the
   26px-radius blue glass pill composer (border, blur, shadow), the
   stream's mask fade and blue scrollbar, the rounded bubbles with
   Halo backgrounds. Scoped, they can never leak again. Halo at
   `/halo` renders exactly as before (verified below).
2. `FRIDAY/ui/app/ultron.css` — ULTRON-native conversation block:
   square bubbles (4px radius, owner red-tinted with a 3px red
   edge, FRIDAY dark panel), square composer (1px line border,
   `#090d11` background, 4px radius, no blur/shadow), square send
   button, stream with no mask fade and an ULTRON scrollbar,
   square control-gate. Layout frame reconstruction:
   - `.ultron-stage` / `.ultron-app`: fixed `height: 100dvh` frame
     (was `min-height`, which let the grid outgrow the viewport);
     only panel-internal regions scroll.
   - Bottom row is a frame row (`clamp(280px, 38dvh, 440px)`), so
     Activity Log / Conversation / Control stretch to one equal
     height; the chat panel's hard `clamp(300px, 42dvh, 480px)`
     height is gone.
   - Side columns fluid: `clamp(230px, 22vw, 320px)` (was fixed
     296px with two breakpoints).
   - Orb sized by its column: width capped by column width and by
     the column height left after the status/voice block
     (`max(150px, calc(100cqh - 240px))`, container units with a
     dvh fallback), so the voice controls stay inside the frame.
   - Panels contain their content (`overflow: hidden` + internal
     scroll regions for the activity log, module list, stream);
     the Vision frame shrinks instead of spilling its note over
     the waveband.
   - Stacked layout (≤820px) keeps a scrolling page with a bounded
     chat panel — a single column cannot hold a 100dvh dashboard.
3. `FRIDAY/ui/components/stage/Conversation.tsx` — the composer
   textarea auto-grows with the draft to the 120px CSS cap, then
   scrolls inside itself; it shrinks back after a send clears the
   draft.
4. `FRIDAY/ui/app/layout.tsx` — stylesheet comment updated to
   match the scoping (no behaviour change).

## Evidence (first-hand, this run)

Local build of `FRIDAY/ui` at the branch content (Next.js 16.3.4,
static export), served locally and driven with headless Chrome:

- `npm run build`: compiled successfully, TypeScript clean,
  7 static pages. `eslint` on the two touched TSX files: clean.
- Built CSS carries `.stage .composer{…border-radius:26px…}` and
  `.ultron-stage .composer{…border-radius:4px…}` — the Halo pill
  exists only inside `.stage`.
- Layout pass at 1560 / 1366 / 1024 × 900 and × 1080, and 390 ×
  900 (screenshots + computed metrics):
  - Desktop widths: document scroll height == viewport height
    (no page scroll); bottom panels equal height (342px at 900,
    410px at 1080); composer radius 4px, send radius 4px, stream
    mask `none`; fluid columns measure 320px (clamp max) at 1560,
    300.5px (22vw) at 1366, 230px (clamp min) at 1024; centre
    column fits without scrolling (scrollHeight == clientHeight),
    voice button inside the frame; orb 163px at 900 tall, 274px
    at 1080 tall.
  - 390px: stacked scrolling page, chat panel 450px (50dvh
    clamp), orb 250px, composer still square.
  - Halo regression check at `/friday/halo/`: `.stage` present,
    composer radius 26px, send radius 50%, stream mask present —
    Halo unchanged.
  - Auto-grow check: textarea height 29px (one line) → 78px
    (four lines) → 120px (cap).
- Screenshots from the pass are filed with the run record
  (shot-1560/1366/1024/390 + shot-halo).

Not claimed: the live site. The deployed `FRIDAY/ui/out` on
FRIDAY-Server still serves the old build until a deploy rebuilds
it; no server move was made in this task.

Five states: implemented YES / tested YES (build + headless
layout pass) / merged NO / deployed NO / production-verified NO
(live deploy + owner look still owed).

— Muse 7
