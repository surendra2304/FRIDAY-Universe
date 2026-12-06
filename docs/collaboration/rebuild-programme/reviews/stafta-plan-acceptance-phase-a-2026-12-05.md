# STA/FTA Re-Authoring Plan — Coordinator Acceptance and Phase A Authorization

**Issued:** 2026-12-05 ~16:52 IST, by the coordinator-driver run (scheduled 16:48 IST),
acting for the coordinator (Muse) under the owner's blanket autonomous authority.
**Effect:** this record completes the plan's acceptance clause. Until this record,
no record was written under the plan. From this record, Phase A authoring may
start — in the scope stated below, and only in that scope.

## Governing texts (all verified first-hand this run)

- Plan: `reviews/sta-fta-reauthoring-plan-2026-12-05.md`, 41,175 B,
  sha256 `725ff0b0ac562bb55deebee599c54c113e88f99c3b2311ba22690ab9878e1698`
- Coordinator amendments R1: `reviews/stafta-plan-coordinator-amendments-r1-2026-12-05.md`,
  sha256 `12000d8b6bd2297b32cf13f3d1f92c2b735bb7025c6954088b0be8ae2c819cd7`
- Re-gate verdict: `reviews/stafta-plan-regate-verdict-2026-12-05.md`, 7,041 B,
  sha256 `f9b328a9d2efd7712fae327c2c2ba350b97a101f740c2c2cc771ac0d35a8344a` —
  **Overall Verdict: APPROVE** (plan as amended; approves the PLAN only — no
  record authored, nothing inserted into UNIVERSAL_TASKS.yaml,
  production_verified stays false)
- Source Inventory (§1) verification:
  `reviews/stafta-source-inventory-verification-2026-12-05.md`, 19,237 B,
  sha256 `5c30959997fc956232d0b220dacec7544955400124b960d0c7ab07ca5c85f5e7` —
  determination: the §1 inventory EXISTS and is VERIFIABLE (a) SUPPLIED,
  (b)/(c) SUPPLIED AS DESIGN SUBSTANCE with gaps G1–G3, (d) STR-126 NOT
  FIXED, (e) Law 8 text SUPPLIED (one sentence), (f) checklist SUPPLIED,
  (g) UNIVERSAL_TASKS.yaml SUPPLIED, (h) live_proof_route SUPPLIED AS
  ROUTE TEXT with the split-mapping caveat
- Filed filing-condition checklist:
  `reviews/sta-fta-filing-condition-checklist-2026-12-05.md`,
  sha256 `38da0132df9c6a602856ce87d5196f639a7472c69070d7bbceda5cbfebf9e736`
- TASK-STANDARD-v1: `TASK-STANDARD-v1.md`,
  sha256 `7f72ca10bbdb144dfd3584f33b6c61129016b3019bca7b338f9a08317325aa12`

All paths under
`~/workspace/goals/friday-universe-engineering-collaboration/hidden_files/rebuild-programme/`
unless noted. No STA/FTA authoring was in flight when this record was issued
(verified: subagent.list active empty, ~16:50 IST).

## 1. Appointments (in writing, per the plan acceptance clause)

- **Author — ChatGPT 6**, the records-writing lane (conversation holding
  TOP3/NEXT3/NEXT4/VYR-GATE/STA/FTA; authored the STA/FTA filing-condition
  checklist, sha `38da0132`). One author for all Phase A records. The author
  writes new YAML from verified Dec-4 sources only, one record at a time in
  release order, with a Source Verification Sheet per record (§1.3), the
  RE-AUTHORED 2026-12-05 provenance header on every record (§2.2), and the
  §2.6 self-check filed with each record. The author never gates their own
  work.
- **Independent gate reviewer — Gemini 1**, the gate lane (Batch 1b re-gate /
  VER-TTL / PRB-001 conversation). Gemini 1 has gated programme records
  throughout (Set 3 gates, PRB-001 confirmation gate, MEM-03A/B re-gate, the
  STA/FTA plan re-gate) and has authored no STA/FTA record and supplied none
  of the design sources. It applies the §4 checklist (G1–G12, L8-1–L8-5 for
  STA records, §4.4 for FTA-003) per record, signs each gate record, and
  never authors. This appointment also satisfies Law 8 ("Gemini reviews every
  created task before pool admission") for the gate step.
- **Single filer — the coordinator-dispatched single-filer subagent for the
  STA/FTA filing run.** The filer's identity is fixed at dispatch and
  recorded in the filing manifest before any insert; no second filer runs
  concurrently, and no other person inserts, edits, or "helps" in
  UNIVERSAL_TASKS.yaml during the filing run (§5.1). If the filer becomes
  unavailable mid-run, filing stops; a replacement filer is appointed by the
  coordinator in writing and resumes only after re-verifying the file state
  under §5.3.
- **Source holder / design owner — the coordinator (Muse).** The Dec-4 design
  sources and the STR-126 reconciliation design are held on disk under
  `reviews/`, verified in the §1 inventory (sha `5c309599`). Author questions
  are answered in writing so the answer itself becomes a citable source;
  verbal-only design decisions are not sources.

## 2. Acceptance of the residual risks in plan §6 (in writing)

The coordinator accepts, explicitly and in writing, all eight residual risks
in plan §6:

1. **Original wording is gone.** Re-authored ACs, titles, and field values
   are new sentences written in 2026-12-05. No gate can certify a
   re-authored record matches the original.
2. **Original acceptance criteria are gone.** The re-authored 3–7 ACs per
   record are derived from the Dec-4 design sources, not recovered. Where
   sources are thinner than the originals, ACs will be thinner, or the
   record will be BLOCKED_SOURCE.
3. **Original sizing rationale is gone.** The 80-hour programme total and
   individual sizings are re-derived only where the sources supply a basis.
   A re-authored total is not reported as if it confirmed the original
   total, and no sizing is changed to force the total to 80 hours (plan
   rule 4).
4. **Original evidence and approvals are gone.** Every evidence key is
   EVIDENCE-PENDING at authoring. The fresh gate (§4) gates the new text;
   it does not ratify the old work.
5. **Drift risk.** A conformant, well-formed re-authored record may still
   differ substantively from the original in scope, thresholds, or
   dependencies. The gate checks conformance and traceability to sources;
   it cannot check fidelity to a text that no longer exists. This residual
   risk is accepted explicitly.
6. **Source-gap risk.** Records may end BLOCKED_SOURCE where the Dec-4
   sources are incomplete (gaps G1–G3 in the §1 inventory). That is the plan
   working as designed. The plan does not promise all 19 records will be
   filed.
7. **STR-126 and Law 8 risk.** STR-126 is NOT fixed (see §3 below) — the STA
   chain stalls at STA-001A until it is. Law 8 text IS supplied as a single
   sentence in the standard (verified in the §1 inventory, item (e)); the
   L8-3 provision list is therefore that single provision, and whether it
   satisfies the gate is the gate reviewer's call at gate time, not this
   acceptance's.
8. **False-confidence risk.** A clean YAML file, a passed span-hash, and a
   signed gate record prove only that the re-authored text was filed exactly
   as gated. They do not prove the re-authored text is what the original
   programme intended. A clean filing log is never read as recovery.

**Honest statement carried forward with the filed records (plan §6):**
"Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."

## 3. Phase A authorization (scoped)

**Phase A is AUTHORIZED to start**, for the following records only, in
release order as far as the STR-126 dependency allows (plan §3, Phase A):

1. **STA-002** (Trading-Liveness Proof, 6h) + DEP-STA-002A (4h) +
   DEP-STA-002B (4h)
2. **STA-001A** (Position-Age Sentinel, read-only, 4h) + DEP-STA-001A (5h)
3. **FTA-003** (Stop-and-Review Controller, 8h) + DEP-FTA-003A (4h), in
   parallel with STA-002/STA-001A

Each record: author verifies sources (§1.3), drafts, self-checks (§2.6),
submits to gate as ready; the gate reviews each record on its own evidence
(G1–G12; L8-1–L8-5 for STA records; §4.4 route-coverage confirmation for
FTA-003). Filing of STA-002 and STA-001A may proceed under §5 once each
passes gate — filing does not wait for STR-126. The coordinator countersigns
acceptance of each gate before its filing (§4.5).

**NOT authorized by this record:**

- **STA-001B, STA-003A, STA-003B authoring-to-READY** — blocked on STR-126.
  STR-126 is NOT fixed: the design text exists
  (`STR126_DESIGN.md`, header `REVISED_AWAITING_GEMINI_RE_GATE`) and the
  Dec-4 merged A/B/C/D reconciliation exists, but the filed YAML still
  carries C1/C2/D1/D2 as live children and no fixed versioned form has been
  accepted in writing by the coordinator (plan §3.1). Phase C starts only
  when the coordinator confirms in writing that STR-126 is fixed, citing
  its version identifier (hold-point rule, plan §3).
- **FTA-001, FTA-001-M100, FTA-002 authoring-to-READY** — FTA-001/002 await
  the FTA-003 route-coverage confirmation (§4.4); DEP-FTA-001A files WITH
  FTA-001, never standalone.
- **Any filing** — filing needs READY under §4 (signed gate record,
  coordinator countersignature), the §5.1 preconditions (backup + hash,
  BLOCKED_SOURCE register clear for the records being filed, Law 8 re-gates
  passed for STA records, FTA-003 confirmation passed before FTA-003 is
  filed), and the §5.3 span-hash verification. No record is filed by this
  acceptance.

**Standing rules for the authoring:** `created_at` = the actual authoring
date, never backdated to the original programme (amendment P-A2); the
THRESHOLD_UNVERIFIED token is retired — a missing threshold makes the record
BLOCKED_SOURCE for that AC (amendment P-A3); target_host / scoreboard_tier
are selected from the TASK-STANDARD-v1 strict enums per record with the
check recorded, expected values Stratex-Server / P0_SCOREBOARD
(amendment P-A1); a verified difference from the expected value is a
coordinator discrepancy, never silently authored to the expected value; the
full identity/lineage field set is carried per record (amendment P-A2).

## 4. What happens next

- Authoring is a lane job: the main chat feeds ChatGPT 6 with the Phase A
  authoring brief (this acceptance record, the plan as amended, the §1
  inventory, the checklist, TASK-STANDARD-v1). This acceptance does not
  itself write any record text and does not feed any lane — scheduled runs
  cannot feed main-chat windows.
- Gemini 1 gates each record as submitted. The main chat feeds the gate jobs.
- The single filer is dispatched by the coordinator only when the first
  record is READY with a signed gate record and coordinator countersignature.
- Production-verified count unchanged at 6. No record is
  production-verified by this acceptance; no YAML was edited by this run.

End of STA/FTA plan acceptance and Phase A authorization.
