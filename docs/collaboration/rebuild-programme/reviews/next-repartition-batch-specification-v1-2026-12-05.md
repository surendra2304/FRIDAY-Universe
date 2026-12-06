- browser: cloud
- declared sites:
  - https://chatgpt.com/c/6b132023-6eac-83ec-816b-8a5176441f93
- environment: Environment 1, the cloud browser environment this run used
- receipts:
  - None
- report:
  - status: completed
  - summary: # NEXT RE-PARTITION BATCH — SPECIFICATION
    
    ## Batch following Batch 1b
    
    Specification status: Implementation-ready for filing
    Applies to: The immediate next re-partition batch after Batch 1b only
    Batch 1b applied baseline: Containers TASK-FRD-CERT-B1B-01C, TASK-FRD-CERT-B1B-01D, TASK-FRD-CERT-B1B-01E, and TASK-VOI-CERT-B1B-02C; 19 members accounted for, 6 + 6 + 1 + 6, zero overlap; whole-file claimable stayed 26.
    This batch: Membership count — TO_BE_RESOLVED_AT_FILING. Member record IDs — TO_BE_RESOLVED_AT_FILING. Container count — TO_BE_RESOLVED_AT_FILING. Sizing per container — TO_BE_RESOLVED_AT_FILING. No record ID, member count, sizing, bound, threshold, fixture, URL, or asset list in this specification is invented. Anything that depends on live board state is defined here by a deterministic rule and marked TO_BE_RESOLVED_AT_FILING, to be resolved from the live board and UNIVERSAL_TASKS.yaml at filing time only.
    
    ---
    
    ## 0. Scope, precedence, and invariants
    
    ### 0.1 Scope
    
    0.1.1 This specification governs the design, gate, and filing of the next re-partition batch after Batch 1b. It does not authorise any later batch, any change to a Batch 1b container, or any change to a member record outside the membership rule in §3.
    
    0.1.2 The next batch re-partitions the remaining eligible legacy certification parents that follow from Batch 1b. The parents to be re-partitioned are determined by the membership rule in §3 from the live board at filing. They are not named by invented IDs in this specification.
    
    0.1.3 This specification follows the Batch 1b design pattern exactly: the same container structure, the same membership discipline, the same shared three-acceptance-criterion shape, the same five evidence keys, the same evidence contract, the same live-proof-route fields, and the same gate and filing sequence, with the additions and adoptions in §§1, 12, and 13 carried forward.
    
    ### 0.2 Precedence
    
    0.2.1 Where this specification and a parent record disagree, the parent record's verbatim member assertion governs the member's behaviour, and this specification governs the container, gate, and filing. A filer must never rewrite a member assertion to fit a container.
    
    0.2.2 Where a live-host fact and a stale legacy record disagree, the live-host fact governs the probe, and the disagreement is recorded as a finding. The stale fact is never used to pass a member.
    
    0.2.3 The programme-wide Claim Header rule in §1 governs every claim-time resolution in this batch. It is not waivable by a container, a gate note, or a filing convenience.
    
    ### 0.3 Invariants that filing must preserve
    
    0.3.1 Whole-file claimable count: filing this batch must leave the whole-file claimable count unchanged. Batch 1b filing left it at 26. The filer must read the whole-file claimable count before filing and again after filing, and record both readings. If filing would change the count, stop. Do not file.
    
    0.3.2 No member is created, deleted, or silently dropped by re-partitioning. Every eligible member is accounted for exactly once, or is explicitly dispositioned under §3.7 with a named reason.
    
    0.3.3 No container in this batch is claimable at filing. Every container in this batch is filed as HELD / BLOCKED_SOURCE, claimable: false, strictly NOT READY_FOR_POOL, until its confirmation gate in §15 passes.
    
    0.3.4 No record is certified on a health check, a process-up signal, or its stale legacy evidence alone. No member is certified by its own author. no_auto_inherit_verified: true for every container.
    
    ---
    
    ## 1. Programme-wide rule — Claim Header: one deterministic live-host command, frozen before the probe
    
    ### 1.1 The rule
    
    1.1.1 Every claim-time resolution in this programme binds to ONE deterministic live-host command.
    
    1.1.2 That command's resolved path and sha256 are frozen into a Claim Header BEFORE the behavioural probe runs.
    
    1.1.3 No behavioural probe, battery, or live assertion in this batch may run before its Claim Header is frozen. A probe run without a frozen Claim Header is not evidence. It is not recorded as a PASS, a FAIL, or an INCOMPLETE. It is discarded, and the probe is re-run after freezing.
    
    1.1.4 One claim-time resolution means one command. A resolution must not be split across two commands, must not be re-resolved mid-probe to a different command, and must not be satisfied by an equivalent-looking command chosen at probe time. If the command, the resolved path, or the sha256 changes for any reason, the existing Claim Header is void, a new Claim Header is frozen, and the probe restarts from the beginning for that member.
    
    ### 1.2 Claim Header — required fields
    
    1.2.1 Every Claim Header must contain, at minimum:
    
    - claim_id: the member record ID the resolution belongs to — TO_BE_RESOLVED_AT_FILING for members of this batch.
    - claim_time_resolution: the exact resolution being claimed, in the member's own words, quoted verbatim from the member assertion.
    - live_host_command: the ONE deterministic live-host command, written exactly as executed, with no placeholders, no unexpanded variables, and no optional branches.
    - resolved_path: the fully resolved path the command binds to on the live host, after all symlinks, aliases, and relative-path resolution.
    - sha256: the SHA-256 of the resolved target, in 64-character lowercase hexadecimal, computed from the live host at claim time.
    - target_host: the live host the command runs on.
    - target_service: the live service the command probes.
    - frozen_at: the timestamp at which the header was frozen, before the probe.
    - frozen_by: the identity that froze the header.
    - probe_id: the probe, battery, or suite run the header belongs to, once assigned; the header is frozen before the probe_id is executed, not after.
    
    1.2.2 A Claim Header with a missing, estimated, remembered, or uncomputed resolved_path or sha256 is not frozen. It is a draft. No probe may run under it.
    
    1.2.3 The resolved_path and sha256 must be read from the live host at claim time. They must never be copied from a stale record, estimated from a historical observation, or invented to match an expected value. A historical observation in a member assertion — for example a timing class or a cold-start decomposition — is not a pinned bound and is not a substitute for a live-resolved path and sha256.
    
    ### 1.3 Freezing order — mandatory sequence
    
    1.3.1 The order is fixed and is not reorderable:
    
    1. Resolve the claim-time command on the live host.
    2. Resolve its path fully on the live host.
    3. Compute its sha256 from the live host.
    4. Write all Claim Header fields, including resolved_path and sha256.
    5. Freeze the Claim Header.
    6. Only then run the behavioural probe.
    7. Record the probe output against the frozen Claim Header, by claim_id and probe_id.
    
    1.3.2 Any probe output recorded before step 5 is not attributable to the Claim Header and must not be filed as evidence for that member.
    
    1.3.3 If a probe fails, times out, or is interrupted, the Claim Header remains frozen for that probe attempt and the failure is recorded against it. A retry under the same unchanged command, path, and sha256 reuses the same frozen Claim Header and records a new probe attempt. A retry under a changed command, path, or sha256 requires a new Claim Header under §1.1.4.
    
    ### 1.4 Blocked-source recovery under the Claim Header rule
    
    1.4.1 Every unrecovered fixture, bound, threshold, procedure, peer map, prompt pair, URL, asset list, or ruling that a member assertion depends on is entered in that container's blocked_source register and recovered verbatim from the live host or its source before execution. It is never invented, never estimated, and never approximated from memory.
    
    1.4.2 A blocked_source item is recovered only when its verbatim text or value, its source, and — where it is a command, file, or asset — its resolved path and sha256 are recorded. Recovery of a name without its verbatim definition is not recovery.
    
    1.4.3 A container whose blocked_source register is non-empty stays HELD / BLOCKED_SOURCE, claimable: false, until every item is recovered verbatim and the confirmation gate in §15 passes.
    
    ### 1.5 What the rule forbids
    
    1.5.1 No second live-host command may be substituted for the frozen command during a probe, including a shorter, faster, or locally available equivalent.
    
    1.5.2 No probe may be justified after the fact by a command resolved after the probe ran.
    
    1.5.3 No roll-up, summary, or batch-level verdict may substitute for a per-member Claim Header. Each member has its own Claim Header, even when members share a battery, a suite, or a proof route.
    
    ---
    
    ## 2. Container structure
    
    ### 2.1 One container per proof surface, except the standalone exception
    
    2.1.1 Each container in this batch is one re-partition child record in UNIVERSAL_TASKS.yaml, in the same form as the Batch 1b containers.
    
    2.1.2 A container holds members that share one proof surface. A member must not be placed in a container whose proof surface cannot execute its assertion.
    
    2.1.3 A member belongs to exactly one container in this batch. Zero overlap. Zero duplicates.
    
    ### 2.2 Container naming rule
    
    2.2.1 Container task IDs follow the Batch 1b pattern: the parent task ID plus the next unused re-partition letter for that parent, in alphabetical sequence.
    
    2.2.2 The filer must, at filing, read the live board, list every existing re-partition letter already used for each parent, and take the next unused letter. The expected continuation after Batch 1b is the next letter after the last letter used for that parent. If that letter is already in use on the live board, the filer takes the next unused letter after it. The filer must not reuse a letter and must not assume a letter is free.
    
    2.2.3 Container task IDs for this batch are therefore TO_BE_RESOLVED_AT_FILING, determined by the rule in §2.2.2. The design file and review file names for this batch follow the same rule, taking the next unused batch designation after Batch 1b.
    
    ### 2.3 Required container fields — exact structure
    
    2.3.1 Every container record must contain, in this order and with these exact field names:
    
    - task_id
    - design_status: BLOCKED_SOURCE
    - claimable: false
    - repartition_provenance
    - repartition_gate
    - blocked_source
    - partial_scope_note (where a partial-scope member exists in the container; otherwise omitted, and its absence means no partial-scope member)
    - per_member_verdict_rule (where the container shares one battery; otherwise omitted)
    - title
    - original_claim
    - canonical_claim
    - member_assertions (one entry per member, verbatim from the parent record)
    - acceptance_criteria (AC-01, AC-02, AC-03, shared by all members of the container)
    - evidence_keys
    - evidence_contract
    - no_auto_inherit_verified: true
    - live_proof_route
    - notes_for_gemini
    
    2.3.2 No container may add a top-level field, rename a field, or drop a required field. A missing field is a filing failure, not a filing variation.
    
    ### 2.4 repartition_provenance — required fields
    
    2.4.1 Every container's repartition_provenance must contain:
    
    - repartition_of: the parent task ID — TO_BE_RESOLVED_AT_FILING.
    - repartition_per: the design source for this batch, naming the design file and the recovery plan it applies under, in the same form as Batch 1b.
    - partition: the shared proof surface for this container, in one sentence.
    - members: the complete member list for this container, in deterministic order — TO_BE_RESOLVED_AT_FILING.
    - supersedes: the superseded sibling parent records collectively, with the sibling re-partition children named — TO_BE_RESOLVED_AT_FILING.
    - text_scoping: 'problem_statement / user_impact / desired_outcome / original_claim / canonical_claim / scope / approach / fixtures scoped from the parent record to this child's members and proof surface by the filer at re-partition application (member + count substitutions only); member assertions are verbatim from the parent record as filed and the shared AC texts are verbatim except the member-count figures.'
    - status_note: 'Filed [filing date] as HELD / BLOCKED_SOURCE per the re-partition gate §7: strictly NOT READY_FOR_POOL; claimable: false. Unblocks when every item in this record's blocked_source register is recovered verbatim and the record passes a confirmation gate.'
    
    2.4.2 Member-count and member-list substitutions are the only permitted text changes when scoping a parent text to a child. No other wording change is permitted in a scoped text.
    
    ### 2.5 repartition_gate — required fields
    
    2.5.1 Every container's repartition_gate must contain:
    
    - gate_file: the gate review file for this batch — TO_BE_RESOLVED_AT_FILING.
    - gated_at: the gate date, in YYYY-MM-DD form.
    - reviewer: the gate reviewer lane, in the same form as Batch 1b.
    - verdict: READY TO FILE AS HELD / BLOCKED_SOURCE
    - ready_for_pool: false
    
    2.5.2 No container may be filed with a different verdict, or with ready_for_pool: true, under this specification.
    
    ### 2.6 blocked_source — required form
    
    2.6.1 blocked_source is a list. Each item names one unrecovered fixture, bound, threshold, procedure, peer map, prompt pair, URL, asset list, or ruling, names the member it blocks, and states that it must be recovered verbatim from source before execution.
    
    2.6.2 An item that does not name its member, or that states a value instead of requiring its verbatim recovery, is not a valid blocked_source item. The filer must rewrite it before filing.
    
    2.6.3 The blocked_source register is the container's fixture-recovery checklist. It is the only place an unrecovered item may live. An unrecovered item must never be hidden in a note, a title, or a member assertion.
    
    ---
    
    ## 3. Membership rules — deterministic, resolved at filing
    
    ### 3.1 Eligible pool — definition
    
    3.1.1 The eligible pool for this batch is determined at filing, from the live board and UNIVERSAL_TASKS.yaml, by all of the following conditions together. A record is eligible only if it satisfies every condition:
    
    (a) It is a legacy VERIFIED record whose live fix requires fresh live re-certification under the Batch 1b programme; and
    (b) It was a member of a Batch 1b parent, or of a successor parent created by a Batch 1b filing, and it was not accounted for in Batch 1b containers 01C, 01D, 01E, or 02C; and
    (c) It is not already VERIFIED independently by a completed, gated re-certification; and
    (d) It is not already assigned to another live re-partition child; and
    (e) It is not dispositioned CLOSE_SUPERSEDED, and no CLOSE_SUPERSEDED ruling governs it; and
    (f) Its member assertion is recoverable verbatim from its parent record as filed.
    
    3.1.2 The eligible pool count is TO_BE_RESOLVED_AT_FILING. The eligible member IDs are TO_BE_RESOLVED_AT_FILING. The filer must list the pool, with one line per record, showing for each record which of conditions (a)–(f) it satisfies and, for any record excluded, which condition it fails.
    
    ### 3.2 Deterministic ordering
    
    3.2.1 Sort the eligible pool by legacy_id in ascending lexicographical order. That order is the filing order, the partition order, and the receipt order. No other ordering is permitted.
    
    3.2.2 Where two records share a legacy_id, stop. That is a duplicate. Do not file. Resolve the duplicate on the live board first.
    
    ### 3.3 Partition by shared proof surface
    
    3.3.1 Partition the sorted eligible pool by shared proof surface, in this priority order:
    
    1. Live chat execution / provider-policy routing / turn controls.
    2. Conversation history / persistence / recall / delegated reads.
    3. Live voice acceptance battery (LiveKit rooms, token dispatch, voice delegation, split-STT handling).
    4. Standalone browser response probe against the production website.
    5. Any further proof surface that appears in the eligible pool at filing, named in one sentence by the filer, only if no member in it shares a proof surface with any member in surfaces 1–4.
    
    3.3.2 A member is assigned to the first surface in that priority order whose probe can execute its assertion. A member whose assertion requires two surfaces is assigned to the surface that executes its primary behavioural leg, and the secondary leg is recorded as a partial-scope note under §12.1 or as a blocked_source item, never silently dropped.
    
    3.3.3 The proof-surface assignment for each member, and the reason for it, must be recorded in the filing record. An assignment without a reason is not a valid assignment.
    
    ### 3.4 Container size — floor and cap
    
    3.4.1 Maximum: 6 members per container. No container in this batch may hold more than 6 members.
    
    3.4.2 Minimum for a shared-surface container: 5 members. A shared-surface container with fewer than 5 members is a floor violation, unless it is the final remainder container for that surface under §3.4.3.
    
    3.4.3 Remainder rule: if a proof surface has more than 6 eligible members, split it in sorted order into successive containers of 6, and the final container for that surface holds the remainder. The remainder container may hold fewer than 5 members, and that is permitted only as a remainder, and only when no other eligible member for that surface exists to fill it. The filer must record that the remainder is a remainder and state the remainder count.
    
    3.4.4 Standalone exception: a container with exactly 1 member is permitted only when that member shares no proof surface with any other eligible member, and its proof is a distinct standalone probe — in the Batch 1b pattern, a standalone browser response probe against the production website. A singleton container for any other reason is a floor violation. A singleton container must carry the standalone disposition in its title, canonical_claim, and AC-03, in the Batch 1b 01E form, including the honest CLOSE_SUPERSEDED alternative where the current production build no longer exhibits the claimed behaviour at all.
    
    3.4.5 The number of containers in this batch is TO_BE_RESOLVED_AT_FILING, determined by §§3.3–3.4 from the eligible pool at filing.
    
    ### 3.5 Zero overlap, zero loss
    
    3.5.1 The union of all containers' member lists must equal the eligible pool exactly. Every eligible member appears exactly once.
    
    3.5.2 The filer must prove this at filing with a count check: sum of container member counts equals the eligible pool count, and the count of distinct member IDs across all containers equals the same number. If either check fails, do not file.
    
    3.5.3 No member may be moved between containers after filing without a new gate. A move is a re-partition, not a correction.
    
    ### 3.6 Member assertions — verbatim
    
    3.6.1 Each member's assertion is copied verbatim from its parent record as filed, under its legacy_id, in the container's member_assertions list.
    
    3.6.2 No assertion may be paraphrased, shortened, strengthened, weakened, or updated to a live-host value at filing. Live-host values belong in the Claim Header and the probe receipt, not in the assertion.
    
    3.6.3 Where a member assertion in the parent record is line-wrapped, truncated, or otherwise not separately readable at filing, the filer must mark that assertion's tail TO_BE_CITED from UNIVERSAL_TASKS.yaml, with the line range, at filing, and must not invent its continuation. The Batch 1b precedent is container 02C's canonical_claim, whose tail is TO_BE_CITED from UNIVERSAL_TASKS.yaml lines 5386–5551 at filing; the same rule governs any such text in this batch.
    
    ### 3.7 Explicit dispositions — what is not a member
    
    3.7.1 A record that satisfies §3.1(a)–(e) but fails §3.1(f) is not a member of this batch. It is recorded in the filing record as BLOCKED_SOURCE, with the unrecovered text named, and it is not counted in any container.
    
    3.7.2 A record excluded because the current production build no longer exhibits the claimed behaviour at all is dispositioned CLOSE_SUPERSEDED, not passed, not held, and not counted as a member. The probe evidence that supports the CLOSE_SUPERSEDED disposition must be filed with the disposition.
    
    3.7.3 A record excluded for any other reason must be named, with its reason, in the filing record. An unnamed exclusion is a loss, and filing must stop until it is named.
    
    ---
    
    ## 4. Claim-header requirements
    
    ### 4.1 Per-member Claim Header
    
    4.1.1 Each member in this batch has its own Claim Header, frozen under §1 before its behavioural probe runs, even when members share a battery, a suite, a container, or a proof route.
    
    4.1.2 The Claim Header is filed with the member's probe receipt. A receipt without its member's frozen Claim Header is incomplete evidence.
    
    4.1.3 The Claim Header fields are those in §1.2. The filer and the verifier must both check, before the probe, that resolved_path and sha256 are present, are 64-character lowercase hexadecimal for sha256, and were read from the live host.
    
    ### 4.2 One command per resolution
    
    4.2.1 The live_host_command in a Claim Header is the single deterministic command that resolves the claim-time resolution. It must be written exactly as executed.
    
    4.2.2 Where a resolution requires a command with arguments, the arguments are part of the command and part of the frozen header. A change to an argument is a change to the command.
    
    4.2.3 Where a resolution is a file, an asset, or a fixture, the command is the deterministic live-host command that resolves it, and the resolved_path and sha256 are those of the resolved target. The file, asset, or fixture is never claimed by name alone.
    
    ### 4.3 Claim Header and blocked_source
    
    4.3.1 A member whose assertion depends on a blocked_source item has no complete Claim Header until that item is recovered verbatim under §1.4. The probe for that member must not run until recovery.
    
    4.3.2 Recovery of a blocked_source item and freezing of the Claim Header are separate steps. Recovery supplies the verbatim definition; freezing binds the live-host command, path, and sha256. Both must be recorded.
    
    ### 4.4 Claim Header and the probe receipt
    
    4.4.1 The host JSON receipt for a container must contain, for each member, the member's frozen Claim Header reference — claim_id, live_host_command, resolved_path, and sha256 — alongside that member's PASS/FAIL verdict and probe output excerpt.
    
    4.4.2 A receipt entry that lacks its Claim Header reference is missing evidence. The member is INCOMPLETE, never certified, until the receipt is corrected by a re-run under a frozen header, not by editing the receipt.
    
    ---
    
    ## 5. Container shared texts — title, original_claim, canonical_claim
    
    ### 5.1 Title — template
    
    5.1.1 A shared-surface container's title follows the Batch 1b form:
    
    'Batch-certify [N] legacy FRIDAY [domain] fixes on FRIDAY-Server (re-partition [letter] of [parent task ID] — [proof surface]): fresh per-task behavioural assertions, CI links, and independent verdicts'
    
    where [N] is the container's member count, [letter] is the container's re-partition letter, [parent task ID] is the parent, and [domain] and [proof surface] name the container's domain and proof surface.
    
    5.1.2 A standalone container's title follows the Batch 1b 01E form:
    
    'Certify [member ID] standalone (re-partition [letter] of [parent task ID]): [behaviour] proven by a [standalone probe] — or CLOSE_SUPERSEDED'
    
    5.1.3 A voice-battery container's title follows the Batch 1b 02C form, naming the one live acceptance battery on FRIDAY-Server.
    
    ### 5.2 original_claim — template
    
    5.2.1 A shared-surface container's original_claim follows the Batch 1b form:
    
    '[N] of the [total] legacy VERIFIED records (see legacy_source_ids) whose live fixes were self-verified in the [era] era.'
    
    where [N] is the container's member count, [total] is the parent's legacy total, and [era] is the parent record's era as filed. The filer must copy [total] and [era] from the parent record, not from memory.
    
    5.2.2 A standalone container's original_claim follows the Batch 1b 01E form, with N = 1.
    
    ### 5.3 canonical_claim — template
    
    5.3.1 A shared-surface container's canonical_claim follows the Batch 1b form:
    
    'When a non-author verifier runs the per-member behavioural assertions for the [N] members of this child ([member IDs in sorted order]) against the live FRIDAY on FRIDAY-Server, every member's claimed behaviour must still hold, satisfying: the host JSON receipt contains one explicit PASS/FAIL assertion per legacy_id with its probe output, without any member being certified on a health check, a process-up signal, or its stale legacy evidence alone.'
    
    5.3.2 A voice-battery container's canonical_claim follows the Batch 1b 02C form, naming the voice acceptance battery and the live FRIDAY voice line on FRIDAY-Server. Where any part of the canonical_claim text is not separately readable at filing, §3.6.3 applies: mark it TO_BE_CITED from UNIVERSAL_TASKS.yaml with its line range at filing, and do not invent its continuation.
    
    5.3.3 A standalone container's canonical_claim follows the Batch 1b 01E form, naming the standalone probe, the live production site, the expected observable result, and the honest CLOSE_SUPERSEDED alternative where the current production build no longer exhibits the claimed behaviour at all.
    
    5.3.4 No canonical_claim may promise a PASS. A canonical_claim states what must still hold, and what evidence must show it. The verdict is recorded after the probe, per member, under AC-03.
    
    ---
    
    ## 6. Acceptance criteria — shared three-AC shape
    
    ### 6.1 AC-01 — Fresh execution against the live host
    
    6.1.1 Every container in this batch carries AC-01 in the Batch 1b form, with the member count substituted for that container:
    
    - ac_id: AC-01
    - description: Every member assertion is executed fresh against the live host (for a voice container: executed fresh in the live battery; for a standalone container: executed fresh against the live production site)
    - given: The live FRIDAY services on FRIDAY-Server (for a voice container: the live FRIDAY voice line on FRIDAY-Server in a calm window; for a standalone container: the current production FRIDAY site)
    - when: The certification probe suite runs (for a voice container: the acceptance battery runs; for a standalone container: the standalone probe runs against the live page and every asset it preloads or references)
    - then: Each of the [N] legacy IDs receives an explicit PASS or FAIL with its probe output recorded
    - measurable_assertion: The host JSON receipt contains exactly [N] per-legacy_id entries, each with assertion text, probe output excerpt, and PASS/FAIL; no entry rests on /health, process state, or legacy evidence alone (for a voice container: each entry also carries evidence excerpts — transcript lines, journal lines, timings; for a standalone container: the probe receipt lists every probed asset URL with its HTTP status and content type plus the computed-style evidence)
    - evidence_to_capture: The JSON receipt file (path + hash) and the probe suite output (for a standalone container: the probe receipt — probed URLs, statuses, content types, computed styles — and its capture timestamp)
    - failure_condition: Any member missing from the receipt, asserted without fresh probe output, or passed on a health/process signal (for a standalone container: any required asset failing, a required font falling back, evidence limited to a local build — or a PASS claimed after the probe showed the behaviour is no longer present)
    
    6.1.2 AC-01 is not satisfied by a receipt that contains fewer than [N] entries, by an entry without probe output, or by an entry whose Claim Header reference is missing under §4.4.
    
    ### 6.2 AC-02 — CI links backfilled for every member
    
    6.2.1 Every container carries AC-02 in the Batch 1b form:
    
    - ac_id: AC-02
    - description: CI links backfilled for every member (for a standalone container: CI link confirmed for the member)
    - given: The [N] legacy PRs on GitHub (for a standalone container: the member's legacy PR on GitHub)
    - when: The read-only GitHub API backfill runs (for a standalone container: the read-only GitHub API confirmation runs)
    - then: Each member record gains a real CI run URL for a real Actions run that tested that member's merged implementation SHA
    - measurable_assertion: [N] of [N] members carry a valid actions/runs URL for a run that tested their merged implementation SHA; a member with no run is INCOMPLETE, never certified
    - evidence_to_capture: Per-member CI link list (for a standalone container: the member CI link)
    - failure_condition: Any member without a real CI run URL for its merged implementation SHA, an unrelated run, or an unverified SHA — the member stays INCOMPLETE
    
    6.2.2 No CI waiver is permitted in this batch. For a live-test record with no code change, use the deployed implementation's merged SHA and run its relevant test suite against that SHA, in the Batch 1b VOI-007 form. A missing run is a missing evidence piece. A standalone ruling text on a member's CI treatment, where one is required, is a blocked_source item until it is recovered and confirmed at the confirmation gate; the filed parent record's no-CI-waiver correction governs until then.
    
    ### 6.3 AC-03 — Independent verdicts; failures split out, never papered over
    
    6.3.1 Every shared-surface and voice container carries AC-03 in the Batch 1b form:
    
    - ac_id: AC-03
    - description: Independent verdicts recorded; failures split out, never papered over
    - given: The completed receipt and CI list
    - when: A non-author verifier reviews the batch
    - then: Each PASS member gains its independent verdict; each FAIL member is split into its own named fix task and stays uncertified
    - measurable_assertion: Verdict count == [N]; FAIL members have spawned fix-task IDs recorded in the batch record
    - evidence_to_capture: Verdict lines per member; fix-task IDs for any FAIL
    - failure_condition: Any member certified by its own author, or any FAIL silently carried as PASS
    
    6.3.2 A standalone container carries AC-03 in the Batch 1b 01E form, with the verdict options PASS, FAIL (split into its own named fix task), or CLOSE_SUPERSEDED if the current production build no longer exhibits the claimed behaviour, and with measurable_assertion: Verdict count == 1, recorded by a verifier != the task owner.
    
    6.3.3 A verdict is recorded per member, by a verifier who is not the task owner. A batch-level verdict, a roll-up verdict, or a verdict that covers more than one member is not a valid AC-03 verdict.
    
    ---
    
    ## 7. Evidence contract
    
    ### 7.1 evidence_keys — exact five
    
    7.1.1 Every container carries exactly these five evidence_keys, in this order:
    
    - merged_commit_sha
    - ci_run_url
    - deploy_proof
    - live_behavioral_probe
    - independent_verdict
    
    7.1.2 No container may add, remove, rename, or reorder an evidence key.
    
    ### 7.2 evidence_contract — exact text
    
    7.2.1 Every container carries this evidence_contract, in the Batch 1b form:
    
    'Production verification requires all 5 evidence_keys; the non_author_verdict key must be satisfied by a verifier != the task owner.'
    
    7.2.2 For a voice container, and for any container with a live-test member, the contract also carries the Batch 1b 02C no-CI-waiver sentence:
    
    'No CI waiver: for [live-test member ID] use the deployed [implementation] merged SHA and run its relevant test suite against that SHA; a missing run is a missing evidence piece.'
    
    with the member ID and implementation filled from the live board at filing — TO_BE_RESOLVED_AT_FILING where the member is not yet known.
    
    ### 7.3 no_auto_inherit_verified
    
    7.3.1 Every container carries no_auto_inherit_verified: true.
    
    7.3.2 No member in this batch inherits VERIFIED from its legacy record, from its parent, from a sibling container, or from a previous batch. VERIFIED is earned only by AC-01, AC-02, and AC-03 passing for that member, under a frozen Claim Header, after the confirmation gate.
    
    ---
    
    ## 8. Live proof routes
    
    ### 8.1 Required live_proof_route fields
    
    8.1.1 Every container carries a live_proof_route with exactly these fields:
    
    - proof_route_id
    - proof_mode: PRODUCTION_LIVE
    - target_host
    - target_server
    - target_service
    - target_environment: production
    - entrypoint
    - trigger
    - input_fixture
    - expected_observable_result
    - verification_method
    - evidence_destination
    - safety_constraints
    - cleanup_procedure
    - notes_for_gemini
    
    8.1.2 proof_route_id follows the Batch 1b pattern: PR-CERT[batch][container]-LIVE-01, with the batch and container designations filled at filing — TO_BE_RESOLVED_AT_FILING.
    
    8.1.3 target_host and target_server are FRIDAY-Server for every container in this batch, unless the container is a standalone production-site probe, in which case target_host and target_server remain FRIDAY-Server and target_service names the FRIDAY production website (console), in the Batch 1b 01E form.
    
    ### 8.2 Proof-route templates by surface
    
    8.2.1 Live chat / provider routing / turn controls — in the Batch 1b 01C form: target_service is the FRIDAY chat service, provider pool, routing policy; entrypoint is the production chat endpoint and the FRIDAY journal, probed by the certification suite; trigger is a verifier-executed certification run; input_fixture is the member assertions in the record, live FRIDAY state plus the suite's seeded test facts; expected_observable_result is a host JSON receipt with one PASS/FAIL assertion per legacy_id, each backed by fresh probe output; verification_method is that a non-author verifier runs or witnesses the suite and signs per-member verdicts; evidence_destination is the host JSON receipt on FRIDAY-Server plus the batch evidence pack on the board record; safety_constraints are that seeded facts are novel and harmless and are forgotten afterwards, no service restart in this child, no config edits, credentials never printed; cleanup_procedure is to forget all seeded test facts and read the store back clean.
    
    8.2.2 History / persistence / recall / delegated reads — in the Batch 1b 01D form: target_service is the FRIDAY chat service, history store, recall seam; entrypoint is the production chat and history endpoints and the FRIDAY journal, probed by the certification suite; trigger is a verifier-executed certification run, including one planned FRIDAY.service restart for the history legs; input_fixture is the member assertions in the record, live FRIDAY state plus the suite's seeded test facts and a >=12-exchange history fixture; safety_constraints add that the single service restart is planned, announced in the run log, and executed in a quiet window; cleanup_procedure adds that the restart legs restore full service before the suite ends.
    
    8.2.3 Live voice acceptance battery — in the Batch 1b 02C form: target_service is the FRIDAY voice worker (LiveKit) plus token endpoint; entrypoint is real LiveKit voice calls driven by the FRD-005 acceptance harness against the production voice worker, plus the production token endpoint; trigger is a verifier-executed battery in a calm window; input_fixture is the member assertions in the record, harness voice turns including the scripted split-fragment utterance where the members require it, and the live Stratex snapshot as the delegation answer key; expected_observable_result is a host JSON receipt with one PASS/FAIL assertion per legacy_id, backed by transcripts, journal lines, and measured timings; verification_method is that a non-author verifier witnesses the battery and reconciles transcripts and journals against each assertion; safety_constraints are harness calls only — owner calls never used — test facts novel and forgotten afterwards, no config or provider changes, credentials never printed; cleanup_procedure is to forget the battery's test fact and read the store back clean, and close all harness sessions.
    
    8.2.4 Standalone browser response probe — in the Batch 1b 01E form: target_service is the FRIDAY production website (console); entrypoint is the live production page and the asset URLs it preloads or references, probed by a browser response probe; trigger is a verifier-executed probe against the live production page; input_fixture is the single member assertion in the record and the live production page as served today; expected_observable_result is a probe receipt listing each referenced asset with HTTP 200 and a font content type, plus computed-style evidence — or the finding that the current build preloads none, which dispositions the member CLOSE_SUPERSEDED; safety_constraints are read-only probe against production, no config, build, or font changes, credentials never printed; cleanup_procedure is none — the probe writes nothing and changes nothing.
    
    8.2.5 Any further proof surface under §3.3.1(5) must define its live_proof_route in the same field structure, with its own entrypoint, trigger, input_fixture, expected_observable_result, verification_method, evidence_destination, safety_constraints, and cleanup_procedure, and must state why no existing surface can execute its members. The filer must not copy a proof route from another surface and rename it.
    
    ### 8.3 notes_for_gemini
    
    8.3.1 Every container's notes_for_gemini must carry the gate conditions that apply to that container, and must state: 'The blocked_source register is this child's fixture-recovery checklist — every item must be recovered verbatim before the confirmation gate.'
    
    8.3.2 A voice-battery container's notes_for_gemini must also carry the §6 per-member verdict logging condition and must name any standalone designs that govern legs inside the shared battery, in the Batch 1b 02C form, with their proof routes and their share of the container's hours — TO_BE_RESOLVED_AT_FILING where those designs are not yet known.
    
    8.3.3 A container with a partial-scope member must carry the partial-scope condition in its notes_for_gemini, in the Batch 1b 01C §5 form.
    
    ---
    
    ## 9. Sizing
    
    ### 9.1 BATCH_CERTIFY cap
    
    9.1.1 Every container in this batch must be within the ≤6h BATCH_CERTIFY cap. A container whose sizing exceeds 6h must be split under §3.4 before filing. A container must never be filed over cap on the ground that its members share a battery.
    
    9.1.2 Sizing per container is TO_BE_RESOLVED_AT_FILING, determined from the live board at filing by the same sizing method used for Batch 1b, and recorded per container in hours, with the total for the batch as the sum of the containers.
    
    9.1.3 Batch 1b precedent, for sizing method only and not as a member of this batch: 01C 5.75h, 01D 5.75h, 01E 2.0h S, 02C 5.5h; total 19.0h, all within bounds. This batch must record its own sizing in the same form, and must not copy Batch 1b's hours onto different members.
    
    ### 9.2 Shared-battery sizing
    
    9.2.1 Where members share one sequential battery, the battery's hours are the container's hours, shared by its members, not multiplied by the member count. Each member's leg inside the battery must still be logged independently under §12.3, and any standalone design governing a leg inside the battery must state its share of the container's hours.
    
    9.2.2 A shared battery does not reduce the per-member evidence requirement. Every member still requires its own Claim Header, its own receipt entry, its own CI link, and its own independent verdict.
    
    ---
    
    ## 10. Lineage — supersession and closure
    
    ### 10.1 Parents superseded
    
    10.1.1 Each container's repartition_provenance.supersedes names the superseded sibling parent records collectively, with the sibling re-partition children — TO_BE_RESOLVED_AT_FILING.
    
    10.1.2 The parents superseded by this batch are filed as SUPERSEDED_BY_SPLIT. The filer must record the supersession on each parent, pointing to the new children collectively.
    
    ### 10.2 Earlier parents closed
    
    10.2.1 The earlier parent records that this batch's parents replace are filed as CLOSE_SUPERSEDED, collectively pointing to the new children — in the Batch 1b form, where 01A/01B and 02A/02B were CLOSE_SUPERSEDED, collectively pointing to 01C/01D/01E and 02C. The exact earlier parents for this batch are TO_BE_RESOLVED_AT_FILING.
    
    10.2.2 A parent filed as CLOSE_SUPERSEDED must not be used as the sole home of a live observation, ruling, or allocation after closure. §12.2 applies.
    
    ### 10.3 Unrecovered old allocations
    
    10.3.1 Unrecovered old allocations are honestly BLOCKED_SOURCE. They are not silently dropped, not estimated, and not re-assigned to a new container on the ground that they are old.
    
    10.3.2 An unrecovered old allocation that belongs to a member in this batch is entered in that member's container blocked_source register. An unrecovered old allocation that belongs to no member in this batch is recorded in the filing record as BLOCKED_SOURCE, with its parent named.
    
    ---
    
    ## 11. Design file and review file
    
    ### 11.1 Design file
    
    11.1.1 The design for this batch is filed in the programme's design file, taking the next unused batch designation after Batch 1b, in the same form as reviews/chatgpt-batch1b-cert-repartition-2026-12-04.md. The exact file name is TO_BE_RESOLVED_AT_FILING.
    
    11.1.2 The design file must contain the full re-partition design for every container in this batch, including every proof route, before the gate is requested.
    
    ### 11.2 Gate file
    
    11.2.1 The gate for this batch is filed in the programme's review file, taking the next unused gate designation after the Gemini 1 Batch 1b gate, in the same form as reviews/gemini1-batch1b-repartition-gate-2026-12-04.md. The exact file name, gate date, and reviewer lane are TO_BE_RESOLVED_AT_FILING.
    
    11.2.2 The full gate reply text stays in the gate conversation. The gate file carries the verdict and the adopted conditions, in the same form as the Batch 1b gate file.
    
    ---
    
    ## 12. Adopted conditions carried forward
    
    ### 12.1 Partial-scope certification — the §5 rule
    
    12.1.1 A member whose assertion has a sub-leg that was never live-exercised, or whose approved safe procedure is unrecovered, is partial-scope certified only in its container. The unexercised or unrecovered sub-leg is EXCLUDED and stays BLOCKED_SOURCE.
    
    12.1.2 The exclusion must be recorded in the container's partial_scope_note, naming the member, the sub-leg, and the unrecovered procedure, and stating that full VERIFIED for that member stays blocked until the sub-leg resolves or the owner explicitly waives it.
    
    12.1.3 The sub-leg is never silently passed. A receipt that passes the member without naming the excluded sub-leg is not a valid receipt for that member.
    
    12.1.4 A partial-scope member's canonical_claim, AC-01, and AC-03 apply to the certified scope only. The excluded sub-leg is not part of the certified scope.
    
    ### 12.2 Standalone MANUAL_OWNER_OBSERVATION — the §4 rule
    
    12.2.1 A live MANUAL_OWNER_OBSERVATION sitting solely on a closed SUPERSEDED_BY_SPLIT parent is an orphan risk. It must not be silently dropped when closed parents are filtered out.
    
    12.2.2 The adopted change, carried forward from Batch 1b §4: register each such observation as a standalone MANUAL_OWNER_OBSERVATION item linked back to its parent, so it cannot be silently dropped when closed parents are filtered out. In Batch 1b this was V1-AC-04, filed as a DRAFT standalone MANUAL_OWNER_OBSERVATION item linked back to the VOI parent. In this batch, any observation in the same position is registered in the same way — the observation ID is TO_BE_RESOLVED_AT_FILING, determined from the live board at filing.
    
    12.2.3 Keeping such an observation off a container — blocks_children: false — is right where the observation does not belong to that container's proof surface. The standalone registration in §12.2.2 is what makes that separation safe. The filer must not delete the observation, and must not attach it to a container merely to keep it visible.
    
    ### 12.3 Per-member verdict logging in a shared battery — the §6 rule
    
    12.3.1 Where a container shares one sequential battery, each member's route receipt and PASS/FAIL verdict must be logged independently inside that container's evidence bundle.
    
    12.3.2 No roll-up may hide a member failure behind another member's pass. In particular, a dispatch fail-closed failure may not be hidden behind a room pass, in the Batch 1b 02C form. The same rule applies, by analogy, to every shared battery in this batch: no member's failure may be hidden behind any other member's pass.
    
    12.3.3 The container must carry a per_member_verdict_rule field stating this rule in its own words, naming the members it protects where they are known, and the gate must adopt it as a condition before filing.
    
    ---
    
    ## 13. Gate criteria — Gemini gate §§1–7, adapted to this batch
    
    ### 13.1 Gate standard
    
    13.1.1 This batch must pass the same gate standard as Batch 1b, section by section. The gate verdict for this batch must be READY TO FILE AS HELD / BLOCKED_SOURCE, with any REVISE adopted into the records before filing, in the Batch 1b form.
    
    13.1.2 A gate verdict of READY_FOR_POOL, or a filing as READY_FOR_POOL, is not available under this specification. The only filing verdict is READY TO FILE AS HELD / BLOCKED_SOURCE.
    
    ### 13.2 §1 Partition validity — READY required
    
    13.2.1 The gate must verify: the member counts sum to the eligible pool count, zero duplicates, zero overlap, every eligible member accounted for exactly once or explicitly dispositioned under §3.7, and coherent proof surfaces for every container.
    
    13.2.2 A partition that leaves an eligible member unaccounted for, or that places a member in a container whose proof surface cannot execute its assertion, is not READY.
    
    ### 13.3 §2 Sizing — READY required
    
    13.3.1 The gate must verify: every container is within the ≤6h BATCH_CERTIFY cap, the per-container hours are recorded, and the batch total is the sum of the containers.
    
    13.3.2 A container over cap, or a sizing copied from Batch 1b onto different members, is not READY.
    
    ### 13.4 §3 Lineage — READY required
    
    13.4.1 The gate must verify: parents SUPERSEDED_BY_SPLIT, earlier parents CLOSE_SUPERSEDED collectively pointing to the new children, and unrecovered old allocations honestly BLOCKED_SOURCE.
    
    13.4.2 A lineage that drops an old allocation, or that points a closed parent to a child that does not hold its members, is not READY.
    
    ### 13.5 §4 Separation and standalone registration — REVISE if applicable, adopted
    
    13.5.1 The gate must check every live MANUAL_OWNER_OBSERVATION sitting solely on a closed SUPERSEDED_BY_SPLIT parent, and must require its standalone registration under §12.2 where one exists.
    
    13.5.2 Keeping such an observation off a container is right where it does not belong there. The gate must not require it to be attached to a container. It must require the standalone registration instead.
    
    ### 13.6 §5 Partial-scope — READY with execution note, adopted
    
    13.6.1 The gate must check every partial-scope member, and must require its partial_scope_note under §12.1, recording the member as partial-scope certified only, with full VERIFIED blocked until the sub-leg resolves or the owner explicitly waives it.
    
    13.6.2 A partial-scope member without a partial_scope_note, or with a note that does not name the excluded sub-leg, is not READY.
    
    ### 13.7 §6 Shared-battery claim — READY with condition, adopted
    
    13.7.1 The gate must check every shared-battery container, and must require per-member verdict logging under §12.3 as a condition, with each member's route receipt and PASS/FAIL verdict logged independently inside the container's evidence bundle.
    
    13.7.2 A shared-battery container without a per_member_verdict_rule, or with a roll-up verdict, is not READY.
    
    ### 13.8 §7 Filing timing — READY required
    
    13.8.1 The gate must require: file all children NOW as HELD / BLOCKED_SOURCE, strictly NOT READY_FOR_POOL; filing locks the member lineage, closes the superseded parents, and tracks the fixture-recovery checklist — the blocked_source registers of all containers in this batch — while all containers stay unclaimable until fixtures recover and verbatim specs confirm.
    
    13.8.2 Filing timing is not deferred to a later batch. The lineage lock in §13.8.1 is the purpose of filing as HELD. A batch that is designed but not filed does not lock its lineage.
    
    ---
    
    ## 14. Filing sequence
    
    ### 14.1 Filing order — fixed
    
    14.1.1 File in this order, and do not reorder the steps:
    
    1. Resolve the eligible pool, the member lists, the container letters, and the sizing from the live board under §§2–3 and 9. Record the resolution, with the live-board reading date and the whole-file claimable count before filing.
    2. Write the design file under §11.1, with the full design for every container.
    3. Obtain the gate under §13, with the gate file under §11.2. Adopt every REVISE into the records before filing.
    4. Create every container in UNIVERSAL_TASKS.yaml, in the exact structure in §2.3, with design_status: BLOCKED_SOURCE and claimable: false.
    5. File every standalone MANUAL_OWNER_OBSERVATION item required by §12.2 as DRAFT, linked back to its parent.
    6. CLOSE_SUPERSEDE the earlier parents under §10.2, collectively pointing to the new children.
    7. File the parents superseded by this batch as SUPERSEDED_BY_SPLIT under §10.1.
    8. Re-point every member record to its new container.
    9. Verify the count checks in §3.5.2 and the whole-file claimable count in §0.3.1. Record both readings after filing.
    10. Record the filing record: the filing date, the gate file, the container IDs, the member lists, the sizing, the blocked_source registers, and the whole-file claimable count before and after filing.
    
    14.1.2 If any step fails, stop. Do not file the remaining steps. Do not file a partial batch. A partial filing is a mixed-state filing, and §16 applies.
    
    ### 14.2 Filing locations
    
    14.2.1 The containers are created in UNIVERSAL_TASKS.yaml. The design is filed in the design file under §11.1. The gate is filed in the gate file under §11.2.
    
    14.2.2 A pre-repartition design file that contains the parent designs must be checked and NOT used as the source for the re-partition text, where the YAML re-partition records contain the current design text — in the Batch 1b form, where BATCH1B_DESIGNS.md contained the pre-repartition parent designs and was checked and NOT used, because the YAML re-partition records contained the current re-partition design text including every proof route. The same check applies to this batch: the filer must state which file was checked and not used, and why.
    
    ### 14.3 What filing does and does not do
    
    14.3.1 Filing locks the lineage, closes the superseded parents, re-points the members, and tracks the fixture-recovery checklist.
    
    14.3.2 Filing does not make any container claimable. Filing does not certify any member. Filing does not recover any blocked_source item. Filing does not change the whole-file claimable count. Filing does not change the production-verified count.
    
    14.3.3 Production-verified count: Batch 1b filing left it unchanged at 6. This batch's filing must also leave it unchanged, and the filer must record the production-verified count before and after filing. If filing would change it, stop. Do not file.
    
    ---
    
    ## 15. Confirmation gate — unblocking
    
    ### 15.1 Unblocking conditions
    
    15.1.1 A container in this batch unblocks only when every item in its blocked_source register is recovered verbatim under §1.4, and the container passes a confirmation gate.
    
    15.1.2 The confirmation gate must verify, for that container: every blocked_source item recovered verbatim with its source recorded; every member's Claim Header frozen under §1 before its probe; every member's probe receipt complete under AC-01; every member's CI link complete under AC-02; and every member's independent verdict recorded under AC-03.
    
    15.1.3 A container that has recovered some but not all blocked_source items stays HELD / BLOCKED_SOURCE. Partial recovery does not partially unblock a container.
    
    ### 15.2 What unblocking does not do
    
    15.2.1 Unblocking a container does not certify its members. Certification requires AC-01, AC-02, and AC-03 to pass for each member, under a frozen Claim Header, with a non-author verifier.
    
    15.2.2 A member that FAILs stays uncertified and is split into its own named fix task under AC-03. A member that is INCOMPLETE stays INCOMPLETE, never certified.
    
    15.2.3 A member whose excluded sub-leg under §12.1 has not resolved or been explicitly waived by the owner stays partial-scope certified only. Full VERIFIED stays blocked.
    
    ---
    
    ## 16. Failure, no-mixed-state, and rollback
    
    ### 16.1 No-mixed-state rule
    
    16.1.1 A failed filing, a failed probe, or a failed gate must never leave the board in a mixed state: no container filed without its siblings, no member re-pointed without its container, no parent closed without its children filed, and no container claimable while its blocked_source register is non-empty.
    
    16.1.2 If filing fails part-way, the filer must restore the pre-filing state — the pre-filing member assignments, parent statuses, and whole-file claimable count — and record the failure, before any further filing is attempted.
    
    ### 16.2 Failure handling
    
    16.2.1 A probe failure for a member is recorded per member, with its frozen Claim Header, its probe output, and its PASS/FAIL verdict. It is not hidden, not averaged, and not carried as a PASS.
    
    16.2.2 A hash mismatch, a missing receipt entry, a missing CI link, or a missing Claim Header reference is a failure for that member, not a filing variation. The member stays INCOMPLETE or FAIL, as AC-01 and AC-02 require, until a re-run under a frozen Claim Header produces complete evidence.
    
    16.2.3 A sizing, lineage, or count failure at the gate is a design failure. The design is revised and re-gated. The batch is not filed over a failed gate.
    
    ### 16.3 Rollback
    
    16.3.1 Rollback of a filing in this batch means: restore the pre-filing parent statuses, restore the pre-filing member assignments, remove the filed children, and verify the whole-file claimable count and the production-verified count are restored to their pre-filing values.
    
    16.3.2 Rollback must not delete a standalone MANUAL_OWNER_OBSERVATION item registered under §12.2. That item is linked back to its parent and survives a rollback of the batch.
    
    ---
    
    ## 17. Filing checklist — acceptance
    
    ### 17.1 Before filing
    
    - [ ] Eligible pool resolved from the live board under §3.1, listed with conditions (a)–(f) per record.
    - [ ] Eligible pool sorted under §3.2, with no duplicate legacy_id.
    - [ ] Partition by proof surface under §3.3, with a reason per member.
    - [ ] Container sizes within §3.4, with the remainder rule applied where it applies and the standalone exception applied only where it applies.
    - [ ] Count checks under §3.5.2 pass on the design, before filing.
    - [ ] Every member assertion copied verbatim under §3.6, with any unreadable tail marked TO_BE_CITED under §3.6.3.
    - [ ] Every blocked_source item named under §2.6, with its member named.
    - [ ] Every partial-scope member recorded under §12.1.
    - [ ] Every standalone MANUAL_OWNER_OBSERVATION item identified under §12.2.
    - [ ] Every shared-battery container carries a per_member_verdict_rule under §12.3.
    - [ ] Sizing per container recorded under §9, every container within the ≤6h BATCH_CERTIFY cap.
    - [ ] Whole-file claimable count and production-verified count read before filing and recorded.
    - [ ] Design file written under §11.1; gate obtained under §13, with every REVISE adopted.
    
    ### 17.2 At filing
    
    - [ ] Every container created in UNIVERSAL_TASKS.yaml in the exact structure in §2.3, design_status: BLOCKED_SOURCE, claimable: false.
    - [ ] Every container's repartition_gate carries verdict READY TO FILE AS HELD / BLOCKED_SOURCE and ready_for_pool: false.
    - [ ] Standalone MANUAL_OWNER_OBSERVATION items filed as DRAFT under §12.2.
    - [ ] Earlier parents CLOSE_SUPERSEDED under §10.2; superseded parents SUPERSEDED_BY_SPLIT under §10.1.
    - [ ] Every member record re-pointed to its new container.
    - [ ] Count checks under §3.5.2 pass after filing.
    - [ ] Whole-file claimable count unchanged after filing; production-verified count unchanged after filing.
    
    ### 17.3 After filing — before any probe
    
    - [ ] Every container remains HELD / BLOCKED_SOURCE, claimable: false, strictly NOT READY_FOR_POOL.
    - [ ] Every blocked_source item remains tracked as the container's fixture-recovery checklist.
    - [ ] No Claim Header is frozen, and no probe runs, until the blocked_source items that member depends on are recovered verbatim under §1.4.
    - [ ] Every claim-time resolution, when it is made, binds to ONE deterministic live-host command, with its resolved path and sha256 frozen into a Claim Header BEFORE the behavioural probe runs, under §1.
    
    ---
    
    ## 18. Final directive
    
    Design the next batch by the membership rule in §3, not by reusing Batch 1b's member lists. Gate it by §§1–7 in §13. File it as HELD / BLOCKED_SOURCE under §14. Recover every blocked_source item verbatim, freeze every Claim Header before its probe under §1, and certify no member on a health check, a process-up signal, or its stale legacy evidence alone.
    
    The complete board is the logical union of its manifest, index, shards, and evidence — not a single payload. The complete re-partition is the logical union of its containers, their member lists, their blocked_source registers, and their per-member verdicts — not a roll-up.
    
    [End of specification — Next re-partition batch following Batch 1b]