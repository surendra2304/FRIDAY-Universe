# NEXT RE-PARTITION BATCH SPECIFICATION — v3
    
    **File:** `reviews/next-repartition-batch-specification-2026-12-05.md` — v3
    **Date of revision:** 2026-12-05
    **Supersedes:** v2 (spec v2 as received in chunks s2-a to s2-f); v1, 60,420 bytes, sha `1f139ce1`
    **Gate:** Gemini 1, independent gate reviewer, 2026-12-05, re-gate of v2 against TASK-STANDARD-v1.1 and the v1 gate verdict. Overall verdict on v2: REVISE — 35 of 39 changes ADOPTED, 4 PARTIALLY ADOPTED (2-B, 2-E, 4-C, 5-B).
    **Status of this revision:** REVISED — THE 4 PARTIALLY ADOPTED CHANGES ARE COMPLETED IN THE TEXT BELOW AS FAR AS THE SUPPLIED BATCH 1B SOURCES PERMIT. WHERE A SUPPLIED SOURCE DOES NOT DETERMINE A VALUE, THE EXACT GAP IS STATED IN THE SPEC TEXT AND NO VALUE IS INVENTED. **RE-GATE REQUIRED BEFORE FILING.** This specification is not filing-ready until it is re-gated.
    **Filing posture (unchanged, confirmed sound by the gate):** Every container in this batch is filed as HELD / BLOCKED_SOURCE, `claimable: false`, strictly NOT READY_FOR_POOL.
    **Batch 1b baseline (as stated in the gate):** Containers `TASK-FRD-CERT-B1B-01C`, `TASK-FRD-CERT-B1B-01D`, `TASK-FRD-CERT-B1B-01E`, `TASK-VOI-CERT-B1B-02C`; 19 members, 6 + 6 + 1 + 6, zero overlap; whole-file claimable 26; production-verified 6. Batch 1b precedent hours: 01C 5.75h, 01D 5.75h, 01E 2.0h, 02C 5.5h; total 19.0h. Those hours are precedent for sizing method only and are not to be copied onto different members.
    **Batch 1b source records for rules stated in this revision:** The Batch 1b containers as filed in `UNIVERSAL_TASKS.yaml` lines 4956–5551; `reviews/batch1b-repartition-design-extracts-2026-12-05.md`; `reviews/gemini1-batch1b-repartition-gate-2026-12-04.md`.
    **Anti-invention rule (governing this whole specification):** No membership, count, container ID, sizing value, host, SHA, or route is invented in this specification. Every value that depends on the live board or on `UNIVERSAL_TASKS.yaml` at filing is marked TO_BE_RESOLVED_AT_FILING and is resolved only by the corrected deterministic rules in this specification, at filing time only. Where a rule's source value could not be recovered from the Batch 1b records stated above, this revision marks it TO_BE_RESOLVED_AT_FILING with the stated identification rule, and does not invent it. In particular the Batch 1b sizing method (§9.5) is recorded verbatim in §9.5 only to the extent the supplied Batch 1b sources determine it, with the exact gap stated there; the voice canonical_claim text (§5.3.2), and the exact line sub-ranges of the §8.2 route templates are so marked; no sizing value, canonical_claim text, or route may be filed until the gate has recovered and recorded the source as §9.5, §5.3.2, and §8.2 require, and this specification has been re-gated. The eligibility checks (d)–(f) (§3.1.2) are likewise not invented: their exact gap is stated in §3.1.2, and no eligibility decision under (d)–(f) may be filed until they are recovered verbatim and this specification is re-gated.
    
    ## REVISION LOG — v3 (THIS REVISION)
    
    | Change | Section in v3 | Change adopted |
    |---|---|---|
    | 2-B | §3.1.2, §18.3 | The exact (d)–(f) checks are stated in the spec text in §3.1.2 as far as the supplied sources permit: (a)–(c) and the starting candidate set are unchanged from v2; for (d)–(f) the spec now states in its own text the exact gap — the v1 (d)–(f) text was not supplied among this job's chunks and is not recoverable from the supplied Batch 1b sources — and states the filing stop that follows. No (d)–(f) check is invented, paraphrased, or treated as decided by the v2 deferral. |
    | 2-E, 5-B | §9.5, §18.3 | The Batch 1b sizing method is recorded verbatim in §9.5, recovered from the supplied Batch 1b sources (gate file gate-a §§2 and 6; design extracts ex-e, 02C notes_for_gemini; §9.1.3 precedents): container totals 01C 5.75h, 01D 5.75h, 01E 2.0h S, 02C 5.5h, total 19.0h; 02C one shared 5.5h sequential battery; ROOM 0.75h and DISPATCH 1.00h as shares within 02C's 5.5h. The exact gap is stated in §9.5(e): no per-member computation (except those two 02C shares), no per-battery computation, no per-container aggregation formula, and no split re-derivation computation are determined by the supplied sources. No sizing may be filed until that gap is closed and this specification is re-gated. |
    | 4-C | §2.3.1, §2.3.3 | The remaining Part A §2 mandatory fields are added to §2.3.1 and are carried on the container itself: recreation_batch, record_disposition, duplicate_of, supersedes, created_at, schema_version, affected_agents, component, task_type, problem_statement, scope_in, scope_out (the scope_in/out fields), implementation_approach, rollback_plan. §2.3.3 now states this per-field disposition itself: no Part A §2 mandatory field named in the re-gate is carried only by mapping to a parent or board record, and any other Part A §2 mandatory field found not carried is a filing stop. |
    
    No other change in substance is made from v2 in this revision. Every other section below is v2 as received, except for the v3 header above, this v3 revision log, and the four fixes listed above.
    
    ## REVISION LOG — ALL 39 REQUIRED CHANGES (v2)
    
    | Change | Section in v2 | Change adopted |
    |---|---|---|
    | 1-A | §1.2.1, §8.1 | target_host bound to the standard's strict enum and to the container live_proof_route; target_service bound to that route. |
    | 1-B | §1.2.1 | probe_id wording fixed; frozen_at (UTC, ISO 8601) and frozen_by (lane + individual/chat) specified. |
    | 1-C | §1.3.4 | Pre-probe re-read of resolved_path and sha256; mismatch voids the header. |
    | 1-D | §4.4.1 | Receipt must contain claim_id, live_host_command, resolved_path, sha256, frozen_at, and frozen_by. |
    | 1-E | §1.2.2 | sha256 defined per target kind; substitute frozen evidence stated for non-file targets; URL string, remembered hash, or estimated value is never a sha256. |
    | 1-F | §1.6, §2.3.1, §6.3, §7.2 | One verifier standard everywhere: a verifier who is neither the task author nor the task owner. |
    | 2-A | §2.2.2, §2.2.3, §11 | One container-letter rule only: lowest unused letter in alphabetical sequence. |
    | 2-B | §3.1 | Operational eligibility tests for §3.1.1(a)–(f); "successor parent" defined; starting candidate set stated. |
    | 2-C | §3.3 | Fifth surface only as gate-named and gate-defined; deterministic primary-leg rule for multi-surface members. |
    | 2-D | §3.4.3–§3.4.4 | One rule for a 1-member remainder: held over to the next batch; §3.4.4 governs. |
    | 2-E | §9.5 | Sizing method: gate-recorded method; no sizing filed until the gate records the method. |
    | 2-F | §7.2.2, §10.1, §10.2 | No-CI-waiver sentence repeated once per live-test member; per-member listing rules for supersedes and CLOSE_SUPERSEDED. |
    | 2-G | §3.6.3, §2.4.1, §14.2.2 | Citations give record ID + field name + line range and are re-verified at filing; recovery plan and checked-and-not-used file identified by rule. |
    | 3-A | §0.3.1, §14.3.3, §17.1 | Two-part invariant checks: before-reading must equal 26 (production-verified must equal 6), and after-reading must equal before-reading. |
    | 3-B | §0.3.2, §14.1.1 | Counting rule defined; single uninterrupted filing window; re-reads immediately before step 4 and immediately after step 9. |
    | 3-C | §14.1.1 step 9, §14.1.2 | Step-9 count mismatch is a filing failure triggering §16.1.2 restore and §16.3.1 rollback. |
    | 4-A | §7.2.1 | "non_author_verdict" corrected to "independent_verdict". |
    | 4-B | §2.3.1, §5.2.1 | legacy_source_ids added to the container field list, with source_record_url and source_board_state. |
    | 4-C | §2.3.1, §2.3.3 | Missing standard fields added to §2.3.1; mapping clause for any standard mandatory field not carried on the container. |
    | 4-D | §2.3.1, §8.1.1 | notes_for_gemini fixed to one location: the container level only. |
    | 4-E | §5.3.2 | Voice canonical_claim: exact parent record and field cited for verbatim copying; text marked TO_BE_RESOLVED_AT_FILING until copied. |
    | 4-F | §3.6.3 | TO_BE_CITED limited: only where text is not separately readable, verified at filing, and pasted into the filing record; no member filed on a citation alone. |
    | 4-G | §13.8 | Filing-gate check for Claim Header readiness and proof routes added. |
    | 5-A | §9.3 | S/M/L/XL bands reproduced; size_band required per container; gate (§13.3) verifies band as well as cap. |
    | 5-B | §9.5 | Sizing method to be stated/recorded as in 2-E before filing. |
    | 5-C | §9.4 | Hours re-derived on split, including for a shared battery; disposition for a single leg over 6h stated. |
    | 5-D | §3.4.5, §9.6 | Remainder hours recorded and floor-checked at 2h; disposition for sub-2h remainders stated. |
    | 5-E | §3.8 | Governing batch record cap named (v1.1 amendment 4: 25–30 lane-homogeneous records); stop/split rule if the pool exceeds it. |
    | 6-A | §15.1, §15.4 | Confirmation-gate actor, verdict form, record location, and exact field-by-field transition stated. |
    | 6-B | §15.3 | One probe sequence stated: recovery → freeze → probe while HELD → gate → transition. |
    | 6-C | §15.1.2 | Four checks added: Claim Header ordering, partial-scope, standalone observation, invariant re-check. |
    | 6-D | §15.5 | Recovery-contradicts-assertion disposition stated. |
    | 6-E | §15.6 | Post-gate re-gate rule stated. |
    | 7-A | §3.1.1(g), §5.3.1, §8.1.3 | Host precondition added; blanket FRIDAY-Server assertion removed. |
    | 7-B | §8.2.2 | 12-exchange fixture marked TO_BE_RESOLVED_AT_FILING, to be recovered verbatim from the parent record or cited to its Batch 1b source. |
    | 7-C | §6.2.2 | VOI-007 CI form confirmed per member at the confirmation gate; where it does not fit, the member's CI treatment is a blocked_source item. |
    | 7-D | §12.1.2, §13.6.1, §15.2.3 | Owner-waiver rule stated: recorded identity, date, member, exact sub-leg, filed before the confirmation gate; unrecorded waiver has no effect. |
    | 7-E | §3.3, §5.1, §2.4.1, §14.2.2, §8.2 | Filer-chosen values fixed by stated rule or gate naming; §8.2 route templates cite source record and field. |
    | 7-F | §3.7.2 | CLOSE_SUPERSEDED disposition probe run under a frozen Claim Header under §1. |
    
    ---
    
    ## §0. PREAMBLE, POSTURE, AND INVARIANTS
    
    ### §0.1 Scope
    This specification designs the next re-partition batch after Batch 1b, following the Batch 1b pattern and TASK-STANDARD-v1.1 (Parts A–D plus the five v1.1 amendments). It is a design and filing specification only. It certifies nothing. No member of this batch is VERIFIED by this specification.
    
    ### §0.2 Filing posture
    §0.2.1 Every container in this batch is filed as HELD / BLOCKED_SOURCE.
    §0.2.2 Every container is filed with `claimable: false`.
    §0.2.3 Every container is strictly NOT READY_FOR_POOL.
    §0.2.4 No container in this batch unblocks except through the §15 confirmation gate, after every item in its blocked_source register is recovered verbatim under §1.4 and the gate passes under §15.1.
    §0.2.5 `no_auto_inherit_verified: true` on every container. No member inherits VERIFIED from a parent, a sibling, a shared battery, or a shared canonical_claim.
    
    ### §0.3 Invariants
    #### §0.3.1 Whole-file claimable count — two separate checks [REVISED — 3-A]
    (i) The before-filing reading must equal 26. If it does not, stop, record the reading, and escalate; do not file on the ground that filing would leave it unchanged. A before-reading other than 26 is not cured by neutrality.
    (ii) The after-filing reading must equal the before-filing reading. If filing would change the count, stop. Do not file.
    Both checks are required. Neither check substitutes for the other.
    #### §0.3.2 Counting rule and filing window [REVISED — 3-B]
    "Whole-file claimable count" means: the number of records in the whole `UNIVERSAL_TASKS.yaml` file with `claimable: true`. That is the one counting rule. Records in READY_POOL are not counted unless they also have `claimable: true`; no other record is counted. Two filers applying this rule to the same file produce the same count.
    This batch is filed in a single uninterrupted filing window during which no other filing on `UNIVERSAL_TASKS.yaml` is in progress. The claimable count is re-read immediately before step 4 of §14.1.1 and immediately after step 9 of §14.1.1. If either re-read differs from the recorded before-reading for any reason other than this filing's own (neutral) effect, stop and roll back under §16. The same single-writer rule applies to the production-verified count.
    #### §0.3.3 Production-verified count
    The production-verified count is 6 at the Batch 1b baseline. The two-part form of §0.3.1 applies to it in §14.3.3: the before-filing reading must equal 6, and the after-filing reading must equal the before-filing reading.
    #### §0.3.4 No bound or threshold in this specification is invented
    No bound, threshold, count, or sizing value in this specification is invented. A value stated in this specification is either (a) stated in TASK-STANDARD-v1.1, (b) stated in the Batch 1b record cited for it, or (c) marked TO_BE_RESOLVED_AT_FILING with the stated identification rule in this specification.
    
    ### §0.4 How to read TO_BE_RESOLVED_AT_FILING
    A value marked TO_BE_RESOLVED_AT_FILING is not a value. It is a placeholder for a value to be resolved at filing, by the rule stated beside it, from the live board or from `UNIVERSAL_TASKS.yaml` at filing. A filer must not estimate it, remember it, copy it from a stale record, or invent it to match an expected value.
    
    ---
    
    ## §1. CLAIM HEADER
    
    ### §1.1 One claim-time resolution
    §1.1.1 One claim-time resolution binds to ONE deterministic live-host command.
    §1.1.2 The resolved path and sha256 are frozen into a Claim Header BEFORE the behavioural probe.
    §1.1.3 A probe run without a frozen header is not evidence, is discarded, and is re-run.
    §1.1.4 One resolution means one command, no splitting, no mid-probe re-resolution, no equivalent-looking substitute, and any change voids the header and restarts the probe.
    
    ### §1.2 The Claim Header
    #### §1.2.1 Fields [REVISED — 1-A, 1-B]
    A Claim Header contains:
    - `claim_id`: the identifier of the claim.
    - `live_host_command`: the one deterministic live-host command.
    - `resolved_path`: the resolved path of the target on the live host.
    - `sha256`: the SHA-256 defined by §1.2.2.
    - `target_host`: the live host the command runs on. `target_host` must be one of the standard's strict target_host enum values — Oracle Server 1 | Oracle Server 2 | FRIDAY-Server | Stratex-Server | VyralX-Server | IntelX-Server | GitHub-CI — and must equal the target_host of the member's container live_proof_route (§8.1). A header naming any other host, including a sleeping copy, is not frozen. Tasks pointing at sleeping copies auto-reject under the standard (v1.1 amendment 2).
    - `target_service`: the live service the command probes. `target_service` must equal the target_service of that route (§8.1). A header naming any other service is not frozen.
    - `probe_id`: the identifier of the probe, battery, or suite run the header belongs to, assigned before freezing where the run is pre-registered; where a probe_id cannot be assigned before freezing, the header records probe_id as unassigned at freeze time and the receipt records the probe_id when the run is assigned; in all cases the header is frozen before the probe identified by probe_id is executed, not after.
    - `frozen_at`: the UTC timestamp at which the header was frozen, in ISO 8601 form.
    - `frozen_by`: the identity that froze the header, stated as lane plus the individual or chat that performed the freeze.
    #### §1.2.2 What sha256 is computed over [REVISED — 1-E]
    The sha256 is computed over the resolved target, per target kind, as follows:
    - File target: the SHA-256 of the file bytes at the resolved_path.
    - Asset or fixture target: the SHA-256 of the asset or fixture bytes at the resolved_path (§4.2.3).
    - Live service, endpoint, or page target (including a production website and a LiveKit room, §8.2), where there is no file to hash: there is no sha256 of a file. The substitute frozen evidence that binds the resolution is the fully resolved endpoint or URL together with the record that identifies it (the live_proof_route entry for that member, including its target_host, target_service, and the resolved endpoint or URL as recorded at freeze time). The header records that substitute evidence in place of a file hash and states its kind. A URL string, a remembered hash, or an estimated value must never be treated as a sha256, and must never be entered in the sha256 field.
    - Any other target kind: the spec states the computation in the member's live_proof_route at filing; if no computation is stated, the target is a blocked_source item under §1.4 until the computation is recovered verbatim.
    #### §1.2.3 Forbidden sources
    Do not copy a path or sha from a stale record, estimate from a historical observation, or invent to match an expected value.
    
    ### §1.3 Freezing order
    §1.3.1 The freezing order is fixed and non-reorderable:
    1. Resolve the claim-time command on the live host.
    2. Resolve the path.
    3. Compute the sha256 under §1.2.2 (or record the substitute frozen evidence for a non-file target).
    4. Record target_host and target_service under §1.2.1.
    5. Freeze the Claim Header, recording frozen_at and frozen_by.
    6. Run the probe.
    §1.3.2 No step may be reordered. No step may be skipped.
    §1.3.3 A header frozen after the probe is not a frozen header.
    #### §1.3.4 Pre-probe re-read [REVISED — 1-C]
    Immediately before the probe runs, the verifier re-reads the resolved_path and sha256 from the live host and confirms they match the frozen Claim Header; the re-read and its result are recorded in the probe receipt. On any mismatch the header is void and §1.1.4 applies — a new header is frozen and the probe restarts from the beginning. A deploy or a symlink change between step 5 and step 6 of §1.3.1 is therefore caught before the probe, not after it.
    
    ### §1.4 Blocked_source recovery
    §1.4.1 Blocked_source items must be recovered verbatim before execution. Do not invent, estimate, or approximate a blocked_source item from memory.
    §1.4.2 Recovery is verbatim recovery from the parent record or the live host, recorded in the filing record. A recovered item that contradicts a member assertion or the container's canonical_claim is handled under §15.5, not by adjusting the assertion.
    
    ### §1.5 Prohibitions
    Substitution, after-the-fact justification, and batch-level roll-up verdicts are forbidden. No canonical_claim promises a PASS (§5.3.4).
    
    ### §1.6 Verifier [REVISED — 1-F]
    Wherever this specification states the verifier condition, it states: a verifier who is neither the task author nor the task owner. The phrases "non-author verifier" and "a verifier != the task owner" are not used as separate conditions anywhere in this specification. §2.3.1 carries the author and owner fields that make that check possible.
    
    ---
    
    ## §2. CONTAINER SHAPE AND NAMING
    
    ### §2.1 Batch 1b pattern
    Containers in this batch follow the Batch 1b container pattern: repartition_provenance (§2.4), blocked_source register (§2.6), shared canonical_claim (§5.3), the shared three-AC shape (§6), live_proof_route (§8.1), member_assertions verbatim (§3.6), exactly the five evidence_keys in order (§7.1), and `no_auto_inherit_verified: true` (§7.3).
    
    ### §2.2 Container letters and designations
    §2.2.1 A container ID is TO_BE_RESOLVED_AT_FILING, determined by the rules in this section from the live board at filing. No container ID is stated in this specification.
    §2.2.2 Container-letter rule [REVISED — 2-A]: List every re-partition letter already used for that parent, in ascending order, and take the lowest unused letter in alphabetical sequence. That is the one rule. The formulation "the next letter after the last letter used" is deleted and must not be applied. If letters A and C are used, the next container is B, not D. If a letter is already in use on the live board, the filer takes the next unused letter after it in the same lowest-unused-letter sense; a letter is never reused (§2.2.2, continued: reusing a letter is forbidden, and a filer must not assume a letter is free).
    §2.2.3 Design-file and gate-file designations [REVISED — 2-A]: The same single rule governs the design-file and gate-file designations in §2.2.3 and §11: list every batch designation already used, in ascending order, and take the lowest unused batch designation in sequence. "Next unused batch designation" has no other meaning in this specification.
    
    ### §2.3 Exact container structure
    #### §2.3.1 Field list [REVISED — 4-B, 4-C, 4-D, 1-F; v3 — 4-C completed]
    Every container carries exactly the following top-level fields, in this order, and no other top-level field except as §2.3.3 provides:
    `task_id`, `title`, `task_class`, `lane`, `priority`, `author`, `owner`, `worker_queue`, `assigned_worker`, `dependencies`, `dependency_status`, `design_status`, `claimable`, `ready_for_pool`, `scoreboard_tier`, `estimated_worker_hours`, `size_band`, `sizing_rationale`, `repartition_provenance`, `legacy_source_ids`, `source_record_url`, `source_board_state`, `member_assertions`, `canonical_claim`, `acceptance_criteria`, `live_proof_route`, `evidence_keys`, `evidence_contract`, `no_auto_inherit_verified`, `blocked_source`, `repartition_gate`, `notes_for_gemini`, `recreation_batch`, `record_disposition`, `duplicate_of`, `supersedes`, `created_at`, `schema_version`, `affected_agents`, `component`, `task_type`, `problem_statement`, `scope_in`, `scope_out`, `implementation_approach`, `rollback_plan`.
    - `legacy_source_ids`: the list of legacy source record IDs for the container's members, as required by §5.2.1. `source_record_url` and `source_board_state` record where each source record was read from and the board state at reading.
    - `author` and `owner` are the fields that make the §1.6 verifier check possible: a verifier must be neither the author nor the owner recorded here.
    - `estimated_worker_hours`, `size_band`, and `sizing_rationale` record sizing per §9. `scoreboard_tier` is required on every ACTIVE_RECREATE under v1.1 amendment 5. `task_class` is as defined by v1.1 amendment 1. `lane`, `priority`, `worker_queue`, `assigned_worker`, `dependencies`, and `dependency_status` are mandatory under Part A §2 of the standard.
    - `notes_for_gemini` appears at the container level only (see §2.3.4). It does not appear as a field of live_proof_route.
    - `recreation_batch`, `record_disposition`, `duplicate_of`, `supersedes`, `created_at`, `schema_version`, `affected_agents`, `component`, `task_type`, `problem_statement`, `scope_in`, `scope_out`, `implementation_approach`, and `rollback_plan` are the remaining Part A §2 mandatory fields added in v3 (change 4-C); they are carried on the container itself under §2.3.3, and no mapping to another record is needed for them. `scope_in` and `scope_out` are the two fields named as scope_in/out in the re-gate.
    §2.3.2 No container may add a top-level field, rename a field, or drop a required field, except as §2.3.3 provides.
    #### §2.3.3 Mapping clause [REVISED — 4-C, v3]
    Every Part A §2 mandatory field is now carried on the container itself. The fields listed in §2.3.1 include, in addition to the v2 fields, `recreation_batch`, `record_disposition`, `duplicate_of`, `supersedes`, `created_at`, `schema_version`, `affected_agents`, `component`, `task_type`, `problem_statement`, `scope_in`, `scope_out` (the scope_in/out fields), `implementation_approach`, and `rollback_plan`. No Part A §2 mandatory field named in the v1 gate verdict is carried only by a mapping to a parent record or board record; the per-field disposition for each of those fields is that it is carried on the container, as listed above. If, at filing, any other Part A §2 mandatory field is found not to be carried on the container, the disposition is a filing stop: the field is not carried by an unrecorded mapping, the filer does not choose a substitute location, and no container is filed until the field is carried or the standard is satisfied by a recorded mapping in repartition_provenance. A container filed exactly per §2.3 must therefore still satisfy Part A §2 of the standard, either by carrying the field or by the recorded mapping. Exact compliance with §2.3 and exact compliance with the standard must both be achievable; a conflict between them is a filing stop, not a choice by the filer.
    #### §2.3.4 notes_for_gemini [REVISED — 4-D]
    `notes_for_gemini` has one location: the container level, listed in §2.3.1. The §8.3 gate conditions live inside the proof route; they are not a second notes_for_gemini field, and §8.1.1 does not list notes_for_gemini as a field of live_proof_route.
    
    ### §2.4 Repartition provenance
    §2.4.1 `repartition_per` names the design file and the recovery plan it applies under. The recovery plan is identified by the following rule [REVISED — 2-G, 7-E]: the recovery plan is the recovery plan recorded for the Batch 1b re-partition programme in the Batch 1b gate file `reviews/gemini1-batch1b-repartition-gate-2026-12-04.md`, as identified by its title and date at filing; if that gate file names no recovery plan, the recovery plan is TO_BE_RESOLVED_AT_FILING, to be identified by the gate at filing by its file path and title, recorded in repartition_provenance, and no container is filed until it is so identified. The filer must not choose a recovery plan.
    §2.4.2 repartition_provenance carries the required fields: parent record IDs, Batch 1b precedent containers, design file, gate file, and the recovery plan identified under §2.4.1.
    
    ### §2.5 Repartition gate (filing gate)
    `repartition_gate` is the filing gate, with verdict READY TO FILE AS HELD / BLOCKED_SOURCE and `ready_for_pool: false`. It is not the §15 confirmation gate.
    
    ### §2.6 Blocked_source register
    §2.6.1 The blocked_source register is the only home for unrecovered items.
    §2.6.2 An item must name its member and must require verbatim recovery, not state a value. A blocked_source item that states a value instead of requiring verbatim recovery is invalid.
    §2.6.3 No container unblocks while any blocked_source item remains unrecovered (§15.1.1).
    
    ---
    
    ## §3. ELIGIBILITY, POOL, PARTITIONING, AND DISPOSITIONS
    
    ### §3.1 Eligibility — operational tests [REVISED — 2-B, 7-A; v3 — 2-B completed]
    §3.1.1 Starting candidate set: the eligibility conditions (a)–(f) below are applied to all legacy VERIFIED records on the live board. That is the starting candidate set. No other starting set is used.
    §3.1.2 For each condition, the exact live-board / YAML check that decides it is:
    - (a) "Live fix requires fresh live re-certification under the Batch 1b programme": the record's live fix is recorded as self-verified in the parent record, and the record has no completed gated re-certification as defined in (c) below. Both parts must hold. "Requires" has no other test.
    - (b) "Member of a successor parent created by a Batch 1b filing": "successor parent" means a child record created by a Batch 1b filing, identified by its repartition_provenance naming a Batch 1b container as its creating filing. The check is: the record's repartition_provenance names a Batch 1b container (01C, 01D, 01E, or 02C) as the filing that created it.
    - (c) "Already VERIFIED independently by a completed, gated re-certification" (excluded): a completed gated re-certification is present only where the record carries a repartition_gate verdict of READY TO FILE AS HELD / BLOCKED_SOURCE or a §15 confirmation-gate pass recorded under §15.4, together with a completed independent_verdict evidence key (§7.1). Absence of any of those fields means the record is not excluded by (c).
    - (d)–(f): [REVISED — 2-B, v3] The exact (d)–(f) checks are NOT stated in specification v2, and they are NOT recoverable from the Batch 1b sources supplied for specification v3 (the Batch 1b design extracts ex-a–ex-e and the Batch 1b re-partition gate file gate-a, 2026-12-04), which contain no eligibility (d)–(f) definitions. The v1 text in which (d)–(f) were stated was not supplied among the chunks for this revision. This specification therefore does not invent (d)–(f), does not paraphrase them, and does not treat the v2 deferral — "as stated in v1, each decided by the live-board / YAML field named for it in the filing record at filing" — as a check. The exact gap is: the (d), (e) and (f) checks, and the live-board / YAML field named for each, are UNKNOWN in this specification until the exact v1 (d)–(f) text is recovered verbatim and this specification is re-gated. Until then, no record may be included or excluded on the basis of (d), (e) or (f), and no eligibility decision under (d)–(f) may be filed; a record whose eligibility turns on (d), (e) or (f) is a filing stop, recorded as such in the filing record. For any record excluded under (a), (b) or (c), the filing record states which condition it fails, and the condition is one of (a)–(c) as tested above.
    §3.1.1(g) Host precondition [REVISED — 7-A]: A member whose live host is not FRIDAY-Server is either excluded under §3.7 with its reason named, or is assigned a route on its own host by a stated rule — and the specification states which: it is excluded under §3.7 with the reason "live host is not FRIDAY-Server; route on own host not assigned in this batch", unless the gate names, for that member, a route on its own host under §8.1 and records it in the gate file. The FRIDAY-Server assumption is a checked precondition at filing, not a blanket assertion in §§5.3.1 and 8.1.3.
    §3.1.3 No member is eligible on the basis of a host, SHA, route, or sizing value assumed in this specification.
    
    ### §3.2 Ordering
    Members are ordered lexicographically by legacy_id (§3.2, v1). The sum-of-counts and distinct-ID checks are required (§3.5.2): the sum of container member counts equals the eligible pool count, and every member ID is distinct across containers (zero overlap).
    
    ### §3.3 Proof surfaces [REVISED — 2-C, 7-E]
    §3.3.1 The proof surfaces are:
    (1)–(4) as stated in v1 (the four surfaces that execute the eligible pool's members).
    (5) Any further proof surface: a fifth surface may be used only if the gate names it, states why surfaces 1–4 cannot execute those members, and fixes its one-sentence definition in the gate file; the filer must not name a new surface unilaterally. A surface name and boundary chosen by the filer in one sentence is not deterministic and is forbidden.
    §3.3.2 Multi-surface members: the primary leg is the leg whose observable result is the member assertion's measurable_assertion. If two legs each carry a measurable assertion, the member is not assigned by judgment but is recorded as partial-scope under §12.1 (or split, if the gate so directs), with the secondary leg as a blocked_source item or partial_scope_note, never silently dropped. "Primary" has no other meaning in this specification.
    
    ### §3.4 Partitioning
    §3.4.1 Maximum 6 members per container; minimum 5 members per container, subject to §3.4.3–§3.4.5.
    §3.4.2 Containers are formed by proof surface, in lexicographical legacy_id order within each surface.
    §3.4.3 Remainder rule: the final container for a surface may hold fewer than 5 members.
    §3.4.4 Singleton rule [REVISED — 2-D]: A singleton container for any other reason is a floor violation, and a 1-member container is permitted only when that member shares no proof surface with any other eligible member and its proof is a distinct standalone probe. §3.4.4 governs a 1-member remainder: a 1-member remainder for a shared surface is NOT filed as a remainder container. It is held over to the next batch, and is recorded as held over in the filing record, unless the gate directs in the gate file that it be merged with another container for that surface, in which case the gate's direction and the resulting container are recorded. §3.4.3 does not govern the 1-member case. The two sections cannot both permit a 1-member shared-surface remainder, and they do not: §3.4.4 governs.
    §3.4.5 Remainder hours [REVISED — 5-D]: A remainder container's hours are recorded and checked against the 2h floor under §9.6. See §9.6 for the disposition of a sub-2h remainder.
    
    ### §3.5 Counts
    §3.5.1 Membership count, member IDs, and container count are TO_BE_RESOLVED_AT_FILING, determined from the live board at filing by §§3.1–3.4.
    §3.5.2 Sum-of-counts and distinct-ID checks: see §3.2.
    
    ### §3.6 Member assertions — verbatim
    §3.6.1 Each member's assertion is copied verbatim from its parent record as filed, under its legacy_id, in the container's member_assertions list.
    §3.6.2 Do not paraphrase, strengthen, or update an assertion to a live-host value at filing.
    #### §3.6.3 TO_BE_CITED [REVISED — 2-G, 4-F]
    A TO_BE_CITED citation must give the record ID and field name in addition to the line range, and must be re-verified against the live YAML at filing. Line ranges shift on any YAML edit; a line range alone is not a stable citation.
    TO_BE_CITED is permitted only where the text is not separately readable, the citation is verified at filing, and the cited text is pasted into the filing record. A container must not be filed with a member whose assertion exists in the container only as a citation. The Batch 1b precedent (a canonical_claim tail) does not extend to "any such text in this batch" as a general escape hatch.
    
    ### §3.7 Exclusions and dispositions
    §3.7.1 For any record excluded, the filing record states which condition in §3.1 it fails.
    #### §3.7.2 CLOSE_SUPERSEDED [REVISED — 7-F]
    A record is dispositioned CLOSE_SUPERSEDED where the current production build no longer exhibits the claimed behaviour at all. The probe evidence that supports the CLOSE_SUPERSEDED disposition must be filed with the disposition. The disposition probe is run under a frozen Claim Header under §1, and its receipt is filed with the disposition; a disposition supported only by a probe run without a frozen header is not a valid disposition.
    
    ### §3.8 Batch record cap [REVISED — 5-E]
    The governing batch record cap for this batch is v1.1 amendment 4: 25–30 lane-homogeneous records. Part B §8 of the standard caps batches at 25–40 records; for this programme the v1.1 amendment 4 figure governs, because it is the later amendment and the lane-homogeneous figure. The governing cap is recorded here as 25–30 lane-homogeneous records. If the eligible pool exceeds it, filing stops and the batch is split into successive batches (or the excess is held), rather than filing an over-cap batch. The split and the held excess are recorded in the filing record.
    
    ---
    
    ## §4. RECEIPTS AND EVIDENCE RECORDING
    
    ### §4.1 Host JSON receipt
    The host JSON receipt records, per member, the probe evidence for that member.
    ### §4.2 Resolution evidence
    §4.2.3 Where a resolution is a file, an asset, or a fixture, the sha256 is the SHA-256 of that file, asset, or fixture (§1.2.2).
    ### §4.3 (v1, unchanged)
    ### §4.4 Receipt contents
    #### §4.4.1 [REVISED — 1-D]
    The host JSON receipt must contain, for each member, the member's frozen Claim Header reference — claim_id, live_host_command, resolved_path, sha256, frozen_at, and frozen_by.
    #### §4.4.2
    A receipt entry lacking frozen_at is missing evidence, as §4.4.2 already provides for a missing header reference. A receipt entry lacking frozen_by is likewise missing evidence. A receipt that cannot establish from its own contents that freezing preceded the probe cannot support a §15 confirmation gate.
    
    ---
    
    ## §5. TITLES AND CANONICAL CLAIMS
    
    ### §5.1 Container titles [REVISED — 7-E, 2-F]
    Container titles are determined by a stated rule, not by the filer's wording. The title form is: `[Batch designation] [domain] — [proof surface] re-certification`, where [domain] is the parent domain as recorded on the parent record, and [proof surface] is the proof surface name as fixed in §3.3 (or, for a fifth surface, as fixed in the gate file under §3.3.1(5)). No other wording is used. [domain] and [proof surface] are filled from the live board at filing by that rule.
    ### §5.2 Original claim
    §5.2.1 `original_claim` is: "'[N] of the [total] legacy VERIFIED records (see legacy_source_ids) whose live fixes were self-verified in the [era] era.'" The field `legacy_source_ids` it points at is carried in §2.3.1, with `source_record_url` and `source_board_state`.
    ### §5.3 Shared canonical_claim
    §5.3.1 A shared-surface container's canonical_claim runs against the live FRIDAY on FRIDAY-Server only where the §3.1.1(g) host precondition is met for every member of that container. The FRIDAY-Server statement in this section is a checked precondition, not a blanket assertion: if any member's live host is not FRIDAY-Server, §3.1.1(g) applies to that member.
    §5.3.2 Voice container canonical_claim [REVISED — 4-E]: A voice-battery container's canonical_claim follows the Batch 1b 02C form, naming the voice acceptance battery and the live FRIDAY voice line on FRIDAY-Server. The template is reproduced here by exact citation, not by paraphrase: it is copied verbatim from the parent record `TASK-VOI-CERT-B1B-02C`, field `canonical_claim`, in `UNIVERSAL_TASKS.yaml` lines 5386–5551 (the 02C canonical_claim tail as cited in §3.6.3), as filed for Batch 1b. The exact text for this batch is TO_BE_RESOLVED_AT_FILING, to be copied verbatim from that record and field at filing, with the voice acceptance battery and the live FRIDAY voice line as named in that record, and pasted into the filing record. No voice canonical_claim text is invented in this specification. A container's canonical_claim must be determined by this specification, not by a line-range citation to another batch's record without the verbatim copy.
    §5.3.3 (v1, unchanged)
    §5.3.4 No canonical_claim promises a PASS.
    
    ---
    
    ## §6. ACCEPTANCE CRITERIA — THE SHARED THREE-AC SHAPE
    
    §6.1 The shared three-AC shape is: AC-01 fresh execution; AC-02 CI backfill; AC-03 independent verdicts, with FAIL members split into their own named fix tasks.
    ### §6.2 AC-02 CI backfill
    #### §6.2.1 (v1, unchanged)
    #### §6.2.2 VOI-007 form [REVISED — 7-C]
    "For a live-test record with no code change, use the deployed implementation's merged SHA and run its relevant test suite against that SHA, in the Batch 1b VOI-007 form." VOI-007 is one member's treatment. Per-member confirmation is required at the confirmation gate that the VOI-007 form fits that member (same implementation, same relevant suite, same merged SHA basis), recorded per member. Where it does not fit, the member's CI treatment is a blocked_source item until recovered, as §6.2.2 already provides for a standalone ruling text.
    ### §6.3 AC-03 independent verdicts
    §6.3.1, §6.3.3: The independent verdict must be given by a verifier who is neither the task author nor the task owner (§1.6). [REVISED — 1-F, 4-A]
    
    ### §6.4 (v1, unchanged)
    
    ---
    
    ## §7. EVIDENCE CONTRACT
    
    ### §7.1 Evidence keys
    Exactly the five evidence_keys, in order: merged_commit_sha, ci_run_url, deploy_proof, live_behavioral_probe, independent_verdict.
    ### §7.2 Evidence contract
    #### §7.2.1 [REVISED — 4-A, 1-F]
    Production verification requires all 5 evidence_keys; the independent_verdict key must be satisfied by a verifier who is neither the task author nor the task owner. There is no evidence key named non_author_verdict.
    #### §7.2.2 No-CI-waiver sentence [REVISED — 2-F]
    The no-CI-waiver sentence is: "for [live-test member ID] use the deployed [implementation] merged SHA…" The sentence is repeated once per live-test member, each with that member's ID and implementation. If a container has more than one live-test member, the sentence is repeated for each of them; no member is covered by another member's sentence, and no member is left unnamed.
    ### §7.3 no_auto_inherit_verified
    `no_auto_inherit_verified: true` on every container.
    
    ---
    
    ## §8. PROOF ROUTES
    
    ### §8.1 live_proof_route
    §8.1.1 live_proof_route carries the full field set as in v1, except that notes_for_gemini is not a field of live_proof_route (§2.3.4).
    §8.1.2 (v1, unchanged)
    #### §8.1.3 Host [REVISED — 7-A, 1-A]
    `target_host` and `target_service` are determined per member by §1.2.1 and the member's live_proof_route, subject to the §3.1.1(g) host precondition. There is no blanket rule that target_host and target_service are FRIDAY-Server for every container in this batch, and no blanket rule that a standalone production-site probe keeps target_host and target_service as FRIDAY-Server while target_service names the FRIDAY production website (console). A route on a member's own host is assigned only under §3.1.1(g) and §1.2.1, and is recorded per member.
    ### §8.2 Proof route templates [REVISED — 7-E]
    §8.2.1–§8.2.4 The proof routes are given as templates copied from the Batch 1b record, not reproduced from memory. Source record and field for each template:
    - §8.2.1 (01C form): copied from `TASK-FRD-CERT-B1B-01C`, field `live_proof_route`, in `UNIVERSAL_TASKS.yaml` lines 4956–5551.
    - §8.2.2 (01D form): copied from `TASK-FRD-CERT-B1B-01D`, field `live_proof_route`, in `UNIVERSAL_TASKS.yaml` lines 4956–5551.
    - §8.2.3 (02C form): copied from `TASK-VOI-CERT-B1B-02C`, field `live_proof_route`, in `UNIVERSAL_TASKS.yaml` lines 4956–5551.
    - §8.2.4 (01E form): copied from `TASK-FRD-CERT-B1B-01E`, field `live_proof_route`, in `UNIVERSAL_TASKS.yaml` lines 4956–5551.
    The exact line sub-range for each container within lines 4956–5551 is TO_BE_RESOLVED_AT_FILING, to be verified against the live YAML at filing and recorded in the filing record. The routes in §8.2 include live services, endpoints, a production website, and LiveKit rooms; for those targets §1.2.2 applies.
    #### §8.2.2 Input fixture [REVISED — 7-B]
    The input_fixture is "live FRIDAY state plus the suite's seeded test facts and a history fixture of TO_BE_RESOLVED_AT_FILING exchanges". The number 12 is not stated as the fixture size in this specification. The fixture size is TO_BE_RESOLVED_AT_FILING, to be recovered verbatim from the parent record, or stated in §8.2.2 as the Batch 1b 01D carried fixture value with a citation to the parent record and field it is carried from. As written in v1 it was an assumed numeric threshold; in v2 it is not assumed.
    
    ---
    
    ## §9. SIZING
    
    ### §9.1 Cap
    §9.1.1 The ≤6h BATCH_CERTIFY cap is a filing bar. A container whose sizing exceeds 6h must be split under §3.4 and §9.4 before filing. A container must never be filed over cap on the ground that its members share a battery.
    §9.1.2 Sizing per container is TO_BE_RESOLVED_AT_FILING, determined from the live board at filing by the sizing method in §9.5, and recorded per container in hours.
    §9.1.3 Batch 1b precedents (for sizing method only, not to be copied): 01C 5.75h, 01D 5.75h, 01E 2.0h, 02C 5.5h; total 19.0h. Under the §9.3 bands, 5.75h is M, 5.5h is M, and 2.0h is S.
    ### §9.2 Shared battery
    §9.2.1 Shared-battery hours are the container's hours, shared by its members, not multiplied by the member count.
    §9.2.2 Per-member evidence is not reduced by sharing a battery.
    ### §9.3 Size bands [REVISED — 5-A]
    The standard (Part A §4) defines: S = 2–3h, M = 3–6h, L = 6–8h, XL > 8h must split; 2–6 focused hours per task, with a 3–5h target. This specification reproduces those bands. A size_band is required per container, recorded in §2.3.1. The gate (§13.3) must verify band as well as cap: a container of 5.75h is M, a container of 2.0h is S, and a container whose band does not match its recorded hours fails the gate.
    ### §9.4 Split rule [REVISED — 5-C]
    §3.4 is a member-count rule, not an hours rule; splitting by count alone does not necessarily reduce hours for a shared battery, since each resulting container may still need the battery run. Hours are therefore re-derived when a container is split: the gate-recorded sizing method in §9.5 is re-run on each resulting container's membership, with shared-battery hours counted once per resulting container that still needs the battery run, and with per-member legs counted for the members in that container. A split is complete only when every resulting container is within the ≤6h cap and its band is verified under §9.3.
    If a single member's leg alone exceeds 6h, no count split can cure it. The disposition for that case is: the container is not filed; the leg is split if the gate so directs in the gate file, or the case is escalated to the gate / owner decision recorded in the filing record. The spec states this one disposition; the case is not left unaddressed and is not filed over cap.
    ### §9.5 Sizing method [REVISED — 2-E, 5-B, v3]
    The Batch 1b sizing method, as recovered verbatim from the Batch 1b sources supplied for this revision, is recorded in this section. It is recorded only to the extent those sources determine it; where they do not, the exact gap is stated and no value is invented.
    (a) Recovered verbatim — container totals (Batch 1b gate file, §2): "01C 5.75h, 01D 5.75h, 01E 2.0h S, 02C 5.5h; total 19.0h, all within bounds."
    (b) Recovered verbatim — 02C shared battery (Batch 1b gate file, §6): "one shared 5.5h sequential battery on FRIDAY-Server is honest".
    (c) Recovered verbatim — per-leg shares within 02C (Batch 1b design extracts, 02C live_proof_route notes_for_gemini, ex-e): "TASK-VOICE-ROOM-001 and TASK-VOICE-DISPATCH-001 additionally carry their own standalone designs in BATCH1B_DESIGNS.md §3 (4 ACs each; routes PR-VOICE-ROOM-001-LIVE-01 and PR-VOICE-DISPATCH-001-LIVE-01; batch shares 0.75h and 1.00h within the 5.5h of this child)" — that is, ROOM 0.75h and DISPATCH 1.00h as shares within 02C's 5.5h.
    (d) Recovered verbatim — container totals as precedents (§9.1.3): 01C 5.75h, 01D 5.75h, 01E 2.0h, 02C 5.5h; total 19.0h. Under the §9.3 bands, 5.75h is M, 5.5h is M, and 2.0h is S.
    (e) Exact gap — the supplied Batch 1b sources do NOT determine the full sizing method, as follows: (i) no per-member hours are stated for any member of 01C, 01D or 01E, and no per-member hours are stated for 02C members other than the ROOM 0.75h and DISPATCH 1.00h shares in (c); (ii) no per-battery computation is stated — no rule deriving a battery's hours from its legs, and no battery hours are stated for 01C, 01D or 01E; (iii) no per-container aggregation formula is stated — no rule, other than §9.2.1 (shared-battery hours counted once per container) and the 02C share note in (c), stating how member or battery hours sum to a container total; (iv) no split re-derivation computation is stated beyond §9.4 (re-run the method on each resulting container) — since the method itself is incomplete, hours on split cannot be computed from this specification. The full method — the inputs, the per-member computation, the per-battery computation, the per-container aggregation, and how hours change when a container is split (per §9.4) — therefore remains UNKNOWN in part, exactly to the extent stated in (e)(i)–(iv).
    (f) Filing bar: no container sizing may be filed on the basis of this section until the gap in (e) is closed by the gate recovering the full method verbatim from the Batch 1b record — the Batch 1b gate file `reviews/gemini1-batch1b-repartition-gate-2026-12-04.md` and the Batch 1b design extracts `reviews/batch1b-repartition-design-extracts-2026-12-05.md`, together with the Batch 1b containers as filed in `UNIVERSAL_TASKS.yaml` lines 4956–5551 — recording it in the gate file, and this specification being re-gated. Sizing is then computed by the gate from that stated method recorded in the gate file, and the gate checks the hours against it under §13.3. This specification must be re-gated once the method is recorded in full.
    ### §9.6 Remainder floor [REVISED — 5-D]
    A remainder container's hours are recorded and checked against the 2h floor. If below 2h, the disposition is: the remainder is held for the next batch, and is recorded as held. A sub-2h container must not be filed without a gate-recorded basis in the gate file; a gate-recorded basis, where given, states why the sub-2h filing is permitted for that container and is filed with the container. Combining a sub-2h remainder with the preceding container for that surface is permitted only where the gate so directs in the gate file; it is not the default disposition.
    
    ---
    
    ## §10. SUPERSEDES AND CLOSE_SUPERSEDED LISTINGS [REVISED — 2-F]
    
    ### §10.1 Supersedes
    §10.1.1 Which sibling parents and children are named in supersedes is determined by a stated rule from the live board, not by the filer's selection: every sibling parent and every child of a parent in this batch, as recorded on the live board at filing, is named. The list is the complete list produced by that rule.
    ### §10.2 CLOSE_SUPERSEDED
    §10.2.1 Which earlier parents are CLOSE_SUPERSEDED is determined by a stated rule from the live board, not by the filer's selection: every earlier parent that is superseded by a container in this batch under §3.7.2, as recorded on the live board at filing, is named. The list is the complete list produced by that rule.
    
    ---
    
    ## §11. DESIGN-FILE AND GATE-FILE DESIGNATIONS [REVISED — 2-A]
    Design-file and gate-file designations follow §2.2.3: list every batch designation already used, in ascending order, and take the lowest unused batch designation in sequence.
    
    ---
    
    ## §12. PARTIAL SCOPE AND STANDALONE OBSERVATIONS
    
    ### §12.1 Partial scope
    §12.1.1 A partial-scope member is certified for its exercised scope only. An unexercised sub-leg is not certified.
    #### §12.1.2 Owner waiver [REVISED — 7-D]
    Full VERIFIED for a partial-scope member stays blocked until the sub-leg resolves or the owner explicitly waives it. An owner waiver must be recorded in the filing record with the owner's identity, the date, the member, and the exact sub-leg waived, and must be filed before the confirmation gate. An unrecorded waiver has no effect, and a waiver never converts an unexercised sub-leg into a passed one — it only permits the partial-scope certification already described in §12.1 to stand as the member's certification scope. The waiver is limited to the named sub-leg.
    ### §12.2 Standalone observations
    Standalone observation registrations under §12.2 are recorded per member in the filing record and are verified at the confirmation gate under §15.1.2(iii).
    
    ---
    
    ## §13. FILING GATE (REPARTITION GATE)
    
    §13.1–§13.7 adapt the Batch 1b gate sections (§§1–7: partition, sizing, lineage, separation, partial-scope, shared-battery, filing timing), as in v1.
    ### §13.3 Sizing gate
    The gate verifies every container is within the ≤6h BATCH_CERTIFY cap, the per-container hours are recorded, the batch total is the sum of the containers, and the size_band per container matches its recorded hours under §9.3. [REVISED — 5-A]
    ### §13.6 Owner waiver
    §13.6.1 repeats the waiver rule in §12.1.2: a waiver is effective only as recorded there, before the confirmation gate.
    ### §13.8 Claim Header and proof-route gate check [REVISED — 4-G]
    Before the verdict READY TO FILE AS HELD / BLOCKED_SOURCE is given, the gate checks that each container's proof route is Claim-Header-ready: no command, path, or SHA is pre-named in the design, and no route presupposes a frozen header. A route that pre-names a command, path, or SHA, or that presupposes a frozen header, fails this check and the container is not gated ready.
    
    ---
    
    ## §14. FILING PROCEDURE
    
    ### §14.1 Filing steps
    §14.1.1 Steps 1–9 as in v1, with the following revisions:
    - Immediately before step 4, re-read the whole-file claimable count and the production-verified count, and record both readings. [REVISED — 3-B]
    - Step 9: read the whole-file claimable count and the production-verified count after filing, and record both readings. A count mismatch at this step is a filing failure under §14.1.2 and triggers §16.1.2 restore and §16.3.1 rollback before any further filing is attempted. [REVISED — 3-C]
    §14.1.2 If any step fails, stop. Do not file the remaining steps. Do not file a partial batch.
    ### §14.2 Checked-and-not-used file
    #### §14.2.2 [REVISED — 2-G, 7-E]
    The filer must state which pre-repartition design file was checked and NOT used, and why. That file is identified by rule: the design file holding the parent designs for this batch's parents. If that file cannot be identified by that rule at filing, it is TO_BE_RESOLVED_AT_FILING, to be identified by the gate at filing by its file path and title, recorded in the filing record, and no container is filed until it is so identified.
    ### §14.3 Invariant verification
    #### §14.3.3 [REVISED — 3-A]
    The production-verified count is checked in the two-part form: the before-filing reading must equal 6, not merely be unchanged; and the after-filing reading must equal the before-filing reading. The same two-part form applies to the whole-file claimable count (26) in §0.3.1.
    
    ---
    
    ## §15. CONFIRMATION GATE
    
    ### §15.1 Unblocking condition
    §15.1.1 A container in this batch unblocks only when every item in its blocked_source register is recovered verbatim under §1.4, and the container passes a confirmation gate.
    #### §15.1.2 Gate checklist [REVISED — 6-C]
    The confirmation gate verifies, for that container:
    - every member's probe receipt complete under AC-01;
    - every member's CI link complete under AC-02;
    - every member's independent verdict recorded under AC-03;
    - (i) the Claim Header ordering check — that each header was frozen before its probe, verified from frozen_at and frozen_by in the receipt under §4.4.1 (see change 1-D);
    - (ii) the partial-scope check — the partial_scope_note is still accurate and the excluded sub-leg is still excluded;
    - (iii) the standalone observation check — the §12.2 registrations are verified;
    - (iv) the invariant re-check — the whole-file claimable count (26) and production-verified count (6) are re-read at unblocking, and must equal 26 and 6 respectively, and must equal the readings recorded at filing.
    §15.1.3 Partial recovery does not partially unblock a container.
    #### §15.1.4 Gate actor, verdict, record, and transition [REVISED — 6-A]
    - Actor: the confirmation gate is run by one named actor: a verifier who is neither the task author nor the task owner (§1.6), acting as the non-author verifier; where the programme assigns the gate to a Gemini gate, that Gemini gate is the named actor and is recorded as such. The actor is named in the filing record before the gate runs.
    - Verdict form: the verdict is recorded as `CONFIRMATION GATE: PASS — <container ID>` or `CONFIRMATION GATE: FAIL — <container ID> — <reason>`, with the actor, the date, and the checklist results under §15.1.2.
    - Record location: the verdict is filed in the filing record for that container, and in the container's repartition_gate record.
    - Exact status transition on passing, field by field: `design_status`: HELD → UNBLOCKED (confirmation-gate passed); `claimable`: false → true only for the members whose blocked_source items are recovered and whose AC-01/AC-02/AC-03 evidence is complete; `ready_for_pool`: false → true only where the gate so states for that container; no other field changes on passing. Until that transition is stated and recorded, a container must not drift into the pool by an undocumented flip of claimable to true, and a container that has passed the gate but whose transition is not recorded is not claimable.
    ### §15.2 Unblocking is not certification
    §15.2.1 Unblocking a container does not certify its members. Unblocking changes the fields in §15.1.4 and nothing else; certification is a separate act under the ACs and the evidence contract.
    §15.2.2 FAIL members stay uncertified.
    §15.2.3 Partial-scope members stay partial-scope only, subject to the recorded owner-waiver rule in §12.1.2.
    ### §15.3 Probe sequence [REVISED — 6-B]
    One sequence is adopted, and no other sequence is permitted:
    1. Recover every blocked_source item verbatim (§1.4).
    2. Freeze each member's Claim Header under §1.
    3. Run the probes by the named verifier (§15.1.4) while the container remains HELD / claimable: false.
    4. Confirmation gate verifies the receipts and verdicts (§15.1.2).
    5. Only then does the §15.1.4 transition take effect.
    The probes are run by the named verifier while HELD, under that authority, and the container stays claimable: false throughout steps 1–4. §15.1.2 does not require completed receipts before the gate in any other order; it requires them at step 4 of this sequence.
    ### §15.4 Confirmation-gate record
    The gate record is the record described in §15.1.4. No field is provided in §2.5 for a confirmation-gate pass; §2.5 is the filing gate, not the confirmation gate.
    ### §15.5 Recovery contradicts an assertion [REVISED — 6-D]
    If a recovered item contradicts a member assertion or the canonical_claim, the container does not unblock; the contradiction is recorded as a finding and the container is re-gated. A contradicted assertion is never unblocked on the ground that its recovery is verbatim. For example, if the recovered bound differs from the behaviour the assertion describes, the container does not unblock.
    ### §15.6 Post-gate change [REVISED — 6-E]
    Any change after the confirmation gate to a recovered blocked_source item, or to a frozen command, resolved path, or sha256, voids the gate for the affected members under §1.1.4 and re-opens the confirmation gate for the container.
    
    ---
    
    ## §16. ROLLBACK AND THE NO-MIXED-STATE RULE
    
    §16.1.2 If filing fails part-way, the filer must restore the pre-filing state. A step-9 count mismatch expressly triggers this restore (§14.1.1 step 9, change 3-C).
    §16.3.1 Rollback must verify the counts are restored: the whole-file claimable count returns to the recorded before-reading (26) and the production-verified count returns to its recorded before-reading (6).
    §16.4 No-mixed-state rule: no partial filing, no mixed HELD / claimable state, no container left partly created and partly closed. Rollback restores the pre-filing state in full before any further filing is attempted.
    
    ---
    
    ## §17. FILING CHECKLIST
    
    ### §17.1 Before filing [REVISED — 3-A]
    The checklist lists "before-reading equals 26 (and production-verified equals 6)" as a check, not merely "read before filing and recorded". If the before-reading is not 26, or the production-verified before-reading is not 6, stop, record the reading, and escalate; do not file.
    ### §17.2 After filing
    After-filing verification repeats the readings in §14.1.1 step 9 and §0.3.1(ii).
    ### §17.3
    Every container remains unclaimable and no probe runs until the blocked_source items that member depends on are recovered, except as §15.3 provides for probes run by the named verifier while HELD.
    
    ---
    
    ## §18. RE-GATE, DEFINITIONS, AND TO_BE_RESOLVED REGISTER
    
    ### §18.1 Re-gate
    After the changes in this revision are adopted into the specification text, the specification must be re-gated before filing. No change in the gate verdict invents a membership, count, container ID, sizing value, host, SHA, or route; every value that depends on the live board or YAML remains TO_BE_RESOLVED_AT_FILING, to be resolved by the corrected deterministic rules at filing time only.
    ### §18.2 Definitions
    - "Successor parent": see §3.1.2(b).
    - "Whole-file claimable count": see §0.3.2.
    - "Verifier": see §1.6.
    - "Lowest unused letter": see §2.2.2.
    ### §18.3 TO_BE_RESOLVED_AT_FILING register (open items in this revision)
    The following are open in v3 and must be resolved at filing by the stated rule, or, where stated, by the gate before filing; none is a value in this specification:
    - Membership, member IDs, container count, container IDs, sizing values (§§3.1–3.5, §9).
    - Eligibility checks (d)–(f) (§3.1.2) — the exact v1 (d)–(f) text was not supplied among this job's chunks and is not recoverable from the supplied Batch 1b sources; no eligibility decision under (d)–(f) may be filed until the exact text is recovered verbatim and this specification is re-gated.
    - Batch 1b sizing method (§9.5) — recorded verbatim in §9.5 to the extent the supplied Batch 1b sources determine it; the exact gap is stated in §9.5(e); the gate is to recover and record the full method before any sizing is filed, and this specification is to be re-gated once it is recorded.
    - Voice canonical_claim text (§5.3.2) — to be copied verbatim from TASK-VOI-CERT-B1B-02C, canonical_claim, UNIVERSAL_TASKS.yaml lines 5386–5551.
    - §8.2 route template line sub-ranges within UNIVERSAL_TASKS.yaml lines 4956–5551 — to be verified at filing.
    - 12-exchange fixture size (§8.2.2) — to be recovered verbatim from the parent record or cited to its Batch 1b 01D source.
    - Recovery plan identification (§2.4.1) and checked-and-not-used design file (§14.2.2) — by the stated rules, or TO_BE_RESOLVED_AT_FILING by the gate.
    - Any fifth proof surface (§3.3.1(5)) — gate-named and gate-defined only.
    - Any host route on a non-FRIDAY-Server host (§3.1.1(g)) — gate-named only.
    
    End of next re-partition spec v3.
