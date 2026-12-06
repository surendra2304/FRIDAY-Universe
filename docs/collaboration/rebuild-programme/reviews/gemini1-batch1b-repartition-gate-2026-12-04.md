# Gemini 1 — Batch 1b certificate re-partition gate (2026-12-04, ~19:52 IST)

Source: Gemini 1 conversation https://gemini.google.com/app/42e60c40512c2f79 (Comet account). Design under gate: ChatGPT 1's re-partition (reviews/chatgpt-batch1b-cert-repartition-2026-12-04.md), applying Gemini 1's own recovery plan. Full reply text stays in the conversation; this note carries the verdict and the adopted conditions.

## Verdict: READY TO FILE AS HELD / BLOCKED_SOURCE (1 minor REVISE on §4)

The re-partition cleanly executes the recovery plan, eliminates the <5-member floor violation on voice, accounts for all 19 members with zero overlap, and keeps every child within the ≤6h BATCH_CERTIFY cap.

- §1 Partition validity READY — 6+6+1+6 = 19, zero duplicates, coherent proof surfaces (01C live chat/provider routing; 01D history/persistence/delegated reads; 01E standalone browser webfont probe; 02C LiveKit/voice battery on FRIDAY-Server).
- §2 Sizing READY — 01C 5.75h, 01D 5.75h, 01E 2.0h S, 02C 5.5h; total 19.0h, all within bounds.
- §3 Lineage READY — parents SUPERSEDED_BY_SPLIT; 01A/01B + 02A/02B CLOSE_SUPERSEDED (collectively pointing to 01C/01D/01E and 02C); unrecovered old allocations honestly BLOCKED_SOURCE.
- §4 V1-AC-04 separation REVISE (adopted) — keeping V1-AC-04 off 02C (blocks_children: false) is right, but a live MANUAL_OWNER_OBSERVATION sitting solely on a closed SUPERSEDED_BY_SPLIT parent is an orphan risk. **Adopted change: register V1-AC-04 as a standalone MANUAL_OWNER_OBSERVATION item linked back to the VOI parent, so it cannot be silently dropped when closed parents are filtered out.**
- §5 REL-010 sub-leg READY with execution note (adopted) — **01C records REL-010 as partial-scope certified only (offline-timezone sub-leg excluded / BLOCKED_SOURCE); full VERIFIED stays blocked until the sub-leg is resolved or explicitly waived by the owner.**
- §6 02C single-battery claim READY with condition (adopted) — one shared 5.5h sequential battery on FRIDAY-Server is honest; **each member's route receipt and PASS/FAIL verdict must be logged independently inside 02C's evidence bundle — no roll-up may hide a DISPATCH fail-closed failure behind a ROOM pass.**
- §7 Filing timing READY — **file all four children NOW as HELD / BLOCKED_SOURCE (strictly NOT READY_POOL)**; filing locks the 19-member lineage, closes 01A/01B/02A/02B, and tracks the fixture-recovery checklist (REL-027, REL-039, REL-044, FRD-006, FRD-021, 01E URL/WOFF2, VOI-006, VOI-008, VOI-007 no-CI ruling) while all four stay unclaimable until fixtures recover and verbatim specs confirm.

## Coordinator disposition

Gate cleared for application with the §4 registration change and the §5/§6 conditions carried into the records. The application (filer) creates 01C/01D/01E/02C in BATCH1B_DESIGNS.md + UNIVERSAL_TASKS.yaml, CLOSE_SUPERSEDEs 01A/01B/02A/02B, re-points the 19 member records, and files V1-AC-04 as a DRAFT standalone MANUAL_OWNER_OBSERVATION item per §4. Production-verified count unchanged at 6.
