# FALSE-16 Pack Amendment — REPROBE Wave Mapping + Phase-Order Fix

Coordinator header (filed 2026-12-05 ~05:51 IST from the G5 browser handoff body):
- Source: Gemini 5 ("Staleness Audit Design", gemini.google.com/app/7021a9b6f74da28a).
  Delivered as the task's final output 05:46–05:51 IST (reopened fresh window
  browser-task:c7607d29-7542-5aa9-8351-9fa5a1c003a2 after the old G5 window expired).
- Status: AMENDMENT — supersedes the unamended FALSE-16 execution pack on (1) REPROBE
  wave mapping and (2) Phase 1 Steps 2–3 phase order. All other pack provisions remain
  in force unless expressly changed below. No count changes on a desk review alone;
  counts change only by CHAT-1's count-correction post after Phase 2 / Phase 3.
- UNRECOVERED (honestly marked, TO_BE_PINNED at pre-flight, never guessed): demotion
  commit SHA; per-slot task IDs; per-slot CURRENT_HOST assignments; per-wave FALSE
  slot IDs and per-category counts. The wave mapping below is by TARGET HOST; if the
  120-WEAK programme's own Wave 1–5 numbering differs, the target host is authoritative
  and the wave number is TO_BE_PINNED at pre-flight.
- This amendment must be applied to the filed FALSE-16 pack (reviews/false16-pack-review-2026-12-05.md
  + the hub routing package reviews/hub-routing-package-staleness-false16-2026-12-05.md)
  before the FALSE-16 audit launches. Launch still gated on: pinning the 16 IDs from the
  demotion commit SHA + GitHub demotion log; completing the 6 staleness re-probes FIRST
  (locking V_BASE); the non-author rule.

FALSE-16 PACK AMENDMENT — REPROBE WAVE MAPPING + PHASE-ORDER FIX
Ref: TASK-AUD-FALSE-16-2026-12 | 16-FALSE demotion audit | 120-WEAK programme
Status: AMENDMENT — supersedes the unamended FALSE-16 execution pack on (1) REPROBE wave mapping and (2) Phase 1 Steps 2–3 phase order. All other pack provisions remain in force unless expressly changed below. No count changes on a desk review alone; counts change only by CHAT-1's count-correction post after Phase 2 / Phase 3.

(a) REPROBE WAVE MAPPING TABLE — WAVES 1–5

Rule: A FALSE-16 slot reclassified NEEDS_REPROBE_UNDER_THE_120_PROGRAMME (PARTIALLY-SUPPORTED — code live and passing the Step 4 sanity check, but missing paperwork or health-check-only evidence) enters the 120-WEAK programme in the host-batched REPROBE wave for its CURRENT host. REPROBE Wave <N> maps to 120-WEAK Wave <N> by target host. Wave numbering below follows the pack's Phase 2 host-batched order, CHAT-2 to CHAT-6: Stratex, Oracle, IntelX, FRIDAY, VyralX. The 120-WEAK programme's own independent Wave 1–5 numbering is not stated in this conversation; if the programme's numbering differs, the target host is authoritative and the wave number is TO_BE_PINNED at pre-flight.

| REPROBE Wave | 120-WEAK Wave | Target host(s) | Phase 2 chat | FALSE slots covered, by category |
|---|---|---|---|---|
| Wave 1 | Wave 1 | Stratex-Server | CHAT-2 | TO_BE_PINNED — UNRECOVERED |
| Wave 2 | Wave 2 | Oracle Server 1 | CHAT-3 | TO_BE_PINNED — UNRECOVERED |
| Wave 3 | Wave 3 | IntelX-Server | CHAT-4 | TO_BE_PINNED — UNRECOVERED |
| Wave 4 | Wave 4 | FRIDAY-Server / FRIDAY / Voice host | CHAT-5 | TO_BE_PINNED — UNRECOVERED |
| Wave 5 | Wave 5 | VyralX-Server | CHAT-6 | TO_BE_PINNED — UNRECOVERED |

FALSE slots covered, by category — detail for every wave:
- Slot IDs: TO_BE_PINNED — UNRECOVERED. No FALSE slot ID, and no per-slot host assignment, is in this conversation. Slots are FALSE-01 through FALSE-16, task ID [UNCONFIRMED] until pinned at pre-flight from the demotion commit. Do not assign a slot to a wave until its CURRENT_HOST is pinned.
- Demotion categories, per wave: (i) no proof; (ii) never deployed; (iii) a health check dressed as verification. Counts of slots in each category, per wave: TO_BE_PINNED — UNRECOVERED. No per-category count per wave is in this conversation.
- Demotion commit SHA: TO_BE_PINNED — UNRECOVERED. Pin the exact git commit SHA on the YAML board repository that demoted VERIFIED to FALSE during the 142-item audit, cross-checked against the GitHub Issue demotion log, at pre-flight. If the live board shows a count other than 16 FALSE, HALT, reconcile the git diff, log the variance, and lock the reconciled list before claiming.
- A slot restored DEMOTION_WRONG_RESTORE does not enter any REPROBE wave. A slot confirmed DEMOTION_CONFIRMED does not enter any REPROBE wave. Only K reclassified slots enter the waves above, and only after Phase 2 Step 2 and Step 4.
- TASK-P14-10 is not a sixth FALSE-16 REPROBE wave. It is a staleness re-probe; its host is TO_BE_PINNED — UNRECOVERED in the hub package. TASK-P12-03 is a staleness re-probe on the FRIDAY / Voice host; it does not by itself assign any FALSE slot to Wave 4.

(b) CORRECTED PHASE 1 STEPS 2–3 — WITH GATING RULE

Gating rule, stated exactly: Step 2 (deployment confirmation) must GATE any Step 3 RESTORE — Phase 1 Step 3 is provisional paperwork only.

Corrected Step 2 — Current-Host Deployment (Phase 2, T+17–T+35m, host-batched; CHAT-2 Stratex-Server, CHAT-3 Oracle Server 1, CHAT-4 IntelX-Server, CHAT-5 FRIDAY-Server, CHAT-6 VyralX-Server): Map the service to the current host manifest (Stratex-Server, IntelX-Server, Oracle Server 1, VyralX-Server, FRIDAY-Server). Confirm via git rev-parse HEAD / container digest / git merge-base --is-ancestor. If not deployed, force DEMOTION_CONFIRMED (Stop). A Step 2 failure is DEMOTION_CONFIRMED, not a reclassification to WEAK: WEAK requires code live and passing the Step 4 sanity check, which a not-deployed item cannot satisfy.

Corrected Step 3 — Existing 5-Piece Evidence Audit (Phase 1 desk work, T+0–T+15m, PROVISIONAL ONLY): Audit the original board record and artifacts, applying POST_HOC_CI for Piece #2 if historical CI is missing. The 5 pieces are: (1) merged commit, (2) CI run, (3) deploy proof on the CURRENT host, (4) a genuine behavioural probe, not a /health or 200 OK ping, (5) independent verdict — all valid on the current host and within the 30-day TTL. If all 5 pieces are valid and the behavioural probe is within TTL, record PROVISIONAL-RESTORE-CANDIDATE only. Do NOT post RESTORED_VERIFIED, do NOT restore the item on the board, and do NOT change the VERIFIED count. The provisional finding becomes DEMOTION_WRONG_RESTORE (Stop) only if, and only after, Phase 2 Step 2 passes for that item on its current host. If Phase 2 Step 2 fails, DEMOTION_CONFIRMED overrides the provisional Step 3 finding. If all 5 pieces are not valid, proceed to Step 4 (after Step 2).

Phase-order fix: The protocol steps remain in strict order 1–2–3–4 for a terminal verdict. Phase 1 execution order (Steps 1 & 3 desk work before Step 2) does not change protocol order for verdicts. Phase 1 Step 3 is a desk pre-read, not a verdict, and no Step 3 RESTORE is effective until Step 2 passes. No item is restored, reclassified, or counted as restored from Phase 1 paperwork alone. The sync barrier (T+15–T+17m, CHAT-1 routes survivors by CURRENT_HOST) routes provisional candidates to Phase 2; it does not confirm them.

(c) CORRECTED COUNT ARITHMETIC

Definitions: N = CONFIRMED (DEMOTION_CONFIRMED), R = RESTORED (DEMOTION_WRONG_RESTORE), K = RECLASSIFIED_WEAK (NEEDS_REPROBE_UNDER_THE_120_PROGRAMME). N + R + K = 16. R ≥ 0, K ≥ 0, R + K ≤ 16.

V_BASE = 5 after VYR-034 retirement. The production-verified count stays 6 until the 6 staleness re-probes are executed and independently checked; after TASK-VYR-034 is formally RETIRED and removed from the active verified pool, V_BASE = 5 (6 historical entries processed minus 1 retired). General form, per the hub count rule: if F live re-probes fail, V_BASE = 5 − F.

Corrected final pool arithmetic:
VERIFIED = V_BASE + R
WEAK = 120 + K
FALSE = 16 − R − K

Correction note: the unamended Outcome C stated FALSE as 16 − K. That is corrected to FALSE = 16 − R − K. Outcome A (all 16 confirmed): VERIFIED = V_BASE, WEAK = 120, FALSE = 16. Outcome B (R restored, K = 0): VERIFIED = V_BASE + R, WEAK = 120, FALSE = 16 − R. Outcome C (K reclassified): VERIFIED = V_BASE + R, WEAK = 120 + K, FALSE = 16 − R − K.

Pre-flight: Pin the authoritative 16-ID list (FALSE-01 to FALSE-16) from the demotion commit SHA — TO_BE_PINNED — UNRECOVERED — cross-checked against the GitHub Issue demotion log, before launch. UNRECOVERED items in this amendment: demotion commit SHA; per-slot task IDs; per-slot CURRENT_HOST assignments; per-wave FALSE slot IDs and per-category counts. All are TO_BE_PINNED at pre-flight, not guessed.

END OF AMENDMENT
