# SPEC v3 RE-GATE GAP RECOVERY — 2-B (d)–(f) + 2-E/5-B sizing method
## Coordinator-continuity recovery, 2026-12-05 ~14:40 IST

Purpose: close the two open gaps named in the G1 spec-v3 re-gate verdict
(`reviews/next-repartition-spec-v3-regate-verdict-2026-12-05.md`, sha 34cc4803,
OVERALL REVISE, 2026-12-05 ~14:38 IST) by recovering the exact source texts
verbatim from the programme's own filed sources — nothing invented, nothing
paraphrased where the verdict requires verbatim recovery. The gate (Gemini 1)
records this recovery in the gate file and re-gates; this file does not itself
rule on whether a gap is closed.

Method: every value below was read first-hand from the named file at the
named line, with sha256 recorded. Searches that found nothing are reported as
NOT FOUND with the searched files listed, never as an invented value.

---

## §1 — Change 2-B: the exact v1 (d)–(f) text — RECOVERED VERBATIM

Source: `reviews/next-repartition-batch-specification-v1-2026-12-05.md`,
sha256 `1f139ce1789f747067ce5a8ef4b4c5c37df826dd51151998c6d6685d0903c438`,
731 lines. §3.1.1, lines 200–205 (the full (a)–(f) list, reproduced verbatim
so (d)–(f) are read in their exact context):

> 3.1.1 The eligible pool for this batch is determined at filing, from the
> live board and UNIVERSAL_TASKS.yaml, by all of the following conditions
> together. A record is eligible only if it satisfies every condition:
>
> (a) It is a legacy VERIFIED record whose live fix requires fresh live
> re-certification under the Batch 1b programme; and
> (b) It was a member of a Batch 1b parent, or of a successor parent created
> by a Batch 1b filing, and it was not accounted for in Batch 1b containers
> 01C, 01D, 01E, or 02C; and
> (c) It is not already VERIFIED independently by a completed, gated
> re-certification; and
> (d) It is not already assigned to another live re-partition child; and
> (e) It is not dispositioned CLOSE_SUPERSEDED, and no CLOSE_SUPERSEDED
> ruling governs it; and
> (f) Its member assertion is recoverable verbatim from its parent record as
> filed.

The (d), (e) and (f) checks are therefore:

- (d) "It is not already assigned to another live re-partition child"
- (e) "It is not dispositioned CLOSE_SUPERSEDED, and no CLOSE_SUPERSEDED ruling governs it"
- (f) "Its member assertion is recoverable verbatim from its parent record as filed"

### What v1 does NOT contain (verified by full-text search of the same file)

The v1 file was searched in full for any live-board / YAML field named for
(d), (e) or (f). The only (d)/(e)/(f) mentions in the whole file are:

- lines 203–205: the conditions above (§3.1.1);
- line 207 (§3.1.2): "The filer must list the pool, with one line per
  record, showing for each record which of conditions (a)–(f) it satisfies
  and, for any record excluded, which condition it fails." — a listing rule,
  not a per-condition field test;
- line 259 (§3.7.1): "A record that satisfies §3.1(a)–(e) but fails §3.1(f)
  is not a member of this batch. It is recorded in the filing record as
  BLOCKED_SOURCE, with the unrecovered text named, and it is not counted in
  any container.";
- line 693 (filing checklist): "Eligible pool resolved from the live board
  under §3.1, listed with conditions (a)–(f) per record."

No line in v1 names a live-board or YAML field that decides (d), (e) or (f).
The v2 deferral — "(d)–(f): as stated in v1, each decided by the live-board
/ YAML field named for it in the filing record at filing" (v2 re-gate
verdict, `reviews/next-repartition-spec-v2-regate-verdict-2026-12-05.md`)
— is therefore NOT borne out by the v1 file as it stands on disk: the
condition texts are in v1, the field-naming is not.

### What the gate must still rule (not decided here)

1. Whether the verbatim (d)–(f) condition texts above close change 2-B, or
   whether 2-B additionally requires an operational test per condition (the
   exact live-board / YAML field that decides it) to be authored and gated
   as a new spec step. If the latter, that authoring is a design decision,
   not a recovery — no filed source states it.
2. Note for the gate: v3 §3.1.2 already states operational tests for
   (a)–(c) in the spec's own text; (d)–(f) have no counterpart test anywhere
   in the filed sources.

---

## §2 — Changes 2-E / 5-B: the Batch 1b sizing method — VALUES RECOVERED, METHOD NOT FOUND

### §2.1 Container totals (recovered verbatim, three independent sources agree)

| Container | Hours | Band | Sources |
|---|---|---|---|
| TASK-FRD-CERT-B1B-01C | 5.75h | M | re-partition design `reviews/chatgpt-batch1b-cert-repartition-2026-12-04.md` (2,244 B); Gemini gate `reviews/gemini1-batch1b-repartition-gate-2026-12-04.md` §2; `UNIVERSAL_TASKS.yaml` line 5046 `estimated_worker_hours: 5.75` |
| TASK-FRD-CERT-B1B-01D | 5.75h | M | same three sources; YAML line 5199 |
| TASK-FRD-CERT-B1B-01E | 2.0h | S | same three sources; YAML (standalone ops_only) |
| TASK-VOI-CERT-B1B-02C | 5.5h | M | same three sources; YAML line 5484 area |
| Batch total | 19.0h | — | design ("Total 19.0h"); gate §2 ("total 19.0h") |

### §2.2 Per-member hours (recovered verbatim from the Batch 1b design table)

Source: `BATCH1B_DESIGNS.md`, "Individual member acceptance criteria" table,
rows at lines ~330–370 (member / size column). All 19 members, verbatim:

- 0.5h (4): TASK-FRD-014, TASK-REL-027, TASK-REL-040, TASK-UI-FONTS-001
- 0.75h (8): TASK-FRD-006, TASK-FRD-021, TASK-REL-012, TASK-REL-025,
  TASK-REL-039, TASK-REL-044, TASK-VOICE-ROOM-001, TASK-VOICE-DISPATCH-001
- 1.0h (4): TASK-REL-010, TASK-REL-029, TASK-REL-041, TASK-VOI-008
- 1.25h (2): TASK-FRD-015, TASK-VOI-006
- 1.5h (1): TASK-VOI-007

### §2.3 Per-container sums — COMPUTED, not filed (arithmetic shown, no formula claimed)

Per-member sums from §2.2, grouped by the filed container memberships
(design + `GATE_BATCH1B_REPARTITION_APPLICATION.md` per-record table):

| Container | Per-member sum | Container total | Difference |
|---|---|---|---|
| 01C (REL-010/025/027/039/040/044) | 4.25h | 5.75h | +1.50h |
| 01D (REL-012/029/041, FRD-006/014/021) | 4.75h | 5.75h | +1.00h |
| 01E (UI-FONTS-001) | 0.50h | 2.0h | +1.50h |
| 02C (ROOM/DISPATCH, VOI-006/007/008, FRD-015) | 6.50h | 5.5h | −1.00h |
| All 19 members | 16.0h | 19.0h | +3.00h |

The sums do NOT equal the totals in either direction: 01C/01D/01E sit above
their per-member sums, 02C sits below its per-member sum. The 02C direction
is consistent with its stated shared battery (members share calls, so the
container is less than the sum of standalone legs); the 01C/01D/01E direction
is consistent with shared overhead added on top. Neither direction is stated
as a computation anywhere in the sources — see §2.6.

### §2.4 02C internal split (recovered verbatim from the filed record)

`UNIVERSAL_TASKS.yaml` line 5484, TASK-VOI-CERT-B1B-02C `sizing_rationale`
(verbatim): "one shared 5.5h sequential live voice acceptance battery on
FRIDAY-Server asserts all six members (several share a call), plus token
read-back, CI backfill and verdict handling — inside the 2-6h BATCH_CERTIFY
cap that the parent 7-8h sizing breached and the 3+3 split could not meet
without a below-floor waiver. TASK-VOICE-ROOM-001 carries a 0.75h batch
share and TASK-VOICE-DISPATCH-001 a 1.00h batch share per their standalone
designs in BATCH1B_DESIGNS.md §3; the remaining 3.75h covers VOI-006/007/008
+ FRD-015."

Check: 0.75 + 1.00 + 3.75 = 5.50h. The split adds up exactly as stated.

BUT the remaining four members' per-member table values (§2.2) sum to
1.25 + 1.50 + 1.00 + 1.25 = 5.00h, not 3.75h. The "remaining 3.75h" is a
shared-battery figure, not the sum of the four standalone legs. No source
states how 5.00h of standalone legs becomes 3.75h of shared battery.

### §2.5 DISPATCH discrepancy (recorded, not resolved)

Two filed values disagree for TASK-VOICE-DISPATCH-001:

- Per-member table (`BATCH1B_DESIGNS.md`): 0.75h.
- 02C `sizing_rationale` (YAML line 5484) and 02C `notes_for_gemini`
  (`reviews/batch1b-repartition-design-extracts-2026-12-05.md` line 570):
  a 1.00h batch share within 02C's 5.5h.

ROOM agrees in both places (0.75h). The DISPATCH 0.75h-vs-1.00h difference
is a filed inconsistency; this recovery does not choose between them.

### §2.6 The sizing METHOD itself — NOT FOUND in any filed source

Searched, first-hand, for a stated per-member computation, per-battery
computation, per-container aggregation formula, or split re-derivation
computation:

- `reviews/chatgpt-batch1b-cert-repartition-2026-12-04.md` (full text):
  container totals only, no computation.
- `reviews/gemini1-batch1b-repartition-gate-2026-12-04.md` (full text):
  §2 "Sizing READY" states the four totals only; §6 states the single
  5.5h shared battery with the per-member-verdict condition, no computation.
- `GATE_BATCH1B_REPARTITION_APPLICATION.md` (full text): totals, member
  lists, blocked registers; no computation.
- `UNIVERSAL_TASKS.yaml` container `sizing_rationale` fields (01C line
  5048, 01D line 5201, 01E line 5339, 02C line 5484): prose rationales
  ("one parameterized probe suite ... plus CI backfill and verdict
  handling"), no computation. Parent rationales likewise prose only
  (01 parent 6h for thirteen members, `BATCH1B_DESIGNS.md` line 510 area;
  02 parent 5h for six members, line 628 area).
- `reviews/next-repartition-batch-specification-v1-2026-12-05.md` §9.1.2:
  "Sizing per container is TO_BE_RESOLVED_AT_FILING, determined from the
  live board at filing by the same sizing method used for Batch 1b" — the
  method is invoked, never stated. §9.1.3 gives precedents only.
- `reviews/batch1b-repartition-design-extracts-2026-12-05.md`: no sizing
  computation beyond the 02C notes quoted in §2.4/§2.5.
- `TASK-STANDARD-v1.md` §4: defines only the bands (S = 2–3h, M = 3–6h,
  L = 6–8h, XL > 8h must split; 2–6 focused hours per task, 3–5h target)
  and "No padding with artificial doc/test work" — no derivation method.
- `GATE_BATCH1B.md`, `CERTIFY_DESIGNS.md`: no sizing-method statement
  (grep for "sizing method" / "per-member" / "per member" — no hits).

CONCLUSION FOR 2-E/5-B: the Batch 1b sizing METHOD, as a stated computation
(inputs → per-member hours → per-battery hours → container total, and how
hours change on split), does not exist in any filed source. What exists and
is recovered above in full is: the four container totals, the nineteen
per-member hours, the 02C internal split, the prose rationales, and the
arithmetic relationships between them (computed, §2.3–§2.4). The v3 spec
§9.4 already states the NEXT batch's split re-derivation rule (change 5-C,
adopted) — that is the next batch's rule, not Batch 1b's method, and is not
presented here as the method.

### What the gate must still rule (not decided here)

1. Whether the recovered values + rationales above count as "the Batch 1b
   sizing method" for §9.5, or whether the method must be DEFINED as a new
   design decision (authoring, not recovery) before it can be stated in §9.
2. The DISPATCH 0.75h-vs-1.00h discrepancy (§2.5) must be resolved on the
   record before any sizing is filed on it.
3. Until the gate rules, the v3 filing bar stands: no sizing may be filed
   on the basis of §9.5.

---

## §3 — Change 4-C: no recovery owed

The remaining Part A §2 mandatory fields are carried on the container itself
in v3 §2.3.1/§2.3.3 (re-gate verdict: PARTIALLY ADOPTED only because a
conditional filing stop remains for any unlisted legacy omission). That stop
is discharged at filing time by verification, not by recovery. Nothing to
stage here.

---

## §4 — Feed plan for the next re-gate

This file is the recovery the G1 re-gate verdict requires ("recover the exact
v1 (d)–(f) text verbatim + re-gate"; "gate recovers the full Batch 1b sizing
method verbatim into the gate file + re-gate"). Feed it to Gemini 1 in
~9.5 KB chunks with the standard chunk protocol (verbatim post, lane
acknowledges receipt, no analysis until all chunks are in hand), together
with the v3 re-gate verdict (sha 34cc4803) and the instruction to record the
recovery in the gate file and re-gate spec v3, ruling explicitly on the two
open questions in §1 ("what the gate must still rule") and the three in
§2.6. Do NOT present the computed sums in §2.3 as a filed method — they are
computed evidence only.

— End of recovery — coordinator-continuity, 2026-12-05 ~14:40 IST.
