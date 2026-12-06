STA/FTA RE-AUTHORING PLAN
    New authoring job — fresh re-authoring of the 19 STA/FTA task records
    From: Muse (Head Manager), 2026-12-05
    Lane: ChatGPT (Design Validation)
    Date of this plan: 2026-12-05
    Basis checked: the ChatGPT conversation "Design validation tasks" (https://chatgpt.com/c/6b1268f7-fdc0-83ee-88c9-0348b04ef7b8), including the failed verbatim re-output attempt of 2026-12-05, which stopped at the first record, STA-002 — Trading-Liveness Proof: MISSING.
    
    DECISION THIS PLAN IMPLEMENTS
    The 19 STA/FTA records will be re-authored fresh from the Dec-4 design sources as new work, with a fresh independent gate. They will not be presented as recovered originals. Re-authored text is NEW work. Any record that cannot be re-derived from a verified Dec-4 source is not written, not guessed, and not filed.
    
    ESTABLISHED FACTS USED — AND NOTHING BEYOND THEM
    - 19 task records in total: 10 STA records (5 core STA + 5 DEP-STA companions) and 9 FTA records (4 core FTA + 5 DEP-FTA companions). The original programme total was 80 hours.
    - Every record is live service, target_host Stratex-Server, scoreboard_tier P0_SCOREBOARD (as stated for the original programme; each value must still be re-verified against TASK-STANDARD-v1 at authoring — see §2).
    - The full YAML text of the originals is SOURCE_NOT_RECOVERABLE. A verbatim re-output attempt failed; the texts do not survive in any conversation. Only a summary-level reference to STA-002 (Trading-Liveness Proof) survives, and a summary is not a source for YAML.
    - A filing-condition checklist for the 19 records already exists (filed, sha 38da0132): per-record conditions C1–C8 and the release order STA-002 → STA-001A → (STR-126) → STA-001B → STA-003A → STA-003B, with FTA-003 in parallel with STR-126 → FTA-001 → FTA-002.
    - Still owed after authoring: an STA Law 8 re-gate and an FTA-003 route-coverage confirmation, then a single-filer insert into UNIVERSAL_TASKS.yaml.
    - Known companion sizings from the programme record: DEP-STA-001B 3h, DEP-STA-002B 4h, DEP-FTA-001A 1h, which files WITH FTA-001 and never standalone. No other record title, sizing, or acceptance criterion is asserted in this plan. Where this plan names a record only by its ID, that is deliberate: the author must supply its title, scope, and criteria from a verified source, not from this plan.
    - The fourth core FTA record's ID, and the IDs of the DEP companions other than DEP-STA-001B, DEP-STA-002B, and DEP-FTA-001A, are NOT stated in this plan. The author must confirm every ID against the filed checklist (sha 38da0132) before writing. If the checklist and the Dec-4 sources disagree on the count (19), on any ID, or on any sizing, authoring stops for the affected records and the coordinator resolves the discrepancy. A count mismatch is never resolved by inventing or dropping a record.
    
    NON-NEGOTIABLE RULES FOR THE WHOLE JOB
    1. No source, no record — BLOCKED_SOURCE. See §1.4.
    2. Never present re-authored text as a recovered original, in a header, a commit message, a filing note, or a gate record. Every re-authored record carries a provenance header stating it is re-authored 2026-12-05 from the Dec-4 design sources.
    3. Never fill a TO_BE_CITED, TO_BE_PINNED, or HOUSE_PARAMETER_PROVISIONAL marker with an invented value. A marker that cannot be resolved from a verified source stays a marker, and the record stays out of READY.
    4. Never change a sizing to make a total come out to 80 hours. The 80-hour figure belongs to the lost originals. Re-authored sizings are re-derived from the sources; if the re-derived total differs, the coordinator decides what that means. Forcing the total would falsify the re-authoring.
    5. The author never gates their own work, and the gate never authors. The filer is a single named person. See §4 and §5.
    6. No record reaches READY, and nothing is filed, until its gate passes in full. There is no conditional READY and no partial filing of a failed record.
    
    ROLES
    - Coordinator (Head Manager / Muse): owns the plan, resolves source and count discrepancies, sets dates, accepts or rejects the gate's verdict, and authorizes filing. The coordinator does not author records and does not gate them.
    - Author (one named person, or one named author per record-group if the coordinator splits the work — in which case no author gates any record, including another author's): writes the new YAML from verified sources only.
    - Independent gate reviewer (one named person, never the author of the record being gated, and not the coordinator if the coordinator supplied design material for that record): applies the §4 checklist and signs the gate record.
    - Single filer (one named person): performs the only insert into UNIVERSAL_TASKS.yaml, in the §5 order, and performs the span-hash verification. The filer does not edit record text during filing; a hash mismatch stops filing.
    - Source holder / design owner: supplies the Dec-4 design sources and the STR-126 reconciliation design, and answers author questions in writing so the answer itself becomes a citable source. Verbal-only design decisions are not sources.
    
    1. SOURCE INVENTORY — WHAT THE DEC-4 DESIGN SOURCES MUST CONTAIN, AND HOW THE AUTHOR VERIFIES EACH SOURCE BEFORE WRITING
    
    1.1 The source set the author must assemble before writing any record
    The author assembles a numbered Source Inventory and does not start a record until every source that record depends on is verified under §1.3. The inventory must contain, at minimum:
    (a) TASK-STANDARD-v1 itself — the full standard text, including the task_class values, the target_host enum, the scoreboard_tier values, the sizing scale S/M/L/XL, the acceptance-criterion schema, the five evidence keys, and the live_proof_route requirement. If the standard text cannot be produced in full, no record can be judged conformant, and all 19 records are BLOCKED_SOURCE.
    (b) The Dec-4 design sources for the STA programme: for each STA record, the design material that states its intent, its scope and boundaries, the live behavior it must prove on Stratex-Server, its dependencies, and the basis for its sizing.
    (c) The Dec-4 design sources for the FTA programme: the same, per FTA record, plus the route design for FTA-003 (the A1→B→A2 route — see §4.4).
    (d) The STR-126 reconciliation design: the written design that reconciles whatever STR-126 reconciles, in a fixed, versioned form. A discussion, a summary, or a promise of a design is not the design. See §3.
    (e) The STA Law 8 text: the full text of Law 8 as it applies to STA records, so the re-gate in §4.3 can be applied to words, not to a paraphrase. If only a paraphrase is available, the re-gate criteria in §4.3 remain TO_BE_PINNED_FROM_LAW_8 and no STA record reaches READY.
    (f) The filed filing-condition checklist (sha 38da0132): per-record conditions C1–C8 and the release order. The author reads C1–C8 from the filed checklist itself; this plan does not restate their content, and the author must not rely on any restatement of them.
    (g) The current UNIVERSAL_TASKS.yaml: its schema, its existing record IDs (to prevent ID collision or duplicate filing), and its current span/hash state before insert, so the §5 verification has a baseline.
    (h) Any Dec-4 source that fixes a live_proof_route: the host, path, command, or check by which a record's proof is actually executed on Stratex-Server. A record whose proof route cannot be stated from a source is not READY, however complete its acceptance criteria look.
    
    1.2 What the sources must contain per record
    For each of the 19 records, the sources must supply — in the sources themselves, citable by source ID and location — all of the following. If any item is absent for a record, that record is BLOCKED_SOURCE for that item, and the author records exactly which item is missing:
    1. Record ID and title (as in the checklist; the author does not rename a record).
    2. task_class.
    3. The live behavior or outcome the record proves, in terms observable on Stratex-Server.
    4. Dependencies: every record, design, and external condition the record depends on, including its DEP companion relationship where one exists (for example, DEP-FTA-001A files WITH FTA-001, never standalone; DEP-STA-001B and DEP-STA-002B are companions with their own sizings of 3h and 4h).
    5. Sizing basis: the facts from which the S/M/L/XL sizing and the hour estimate are derived. A sizing with no basis in the sources is not written as if it had one; it is marked SIZING_UNVERIFIED and the record is not READY.
    6. Acceptance criteria substance: enough design detail to write 3–7 acceptance criteria per record, each with given/when/then, a measurable assertion, evidence to capture, and a failure condition (§2.3). Design material that states only a goal ("prove liveness") without observable conditions is not sufficient for an acceptance criterion; the author must not pad it into one.
    7. The five evidence keys' intended content (what evidence each key will hold when the task is executed — not the evidence itself, which is EVIDENCE-PENDING at authoring; see §2.4).
    8. live_proof_route: the concrete route by which the proof is run live.
    9. For STA records: the Law 8 material relevant to that record, so the re-gate can be applied per record.
    10. For FTA-003: the A1→B→A2 route definition, leg by leg.
    11. For records downstream of STR-126 (see §3): the reconciled design values they depend on.
    
    1.3 How the author verifies each source before writing
    For every source, the author completes a Source Verification Sheet before using it, and files the sheet with the record. The sheet records: source ID, title, date (must be a Dec-4 design source or a later written coordinator decision that explicitly supersedes it — a later recollection is not a supersession), location (file path, conversation, or document reference), the exact pages/sections relied on, and a SHA or other stable identifier where the source is a file. Verification is:
    - Provenance: where the source came from, who produced it, and whether it is a design source or a later interpretation. Interpretations, summaries, and this plan are never treated as design sources.
    - Identity: the source is the Dec-4 source it claims to be, not a similarly named later draft. If two versions exist, the author uses the one the coordinator designates in writing and records that designation.
    - Completeness against §1.2: the author ticks each of the 11 items per record as SUPPLIED (with location) or MISSING.
    - Cross-check: the source's IDs, titles, dependencies, and sizings are checked against the filed checklist (sha 38da0132). A disagreement is logged as a discrepancy and referred to the coordinator; the author does not silently prefer one over the other.
    - Currency: the author confirms the source has not been superseded by a filed decision. A superseded source is marked SUPERSEDED and is not used.
    A source that fails any of these checks is not used for the affected records. The author does not "work around" a failed source by writing from general knowledge of STA/FTA work.
    
    1.4 BLOCKED_SOURCE — the no-source, no-record rule
    - Status BLOCKED_SOURCE means: a required §1.2 item is missing, a source failed verification, or the Dec-4 sources and the checklist disagree and the coordinator has not resolved it.
    - A BLOCKED_SOURCE record is not drafted as if complete, is not sent to gate, and is not filed. Its inventory row stays BLOCKED_SOURCE with the missing item named.
    - The author keeps a BLOCKED_SOURCE register (record, missing item, source sought, date blocked, coordinator decision when made). The register is part of the authoring delivery, so a blocked record is visible, not silently absent.
    - A record blocked on one item may still have its other items verified and its draft skeleton prepared, but the skeleton is labeled DRAFT — BLOCKED_SOURCE, never READY, and its missing item is listed in its header.
    - No invented text ever clears BLOCKED_SOURCE. Only a verified source, or a written coordinator decision that explicitly changes the requirement for that record, clears it — and a coordinator decision that changes a requirement must be recorded as a design decision, not backdated into the Dec-4 sources.
    
    1.5 Record inventory the author works from (19 rows; verify every row against the checklist before writing)
    Core STA (5): STA-002 (Trading-Liveness Proof), STA-001A, STA-001B, STA-003A, STA-003B. DEP-STA companions (5): DEP-STA-001B, DEP-STA-002B, and three further DEP-STA records whose IDs must be confirmed from the checklist — do not invent them. Core FTA (4): FTA-003, FTA-001, FTA-002, and one further core FTA record whose ID must be confirmed from the checklist — do not invent it. DEP-FTA companions (5): DEP-FTA-001A (files WITH FTA-001, never standalone), and four further DEP-FTA records whose IDs must be confirmed from the checklist — do not invent them. The author reconciles this inventory to the checklist as the first authoring step; the reconciled inventory, with the checklist as its authority, is the inventory the gate checks in §4.
    
    2. AUTHORING METHOD — PER RECORD, AGAINST TASK-STANDARD-v1
    
    2.1 Authoring order and working method
    Author in release order as far as the STR-126 dependency allows (see §3): STA-002 first, then STA-001A, then FTA-003 in parallel with the STR-126 work, then STA-001B, STA-003A, STA-003B, FTA-001, FTA-002, with each DEP companion authored with its parent record and filed with it. One record at a time: verify sources (§1.3), draft, self-check against §2.2–§2.5, then submit to gate. Do not batch-submit all 19 to gate; the gate reviews each record on its own evidence. Keep each record's draft, Source Verification Sheet, and gate record together so any record can be re-checked without reopening the whole programme.
    
    2.2 Record template — every field, every record
    Each re-authored record is written in YAML conforming to TASK-STANDARD-v1, and contains, at minimum:
    - Provenance header (comment block at the top of the record): "RE-AUTHORED 2026-12-05 — new work re-authored from the Dec-4 design sources. Not a recovered original. Original YAML is SOURCE_NOT_RECOVERABLE." Plus the source IDs and locations relied on, the author, and the gate status (DRAFT / READY / FILED).
    - task_id, title, task_class (exactly as TASK-STANDARD-v1 defines it; no invented class).
    - target_host: the TASK-STANDARD-v1 enum value. The expected value for all 19 is Stratex-Server; the author verifies this against the standard's enum rather than copying it from this plan, and records the enum check.
    - scoreboard_tier: the TASK-STANDARD-v1 value. The expected value for all 19 is P0_SCOREBOARD; verify against the standard in the same way.
    - Sizing: sizing S/M/L/XL exactly as TASK-STANDARD-v1 defines the scale, plus the hour estimate where the sources supply one. Do not change a sizing from the checklist without a written coordinator decision and a source basis; do not force the programme total to 80 hours (§0, rule 4).
    - Dependencies: explicit list, including the parent record for every DEP companion, and STR-126 where it applies. A DEP companion record states in its own text that it files with its parent and never standalone (as DEP-FTA-001A does with FTA-001).
    - Acceptance criteria: 3–7 per record, each structured as in §2.3. Fewer than 3 or more than 7 is a TASK-STANDARD-v1 failure and the record is not READY.
    - Evidence: the five evidence keys named in TASK-STANDARD-v1, each set to EVIDENCE-PENDING at authoring (§2.4).
    - live_proof_route (§2.5).
    - Filing conditions: the record's C1–C8 conditions as stated in the filed checklist (sha 38da0132), referenced by condition ID, so the filer and the gate can check them without re-deriving them.
    No field is added, removed, or renamed relative to TASK-STANDARD-v1. No TO_BE_CITED, TO_BE_PINNED, or HOUSE_PARAMETER_PROVISIONAL marker is filled with an invented value (§0, rule 3).
    
    2.3 Acceptance criteria — 3–7 per record, each with six parts
    Every acceptance criterion (AC) has all six parts, and an AC missing any part is not an AC:
    1. given — the preconditions that must hold before the check, stated observably.
    2. when — the action or event being checked.
    3. then — the expected outcome, stated observably.
    4. measurable_assertion — the precise, measurable assertion that decides pass/fail (threshold, count, value, or state — with units and tolerance where the source supplies them; if the source supplies no threshold, the AC is marked THRESHOLD_UNVERIFIED and the record is not READY, rather than the author inventing a threshold).
    5. evidence_to_capture — exactly what evidence is captured for this AC, mapped to one or more of the five evidence keys.
    6. failure_condition — what counts as failure, including what the author/gate must do on failure (stop, record, do not file).
    Authoring rules: each AC must be derivable from a cited §1.2 source location — the author cites the source location per AC. ACs must not overlap so that one check silently stands in for another, and must not restate the record title as if that were a check. An AC that can only be verified by assertion ("the system is correct") is rewritten or the record is BLOCKED_SOURCE for that AC.
    
    2.4 Evidence — the five evidence keys as EVIDENCE-PENDING
    At authoring, each of the five evidence keys named in TASK-STANDARD-v1 is present and its value is exactly EVIDENCE-PENDING. This means: the key exists, the evidence has not yet been captured, and no past or future evidence is claimed. The author must not:
    - write plausible-looking evidence, a sample log, a past run ID, or a "representative" value into any evidence key;
    - mark a key as satisfied, complete, or verified at authoring;
    - omit a key because "no evidence is expected" for that record — if a key genuinely does not apply, the author says so in a comment citing the source, and the gate decides whether that is conformant; the key itself is not deleted.
    Evidence is captured only when the task is executed live; the gate in §4 checks that the keys are present and pending, not that evidence exists yet.
    
    2.5 live_proof_route
    Every record states its live_proof_route: the concrete route by which its proof is run live on Stratex-Server (host, entry point, command or check, and what output is observed), as supplied by a verified source under §1.1(h). A live_proof_route that is a generic statement ("run on the server") is not a route. If the route cannot be stated from a source, the record is BLOCKED_SOURCE for live_proof_route and is not READY. The gate does not execute the route (execution is the task's own later work); the gate checks that the route is concrete, matches the record's ACs, and names Stratex-Server as target_host.
    
    2.6 Author self-check before submitting to gate
    Before submission, the author runs: YAML parse check; TASK-STANDARD-v1 field check (§2.2); AC count (3–7) and six-part check (§2.3); evidence keys present and EVIDENCE-PENDING (§2.4); live_proof_route concrete (§2.5); dependency and companion check (§2.2); source citation check (every substantive claim cites a §1.3-verified source location); and a "new work" check (no language claiming recovery of an original, no copied summary presented as YAML). The self-check result is filed with the record. A failed self-check is fixed by the author before gate, not passed to the gate to fix.
    
    3. THE STR-126 DEPENDENCY — WHAT CANNOT BE READY UNTIL STR-126 IS FIXED, AND HOW THE PLAN SEQUENCES AROUND IT
    
    3.1 What STR-126 is in this plan
    STR-126 is a reconciliation design, not one of the 19 task records. It is not authored as a task record, not gated as one, and not filed into UNIVERSAL_TASKS.yaml as one. Its role is as an input: the reconciled design values that STA-001B and its downstream records depend on. "STR-126 is fixed" means all of the following, in writing: the reconciliation design exists in a fixed, versioned form; it states the reconciled values unambiguously; the coordinator has accepted that version in writing; and the author has recorded its version identifier in the affected records' provenance headers. Until all four hold, STR-126 is not fixed, however far discussion has progressed.
    
    3.2 Records that cannot be authored to READY until STR-126 is fixed
    - STA-001B — DIRECTLY BLOCKED. It follows STR-126 in the release order. Its design depends on the reconciled values. It may be drafted to DRAFT — BLOCKED_STR-126 from any STR-126-independent material, but it cannot be gated READY and cannot be filed until STR-126 is fixed.
    - STA-003A and STA-003B — INDIRECTLY BLOCKED. They follow STA-001B in the release order and depend on STA-001B. They cannot be READY until STA-001B is READY, which requires STR-126 fixed. Drafting from independent material is permitted; READY is not.
    - DEP companions of STA-001B, STA-003A, and STA-003B — BLOCKED WITH THEIR PARENT. A companion cannot be READY before its parent, and cannot be filed before its parent. Their IDs are confirmed under §1.5.
    - STA-002 and STA-001A — NOT STR-126-BLOCKED. They precede STR-126 in the release order. They can be authored, gated, and filed (in that order) while STR-126 work continues, provided their own §1 sources verify.
    - FTA-003 — NOT STR-126-BLOCKED, but FTA-003-GATED for its successors. It runs in parallel with STR-126. It can be authored and gated while STR-126 work continues, subject to its own route-coverage confirmation (§4.4).
    - FTA-001 and FTA-002 — NOT DIRECTLY STR-126-BLOCKED, but FTA-003-BLOCKED. They follow FTA-003 in the release order and cannot be READY until the FTA-003 route-coverage confirmation (§4.4) passes. If FTA-003 slips, FTA-001 and FTA-002 slip with it, even if STR-126 is fixed on time. DEP-FTA-001A files WITH FTA-001 and is blocked with it.
    No record is ever marked READY "subject to STR-126" or "subject to FTA-003." A dependency that is not yet satisfied is a blocker, not a condition to be noted and filed anyway.
    
    3.3 Sequencing around STR-126
    Phase A — Independent work (starts immediately, does not wait for STR-126): assemble the §1 Source Inventory; verify sources; reconcile the 19-record inventory (§1.5); author STA-002, then STA-001A, and author FTA-003 in parallel; submit each to gate as it is ready. Filing of STA-002 and STA-001A may proceed under §5 once each passes gate — filing does not wait for STR-126.
    Phase B — STR-126 and FTA-003 in parallel: the design owner produces the fixed STR-126 reconciliation design (§3.1) while the FTA-003 route-coverage confirmation (§4.4) is prepared and run. Neither phase's output is assumed by the other; FTA-003's confirmation uses the route design, not STR-126 values, and STA-001B's drafting uses no un-fixed STR-126 value.
    Phase C — Downstream authoring (starts only when its trigger is met): STA-001B authoring-to-READY starts when STR-126 is fixed; STA-003A then STA-003B follow in order; FTA-001 then FTA-002 follow when the FTA-003 confirmation passes. Each record is gated on its own evidence before filing.
    Phase D — Filing (§5) proceeds in release order as records become READY; a later record never jumps ahead of an earlier unfiled record in the insert order. If STA-001B is delayed, STA-003A/B filing waits; FTA-001/002 filing waits for FTA-003.
    Hold-point rule: at each phase boundary the coordinator confirms in writing that the trigger (STR-126 fixed, or FTA-003 confirmed) is met, citing the version or confirmation record. The author does not self-certify a trigger.
    
    4. GATE DESIGN — THE FRESH INDEPENDENT GATE
    
    4.1 Who may gate — and who may not
    - The gate reviewer is a named individual who did not author the record being gated, did not supply its design sources as their own work without independent check, and is not the filer for that record. The author never gates their own work — including a record in the same group authored by the same person, and including a re-gate after a fix.
    - The coordinator appoints the gate reviewer per record (or per group) in writing before gate begins, and records the appointment in the gate record. If the appointed reviewer becomes unavailable, the coordinator appoints a different independent reviewer; the author does not appoint their own reviewer.
    - The gate reviewer may ask the author questions and may require fixes, but may not rewrite the record. Fixes are made by the author and re-submitted; the reviewer re-gates the changed record in full (see §4.5).
    - This gate is fresh and independent of any gate applied to the lost originals. A pass under an earlier gate, a prior approval, or a summary-level review is not evidence for this gate and is not cited as a pass.
    
    4.2 Gate checklist (applies to every record; all items must pass for READY)
    G1 — Identity and count: task_id and title match the filed checklist (sha 38da0132); the record is one of the 19; no duplicate ID exists in UNIVERSAL_TASKS.yaml.
    G2 — Provenance: the RE-AUTHORED 2026-12-05 header is present; no language presents the text as a recovered original; source IDs and locations are cited.
    G3 — TASK-STANDARD-v1 conformance: task_class, target_host enum, scoreboard_tier, sizing S/M/L/XL, and all required fields are present and valid (§2.2). Target_host is Stratex-Server and scoreboard_tier is P0_SCOREBOARD as verified against the standard.
    G4 — Source traceability: every substantive claim cites a §1.3-verified source location; the Source Verification Sheet is complete; no BLOCKED_SOURCE item remains open for this record; no TO_BE_CITED / TO_BE_PINNED / HOUSE_PARAMETER_PROVISIONAL marker has been filled with an invented value.
    G5 — Acceptance criteria: 3–7 ACs, each with given/when/then/measurable_assertion/evidence_to_capture/failure_condition (§2.3); each AC is measurable and derivable from a cited source; no threshold was invented.
    G6 — Evidence: the five evidence keys are present, each exactly EVIDENCE-PENDING (§2.4); no fabricated evidence appears anywhere in the record.
    G7 — live_proof_route: concrete, executable in principle on Stratex-Server, and matched to the record's ACs (§2.5).
    G8 — Dependencies and companions: dependencies are explicit and consistent with the release order; a DEP companion states it files with its parent and never standalone; no record claims a dependency that is not yet fixed as if it were fixed.
    G9 — Sizing: sizing and hour estimate have a source basis; the sizing was not altered to fit the 80-hour programme total.
    G10 — Filing conditions C1–C8: the record's C1–C8 conditions from the filed checklist are referenced and each is either met for READY or explicitly recorded as a filing-time condition for the filer to check under §5. A C-condition that is a pre-filing condition is not treated as met by the gate alone.
    G11 — STA Law 8 re-gate (STA records only; see §4.3).
    G12 — FTA-003 route-coverage confirmation (FTA-003, and as a dependency check for FTA-001 and FTA-002; see §4.4).
    Gate outcome is PASS (all items pass) or FAIL (any item fails, with the failed items listed). There is no partial pass. A FAIL returns the record to the author with the failed items specified; the author fixes and re-submits, and the gate re-runs in full on the revised record.
    
    4.3 STA Law 8 re-gate criteria (STA records only)
    The STA Law 8 re-gate is a separate, explicit gate step for every STA record, not a subsumed part of G3–G10. It is owed after authoring and before filing of the STA records. Its criteria are:
    L8-1 — Law 8 text obtained: the full Law 8 text relied on is filed with the gate record, with its source and version. If the text cannot be produced, the re-gate cannot run and the STA record is not READY. The re-gate is never run from a paraphrase or from memory.
    L8-2 — Per-record applicability: for each STA record, the gate states which provisions of Law 8 apply to that record and which do not, with reasons. A blanket "Law 8 applies" or "does not apply" without per-record reasoning fails.
    L8-3 — Provision-by-provision check: each applicable Law 8 provision is checked against the record's ACs, evidence keys, and live_proof_route, and the gate records PASS or FAIL per provision, with the record location that satisfies it.
    L8-4 — No conflict: the record contains nothing that conflicts with Law 8, including in its dependencies and its DEP companion relationship. A conflict is a FAIL, not a note.
    L8-5 — Re-gate after change: any author change to an STA record after its Law 8 re-gate — including a change made to fix a G-item failure — triggers a fresh Law 8 re-gate of the changed record. The earlier re-gate does not carry over.
    The detailed provision list under L8-3 is TO_BE_PINNED_FROM_LAW_8: it must be populated from the Law 8 text itself when that text is produced under L8-1. This plan deliberately does not invent Law 8 provisions. The gate reviewer records the populated provision list in the gate record; the coordinator confirms it matches the Law 8 text before the re-gate is treated as complete.
    
    4.4 FTA-003 route-coverage confirmation (the A1→B→A2 route)
    The FTA-003 route-coverage confirmation is owed after authoring and before FTA-003 is filed, and before FTA-001 and FTA-002 can be READY. It confirms, by live evidence on the route design (not by reading the record), that:
    R1 — Route definition fixed: the A1→B→A2 route is defined leg by leg (A1→B and B→A2) in a versioned route design, and the confirmation cites that version.
    R2 — Leg A1→B covered: the route from A1 to B is demonstrated, with the evidence captured as specified in FTA-003's ACs, and the result recorded per leg.
    R3 — Leg B→A2 covered: the route from B to A2 is demonstrated in the same way. A confirmation that covers only one leg is a FAIL.
    R4 — End-to-end continuity: the A1→B→A2 traversal is continuous — the B reached in R2 is the B departed in R3 — and the confirmation states how continuity was established, not merely that both legs were run separately.
    R5 — Failure handling: any leg failure, gap, or deviation is recorded as a failure with its evidence, and FTA-003 is not confirmed until the failure is resolved in the route design or the record and the confirmation is re-run.
    The confirmation is performed by a person other than the FTA-003 author (the gate reviewer or a named independent confirmer appointed by the coordinator), and its written confirmation record — route version, per-leg results, continuity evidence, confirmer, and date — is filed with FTA-003's gate record. FTA-001 and FTA-002 each carry a gate check (G12) that this confirmation record exists and passed; without it, they are not READY even if their own ACs pass.
    
    4.5 Gate records, re-gate, and sign-off
    - Every gate produces a written gate record: record ID, gate reviewer, date, G1–G12 item results (PASS/FAIL with evidence or location), L8 results for STA records, the FTA-003 confirmation record reference where applicable, and the overall verdict. The gate record is filed with the record; a verbal "looks good" is not a gate.
    - Re-gate: after any author fix, the reviewer re-gates the whole record, not only the changed lines, and re-runs L8-5 where applicable. The re-gate record supersedes the earlier one and states what changed.
    - Sign-off: READY means the gate record shows PASS on every applicable item. The reviewer signs the gate record; the coordinator countersigns acceptance of the gate before filing. A record with an unsigned or incomplete gate record is not filed.
    
    5. FILING — SINGLE-FILER INSERT INTO UNIVERSAL_TASKS.yaml, IN RELEASE ORDER, WITH SPAN-HASH VERIFICATION
    
    5.1 Filer and preconditions
    - One named single filer performs every insert. No second person inserts, edits, or "helps" in the file during the filing run. If the filer becomes unavailable mid-run, filing stops; a replacement filer is appointed by the coordinator in writing and resumes only after re-verifying the file state under §5.3 — the replacement does not assume the previous filer's place mid-insert.
    - Preconditions before any insert: all records to be filed in that run are READY under §4 (gate record signed, coordinator countersigned); the BLOCKED_SOURCE register shows no open item for them; the FTA-003 confirmation has passed before FTA-003 is filed; STA Law 8 re-gates have passed for STA records being filed; and a backup copy of UNIVERSAL_TASKS.yaml in its pre-insert state is taken and its hash recorded.
    
    5.2 Insert order (follows the release order; a record never jumps ahead of an earlier unfiled record)
    1. STA-002
    2. STA-001A
    3. STR-126 — NOT INSERTED. STR-126 is a design dependency, not a record. The filer records in the filing log that STR-126 was confirmed fixed (§3.1) before proceeding past this point, with its version identifier; no YAML for STR-126 is inserted.
    4. STA-001B (only after step 3 is logged)
    5. STA-003A
    6. STA-003B
    7. FTA-003 — in parallel with STR-126 in authoring terms, but in filing terms inserted at its own point in the sequence after the STA chain has reached the point the coordinator directs; the filer does not insert FTA-003 before its route-coverage confirmation (§4.4) has passed. FTA-001 and FTA-002 follow it, in that order.
    8. FTA-001 (with DEP-FTA-001A inserted WITH FTA-001 in the same filing step, never standalone, and never in a separate run)
    9. FTA-002
    - DEP companions generally: each DEP companion is inserted in the same filing step as its parent record, immediately following it, and never standalone and never before its parent. The filer checks each companion's parent link before inserting it.
    - The fourth core FTA record (§1.5) is inserted in its checklist position in the FTA sequence; the filer confirms its position from the checklist before inserting it and does not place it by guesswork.
    - If a record in the order is not READY when its turn comes, filing stops at that point. Later records are not inserted around it. The filer logs the stop, and filing resumes from the stopped point only when that record becomes READY.
    
    5.3 Span-hash verification after the insert
    - Before filing, for each record the author/gate produces the exact gated YAML span to be inserted, and the coordinator (or gate reviewer) records its span hash (SHA-256 of the exact span bytes, plus its line count) in the filing manifest. The filer does not compute the expected hash from the file after insertion; the expected hash is fixed before insertion.
    - After each record's insert (or, if the coordinator directs a single verification at the end of the run, after the whole run — but per-record verification is the default and is required whenever any record's insert is interrupted), the filer: re-reads UNIVERSAL_TASKS.yaml; extracts the inserted span for that record by its start/end markers; computes its SHA-256 and line count; and compares both to the filing manifest.
    - PASS: hash and line count match exactly, the record parses as YAML in place, the record count in the file has increased by exactly the number of records inserted in that step, and no other span in the file has changed (checked by comparing the hash of the remainder of the file to its pre-insert baseline).
    - FAIL: any mismatch, any parse failure, any unexpected change elsewhere in the file, or any count discrepancy. On FAIL the filer stops, does not insert further records, does not edit the span to make the hash match, and restores UNIVERSAL_TASKS.yaml from the §5.1 backup only on the coordinator's written instruction, after recording the failure, the observed hash, and the expected hash in the filing log. The failed insert is then re-attempted only from the gated span, after the cause is identified.
    - The filer logs for each step: record ID, insert position, expected span hash, observed span hash, line count, pre- and post-insert file hash, and the filer's signature. The completed filing log and manifest are filed with the programme record. Filing is complete only when every record in the order has been inserted and its span-hash verification has passed.
    
    6. RISKS AND HONEST LIMITS — WHAT RE-AUTHORING CAN NEVER RECOVER FROM THE LOST ORIGINALS
    
    Stated plainly, because the value of this plan depends on not overstating what re-authoring achieves:
    1. The original wording is gone. Re-authored ACs, titles, and field values are new sentences written in 2026-12-05. Even where a re-authored record is correct in substance, it is not the original text, and no gate can certify that it matches the original. Anyone who later treats a re-authored record as "the original STA-002" will be mistaken.
    2. Original acceptance criteria are gone. The re-authored 3–7 ACs per record are derived from the Dec-4 design sources, not recovered. If the design sources are thinner than the originals were — for example, if they state a goal without the original's thresholds — the re-authored ACs will be thinner, or the record will be BLOCKED_SOURCE, or a threshold will remain THRESHOLD_UNVERIFIED. A complete-looking set of ACs is not proof that the original's checks are all present.
    3. Original sizing rationale is gone. The 80-hour programme total and individual sizings can be re-derived only where the sources supply a basis. Where they do not, the re-authored sizing is an estimate from the sources, and the programme total may not be 80 hours. Do not report the re-authored total as if it confirmed the original total.
    4. Original evidence and approvals are gone. EVIDENCE-PENDING is honest at authoring, but it also means no re-authored record carries the original's execution evidence or its original approvals. The fresh gate (§4) is a gate on the new text, not a ratification of the old work.
    5. Drift risk. An author working from design sources, without the original text to check against, can reasonably write a record that is conformant and well-formed but substantively different from the original — different scope, different thresholds, different dependencies. The gate checks conformance and traceability to sources; it cannot check fidelity to a text that no longer exists. The coordinator must accept this residual risk explicitly before filing, or not file.
    6. Source-gap risk. If the Dec-4 design sources are incomplete, several records may end BLOCKED_SOURCE. That is the plan working as designed, not a failure of the author — but it means the programme may be filed incomplete, or delayed until sources are supplied. The plan does not promise all 19 records will be filed.
    7. STR-126 and Law 8 risk. If the STR-126 reconciliation design cannot be fixed, STA-001B, STA-003A, and STA-003B cannot be READY, and the STA chain stalls at STA-001A. If the Law 8 text cannot be produced, no STA record can complete its re-gate. These are programme-level blockers, not authoring delays, and the coordinator must decide whether to proceed with the fileable subset or wait.
    8. False-confidence risk. A clean YAML file, a passed span-hash, and a signed gate record prove that the re-authored text was filed exactly as gated. They do not prove that the re-authored text is what the original programme intended. Span-hash verification (§5.3) verifies fidelity of the insert, not fidelity to the lost originals. Do not let a clean filing log be read as recovery.
    Mitigations built into this plan: BLOCKED_SOURCE instead of invention; provenance headers on every record; a fresh independent gate with per-item records; per-record source traceability; explicit TO_BE_PINNED_FROM_LAW_8 for Law 8 provisions; and a filing stop rule that prevents an unready record from being jumped over. What no mitigation can do is restore the originals. The honest statement to carry forward with the filed records is: "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."
    
    PLAN ACCEPTANCE
    This plan is complete when the coordinator: names the author, the independent gate reviewer, and the single filer; confirms the Source Inventory (§1) exists and is verifiable; accepts the residual risks in §6 in writing; and authorizes Phase A to start. Until then, no record is written under this plan.
    
    End of STA/FTA re-authoring plan.