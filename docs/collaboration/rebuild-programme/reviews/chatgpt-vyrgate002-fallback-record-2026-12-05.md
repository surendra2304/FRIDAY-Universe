# Filing header

- Source: ChatGPT lane "Design validation tasks" (chatgpt.com/c/6b1268f7)
- Delivered: 2026-12-05 ~01:54 IST
- Disposition: FALLBACK_PROVISIONAL
- Gate status: NOT PASS (fallback design only)
- Every proposed value in the record below: HOUSE_PARAMETER_PROVISIONAL

---

# TASK-VYR-GATE-002 — Subtitle Quality Gate: NONE_FOUND Parameter Fallback

Filing status: NOT COMPLETE
Record disposition: FALLBACK_PROVISIONAL
Gate status: NOT PASS — fallback design only; implementation, production proof, and remaining source recovery are outstanding.

## 1. Identity and lineage

| Field | Value |
|---|---|
| task_id | TASK-VYR-GATE-002 |
| task_name / title | Subtitle Quality Gate — NONE_FOUND Parameter Fallback |
| standard | TASK-STANDARD-v1.1 |
| schema_version | TASK-STANDARD-v1.1 |
| task_class | video_asset |
| target_host | VyralX-Server |
| scoreboard_tier | P0_SCOREBOARD |
| lane | VYRALX |
| priority | P0 |
| estimated_worker_hours | 5.5h |
| size_band | M |
| status_at_filing | NOT COMPLETE |
| record_disposition | FALLBACK_PROVISIONAL |
| author | ChatGPT — design |
| worker_queue | VYRALX |
| assigned_worker | Unassigned until claimed |
| affected_agents | VyralX |
| component | Subtitle rendering, dwell timing, reading speed, spoken-word highlighting, and subtitle-quality gate |
| task_type | Conditional subtitle-parameter fallback |
| legacy_source_ids | VYR-GATE-002 |
| legacy_id | VYR-GATE-002 |
| original_status | READY_FOR_CLAIM in the earlier design record; historical status only, not inherited as current implementation state |
| original_evidence_summary | The original VYR-GATE-002 design defined J4-J6 and left dwell bounds, reading-speed ceiling, and highlight tolerance blocked pending verbatim recovery from deployed VyralX-Server configuration. No recovered values are asserted by this fallback record. |
| source_record_url | BLOCKED_SOURCE — no board URL supplied in this design |
| source_board_state | BLOCKED_SOURCE — current board state not independently checked |
| recreation_batch | Not supplied |
| duplicate_of | None identified |
| supersedes | No supersession of the original VYR-GATE-002 gate; this record adds a conditional fallback path only |
| created_at | 2026-12-05; exact creation timestamp not supplied |
| family_position | 2 of 3 — parallel with VYR-GATE-001; mandatory input to VYR-GATE-003 |
| dependency_status | No dependency on VYR-GATE-001; VYR-GATE-003 requires this gate to PASS |

Lineage and boundary: This record is a fallback-specific design for the existing VYR-GATE-002 Subtitle Quality Gate. It does not replace the gate's J4, J5, or J6 judgement checks, remove its font or no-intelligible-speech requirements, or change the VYR-GATE-001 / VYR-GATE-002 / VYR-GATE-003 family architecture.

Expected deliverables:
1. A parameter-specific fallback mechanism that activates only for a deployed-config recovery result of NONE_FOUND.
2. Three individually provenance-labelled provisional settings: subtitle dwell bounds; reading-speed ceiling; spoken-word highlight tolerance.
3. A parameter-specific supersession mechanism so a later recovered deployed value replaces only its corresponding provisional parameter.
4. Production-render validation of the requested subtitle style and timing behaviour.
5. J4, J5, and J6 judgement evidence.
6. A complete evidence bundle and gate verdict record, retaining all unresolved BLOCKED_SOURCE items.

Implementation approach: Inspect the actual deployed VyralX-Server pipeline configuration and its recorded recovery result for each parameter. For a parameter whose recovery result is exactly NONE_FOUND, apply the corresponding HOUSE_PARAMETER_PROVISIONAL setting in this record. Retain a distinct provenance state for every parameter. If a deployed value is later recovered, use that recovered value for that parameter alone and leave all other unresolved parameters unchanged.

Affected files or services: Deployed VyralX-Server subtitle-rendering pipeline; the actual configuration source and recovery output, to be identified from the deployed host; the existing subtitle rendering and timing implementation; the actual deployed alignment component, if one is present; its identity is not assumed; J4/J5/J6 review and evidence records. No configuration path, service endpoint, font identity, hash, or alignment-engine name is asserted here.

Resource requirements: Access to the live VyralX-Server rendering pipeline, the deployed configuration and recovery output, a controlled unpublished candidate render, the fixed no-speech fixture once recovered, and a named reviewer for J4-J6.

Risk level: High — this gate determines whether subtitle quality is acceptable before a video can proceed to the publish-authorization controller.

Rollback plan: If provisional parameter application, rendering, or measurement produces ambiguous or unsafe results, disable the fallback for the affected parameter and return that parameter to BLOCKED_SOURCE. Do not silently retain a failed provisional value, substitute a guessed value, or permit the affected gate to PASS. Preserve the deployed configuration, previous parameter provenance, render evidence, judgement records, and failure history. Revert the fallback implementation through the normal repository and deployment process. No rollback may bypass VYR-GATE-003.

## 2. Canonical claim

When the deployed VyralX-Server subtitle pipeline is evaluated for a rendered video and the deployed-config recovery result for one or more of the three specified subtitle parameters is exactly NONE_FOUND, the fallback must apply the corresponding HOUSE_PARAMETER_PROVISIONAL value from this record, satisfy the subtitle style, dwell, reading-speed, highlighting, correctness, and timing requirements, and record the provenance of every effective parameter, without presenting a provisional value as a recovered configuration fact or allowing a missing unrelated configuration value to be silently substituted.

When a deployed value is subsequently recovered for one of those parameters, the recovered value must supersede the provisional value for that parameter only, while every other parameter retains its own recovered or HOUSE_PARAMETER_PROVISIONAL state until independently recovered.

A VYR-GATE-002 PASS remains a prerequisite for VYR-GATE-003. This task does not authorize publication.

## 3. Problem statement

The original VYR-GATE-002 design correctly treated the subtitle dwell bounds, reading-speed ceiling, and spoken-word highlight tolerance as deployed pipeline configuration values that must be recovered verbatim. The recovery case addressed by this fallback is that VyralX-Server returns NONE_FOUND for those parameters.

Leaving all three checks permanently unusable would prevent the subtitle-quality gate from applying a consistent, testable timing policy. Silently inventing values or presenting design assumptions as recovered production configuration would be equally unacceptable.

This fallback provides a clearly labelled provisional house policy for the three missing parameters only.

Every proposed value below is a HOUSE_PARAMETER_PROVISIONAL value. None is a recovered fact, a claim about the current deployed configuration, or an externally verified industry standard.

### 3.1 Provisional house parameters and rationale

| Parameter | Proposed fallback value — provenance is mandatory | Rationale |
|---|---|---|
| Subtitle dwell minimum | HOUSE_PARAMETER_PROVISIONAL: 0.80 seconds | A short subtitle chunk should remain visible long enough to register rather than flash past. This is a provisional lower display-duration bound, not a recovered pipeline setting. |
| Subtitle dwell maximum | HOUSE_PARAMETER_PROVISIONAL: 2.50 seconds | A subtitle should not linger unnecessarily after its intended speech segment. This is a provisional upper display-duration bound intended to preserve natural pacing. |
| Reading-speed ceiling | HOUSE_PARAMETER_PROVISIONAL: 17 characters per second (CPS) | This is a provisional house ceiling intended to discourage dense or hurried subtitle reading, particularly with the requested short 2–4-word chunks. It is not a recovered measurement or a claimed universal readability standard. |
| Spoken-word highlight tolerance | HOUSE_PARAMETER_PROVISIONAL: ±80 milliseconds from the spoken-word onset | The highlight should track the word being spoken rather than visibly lead or trail it. This provisional tolerance allows a limited timing window while requiring close word-level synchronisation. |

Rationale limitation: These rationales explain why the proposed house values are being selected. They do not establish that the values are already deployed, empirically validated, or present in the VyralX-Server configuration.

### 3.2 Fallback trigger

The fallback applies only when deployed VyralX-Server configuration recovery returns the exact result: NONE_FOUND. The result is assessed independently for each parameter: (1) dwell bounds; (2) reading-speed ceiling; (3) spoken-word highlight tolerance.

A recovery result such as ERROR, BLOCKED, UNREADABLE, INCOMPLETE, unavailable source, failed access, or failed parsing is not NONE_FOUND. Such outcomes do not authorize provisional fallback activation. The affected parameter remains BLOCKED_SOURCE until its recovery state is resolved.

### 3.3 Parameter-specific supersession

Each parameter retains its own provenance.
- If dwell bounds are later recovered verbatim from deployed VyralX-Server configuration, those recovered bounds replace the provisional dwell pair only.
- If the reading-speed ceiling is later recovered, it replaces the provisional CPS ceiling only.
- If highlight tolerance is later recovered, it replaces the provisional highlight tolerance only.
- A recovery for one parameter must not silently replace, reset, or reclassify the other two parameters.
- Until separately recovered, the remaining parameters stay explicitly HOUSE_PARAMETER_PROVISIONAL.
- A partial or ambiguous recovery of the dwell pair is not a complete dwell-bounds recovery. Do not mix an incomplete recovered pair with an invented or silently retained companion value; keep the dwell-bounds parameter BLOCKED_SOURCE until its complete deployed value is established.
- The original provisional value and its provenance must remain auditable after supersession. It must not be represented as though it had always been the deployed setting.

## 4. Scope

### 4.1 In scope

A. Parameter-specific fallback — apply the following only when the relevant VyralX-Server configuration recovery returns NONE_FOUND:
- Minimum subtitle dwell: HOUSE_PARAMETER_PROVISIONAL — 0.80 seconds.
- Maximum subtitle dwell: HOUSE_PARAMETER_PROVISIONAL — 2.50 seconds.
- Reading-speed ceiling: HOUSE_PARAMETER_PROVISIONAL — 17 characters per second.
- Spoken-word highlight tolerance: HOUSE_PARAMETER_PROVISIONAL — ±80 milliseconds from the spoken-word onset.
The minimum and maximum dwell values form one dwell-bounds parameter pair. The pair must be provenance-tracked as a unit.

B. Requested subtitle presentation style — the rendered subtitles must follow this house presentation style:
- Calm, natural pacing.
- Short chunks of 2–4 words.
- The currently spoken word is highlighted.
- Subtitles are horizontally centred.
- Subtitle placement is just below mid-frame, approximately within the 52–57% of frame-height band.
- No background box behind the subtitles.
The requested 52–57% placement is a style target for this fallback. It must not be presented as a recovered deployed configuration coordinate or as proof of the actual renderer's anchor convention.

C. Existing judgement checks remain binding — the existing VYR-GATE-002 judgement checks are retained:
- J4 — Subtitle chunking and readability.
- J5 — Subtitle text correctness against the spoken audio.
- J6 — Subtitle timing and sync naturalness.
Each remains a binary PASS/FAIL judgement by a named reviewer, with the evidence payload required by the VYR-GATE family definition. A missing judgement record is a failed gate. No judgement may be converted to a score, rubric average, or automated proxy.

D. Retain the existing no-intelligible-speech and font requirements — the fallback does not remove these original requirements:
- The no-intelligible-speech check still requires the fixed no-speech fixture and an established ASR confidence floor.
- Premium font NAME and PATH remain required for release.
- Premium font SHA-256 remains required for execution.
No provisional value is introduced for these requirements by this record.

### 4.2 Explicitly out of scope
- Meaning and format checks owned by VYR-GATE-001.
- Publish authorization owned solely by VYR-GATE-003.
- Replacing or weakening J4, J5, or J6.
- Inventing a premium font name, font path, or font SHA-256.
- Inventing an ASR confidence floor.
- Inventing a fixed no-speech fixture identity or location.
- Inventing a BGM setting, ducking value, mixer configuration, or audio-provenance value.
- Inventing an alignment-engine name, model, version, or configuration.
- Inventing subtitle-rendering configuration fields that are not recovered from the deployed implementation.
- Treating the requested style reference or provisional values as recovered production facts.
- Publishing a video directly from this task or bypassing VYR-GATE-003.

## 5. Acceptance criteria

All criteria are atomic and must pass. Each criterion includes its own measurable assertion, evidence requirement, and failure condition.

### AC-001 — Exact NONE_FOUND trigger and parameter-specific supersession
Given: The deployed VyralX-Server configuration recovery result for each of the three parameters is recorded separately.
When: The fallback resolver selects the effective dwell-bounds, reading-speed, and highlight-tolerance values, and later processes a newly recovered deployed value.
Then: A HOUSE_PARAMETER_PROVISIONAL value is applied only to the corresponding parameter whose recovery result is exactly NONE_FOUND. A later recovered value replaces only that parameter's provisional value. Every other parameter retains its own provenance and effective value.
Measurable assertion: A NONE_FOUND result activates only the matching provisional parameter; a recovered deployed value takes precedence over the corresponding provisional value; a recovery result other than NONE_FOUND does not activate the fallback; the dwell minimum and maximum are tracked as one complete parameter pair; an incomplete dwell-pair recovery does not produce a mixed or guessed pair; a recovered dwell pair does not replace the CPS or highlight parameter; a recovered CPS value does not replace the dwell or highlight parameter; a recovered highlight value does not replace the dwell or CPS parameter; every effective value has an explicit provenance state: recovered configuration or HOUSE_PARAMETER_PROVISIONAL; superseded provisional values remain traceable.
Evidence to capture: Per-parameter recovery results; effective-value and provenance record; before/after state showing parameter-specific supersession; and the source reference for any recovered deployed value.
Failure condition: Fallback activates for any result other than NONE_FOUND; a provisional value is presented as recovered; one recovered parameter overwrites another; an incomplete dwell pair is silently completed; or provenance cannot be independently established.

### AC-002 — Subtitle style, chunking, and readability [JUDGEMENT J4]
Given: A final subtitle render produced by the deployed VyralX-Server rendering pipeline using the effective parameter values and the requested fallback style.
When: The named reviewer checks subtitle chunking, visual presentation, and readability.
Then: Every subtitle chunk contains 2–4 words, the spoken word is highlighted, subtitles are horizontally centred just below mid-frame within the requested approximate 52–57% frame-height band, and no background box is present. The reviewer records a binary J4 PASS or FAIL.
Measurable assertion: 100% of subtitle chunks contain 2–4 words; the rendered sequence highlights the word being spoken; subtitle placement is centred horizontally and follows the requested approximate 52–57% frame-height target; no background box appears behind the subtitle text; the reviewer records a readability verdict and a one-sentence reason; the J4 evidence identifies the reviewer and review timestamp; the chunk list is retained.
Evidence to capture: J4 payload containing the binary verdict, complete chunk list, readability reason, reviewer name, and timestamp; rendered-frame references showing subtitle position, spoken-word highlighting, and absence of a background box.
Failure condition: Any chunk falls outside 2–4 words; the spoken-word highlight is absent or visibly assigned to the wrong word; subtitles do not follow the requested placement; a background box appears; or the J4 record is missing or incomplete.

### AC-003 — Dwell bounds and reading-speed ceiling
Given: A rendered subtitle sequence and the effective dwell-bounds and CPS parameters, each carrying its own recovered or HOUSE_PARAMETER_PROVISIONAL provenance.
When: The subtitle-quality check measures subtitle display duration and reading speed for every subtitle.
Then: Every subtitle satisfies the effective minimum and maximum dwell bounds and remains within the effective reading-speed ceiling.
Measurable assertion: When dwell recovery is NONE_FOUND, the effective minimum is HOUSE_PARAMETER_PROVISIONAL: 0.80 seconds; when dwell recovery is NONE_FOUND, the effective maximum is HOUSE_PARAMETER_PROVISIONAL: 2.50 seconds; when CPS recovery is NONE_FOUND, the effective ceiling is HOUSE_PARAMETER_PROVISIONAL: 17 characters per second; every measured subtitle dwell duration is at or above the effective minimum and at or below the effective maximum; every measured subtitle reading-speed result is at or below the effective CPS ceiling; if either parameter has been recovered, its recovered value is used for that parameter only; per-subtitle dwell and CPS measurements are retained with the effective parameter provenance.
Evidence to capture: Effective dwell and CPS values with provenance, the configuration recovery results, per-subtitle in/out timings, per-subtitle dwell measurements, per-subtitle CPS measurements, and the resulting pass/fail output.
Failure condition: Any subtitle violates an effective dwell bound or CPS ceiling; any provisional value is used when recovery did not return NONE_FOUND; any recovered value is ignored; or measurement results cannot be reproduced from the captured render and timing evidence.

### AC-004 — Spoken-word highlight timing and natural sync [JUDGEMENT J6]
Given: A rendered subtitle sequence, spoken audio, and a valid word-onset alignment source from the deployed VyralX-Server pipeline.
When: The spoken-word highlight onset is compared with the corresponding spoken-word onset and the named reviewer checks timing and sync naturalness.
Then: When highlight-tolerance recovery is NONE_FOUND, the absolute timing difference must remain within HOUSE_PARAMETER_PROVISIONAL: ±80 milliseconds from the spoken-word onset. The named reviewer records a binary J6 PASS or FAIL for overall timing and sync naturalness.
Measurable assertion: The effective highlight tolerance is the recovered deployed value when one exists; if recovery is NONE_FOUND, the effective tolerance is HOUSE_PARAMETER_PROVISIONAL: ±80 milliseconds; each measured highlighted word is compared against its corresponding spoken-word onset; every measured highlight onset falls within the effective tolerance; the timed subtitle list contains in/out times; the J6 record includes a one-sentence sync reason, reviewer name, timestamp, and binary verdict; missing or unusable word-onset alignment evidence cannot be counted as a pass.
Evidence to capture: Word-onset and highlight-onset timing pairs, effective highlight tolerance with provenance, timed subtitle list, J6 reviewer verdict, one-sentence sync reason, reviewer name, and timestamp.
Failure condition: Any highlight falls outside the effective tolerance; a provisional value is applied without NONE_FOUND; a recovered value is ignored; the alignment source is absent or unverified; or the J6 judgement record is missing.

### AC-005 — Subtitle text correctness against spoken audio [JUDGEMENT J5]
Given: The rendered subtitle text and the corresponding spoken audio.
When: The named reviewer checks all subtitle text against the audio.
Then: The subtitle text passes only if it is correct against the spoken audio, with every mismatch recorded and corrected before a final PASS.
Measurable assertion: 100% of subtitle text is checked against the spoken audio; zero unrecorded text mismatches remain; any mismatch is recorded in the mismatch list; a corrected subtitle is checked again before a PASS is recorded; the J5 record includes the correctness verdict, subtitle text checked, mismatch list, reviewer name, and timestamp.
Evidence to capture: J5 payload exactly as required by the VYR-GATE family: binary reviewer verdict, subtitle text checked against audio, mismatch list (empty when there is no mismatch), reviewer name, and timestamp.
Failure condition: Any uncorrected mismatch; any text not checked against audio; any unrecorded mismatch; or a missing or incomplete J5 record.

### AC-006 — No-intelligible-speech check remains fail-closed
Given: The rendered clip, the fixed no-speech fixture recovered from VyralX-Server, and the ASR confidence floor recovered from deployed configuration.
When: The no-intelligible-speech check executes.
Then: The check uses the fixed recovered fixture and the recovered ASR confidence floor. This fallback record does not invent or silently select an ASR floor.
Measurable assertion: The exact fixed no-speech fixture identity and location are recorded; the ASR confidence floor is recovered verbatim from deployed configuration; ASR results are retained; speech above the recovered floor produces FAIL; if the fixture or floor is still BLOCKED_SOURCE, this criterion cannot PASS.
Evidence to capture: Fixed fixture identity and source location, deployed ASR floor and configuration source, ASR output, and the resulting gate decision.
Failure condition: An invented or substituted fixture is used; an ASR floor is silently adopted or guessed; intelligible speech above the recovered floor is accepted; or the criterion is marked PASS while the required fixture or floor remains unrecovered.

### AC-007 — Premium font identity and execution integrity
Given: The rendered subtitles and the deployed VyralX-Server font configuration.
When: The premium font identity and font-file integrity are checked.
Then: Release remains blocked until the premium font NAME and PATH are established from deployed configuration, and execution remains blocked until the premium font SHA-256 is established and verified.
Measurable assertion: Font NAME equals the verbatim deployed-config value; font PATH equals the verbatim deployed-config value; font SHA-256 equals the recovered and verified deployed font-file hash; the rendered subtitle font matches the recovered font identity; missing NAME or PATH blocks release; missing SHA-256 blocks execution; no font name, path, or hash is invented or substituted.
Evidence to capture: Verbatim deployed font NAME and PATH, the source configuration reference, recovered SHA-256, font-file verification result, and rendered-font comparison.
Failure condition: An invented or mismatched font identity or hash is accepted; release proceeds without NAME/PATH; execution proceeds without SHA-256; or the required evidence is incomplete.

## 6. Live proof route

Proof route ID: VYR-GATE-002-PROVISIONAL-PRODUCTION-RENDER
Proof mode: PRODUCTION_LIVE
Target server: VyralX-Server
Target service: The deployed VyralX-Server subtitle-rendering pipeline.
Target environment: The actual deployed production VyralX-Server rendering environment. The proof uses a controlled candidate render and must not publish the candidate.
Entrypoint: The real deployed subtitle-rendering entrypoint on VyralX-Server. Its exact command, job entrypoint, or service route must be recovered from the live deployment. It is not supplied here and must not be invented.
Trigger: Execute the actual deployed rendering path for a controlled, unpublished candidate after the relevant configuration-recovery results and effective parameter provenance have been captured.
Input fixture: A controlled source clip containing spoken audio suitable for testing subtitle chunking, timing, and word-level highlighting; its corresponding subtitle/render inputs; the fixed no-speech fixture required by AC-006, whose identity and location remain BLOCKED_SOURCE until recovered; the actual deployed alignment output required to establish spoken-word onset timing. Exact fixture identities and locations must be taken from the deployed VyralX-Server records. No fixture path or identity is invented here.
Expected observable result: (1) The candidate render is produced by the actual deployed VyralX-Server subtitle pipeline. (2) The effective dwell-bounds, CPS, and highlight-tolerance values are recorded individually with their provenance. (3) A provisional value is used only where that parameter's recovery result is exactly NONE_FOUND. (4) Any later recovered deployed value supersedes only its matching provisional parameter. (5) Subtitle chunks contain 2–4 words. (6) The spoken word is highlighted. (7) Subtitles are horizontally centred, positioned just below mid-frame within the requested approximate 52–57% frame-height band, and have no background box. (8) Every subtitle satisfies the effective dwell and CPS limits. (9) Every measured word highlight satisfies the effective highlight tolerance. (10) J4, J5, and J6 have complete named-reviewer evidence payloads and binary PASS/FAIL verdicts. (11) The fixed no-speech fixture and recovered ASR confidence floor are used for the no-intelligible-speech check. (12) Premium font identity and hash checks are enforced according to AC-007. (13) Any unresolved mandatory source item remains visibly blocked; it is not silently treated as a successful check. (14) No publication occurs as a result of this proof.
Verification method: Inspect the deployed VyralX-Server configuration recovery records for all three parameters; confirm the exact NONE_FOUND result for every parameter that uses a provisional value; compare each effective value and provenance with this record; execute the real production subtitle-rendering path against the controlled unpublished candidate; inspect subtitle chunk boundaries and measure every subtitle's display duration; measure CPS using the deployed implementation's established measurement method — if the method or character-count semantics are not recoverable, record that gap as BLOCKED_SOURCE; do not invent a measurement convention; compare spoken-word onset and highlight onset using the deployed alignment source; inspect output frames for position, spoken-word highlighting, and absence of a background box; obtain J4/J5/J6 named-reviewer judgement records with their exact required evidence; verify that no unresolved font or no-speech requirement is treated as a pass; preserve the actual render, inputs, measurements, configuration recovery evidence, reviewer records, and failure results.
Evidence destination: The actual VyralX-Server production render record, its retained input/output artifacts, configuration recovery evidence, per-parameter provenance record, J4/J5/J6 judgement records, and the task's completion evidence bundle. Exact deployed storage locations and links must be recovered from the live service.
Safety constraints: Use an unpublished candidate render only; do not invoke or bypass the VYR-GATE-003 publish-authorization controller; do not upload or publish the candidate to a public platform; do not modify production configuration merely to make the test pass; do not silently promote a provisional parameter to a recovered value; do not use a provisional ASR floor, fixture, font name, font path, font hash, BGM setting, or alignment-engine setting; if an unresolved parameter or required source makes the proof inconclusive, fail closed and preserve the BLOCKED_SOURCE state; a production render is proof of the tested rendering behaviour only; it is not production verification of publication authorization or end-to-end publishing.
Cleanup procedure: Retain the render and evidence artifacts needed for independent review. Remove only temporary unpublished test inputs or temporary execution artifacts using the actual deployed cleanup procedure. Do not delete configuration recovery records, reviewer evidence, audit history, or failure results. Do not publish the test candidate. The exact cleanup command or storage path must be recovered from the live implementation rather than invented.

Five-piece evidence contract: Because task_class is video_asset, this task has no ci_only or ops_only evidence exemption. The complete five-piece contract is required.
- merged_commit_sha: Exact merged commit containing the parameter-specific fallback, provenance handling, rendering integration, and applicable tests.
- ci_run_url: Exact CI run URL showing validation of the fallback logic, parameter-specific supersession, and relevant test results. A missing CI run is missing evidence.
- deploy_proof: Evidence that the exact merged implementation is deployed and invoked by the identified VyralX-Server production rendering path.
- live_behavioral_probe: Actual production render evidence showing effective parameter values, provenance, subtitle output, measurements, and relevant J4/J5/J6 results.
- independent_verdict: PASS/FAIL verdict from a reviewer who is not the implementation author, supported by the captured evidence.
Every evidence piece must have an actual reference, timestamp, and result. A placeholder, an author's assertion, a local render, or /health response is not sufficient.
Production-verification boundary: The proof mode is PRODUCTION_LIVE, but no production verification is claimed at filing. Only the captured live behaviour and complete evidence can support later completion. A VYR-GATE-002 PASS does not itself authorize publication.

## 7. Dependencies

7.1 VyralX publishing-assurance family position: The established family order remains: VYR-GATE-001 and VYR-GATE-002 run in parallel → VYR-GATE-003 → TASK-VYR-114 and the NEXT4 VyralX tasks. This fallback remains within VYR-GATE-002. It does not create a second publish controller or change the family dependency structure.
7.2 Upstream and parallel dependencies:
- VYR-GATE-001, parallel gate: No dependency on VYR-GATE-001 for VYR-GATE-002 execution. VYR-GATE-001 independently evaluates meaning, format, and its own fixed proof requirements.
- Existing VYR-GATE-002, logical parent gate: The fallback implements only the conditional parameter policy for the existing subtitle-quality gate. J4-J6 and the original font/no-speech requirements remain binding.
7.3 Downstream dependencies:
- VYR-GATE-003, mandatory downstream consumer: Requires VYR-GATE-002 PASS as a mandatory input, in addition to VYR-GATE-001 PASS and its own required final QA and evidence conditions.
- TASK-VYR-114, downstream consumer: Must use VYR-GATE-003 as its mandatory pre-publish gate. It may not publish through inline or duplicated subtitle-gate logic.
- NEXT4 VyralX tasks, downstream consumers: Must declare VYR-GATE-003 as their mandatory pre-publish gate and may not bypass or soften it.
Dependency rule: VYR-GATE-002 does not authorize publication, issue publish tokens, or record a video as published. VYR-GATE-003 remains the single publish-authorization controller.
Implementation prerequisite: The deployed VyralX-Server configuration and the recovery record for each of the three parameters must be inspected before fallback activation. The exact config source and deployed rendering entrypoint remain BLOCKED_SOURCE until recovered.

## 8. BLOCKED_SOURCE register

The provisional fallback addresses only the three specified parameters. The following sources and configuration facts remain unresolved and must not be invented.

- GATE2-BS-001 — Deployed subtitle dwell bounds. Unknown: verbatim minimum and maximum subtitle dwell values in the deployed VyralX-Server pipeline configuration. Required evidence: deployed configuration source and recorded recovery result. Fallback handling: if the complete dwell-bounds parameter returns exactly NONE_FOUND, use the dwell pair labelled HOUSE_PARAMETER_PROVISIONAL: minimum 0.80 seconds and maximum 2.50 seconds. If the complete deployed pair is later recovered, it supersedes the provisional pair. Partial recovery remains blocked.
- GATE2-BS-002 — Deployed reading-speed ceiling. Unknown: verbatim reading-speed/CPS ceiling in the deployed VyralX-Server pipeline configuration. Required evidence: deployed configuration source and recorded recovery result. Fallback handling: if recovery returns exactly NONE_FOUND, use HOUSE_PARAMETER_PROVISIONAL: 17 characters per second. A later recovered deployed value supersedes this provisional CPS value only.
- GATE2-BS-003 — Deployed spoken-word highlight tolerance. Unknown: verbatim spoken-word highlight tolerance in the deployed VyralX-Server pipeline configuration. Required evidence: deployed configuration source and recorded recovery result. Fallback handling: if recovery returns exactly NONE_FOUND, use HOUSE_PARAMETER_PROVISIONAL: ±80 milliseconds from the spoken-word onset. A later recovered deployed value supersedes this provisional highlight tolerance only.
- GATE2-BS-004 — Premium font NAME. Unknown: exact premium font name from deployed VyralX-Server pipeline configuration. Effect: blocks release. Required evidence: verbatim deployed configuration value and rendered-font identity verification.
- GATE2-BS-005 — Premium font PATH. Unknown: exact premium font path from deployed VyralX-Server pipeline configuration. Effect: blocks release. Required evidence: verbatim deployed configuration value and verification that the renderer uses the identified font file.
- GATE2-BS-006 — Premium font SHA-256. Unknown: exact deployed premium font file SHA-256. Effect: blocks execution. Required evidence: verbatim deployed value and an independently reproducible hash check against the actual font file.
- GATE2-BS-007 — ASR confidence floor. Unknown: exact ASR confidence floor used by the deployed no-intelligible-speech check. Effect: blocks the no-intelligible-speech check and therefore prevents full gate PASS until recovered. Required evidence: verbatim deployed VyralX-Server configuration value and source. No ASR floor is proposed provisionally in this record.
- GATE2-BS-008 — Fixed no-speech fixture. Unknown: identity and location of the fixed no-speech fixture on VyralX-Server. Effect: blocks the no-intelligible-speech check until the correct fixture is identified. Required evidence: fixture identity and location from the deployed VyralX-Server record, plus the fixture execution result.
- GATE2-BS-009 — Word-alignment engine and onset source. Unknown: deployed alignment-engine identity, version, configuration, and the source/timebase used to produce spoken-word onset timestamps. Effect: blocks reproducible highlight-timing verification when the actual alignment source cannot be identified. Required evidence: verbatim deployed configuration and the actual alignment output/source used by the subtitle renderer. No engine, model, version, or parameter is assumed.
- GATE2-BS-010 — CPS measurement semantics. Unknown: the deployed CPS measurement method, including its character-count semantics and handling of spaces or punctuation, if those details are not already explicit in the deployed implementation or configuration. Effect: blocks a reproducible CPS assertion if the effective measurement method cannot be established. Required evidence: existing deployed implementation/configuration definition and reproducible per-subtitle CPS measurement. Do not invent a different counting method to make the provisional ceiling appear satisfied.
- GATE2-BS-011 — Subtitle placement measurement convention. Unknown: the deployed renderer's exact position anchor and coordinate convention for measuring subtitle placement. Effect: blocks exact automated placement verification if the renderer's measurement convention cannot be established. The requested approximate 52–57% frame-height band remains the style target, not a claim about a recovered config value. Required evidence: actual renderer layout implementation or deployed configuration showing the coordinate convention used for the rendered subtitle block.
- GATE2-BS-012 — BGM and mixer configuration (cross-gate source). Unknown: deployed BGM settings, ducking configuration, and mixer-provenance source required by the VYR-GATE-001 audio-proof route. Effect: this is not a parameter supplied by the VYR-GATE-002 subtitle fallback. It remains a separate source-recovery requirement for the audio/format gate and must not be inferred from the subtitle settings. Required evidence: verbatim deployed configuration and mixer-provenance source. No BGM level, ducking value, path, or mixer setting is invented here.
- GATE2-BS-013 — Other required subtitle-render configuration. Unknown: any additional deployed configuration value needed to reproduce the subtitle rendering behaviour but not identified above, including any actual font-rendering or word-highlight presentation settings that the deployed implementation relies on. Effect: an unresolved required configuration value cannot be silently supplied by this fallback. The affected proof step remains blocked until the actual value and source are identified. Required evidence: verbatim deployed configuration or implementation source, with the affected proof step identified.

Register rule: The three provisional parameters are the only numeric configuration fallbacks proposed by this record. No font name, path, hash, ASR floor, fixture, BGM setting, alignment engine, or other configuration value is guessed, inferred, or presented as recovered.

## 9. Sizing breakdown — 5.5h

Proposed estimate: 5.5h — size band M.
- Parameter recovery-state and provenance handling — 1.0h: Inspect the three recovery results; implement exact NONE_FOUND activation; record parameter-specific provenance and supersession behaviour.
- Dwell and CPS fallback enforcement — 1.25h: Apply the provisional dwell pair and CPS ceiling only where authorized; integrate per-subtitle checks and measurement evidence.
- Spoken-word highlight fallback enforcement — 0.75h: Apply provisional highlight tolerance only on NONE_FOUND; validate word-onset comparison using the actual deployed alignment source.
- Subtitle style and J4/J5/J6 integration — 1.0h: Validate 2–4-word chunking, requested placement, spoken-word highlighting, no background box, text correctness, and timing/readability judgement payloads.
- Production render proof — 1.0h: Exercise the actual deployed VyralX-Server rendering path with a controlled unpublished candidate and capture the live observable results.
- Evidence bundle, blocked-source handling, and rollback — 0.5h: Package the five evidence references, preserve unresolved blockers, and verify fail-closed rollback behaviour.
- Total — 5.5h: Proposed M-sized fallback task.

Sizing exclusions: Waiting for configuration recovery, access, or independent review is not worker implementation time; discovering or rebuilding an unknown alignment engine is not included; recovering or recreating the fixed no-speech fixture is not included; recovering the premium font, font path, or font hash is not included; recovering BGM and mixer-provenance configuration belongs to the appropriate audio/format work and is not included; implementing VYR-GATE-001 or VYR-GATE-003 is not included; publishing or platform acceptance is not included; the existing original VYR-GATE-002 judgement requirements are retained; they are not removed to fit this estimate.

## 10. Completion decision

Filing decision: NOT COMPLETE — FALLBACK_PROVISIONAL. This record defines a conditional fallback design. It does not establish that the fallback has been implemented, deployed, exercised on VyralX-Server, or independently verified. The four proposed numeric settings — minimum dwell, maximum dwell, CPS ceiling, and highlight tolerance — remain explicitly HOUSE_PARAMETER_PROVISIONAL. The dwell minimum and maximum together form one provisional dwell-bounds parameter pair.

Conditions for completion — TASK-VYR-GATE-002 may be marked complete only when:
1. The recovery result for each parameter using fallback is exactly NONE_FOUND and the source/recovery evidence is retained.
2. The fallback resolver activates provisional values only for the matching NONE_FOUND parameters.
3. Parameter-specific supersession is implemented and demonstrated: a recovered parameter replaces only its own provisional setting.
4. All seven acceptance criteria pass with captured evidence.
5. The actual deployed VyralX-Server rendering path has been exercised in PRODUCTION_LIVE mode using an unpublished candidate.
6. J4, J5, and J6 are complete binary judgements with their required named-reviewer evidence payloads.
7. The fixed no-speech fixture and ASR confidence floor are recovered and the no-intelligible-speech check passes.
8. Premium font NAME/PATH are recovered and the release condition passes.
9. Premium font SHA-256 is recovered and the execution condition passes.
10. Any required alignment-engine, CPS-measurement, or subtitle-placement measurement source is recovered sufficiently to make the proof reproducible.
11. The complete five-piece evidence contract is present, with an actual reference, timestamp, and result for every piece.
12. The independent verdict is supplied by a non-author reviewer.
13. No unresolved BLOCKED_SOURCE requirement is silently treated as satisfied.

Lifecycle separation — track these outcomes independently: implemented; tested; merged; deployed; production_verified. A merged implementation is not a deployment. A deployed implementation is not a successful live behavioural probe. A successful production render is not automatically a complete gate PASS. No production verification is claimed at filing.

Non-negotiable enforcement:
- The fallback activates only when deployed VyralX-Server configuration recovery returns exactly NONE_FOUND for the relevant parameter.
- Every proposed fallback value remains labelled HOUSE_PARAMETER_PROVISIONAL; no provisional value is a recovered fact.
- The provisional dwell minimum is HOUSE_PARAMETER_PROVISIONAL: 0.80 seconds.
- The provisional dwell maximum is HOUSE_PARAMETER_PROVISIONAL: 2.50 seconds.
- The provisional reading-speed ceiling is HOUSE_PARAMETER_PROVISIONAL: 17 characters per second.
- The provisional spoken-word highlight tolerance is HOUSE_PARAMETER_PROVISIONAL: ±80 milliseconds from the spoken-word onset.
- A recovered deployed value supersedes only its corresponding provisional parameter; other parameters retain their own provenance.
- J4, J5, and J6 remain binary named-reviewer judgements with mandatory evidence. Missing judgement evidence means FAILED gate.
- The requested presentation style remains calm 2–4-word chunks, spoken-word highlighting, centred subtitles just below mid-frame at approximately 52–57% of frame height, and no background box.
- The font identity, font path, font SHA-256, ASR floor, fixed no-speech fixture, alignment-engine details, CPS measurement semantics, BGM configuration, and any other required unknown configuration remain BLOCKED_SOURCE until recovered.
- VYR-GATE-002 PASS is a mandatory input to VYR-GATE-003. It does not authorize publication.
- VYR-GATE-003 remains the single publish-authorization controller.

Final decision at filing: NOT COMPLETE — FALLBACK_PROVISIONAL design recorded; implementation, production live proof, independent verdict, and outstanding source recovery remain necessary before VYR-GATE-002 can PASS.
