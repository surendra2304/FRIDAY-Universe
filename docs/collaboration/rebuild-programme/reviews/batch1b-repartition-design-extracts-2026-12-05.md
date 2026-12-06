# Batch 1b re-partition design extracts — 2026-12-05

Source for every extract below: `UNIVERSAL_TASKS.yaml` in this programme directory (the re-partition container records filed 2026-12-04). Line numbers refer to that file.

IMPORTANT STRUCTURE NOTE (verbatim from each record's `text_scoping`): the 19 requested IDs do NOT exist as standalone records in the YAML. They exist as members of four re-partition container records. Each member has its own verbatim `member_assertions` entry; the `canonical_claim`, `acceptance_criteria` and `live_proof_route` are the container's shared texts, scoped to its members. Below, each member's own assertion is given under its ID, followed once per batch by the container's shared claim / acceptance criteria / live proof route, all verbatim.

Sibling-file check: `BATCH1B_DESIGNS.md` contains the PRE-repartition parent designs (TASK-FRD-CERT-B1B-01 / TASK-VOI-CERT-B1B-02) — it was checked and NOT used, because the YAML re-partition records contain the current re-partition design text including every proof route. The re-partition design/gate originals live in `reviews/chatgpt-batch1b-cert-repartition-2026-12-04.md` and `reviews/gemini1-batch1b-repartition-gate-2026-12-04.md` (provenance only, cited inside the YAML records).

## Batch 01C — container TASK-FRD-CERT-B1B-01C (UNIVERSAL_TASKS.yaml lines 4956–5111)

### Container provenance / gate / blocked_source (verbatim)
```yaml
      - task_id: TASK-FRD-CERT-B1B-01C
        design_status: BLOCKED_SOURCE
        claimable: false
        repartition_provenance:
          repartition_of: TASK-FRD-CERT-B1B-01
          repartition_per: 'ChatGPT lane 1 re-partition design (reviews/chatgpt-batch1b-cert-repartition-2026-12-04.md) under the Gemini lane 1 recovery plan; gated READY TO FILE AS HELD / BLOCKED_SOURCE by Gemini lane 1 re-partition gate, 2026-12-04 (reviews/gemini1-batch1b-repartition-gate-2026-12-04.md; conversation 42e60c40512c2f79).'
          partition: 'Shared proof surface: FRIDAY live chat execution / provider-policy routing / turn controls.'
          members:
          - TASK-REL-010
          - TASK-REL-025
          - TASK-REL-027
          - TASK-REL-039
          - TASK-REL-040
          - TASK-REL-044
          supersedes: 'TASK-FRD-CERT-B1B-01A and TASK-FRD-CERT-B1B-01B collectively (with the sibling re-partition children).'
          text_scoping: 'problem_statement / user_impact / desired_outcome / original_claim / canonical_claim / scope / approach / fixtures scoped from the parent record to this child''s members and proof surface by the filer at re-partition application (member + count substitutions only); member assertions are verbatim from the parent record as filed and the shared AC texts are verbatim except the member-count figures.'
          status_note: 'Filed 2026-12-04 as HELD / BLOCKED_SOURCE per the re-partition gate §7: strictly NOT READY_FOR_POOL; claimable: false. Unblocks when every item in this record''s blocked_source register is recovered verbatim and the record passes a confirmation gate.'
        repartition_gate:
          gate_file: reviews/gemini1-batch1b-repartition-gate-2026-12-04.md
          gated_at: '2026-12-04'
          reviewer: Gemini lane 1
          verdict: READY TO FILE AS HELD / BLOCKED_SOURCE
          ready_for_pool: false
        blocked_source:
        - 'REL-027 failure fixture — the controlled tool-failure fixture for the TASK-REL-027 reply-hygiene assertion is unrecovered; recover its definition verbatim from source before execution (never invent a fixture).'
        - 'REL-039 side-effect fixture — the countable-side-effect tool fixture and per-context identity for the TASK-REL-039 replay assertion are unrecovered; recover verbatim from source.'
        - 'REL-044 prompt fixtures — the simple/complex prompt fixture pair for the TASK-REL-044 routing-boundary assertion is unrecovered; recover verbatim from source.'
        - 'REL-010 offline-timezone sub-leg — the approved safe two-provider procedure is unrecovered (separate disposition on the member; see partial_scope_note).'
        partial_scope_note: 'TASK-REL-010 is partial-scope certified only in this child (re-partition gate §5): its offline-timezone sub-leg is EXCLUDED and stays BLOCKED_SOURCE (the approved safe two-provider procedure is unrecovered). Full VERIFIED for REL-010 stays blocked until the sub-leg resolves or the owner explicitly waives it; the sub-leg is never silently passed.'
```

### Container title (verbatim)
```yaml
        title: 'Batch-certify six legacy FRIDAY chat & core fixes on FRIDAY-Server (re-partition C of TASK-FRD-CERT-B1B-01 — live chat execution / provider-policy routing / turn controls): fresh per-task behavioural assertions, CI links, and independent verdicts'
```

### Container original_claim (verbatim)
```yaml
        original_claim: 'Six of the thirteen legacy VERIFIED records (see legacy_source_ids) whose live fixes were self-verified in the Nov 13-17 era.'
```

### Container canonical_claim (verbatim)
```yaml
        canonical_claim: 'When a non-author verifier runs the per-member behavioural assertions for the six members of this child (TASK-REL-010, TASK-REL-025, TASK-REL-027, TASK-REL-039, TASK-REL-040, TASK-REL-044) against the live FRIDAY on FRIDAY-Server, every member''s claimed behaviour must still hold, satisfying: the host JSON receipt contains one explicit PASS/FAIL assertion per legacy_id with its probe output, without any member being certified on a health check, a process-up signal, or its stale legacy evidence alone.'
```

### Per-member assertions (verbatim, under each requested ID)

#### TASK-REL-010
```yaml
        - legacy_id: TASK-REL-010
          assertion: 'Provider-pool resilience is in force on FRIDAY-Server: the live pool state read-back shows persisted cooldowns clamped to <= 1800s (never the ~20h incident shape), and a live chat
            turn issued while at least one pool key sits in cooldown is answered successfully by an eligible provider, with the journal showing the chain serving rather than dying on CREDENTIAL_EXHAUSTED.
            (The offline-timezone sub-leg was never live-exercised — it needs both providers down — and is flagged for Gemini as a possible split-out; it is NOT asserted here.)'
```

#### TASK-REL-025
```yaml
        - legacy_id: TASK-REL-025
          assertion: 'The InvalidStateTransitionError race stays closed: a barrage of >= 10 concurrent chat turns against live FRIDAY completes with zero HTTP 500s attributable to the race and zero InvalidStateTransitionError
            lines in the FRIDAY journal for the barrage window.'
```

#### TASK-REL-027
```yaml
        - legacy_id: TASK-REL-027
          assertion: 'Reply hygiene holds: in a controlled turn where a tool fails for real, the owner-facing reply contains no raw provider/tool error text and presents no agent experience noise as a memory;
            the journal shows the hygiene path taken for the failed tool.'
```

#### TASK-REL-039
```yaml
        - legacy_id: TASK-REL-039
          assertion: 'Per-context replay guards hold: the same chat turn submitted twice under the same per-context identity executes its tool side effect exactly once (side-effect count == 1), and the
            journal trace for the turn carries its task_context.'
```

#### TASK-REL-040
```yaml
        - legacy_id: TASK-REL-040
          assertion: 'The clock fast path answers place-qualified time questions: ''what time is it in Tokyo'' via live chat is answered by the get_time_date fast path (routing metadata shows the fast path
            taken) with the correct Tokyo time for the probe moment; the compound negative control (''tell me a joke and what time is it in Tokyo'') is NOT claimed by the fast path and is served by the
            cognitive loop, per the record''s own live-negative evidence shape.'
```

#### TASK-REL-044
```yaml
        - legacy_id: TASK-REL-044
          assertion: 'Routing policy is in force: a simple chat turn is served on FRIDAY''s own env keys with no Inference escalation in the journal, and a complex multi-step task turn escalates to Inference
            (journal escalation line present) — both legs in the same proof window.'
```

### Container acceptance_criteria (verbatim, shared by all members of this batch)
```yaml
        acceptance_criteria:
        - ac_id: AC-01
          description: Every member assertion is executed fresh against the live host
          given: The live FRIDAY services on FRIDAY-Server
          when: The certification probe suite runs
          then: Each of the six legacy IDs receives an explicit PASS or FAIL with its probe output recorded
          measurable_assertion: The host JSON receipt contains exactly 6 per-legacy_id entries, each with assertion text, probe output excerpt, and PASS/FAIL; no entry rests on /health, process state, or legacy evidence alone
          evidence_to_capture: The JSON receipt file (path + hash) and the probe suite output
          failure_condition: Any member missing from the receipt, asserted without fresh probe output, or passed on a health/process signal
        - ac_id: AC-02
          description: CI links backfilled for every member
          given: The thirteen legacy PRs on GitHub
          when: The read-only GitHub API backfill runs
          then: Each member record gains a real CI run URL for a real Actions run that tested that member's merged implementation SHA
          measurable_assertion: 6 of 6 members carry a valid actions/runs URL for a run that tested their merged implementation SHA; a member with no run is INCOMPLETE, never certified
          evidence_to_capture: Per-member CI link list
          failure_condition: Any member without a real CI run URL for its merged implementation SHA, an unrelated run, or an unverified SHA — the member stays INCOMPLETE
        - ac_id: AC-03
          description: Independent verdicts recorded; failures split out, never papered over
          given: The completed receipt and CI list
          when: A non-author verifier reviews the batch
          then: Each PASS member gains its independent verdict; each FAIL member is split into its own named fix task and stays uncertified
          measurable_assertion: Verdict count == 6; FAIL members have spawned fix-task IDs recorded in the batch record
          evidence_to_capture: Verdict lines per member; fix-task IDs for any FAIL
          failure_condition: Any member certified by its own author, or any FAIL silently carried as PASS
        evidence_keys:
        - merged_commit_sha
        - ci_run_url
        - deploy_proof
        - live_behavioral_probe
        - independent_verdict
        evidence_contract: Production verification requires all 5 evidence_keys; the non_author_verdict key must be satisfied by a verifier != the task owner.
        no_auto_inherit_verified: true
```

### Container live_proof_route (verbatim, shared by all members of this batch)
```yaml
        live_proof_route:
          proof_route_id: PR-CERTB1B01C-LIVE-01
          proof_mode: PRODUCTION_LIVE
          target_host: FRIDAY-Server
          target_server: FRIDAY-Server
          target_service: FRIDAY chat service, provider pool, routing policy
          target_environment: production
          entrypoint: Production chat endpoint and the FRIDAY journal, probed by the certification suite
          trigger: Verifier-executed certification run
          input_fixture: The six member assertions in this record; live FRIDAY state plus the suite's seeded test facts
          expected_observable_result: A host JSON receipt with one PASS/FAIL assertion per legacy_id, each backed by fresh probe output
          verification_method: Non-author verifier runs or witnesses the suite and signs per-member verdicts
          evidence_destination: Host JSON receipt on FRIDAY-Server + batch evidence pack on the board record
          safety_constraints: Seeded facts are novel and harmless and are forgotten afterwards; no service restart in this child; no config edits; credentials never printed
          cleanup_procedure: Forget all seeded test facts and read the store back clean
        notes_for_gemini: 'Gate conditions carried: §5 REL-010 partial-scope (see partial_scope_note); the blocked_source register is this child''s fixture-recovery checklist — every item must be recovered verbatim before the confirmation gate.'
```

## Batch 01D — container TASK-FRD-CERT-B1B-01D (UNIVERSAL_TASKS.yaml lines 5112–5262)

### Container provenance / gate / blocked_source (verbatim)
```yaml
      - task_id: TASK-FRD-CERT-B1B-01D
        design_status: BLOCKED_SOURCE
        claimable: false
        repartition_provenance:
          repartition_of: TASK-FRD-CERT-B1B-01
          repartition_per: 'ChatGPT lane 1 re-partition design (reviews/chatgpt-batch1b-cert-repartition-2026-12-04.md) under the Gemini lane 1 recovery plan; gated READY TO FILE AS HELD / BLOCKED_SOURCE by Gemini lane 1 re-partition gate, 2026-12-04 (reviews/gemini1-batch1b-repartition-gate-2026-12-04.md; conversation 42e60c40512c2f79).'
          partition: 'Shared proof surface: conversation history / persistence / recall / delegated reads.'
          members:
          - TASK-REL-012
          - TASK-REL-029
          - TASK-REL-041
          - TASK-FRD-006
          - TASK-FRD-014
          - TASK-FRD-021
          supersedes: 'TASK-FRD-CERT-B1B-01A and TASK-FRD-CERT-B1B-01B collectively (with the sibling re-partition children).'
          text_scoping: 'problem_statement / user_impact / desired_outcome / original_claim / canonical_claim / scope / approach / fixtures scoped from the parent record to this child''s members and proof surface by the filer at re-partition application (member + count substitutions only); member assertions are verbatim from the parent record as filed and the shared AC texts are verbatim except the member-count figures.'
          status_note: 'Filed 2026-12-04 as HELD / BLOCKED_SOURCE per the re-partition gate §7: strictly NOT READY_FOR_POOL; claimable: false. Unblocks when every item in this record''s blocked_source register is recovered verbatim and the record passes a confirmation gate.'
        repartition_gate:
          gate_file: reviews/gemini1-batch1b-repartition-gate-2026-12-04.md
          gated_at: '2026-12-04'
          reviewer: Gemini lane 1
          verdict: READY TO FILE AS HELD / BLOCKED_SOURCE
          ready_for_pool: false
        blocked_source:
        - 'FRD-006 peer map — the deployed peer-capability map (which peers serve memory_recall) for the TASK-FRD-006 assertion is unrecovered; recover it from the deployed configuration/source, never from memory.'
        - 'FRD-021 freshness bound — the stratex_watch snapshot freshness bound value for the TASK-FRD-021 assertion is unrecovered; recover the configured bound, never estimate it.'
```

### Container title (verbatim)
```yaml
        title: 'Batch-certify six legacy FRIDAY chat & core fixes on FRIDAY-Server (re-partition D of TASK-FRD-CERT-B1B-01 — conversation history / persistence / recall / delegated reads): fresh per-task behavioural assertions, CI links, and independent verdicts'
```

### Container original_claim (verbatim)
```yaml
        original_claim: 'Six of the thirteen legacy VERIFIED records (see legacy_source_ids) whose live fixes were self-verified in the Nov 13-17 era.'
```

### Container canonical_claim (verbatim)
```yaml
        canonical_claim: 'When a non-author verifier runs the per-member behavioural assertions for the six members of this child (TASK-REL-012, TASK-REL-029, TASK-REL-041, TASK-FRD-006, TASK-FRD-014, TASK-FRD-021) against the live FRIDAY on FRIDAY-Server, every member''s claimed behaviour must still hold, satisfying: the host JSON receipt contains one explicit PASS/FAIL assertion per legacy_id with its probe output, without any member being certified on a health check, a process-up signal, or its stale legacy evidence alone.'
```

### Per-member assertions (verbatim, under each requested ID)

#### TASK-REL-012
```yaml
        - legacy_id: TASK-REL-012
          assertion: 'Console history restore is complete: a session with >= 12 stored exchanges is fetched through the production history path and the restored/rendered exchange count equals the stored
            count (12 of 12 — not the truncated 6 of the original defect), verified from the history payload the console actually receives.'
```

#### TASK-REL-029
```yaml
        - legacy_id: TASK-REL-029
          assertion: 'Conversation history is durable: N marker exchanges are written through the live chat, FRIDAY.service on FRIDAY-Server is restarted, and the post-restart history read-back contains
            all N markers, with the boot-hydration line present in the journal.'
```

#### TASK-REL-041
```yaml
        - legacy_id: TASK-REL-041
          assertion: 'History write-through survives parallel load: a barrage of >= 20 concurrent chat turns completes with zero lost exchanges — every barrage marker is retrievable from the history read-back
            afterwards — and zero ORA-00060/ORA-00054 deadlock failures surface in the journal for the window.'
```

#### TASK-FRD-006
```yaml
        - legacy_id: TASK-FRD-006
          assertion: 'Peer-escalation routing is disciplined: a controlled memory_recall escalation from live FRIDAY is dispatched only to a peer that serves memory_recall (Memora), and the journal for
            the proof window shows zero memory_recall/source_repair broadcasts to peers that cannot serve them.'
```

#### TASK-FRD-014
```yaml
        - legacy_id: TASK-FRD-014
          assertion: 'Recall carries the fact verbatim on the primary draw: a novel fact is remembered via live chat (''my favourite colour is <run-unique word>''), then asked for, and the reply contains
            the exact stored word — the ''safely recorded'' without the fact (defect D10) does not recur. (The retry-draw path is asserted in TASK-FRD-017-R1, not here.)'
```

#### TASK-FRD-021
```yaml
        - legacy_id: TASK-FRD-021
          assertion: 'Read-only Stratex answers are served from the snapshot: ''What is my Stratex portfolio status?'' via live chat is answered with the snapshot''s figures, and the FRIDAY journal shows
            the stratex_watch snapshot path taken (with the snapshot age inside its freshness bound) and no live execute round trip for the read.'
```

### Container acceptance_criteria (verbatim, shared by all members of this batch)
```yaml
        acceptance_criteria:
        - ac_id: AC-01
          description: Every member assertion is executed fresh against the live host
          given: The live FRIDAY services on FRIDAY-Server
          when: The certification probe suite runs
          then: Each of the six legacy IDs receives an explicit PASS or FAIL with its probe output recorded
          measurable_assertion: The host JSON receipt contains exactly 6 per-legacy_id entries, each with assertion text, probe output excerpt, and PASS/FAIL; no entry rests on /health, process state, or legacy evidence alone
          evidence_to_capture: The JSON receipt file (path + hash) and the probe suite output
          failure_condition: Any member missing from the receipt, asserted without fresh probe output, or passed on a health/process signal
        - ac_id: AC-02
          description: CI links backfilled for every member
          given: The thirteen legacy PRs on GitHub
          when: The read-only GitHub API backfill runs
          then: Each member record gains a real CI run URL for a real Actions run that tested that member's merged implementation SHA
          measurable_assertion: 6 of 6 members carry a valid actions/runs URL for a run that tested their merged implementation SHA; a member with no run is INCOMPLETE, never certified
          evidence_to_capture: Per-member CI link list
          failure_condition: Any member without a real CI run URL for its merged implementation SHA, an unrelated run, or an unverified SHA — the member stays INCOMPLETE
        - ac_id: AC-03
          description: Independent verdicts recorded; failures split out, never papered over
          given: The completed receipt and CI list
          when: A non-author verifier reviews the batch
          then: Each PASS member gains its independent verdict; each FAIL member is split into its own named fix task and stays uncertified
          measurable_assertion: Verdict count == 6; FAIL members have spawned fix-task IDs recorded in the batch record
          evidence_to_capture: Verdict lines per member; fix-task IDs for any FAIL
          failure_condition: Any member certified by its own author, or any FAIL silently carried as PASS
        evidence_keys:
        - merged_commit_sha
        - ci_run_url
        - deploy_proof
        - live_behavioral_probe
        - independent_verdict
        evidence_contract: Production verification requires all 5 evidence_keys; the non_author_verdict key must be satisfied by a verifier != the task owner.
        no_auto_inherit_verified: true
```

### Container live_proof_route (verbatim, shared by all members of this batch)
```yaml
        live_proof_route:
          proof_route_id: PR-CERTB1B01D-LIVE-01
          proof_mode: PRODUCTION_LIVE
          target_host: FRIDAY-Server
          target_server: FRIDAY-Server
          target_service: FRIDAY chat service, history store, recall seam
          target_environment: production
          entrypoint: Production chat + history endpoints and the FRIDAY journal, probed by the certification suite
          trigger: Verifier-executed certification run, including one planned FRIDAY.service restart for the history legs
          input_fixture: The six member assertions in this record; live FRIDAY state plus the suite's seeded test facts and a >=12-exchange history fixture
          expected_observable_result: A host JSON receipt with one PASS/FAIL assertion per legacy_id, each backed by fresh probe output
          verification_method: Non-author verifier runs or witnesses the suite and signs per-member verdicts
          evidence_destination: Host JSON receipt on FRIDAY-Server + batch evidence pack on the board record
          safety_constraints: Seeded facts are novel and harmless and are forgotten afterwards; the single service restart is planned, announced in the run log, and executed in a quiet window; no config edits; credentials never printed
          cleanup_procedure: Forget all seeded test facts and read the store back clean; the restart legs restore full service before the suite ends
        notes_for_gemini: 'The blocked_source register is this child''s fixture-recovery checklist — every item must be recovered verbatim before the confirmation gate.'
```

## Batch 01E — container TASK-FRD-CERT-B1B-01E (UNIVERSAL_TASKS.yaml lines 5263–5385)

### Container provenance / gate / blocked_source (verbatim)
```yaml
      - task_id: TASK-FRD-CERT-B1B-01E
        design_status: BLOCKED_SOURCE
        claimable: false
        repartition_provenance:
          repartition_of: TASK-FRD-CERT-B1B-01
          repartition_per: 'ChatGPT lane 1 re-partition design (reviews/chatgpt-batch1b-cert-repartition-2026-12-04.md) under the Gemini lane 1 recovery plan; gated READY TO FILE AS HELD / BLOCKED_SOURCE by Gemini lane 1 re-partition gate, 2026-12-04 (reviews/gemini1-batch1b-repartition-gate-2026-12-04.md; conversation 42e60c40512c2f79).'
          partition: 'Shared proof surface: standalone browser response probe against the production website (deliberately NOT a chat batch — this member shares no proof surface with the chat batteries).'
          members:
          - TASK-UI-FONTS-001
          supersedes: 'TASK-FRD-CERT-B1B-01A and TASK-FRD-CERT-B1B-01B collectively (with the sibling re-partition children).'
          text_scoping: 'problem_statement / user_impact / desired_outcome / original_claim / canonical_claim / scope / approach / fixtures scoped from the parent record to this child''s members and proof surface by the filer at re-partition application (member + count substitutions only); member assertions are verbatim from the parent record as filed and the shared AC texts are verbatim except the member-count figures.'
          status_note: 'Filed 2026-12-04 as HELD / BLOCKED_SOURCE per the re-partition gate §7: strictly NOT READY_FOR_POOL; claimable: false. Unblocks when every item in this record''s blocked_source register is recovered verbatim and the record passes a confirmation gate.'
        repartition_gate:
          gate_file: reviews/gemini1-batch1b-repartition-gate-2026-12-04.md
          gated_at: '2026-12-04'
          reviewer: Gemini lane 1
          verdict: READY TO FILE AS HELD / BLOCKED_SOURCE
          ready_for_pool: false
        blocked_source:
        - 'Production page URL — the current production console page URL is unrecovered in this record; pin the live URL at recovery.'
        - 'WOFF2 list — the list of WOFF2 assets the current production build preloads or references is unrecovered; enumerate it from the live page at recovery (if the current build preloads none, the member flips to CLOSE_SUPERSEDED at certification, per the parent record''s flagged treatment).'
```

### Container title (verbatim)
```yaml
        title: 'Certify TASK-UI-FONTS-001 standalone (re-partition E of TASK-FRD-CERT-B1B-01): current production webfont delivery proven by a browser response probe — or CLOSE_SUPERSEDED'
```

### Container original_claim (verbatim)
```yaml
        original_claim: 'One of the thirteen legacy VERIFIED records (see legacy_source_ids) whose live fix was self-verified in the Nov 13-17 era.'
```

### Container canonical_claim (verbatim)
```yaml
        canonical_claim: 'When a non-author verifier runs the browser response probe against the current production FRIDAY site, the webfont behaviour claimed by TASK-UI-FONTS-001 must still hold (every referenced WOFF2 asset served with HTTP 200 and a font content type; computed Inter / Space Grotesk styles in force), satisfying: the probe receipt lists each probed asset URL with its status and content type, without the member being certified on a local build, a health check, or its stale legacy evidence alone. If the current production build no longer preloads these fonts at all, the honest outcome is CLOSE_SUPERSEDED, not a pass.'
```

### Per-member assertions (verbatim, under each requested ID)

#### TASK-UI-FONTS-001
```yaml
        - legacy_id: TASK-UI-FONTS-001
          assertion: 'The current production FRIDAY site serves its preloaded webfonts: both preloaded woff2 URLs from the live page return HTTP 200 with a font content type from production (a response
            probe against the live site, not a local serve) — the .gitignore exception-ordering fix''s effect, asserted against whatever build production serves today. (Flagged for Gemini: if production''s
            current build no longer preloads these fonts at all, rule this member CLOSE_SUPERSEDED instead.)'
```

### Container acceptance_criteria (verbatim, shared by all members of this batch)
```yaml
        acceptance_criteria:
        - ac_id: AC-01
          description: The member assertion is executed fresh against the live production site
          given: The current production FRIDAY site
          when: The browser response probe runs against the live page and every font asset it preloads or references
          then: The member legacy ID receives an explicit PASS or FAIL with its probe output recorded — or the probe surfaces that the current build no longer preloads these fonts, and the member is dispositioned CLOSE_SUPERSEDED instead
          measurable_assertion: The probe receipt lists every probed asset URL with its HTTP status and content type plus the computed-style evidence; no part of the verdict rests on a local build, /health, process state, or legacy evidence alone
          evidence_to_capture: The probe receipt (probed URLs, statuses, content types, computed styles) and its capture timestamp
          failure_condition: Any required font asset failing, a required font falling back, evidence limited to a local build — or a PASS claimed after the probe showed the fonts are no longer preloaded
        - ac_id: AC-02
          description: CI link confirmed for the member
          given: The member's legacy PR on GitHub
          when: The read-only GitHub API confirmation runs
          then: The member record carries a real CI run URL for a real Actions run that tested the member's merged implementation SHA
          measurable_assertion: 1 of 1 member carries a valid actions/runs URL for a run that tested its merged implementation SHA; with no run the member is INCOMPLETE, never certified
          evidence_to_capture: The member CI link
          failure_condition: No real CI run URL for the merged implementation SHA, an unrelated run, or an unverified SHA — the member stays INCOMPLETE
        - ac_id: AC-03
          description: Independent verdict recorded; a superseded build is closed honestly, never papered over
          given: The completed probe receipt and CI link
          when: A non-author verifier reviews the record
          then: The member gains its independent verdict — PASS, FAIL (split into its own named fix task), or CLOSE_SUPERSEDED if the current production build no longer preloads the fonts
          measurable_assertion: Verdict count == 1, recorded by a verifier != the task owner
          evidence_to_capture: The verdict line; the fix-task ID if FAIL
          failure_condition: The member certified by its own author, or a no-longer-preloaded build carried as PASS
        evidence_keys:
        - merged_commit_sha
        - ci_run_url
        - deploy_proof
        - live_behavioral_probe
        - independent_verdict
        evidence_contract: Production verification requires all 5 evidence_keys; the non_author_verdict key must be satisfied by a verifier != the task owner.
        no_auto_inherit_verified: true
```

### Container live_proof_route (verbatim, shared by all members of this batch)
```yaml
        live_proof_route:
          proof_route_id: PR-CERTB1B01E-LIVE-01
          proof_mode: PRODUCTION_LIVE
          target_host: FRIDAY-Server
          target_server: FRIDAY-Server
          target_service: FRIDAY production website (console)
          target_environment: production
          entrypoint: The live production page and the WOFF2 asset URLs it preloads or references, probed by a browser response probe
          trigger: Verifier-executed probe against the live production page
          input_fixture: The single member assertion in this record; the live production page as served today
          expected_observable_result: A probe receipt listing each referenced WOFF2 asset with HTTP 200 and a font content type, plus computed-style evidence — or the finding that the current build preloads none, which dispositions the member CLOSE_SUPERSEDED
          verification_method: Non-author verifier runs or witnesses the browser response probe and signs the verdict
          evidence_destination: Probe receipt + batch evidence pack on the board record
          safety_constraints: Read-only probe against production; no config, build or font changes; credentials never printed
          cleanup_procedure: None — the probe writes nothing and changes nothing
        notes_for_gemini: 'The blocked_source register is this record''s fixture-recovery checklist (page URL + WOFF2 list) — both must be recovered from the live page before the confirmation gate. The CLOSE_SUPERSEDED alternative is a designed outcome of the probe, not a failure of this record.'
```

## Batch 02C — container TASK-VOI-CERT-B1B-02C (UNIVERSAL_TASKS.yaml lines 5386–5551)

### Container provenance / gate / blocked_source (verbatim)
```yaml
      - task_id: TASK-VOI-CERT-B1B-02C
        design_status: BLOCKED_SOURCE
        claimable: false
        repartition_provenance:
          repartition_of: TASK-VOI-CERT-B1B-02
          repartition_per: 'ChatGPT lane 1 re-partition design (reviews/chatgpt-batch1b-cert-repartition-2026-12-04.md) under the Gemini lane 1 recovery plan; gated READY TO FILE AS HELD / BLOCKED_SOURCE by Gemini lane 1 re-partition gate, 2026-12-04 (reviews/gemini1-batch1b-repartition-gate-2026-12-04.md; conversation 42e60c40512c2f79).'
          partition: 'Shared proof surface: one shared live voice acceptance battery on FRIDAY-Server (LiveKit rooms, token dispatch, voice delegation, split-STT handling).'
          members:
          - TASK-VOICE-ROOM-001
          - TASK-VOICE-DISPATCH-001
          - TASK-VOI-006
          - TASK-VOI-007
          - TASK-VOI-008
          - TASK-FRD-015
          supersedes: 'TASK-VOI-CERT-B1B-02A and TASK-VOI-CERT-B1B-02B collectively.'
          text_scoping: 'problem_statement / user_impact / desired_outcome / original_claim / canonical_claim / scope / approach / fixtures scoped from the parent record to this child''s members and proof surface by the filer at re-partition application (member + count substitutions only); member assertions are verbatim from the parent record as filed and the shared AC texts are verbatim except the member-count figures.'
          status_note: 'Filed 2026-12-04 as HELD / BLOCKED_SOURCE per the re-partition gate §7: strictly NOT READY_FOR_POOL; claimable: false. Unblocks when every item in this record''s blocked_source register is recovered verbatim and the record passes a confirmation gate.'
        repartition_gate:
          gate_file: reviews/gemini1-batch1b-repartition-gate-2026-12-04.md
          gated_at: '2026-12-04'
          reviewer: Gemini lane 1
          verdict: READY TO FILE AS HELD / BLOCKED_SOURCE
          ready_for_pool: false
        blocked_source:
        - 'VOI-006 timing bound — the delegation latency bound for the TASK-VOI-006 assertion is unrecovered (the ~10.5s class in the member assertion is the original record''s historical observation, not a pinned bound); recover or pin the bound before execution.'
        - 'VOI-008 cold-start threshold — the first-audio onset threshold for the TASK-VOI-008 assertion is unrecovered; recover the threshold recorded against the original 25.6s cold decomposition before execution.'
        - 'VOI-007 no-CI exception ruling — a standalone ruling text on the TASK-VOI-007 CI treatment is unrecovered; the filed parent record''s no-CI-waiver correction (use the deployed voice implementation''s merged SHA and run its relevant test suite against that SHA) governs until the ruling is confirmed at the confirmation gate.'
        per_member_verdict_rule: 'Re-partition gate §6 (adopted): each member''s route receipt and PASS/FAIL verdict is logged independently inside this child''s evidence bundle. No roll-up verdict may hide a member failure — in particular a VOICE-DISPATCH-001 fail-closed failure may not be hidden behind a VOICE-ROOM-001 pass.'
```

### Container title (verbatim)
```yaml
        title: 'Batch-certify six legacy FRIDAY voice fixes in one live acceptance battery on FRIDAY-Server (re-partition C of TASK-VOI-CERT-B1B-02): fresh per-task behavioural assertions, CI links, and independent verdicts'
```

### Container original_claim (verbatim)
```yaml
        original_claim: 'Six legacy VERIFIED voice records (see legacy_source_ids) whose live fixes were self-verified in the Nov 13-16 era.'
```

### Container canonical_claim (verbatim)
```yaml
        canonical_claim: 'When a non-author verifier runs the voice acceptance battery against the live FRIDAY voice line on FRIDAY-Server, every member behaviour must still hold (one agent per per-call
```

### Per-member assertions (verbatim, under each requested ID)

#### TASK-VOICE-ROOM-001
```yaml
        - legacy_id: TASK-VOICE-ROOM-001
          assertion: 'Per-call room discipline holds: a fresh battery call joins a unique per-call LiveKit room with exactly ONE remote agent/audio track present (the dead-track second agent of the original
            defect does not recur), the line opens, and FRIDAY''s greeting is audible inside the record''s proven envelope (audio playing within ~6s of the tap in the original production proof) — greeting
            in English for an English greeting, per the owner''s language rule.'
```

#### TASK-VOICE-DISPATCH-001
```yaml
        - legacy_id: TASK-VOICE-DISPATCH-001
          assertion: 'Token-attached dispatch holds: the production token endpoint returns a JWT for a fresh test room whose decoded roomConfig.agents names the friday agent (agent_dispatch = token-room-config),
            and the worker joins that room from the token alone in the battery''s dispatch call — no bare-RoomJoin silent line.'
```

#### TASK-VOI-006
```yaml
        - legacy_id: TASK-VOI-006
          assertion: 'Spoken delegation is fast and substantive: inside a battery call, a spoken Stratex status request completes with the actual figures (matching the live snapshot read-back) and the delegation
            gap is measured and filed — in the record''s proven ~10.5s class, and never the substance-free ''successfully retrieved'' shape (that failure belongs to TASK-VOI-005-R1''s leg; if it recurs
            here, this member FAILs and the finding feeds that recreation).'
```

#### TASK-VOI-007
```yaml
        - legacy_id: TASK-VOI-007
          assertion: 'A complete live conversation holds: a fresh 5-turn harness conversation (greeting, remember a novel fact, recall it, a Stratex delegation, a joke) completes end-to-end on FRIDAY-Server
            with every turn audibly answered and the transcript filed — the VOI-007 event re-run against the current host and build.'
```

#### TASK-VOI-008
```yaml
        - legacy_id: TASK-VOI-008
          assertion: 'Calls no longer start cold: the deployed voice worker''s config read-back shows the warmed thread executor in force (num_idle_processes = 1 with the prewarm function present, per the
            shipped fix), and the battery''s first call after an idle period shows a greeting onset materially below the original record''s 25.6s cold decomposition — the measured onset is filed.'
```

#### TASK-FRD-015
```yaml
        - legacy_id: TASK-FRD-015
          assertion: 'Split-STT fragments are recombined before action: the battery delivers one utterance whose STT emits two finals ~2-3s apart splitting a single remember request; FRIDAY performs exactly
            ONE coherent remember action on the recombined utterance (the stored fact matches the full utterance), and takes no action on the first fragment alone — verified in the journal and the spoken
            reply.'
```

### Container acceptance_criteria (verbatim, shared by all members of this batch)
```yaml
        acceptance_criteria:
        - ac_id: AC-01
          description: Every member assertion is executed fresh in the live battery
          given: The live FRIDAY voice line on FRIDAY-Server in a calm window
          when: The acceptance battery runs
          then: Each of the six legacy IDs receives an explicit PASS or FAIL with its call/journal evidence recorded
          measurable_assertion: The host JSON receipt contains exactly 6 per-legacy_id entries, each with assertion text, evidence excerpt (transcript lines, journal lines, timings) and PASS/FAIL; no entry
            rests on /health, process state, or legacy evidence alone
          evidence_to_capture: The JSON receipt file (path + hash); battery transcripts and timing table
          failure_condition: Any member missing from the receipt, asserted without fresh live-call evidence, or passed on a health/process signal
        - ac_id: AC-02
          description: CI links backfilled for every member
          given: The six legacy PRs on GitHub
          when: The read-only GitHub API backfill runs
          then: Each member record gains a real CI run URL for a real Actions run that tested that member's merged implementation SHA; for TASK-VOI-007 (live-test record, no code change) use the deployed voice implementation's merged SHA and run its relevant test suite against that SHA
          measurable_assertion: 6 of 6 members carry a valid actions/runs URL for a run that tested their merged implementation SHA; a member with no run is INCOMPLETE, never certified
          evidence_to_capture: Per-member CI link list
          failure_condition: Any member without a real CI run URL for its merged implementation SHA, an unrelated run, or an unverified SHA — the member stays INCOMPLETE
        - ac_id: AC-03
          description: Independent verdicts recorded; failures split out, never papered over
          given: The completed receipt and CI list
          when: A non-author verifier reviews the batch
          then: Each PASS member gains its independent verdict; each FAIL member is split into its own named fix task and stays uncertified
          measurable_assertion: Verdict count == 6; FAIL members have spawned fix-task IDs recorded in the batch record
          evidence_to_capture: Verdict lines per member; fix-task IDs for any FAIL
          failure_condition: Any member certified by its own author, or any FAIL silently carried as PASS
        evidence_keys:
        - merged_commit_sha
        - ci_run_url
        - deploy_proof
        - live_behavioral_probe
        - independent_verdict
        evidence_contract: 'Production verification requires all 5 evidence_keys (merged_commit_sha, ci_run_url, deploy_proof, live_behavioral_probe, independent_verdict); the independent_verdict key must be satisfied by a verifier != the task owner. No CI waiver: for TASK-VOI-007 use the deployed voice implementation''s merged SHA and run its relevant test suite against that SHA; a missing run is a missing evidence piece.'
        no_auto_inherit_verified: true
```

### Container live_proof_route (verbatim, shared by all members of this batch)
```yaml
        live_proof_route:
          proof_route_id: PR-CERTB1B02C-LIVE-01
          proof_mode: PRODUCTION_LIVE
          target_host: FRIDAY-Server
          target_server: FRIDAY-Server
          target_service: FRIDAY voice worker (LiveKit) + token endpoint
          target_environment: production
          entrypoint: Real LiveKit voice calls driven by the FRD-005 acceptance harness against the production voice worker, plus the production token endpoint
          trigger: Verifier-executed battery in a calm window
          input_fixture: The six member assertions in this record; harness voice turns including the scripted split-fragment utterance; the live Stratex snapshot as the delegation answer key
          expected_observable_result: A host JSON receipt with one PASS/FAIL assertion per legacy_id, backed by transcripts, journal lines and measured timings
          verification_method: Non-author verifier witnesses the battery and reconciles transcripts/journals against each assertion
          evidence_destination: Host JSON receipt on FRIDAY-Server + batch evidence pack on the board record
          safety_constraints: Harness calls only — owner calls never used; test facts are novel and forgotten afterwards; no config or provider changes; credentials never printed
          cleanup_procedure: Forget the battery's test fact and read the store back clean; close all harness sessions
        notes_for_gemini: 'TASK-VOICE-ROOM-001 and TASK-VOICE-DISPATCH-001 additionally carry their own standalone designs in BATCH1B_DESIGNS.md §3 (4 ACs each; routes PR-VOICE-ROOM-001-LIVE-01 and PR-VOICE-DISPATCH-001-LIVE-01; batch shares 0.75h and 1.00h within the 5.5h of this child), which govern their legs inside the shared battery. Gate conditions carried: §6 per-member verdict logging (see per_member_verdict_rule); the blocked_source register is this child''s fixture-recovery checklist — every item must be recovered verbatim before the confirmation gate.'
```

