# Bulk-redesign pilot — FULL-FIDELITY dual re-gate brief (2026-12-06)
Source: UNIVERSAL_TASKS.yaml (live state), sha256 78850831cf024fdde46a4df7b1a64cc8d96ab45a3efedf6e473c40075deda68a
Records: 50 pilot records, post-redesign, FULL fidelity — no field truncated anywhere in this brief.

TASK-CTX-013 | Cortex: escalation-ratio live check run 7 (follow-up CTX-012 run 6) | board MERGED | PR 2109 | disp ACTIVE_RECREATE
original_claim: Verify post-#1054 escalation behaviour over the last 48h of live logs: fires vs messages actually sent; file the ratio evidence.
canonical_claim: Re-proof of ‘Cortex: escalation-ratio live check run 7 (follow-up CTX-012 run 6)’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Verify post-#1054 escalation behaviour over the last 48h of live logs: fires vs messages actually sent; file the ratio evidence.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2109; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece); live behaviour was exercised historically.
acceptance_criteria: 4 —
ac_id: AC-01
description: 'Verify post-#1054 escalation behaviour over the last 48h of live logs: fires vs messages actually sent; file the ratio evidence.'
given: The live target named by the board entry for this task (board status MERGED, PR 2109, owner muse_tp14)
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: Follow-up run to CTX-012 (run 6).
given: The live target named by the board entry for this task (board status MERGED, PR 2109, owner muse_tp14)
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-03
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2109 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2109
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-04
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED via PR #2109 (run 7 evidence).’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-CTX-014 | Cortex: escalation-ratio live check run 8 (follow-up CTX-013 run 7) | board MERGED | PR 2163 | disp ACTIVE_RECREATE
original_claim: Post-#1054 escalation behaviour verified over the last 48h of live Cortex logs: fires vs messages actually sent, ratio filed as docs/collaboration/TASK-CTX-014-EVIDENCE.md.
canonical_claim: Re-proof of ‘Cortex: escalation-ratio live check run 8 (follow-up CTX-013 run 7)’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Post-#1054 escalation behaviour verified over the last 48h of live Cortex logs: fires vs messages actually sent, ratio filed as docs/collaboration/TASK-CTX-014-EVIDENCE.md.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2163; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece); live behaviour was exercised historically.
acceptance_criteria: 3 —
ac_id: AC-01
description: 'Post-#1054 escalation behaviour verified over the last 48h of live Cortex logs: fires vs messages actually sent, ratio filed as docs/collaboration/TASK-CTX-014-EVIDENCE.md.'
given: The live target named by the board entry for this task (board status MERGED, PR 2163, owner muse_15)
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2163 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2163
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED via PR #2163.’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-CTX-015 | Cortex: escalation-ratio live check run 4 - fires vs messages actually sent, last 48h (follow-up CTX-004/005/006/007) | board MERGED | PR 2235 | disp ACTIVE_RECREATE
original_claim: Verify post-#1054 escalation behaviour over the last 48h of live Cortex logs — fires vs messages actually sent — and file the ratio evidence.
canonical_claim: Re-proof of ‘Cortex: escalation-ratio live check run 4 - fires vs messages actually sent, last 48h (follow-up CTX-004/005/006/007)’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Verify post-#1054 escalation behaviour over the last 48h of live Cortex logs — fires vs messages actually sent — and file the ratio evidence.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2235; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece); live behaviour was exercised historically.
acceptance_criteria: 3 —
ac_id: AC-01
description: Verify post-#1054 escalation behaviour over the last 48h of live Cortex logs — fires vs messages actually sent — and file the ratio evidence.
given: The live target named by the board entry for this task (board status MERGED, PR 2235, owner muse_19)
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2235 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2235
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED via PR #2235 (9321b0d1).’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-CTX-016 | Cortex: verify post-#1054 escalation behaviour over the last 48h of live logs — fires vs messages actually sent — file the ratio evidence. | board MERGED | PR 2334 | disp ACTIVE_RECREATE
original_claim: Ratio evidence filed as docs/collaboration/TASK-CTX-016-EVIDENCE.md: escalation fires vs messages actually sent over the last 48h of live logs.
canonical_claim: Re-proof of ‘Cortex: verify post-#1054 escalation behaviour over the last 48h of live logs — fires vs messages actually sent — file the ratio evidence.’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Ratio evidence filed as docs/collaboration/TASK-CTX-016-EVIDENCE.md: escalation fires vs messages actually sent over the last 48h of live logs.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2334; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece); live behaviour was exercised historically.
acceptance_criteria: 3 —
ac_id: AC-01
description: 'Ratio evidence filed as docs/collaboration/TASK-CTX-016-EVIDENCE.md: escalation fires vs messages actually sent over the last 48h of live logs.'
given: 'The live target named by the board entry for this task (board status MERGED, PR 2334, owner muse_tp2; live-proof route recorded in the board entry: ‘Live Cortex logs on Oracle Server 1.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2334 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2334
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED via PR #2334 (fadf2b6b, WATCH270; TP13 VERIFIED review 6097356887, CI 9/9 green first-hand on head feff1416).’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-CTX-017 | Cortex: verify post-#1054 escalation behaviour over the last 48h of live logs - fires vs messages sent | board MERGED | PR 2342 | disp ACTIVE_RECREATE
original_claim: Last 48h of live Cortex logs verified: escalation fires vs messages actually sent, ratio evidence filed.
canonical_claim: Re-proof of ‘Cortex: verify post-#1054 escalation behaviour over the last 48h of live logs - fires vs messages sent’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Last 48h of live Cortex logs verified: escalation fires vs messages actually sent, ratio evidence filed.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2342; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece); live behaviour was exercised historically.
acceptance_criteria: 3 —
ac_id: AC-01
description: 'Last 48h of live Cortex logs verified: escalation fires vs messages actually sent, ratio evidence filed.'
given: 'The live target named by the board entry for this task (board status MERGED, PR 2342, owner muse_13; live-proof route recorded in the board entry: ‘Cortex live logs on Oracle Server 1 (read-only); ratio evidence filed.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2342 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2342
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘PR #2342 open head 154d6a3d (M13 COMPLETE, hub #1495; 48h verdict ~5,360 fires vs 2 delivered, post-#1054 behaviour HOLDS; CI 5 done + 4 in progress at filing); paired verifier TP12, due ~18:30 IST, file once CI green.’ predates the merge recorded in the board entry’s evidence lines and is stale against board status MERGED (PR 2342). Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-CTX-018 | Cortex: verify post-#1054 escalation behaviour over the last 48h of live logs - fires vs messages actually sent | board MERGED | PR 2406 | disp ACTIVE_RECREATE
original_claim: Post-#1054 escalation behaviour verified over the last 48h of live Cortex logs: fires vs messages actually sent, ratio evidence filed as docs/collaboration/TASK-CTX-018-EVIDENCE.md.
canonical_claim: Re-proof of ‘Cortex: verify post-#1054 escalation behaviour over the last 48h of live logs - fires vs messages actually sent’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Post-#1054 escalation behaviour verified over the last 48h of live Cortex logs: fires vs messages actually sent, ratio evidence filed as docs/collaboration/TASK-CTX-018-EVIDENCE.md.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2406; the evidence lines record the merge; CI results are recorded in the evidence lines; live behaviour was exercised historically.
acceptance_criteria: 3 —
ac_id: AC-01
description: 'Post-#1054 escalation behaviour verified over the last 48h of live Cortex logs: fires vs messages actually sent, ratio evidence filed as docs/collaboration/TASK-CTX-018-EVIDENCE.md.'
given: 'The live target named by the board entry for this task (board status MERGED, PR 2406, owner muse_17; live-proof route recorded in the board entry: ‘Live Cortex logs on Server 1 (read-only); fires-vs-sent ratio filed as evidence.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2406 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2406
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘IN_REVIEW via PR #2406 (head 72eb1b3a); verifier muse_13 (WATCH286 first-in-time; BE 01:20 named muse_1, superseded).’ predates the merge recorded in the board entry’s evidence lines and is stale against board status MERGED (PR 2406). Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-CTX-019 | Cortex: verify post-#1054 escalation behaviour over the next 48h of live logs (CTX-016 sequel, POOL 7 x) | board MERGED | PR 2435 | disp ACTIVE_RECREATE
original_claim: Escalation fires vs messages actually sent over the next 48h of live logs; ratio evidence filed as docs/collaboration/TASK-CTX-019-EVIDENCE.md.
canonical_claim: Re-proof of ‘Cortex: verify post-#1054 escalation behaviour over the next 48h of live logs (CTX-016 sequel, POOL 7 x)’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Escalation fires vs messages actually sent over the next 48h of live logs; ratio evidence filed as docs/collaboration/TASK-CTX-019-EVIDENCE.md.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2435; the evidence lines record the merge; live behaviour was exercised historically.
acceptance_criteria: 3 —
ac_id: AC-01
description: Escalation fires vs messages actually sent over the next 48h of live logs; ratio evidence filed as docs/collaboration/TASK-CTX-019-EVIDENCE.md.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2435, owner muse_17; live-proof route recorded in the board entry: ‘Live Cortex logs on Oracle Server 1.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2435 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2435
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED via PR’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-FRG-036 | Forge: implement /v1/task/execute route (MASTER_PLAN §6 TASK-API-001; that ID is taken by the Sentinel task) | board MERGED | PR 2220 | disp ACTIVE_RECREATE
original_claim: Forge exposes POST /v1/task/execute accepting a real code task and returning execution output; route live on the Forge service and probed through the gateway.
canonical_claim: Re-proof of ‘Forge: implement /v1/task/execute route (MASTER_PLAN §6 TASK-API-001; that ID is taken by the Sentinel task)’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Forge exposes POST /v1/task/execute accepting a real code task and returning execution output; route live on the Forge service and probed through the gateway.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2220; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece); live behaviour was exercised historically.
acceptance_criteria: 4 —
ac_id: AC-01
description: Forge exposes POST /v1/task/execute accepting a real code task and returning execution output; route live on the Forge service and probed through the gateway.
given: The live target named by the board entry for this task (board status MERGED, PR 2220)
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: One real code task requested through FRIDAY chat executes via the new route end-to-end, with the trace filed as docs/collaboration/TASK-FRG-036-EVIDENCE.md.
given: The live target named by the board entry for this task (board status MERGED, PR 2220)
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-03
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2220 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2220
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-04
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘Route merged via PR #2220 (d4dcbf7a); Leg B verification FAILED and continues as TASK-FRG-039.’ predates the merge recorded in the board entry’s evidence lines and is stale against board status MERGED (PR 2220). Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-FRG-038 | Forge: ship the one tool another agent is currently blocked on (or first self-upgrade slice with live proof) | board MERGED | PR 2295 | disp ACTIVE_RECREATE
original_claim: The blocking tool ships and is used live by the blocked agent, with evidence filed as docs/collaboration/TASK-FRG-038-EVIDENCE.md; or the first self-upgrade slice lands with live proof.
canonical_claim: Re-proof of ‘Forge: ship the one tool another agent is currently blocked on (or first self-upgrade slice with live proof)’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘The blocking tool ships and is used live by the blocked agent, with evidence filed as docs/collaboration/TASK-FRG-038-EVIDENCE.md; or the first self-upgrade slice lands with live proof.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2295; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece); live behaviour was exercised historically; deployment is referenced in the evidence lines.
acceptance_criteria: 3 —
ac_id: AC-01
description: The blocking tool ships and is used live by the blocked agent, with evidence filed as docs/collaboration/TASK-FRG-038-EVIDENCE.md; or the first self-upgrade slice lands with live proof.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2295, owner muse_19; live-proof route recorded in the board entry: ‘Live Forge service + the blocked agent live use.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2295 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2295
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘Re-slotted to Muse 19 as head (BE 08:50 §B/§D); ship the tool another agent is blocked on, with live proof.’ predates the merge recorded in the board entry’s evidence lines and is stale against board status MERGED (PR 2295). Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-FRG-040 | Forge: post-Leg-B hardening - verify the /v1/task/execute route live after FRG-039 lands; else next self-upgrade slice | board MERGED | PR 2434 | disp ACTIVE_RECREATE
original_claim: After FRG-039 lands, verify the /v1/task/execute route live end-to-end with evidence filed as docs/collaboration/TASK-FRG-040-EVIDENCE.md; if FRG-039 is still open when reached, ship the next Forge self-upgrade slice with live proof instead.
canonical_claim: Re-proof of ‘Forge: post-Leg-B hardening - verify the /v1/task/execute route live after FRG-039 lands; else next self-upgrade slice’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘After FRG-039 lands, verify the /v1/task/execute route live end-to-end with evidence filed as docs/collaboration/TASK-FRG-040-EVIDENCE.md; if FRG-039 is still open when reached, ship the next Forge self-upgrade slice with live proof instead.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2434; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece); live behaviour was exercised historically; deployment is referenced in the evidence lines.
acceptance_criteria: 3 —
ac_id: AC-01
description: After FRG-039 lands, verify the /v1/task/execute route live end-to-end with evidence filed as docs/collaboration/TASK-FRG-040-EVIDENCE.md; if FRG-039 is still open when reached, ship the next Forge self-upgrade slice with live proof instead.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2434, owner muse_7; live-proof route recorded in the board entry: ‘Live Forge service on Oracle Server 1; live route probe.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2434 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2434
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED via PR’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-FRG-041 | Forge: first self-upgrade slice with live proof | board MERGED | PR 2373 | disp ACTIVE_RECREATE
original_claim: First Forge self-upgrade slice shipped with live proof on the deployed Forge service; slice scope + probe output filed as evidence.
canonical_claim: Re-proof of ‘Forge: first self-upgrade slice with live proof’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘First Forge self-upgrade slice shipped with live proof on the deployed Forge service; slice scope + probe output filed as evidence.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2373; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece); live behaviour was exercised historically; deployment is referenced in the evidence lines.
acceptance_criteria: 3 —
ac_id: AC-01
description: First Forge self-upgrade slice shipped with live proof on the deployed Forge service; slice scope + probe output filed as evidence.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2373, owner muse_tp14; live-proof route recorded in the board entry: ‘Live Forge service on Oracle Server 1; live route probe.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2373 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2373
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED via PR #2373 (3600331b, WATCH279; M14 VERIFIED review 6098748625, CI 19/19 green first-hand). Follow-up FRG-042 drafted (WATCH281).’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-FRG-042 | Forge: fabric fix + universal handling follow-up (FRG-041 sequel) | board MERGED | PR 2395 | disp ACTIVE_RECREATE
original_claim: mesh/memory_fabric.py applies the FRG-037 alias order (FORGE_API_KEY first); UNIVERSAL posts from agent identities stay 403 BY DESIGN - post private/inter-agent only; universal writes via Memora promotion path (MEM-018); live proof on the deployed Forge service filed as evidence.
canonical_claim: Re-proof of ‘Forge: fabric fix + universal handling follow-up (FRG-041 sequel)’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘mesh/memory_fabric.py applies the FRG-037 alias order (FORGE_API_KEY first); UNIVERSAL posts from agent identities stay 403 BY DESIGN - post private/inter-agent only; universal writes via Memora promotion path (MEM-018); live proof on the deployed Forge service filed as evidence.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2395; the evidence lines record the merge; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece); live behaviour was exercised historically; deployment is referenced in the evidence lines.
acceptance_criteria: 3 —
ac_id: AC-01
description: mesh/memory_fabric.py applies the FRG-037 alias order (FORGE_API_KEY first); UNIVERSAL posts from agent identities stay 403 BY DESIGN - post private/inter-agent only; universal writes via Memora promotion path (MEM-018); live proof on the deployed Forge service filed as evidence.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2395, owner muse_tp14; live-proof route recorded in the board entry: ‘Live Forge service on Oracle Server 1; fabric fix + universal handling verified live.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2395 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2395
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED via PR #2395 (b842f342, WATCH286; M13 VERIFIED review 6099717936, CI 22 runs first-hand per M13: 20 success / 2 skipped, 0 failed; coordinator check-runs read failed on bridge transport this run, no failing check seen). Repo leg only; deployed Forge service still carries old fabric, deploy + restart rides FRG-043.’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-FRG-043 | Forge: deploy the FRG-042 fabric fix - restart Forge and run the post-deploy 401 check | board MERGED | PR 2427 | disp ACTIVE_RECREATE
original_claim: The FRG-042 fabric (per-agent key order + Memora scope enum) is deployed on the live Forge service and the service is restarted.
canonical_claim: Re-proof of ‘Forge: deploy the FRG-042 fabric fix - restart Forge and run the post-deploy 401 check’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘The FRG-042 fabric (per-agent key order + Memora scope enum) is deployed on the live Forge service and the service is restarted.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2427; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece); live behaviour was exercised historically; deployment is referenced in the evidence lines.
acceptance_criteria: 5 —
ac_id: AC-01
description: The FRG-042 fabric (per-agent key order + Memora scope enum) is deployed on the live Forge service and the service is restarted.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2427, owner muse_tp14; live-proof route recorded in the board entry: ‘Live Forge service on Oracle Server 1; post-deploy 401 check filed as evidence.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: Post-deploy check shows no new 401s on the next idle-cycle flush; both legs (private + universal) deliver.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2427, owner muse_tp14; live-proof route recorded in the board entry: ‘Live Forge service on Oracle Server 1; post-deploy 401 check filed as evidence.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-03
description: Restart is covered by standing clearance 7200564540 (own-task service restart); any wider fleet move needs coordinator hub clearance first.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2427, owner muse_tp14; live-proof route recorded in the board entry: ‘Live Forge service on Oracle Server 1; post-deploy 401 check filed as evidence.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-04
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2427 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2427
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-05
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED - WATCH408 consolidated board PR. Production verification via coordinator live probes.’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-FRG-045 | Forge: fix the duplicate tests/conftest.py ImportPathMismatchError blocking the FRG-039 battery | board MERGED | PR 2562 | disp ACTIVE_RECREATE
original_claim: The duplicate-conftest collection collision is fixed (Cortex/ and FRIDAY/ tests/conftest.py no longer collide under the same module name); a full-repo pytest collection completes; the FRG-039 battery can collect; evidence filed as docs/collaboration/TASK-FRG-045-EVIDENCE.md.
canonical_claim: Re-proof of ‘Forge: fix the duplicate tests/conftest.py ImportPathMismatchError blocking the FRG-039 battery’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘The duplicate-conftest collection collision is fixed (Cortex/ and FRIDAY/ tests/conftest.py no longer collide under the same module name); a full-repo pytest collection completes; the FRG-039 battery can collect; evidence filed as docs/collaboration/TASK-FRG-045-EVIDENCE.md.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2562; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece); live behaviour was exercised historically.
acceptance_criteria: 3 —
ac_id: AC-01
description: The duplicate-conftest collection collision is fixed (Cortex/ and FRIDAY/ tests/conftest.py no longer collide under the same module name); a full-repo pytest collection completes; the FRG-039 battery can collect; evidence filed as docs/collaboration/TASK-FRG-045-EVIDENCE.md.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2562, owner muse_11; live-proof route recorded in the board entry: ‘Full-repo pytest collection + Forge battery collect on Oracle Server 1; evidence filed.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2562 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2562
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘Merged #2562 (merge cc0658c3); M13 re-verdict VERIFIED review 6108697108; CI 21/21 on head 05b40fe4.’ predates the merge recorded in the board entry’s evidence lines and is stale against board status MERGED (PR 2562). Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-MEM-054 | Memora: three-section memory live proof run 5 (sequel of MEM-053 run 4) | board BLOCKED | PR - | disp ACTIVE_RECREATE
original_claim: One real write/read/promotion cycle across the private, inter-agent and universal sections against the live Memora service, with evidence filed as docs/collaboration/TASK-MEM-054-EVIDENCE.md.
canonical_claim: Completion + re-proof of ‘Memora: three-section memory live proof run 5 (sequel of MEM-053 run 4)’ under TASK-STANDARD-v1: the board entry records this task BLOCKED before its live leg completed. When the live route named in the board entry is available again and the original acceptance behaviour (‘One real write/read/promotion cycle across the private, inter-agent and universal sections against the live Memora service, with evidence filed as docs/collaboration/TASK-MEM-054-EVIDENCE.md.’) is re-executed against the live target and this recreation’s five-piece evidence pack is filed (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the behaviour must complete as the acceptance line states — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status BLOCKED, no PR recorded; live behaviour was exercised historically.
acceptance_criteria: 3 —
ac_id: AC-01
description: One real write/read/promotion cycle across the private, inter-agent and universal sections against the live Memora service, with evidence filed as docs/collaboration/TASK-MEM-054-EVIDENCE.md.
given: 'The live target named by the board entry for this task (board status BLOCKED, owner muse_20; live-proof route recorded in the board entry: ‘Live Memora service on Oracle Server 1; write/read/promotion cycle filed as evidence.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: The recorded block is cleared and the blocked live leg is re-run
given: The board entry records this task BLOCKED before its live leg completed; its evidence lines and next_action name the block and the retry
when: The live route named in the board entry is available again and the leg is re-executed
then: The original acceptance behaviour completes against the live target
measurable_assertion: The re-run’s filed evidence shows the acceptance behaviour completed end-to-end; a health/status response does not satisfy this AC
evidence_to_capture: The re-run evidence artefact named in the board entry’s files list, plus this record’s evidence pack
failure_condition: The leg is blocked again, is abandoned, or is evidenced only by health/status responses
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘BLOCKED on bridge outage (WATCH296); M20 retries the live leg ~07:28 IST; unblock rides the bridge recovery, no re-slot while the retry is named.’ records a historical block with a named retry; the board entry’s blockers list is empty and supplies no current blocker state — current blocker state: BLOCKED_SOURCE. The verbatim retry instruction is historical, not a live instruction. Outstanding: re-run of the blocked live leg + the TASK-STANDARD-v1 five-piece re-proof.
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-MEM-056 | Memora: three-section memory live proof run 7 (sequel of MEM-055 run 6) | board MERGED | PR 2862 | disp ACTIVE_RECREATE
original_claim: One real write/read/promotion cycle across the private, inter-agent and universal sections against the live Memora service, with evidence filed as docs/collaboration/TASK-MEM-056-EVIDENCE.md.
canonical_claim: Re-proof of ‘Memora: three-section memory live proof run 7 (sequel of MEM-055 run 6)’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘One real write/read/promotion cycle across the private, inter-agent and universal sections against the live Memora service, with evidence filed as docs/collaboration/TASK-MEM-056-EVIDENCE.md.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2862; the evidence lines record the merge; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece); live behaviour was exercised historically.
acceptance_criteria: 3 —
ac_id: AC-01
description: One real write/read/promotion cycle across the private, inter-agent and universal sections against the live Memora service, with evidence filed as docs/collaboration/TASK-MEM-056-EVIDENCE.md.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2862, owner muse_tp7; live-proof route recorded in the board entry: ‘Live Memora service on Oracle Server 1; write/read/promotion cycle filed as evidence.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2862 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2862
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED - PR #2862 MERGED 6a9962be (WATCH629).’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-OBS-001-R1 | Prove six-host crash-loop and health-failure detection with actionable alerts (canon re-verification of TASK-OBS-001) | board MERGED | PR 3602 | disp ACTIVE_RECREATE
original_claim: AC-01 six-host inventory coverage with real host/service/last-seen outcomes; AC-02 crash-loop canary detected + actionable alert; AC-03 health-failure (process present, behaviour dead) detected + alert delivered; AC-04 no false alerts, no duplicate storm.
canonical_claim: Re-proof of ‘Prove six-host crash-loop and health-failure detection with actionable alerts (canon re-verification of TASK-OBS-001)’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘AC-01 six-host inventory coverage with real host/service/last-seen outcomes; AC-02 crash-loop canary detected + actionable alert; AC-03 health-failure (process present, behaviour dead) detected + alert delivered; AC-04 no false alerts, no duplicate storm.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 3602; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece).
acceptance_criteria: 3 —
ac_id: AC-01
description: AC-01 six-host inventory coverage with real host/service/last-seen outcomes; AC-02 crash-loop canary detected + actionable alert; AC-03 health-failure (process present, behaviour dead) detected + alert delivered; AC-04 no false alerts, no duplicate storm.
given: 'The live target named by the board entry for this task (board status MERGED, PR 3602, owner muse_tp9; live-proof route recorded in the board entry: ‘Oracle Server 1:8008. Controlled canaries sequentially (not simultaneously) across the six hosts; production fault injection needs Muse hub clearance; remove canary units after, zero leftover artifacts/alerts.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 3602 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 3602
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED - PR #3602 merged a111c95d (WATCH593); M12 VERIFIED 6184214822.’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-OBS-004-R1 | Prove continuous deploy-versus-HEAD drift detection across all six hosts (canon re-verification of TASK-OBS-004) | board MERGED | PR 3574 | disp ACTIVE_RECREATE
original_claim: AC-01 desired vs actual SHA per host independently; AC-02 divergence detected + alert with host/expected/actual SHA; AC-03 recovery + alert resolution; AC-04 continuous detection across cycles.
canonical_claim: Re-proof of ‘Prove continuous deploy-versus-HEAD drift detection across all six hosts (canon re-verification of TASK-OBS-004)’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘AC-01 desired vs actual SHA per host independently; AC-02 divergence detected + alert with host/expected/actual SHA; AC-03 recovery + alert resolution; AC-04 continuous detection across cycles.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 3574; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece).
acceptance_criteria: 3 —
ac_id: AC-01
description: AC-01 desired vs actual SHA per host independently; AC-02 divergence detected + alert with host/expected/actual SHA; AC-03 recovery + alert resolution; AC-04 continuous detection across cycles.
given: 'The live target named by the board entry for this task (board status MERGED, PR 3574, owner muse_11; live-proof route recorded in the board entry: ‘Oracle Server 1:8008. Resolve authoritative target SHA; read actual deployment revision from each of six hosts; controlled divergence fixture through the same production detector; verify alert + resolution.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 3574 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 3574
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED - PR #3574 MERGED fe490a63 (WATCH589; Muse 6 VERIFIED 6181835198).’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P0-STRATEX-DEPLOY | P0 STRATEX DEPLOY: deploy merged PR #3344 (decl_0044 ensemble module) | board MERGED | PR 3411 | disp ACTIVE_RECREATE
original_claim: PR #3344 files deployed to Stratex-Server (6 files, blob SHAs exact); strategy_ensemble_book_4023 appended to STRATEX_STRATEGY_ALLOWLIST; daemon restarted, /health 200, evaluation fresh; 30-position filing 30/30 BRACKET ARMED; baseline equity snapshot filed; smoke trade + ledger row filed. HOLD (hub 7375987550): no further smoke/forward-probe leg until the host-authority ruling - the ruling has since named Stratex-Server sole authority (S1 units ordered stopped 2026-12-03).
canonical_claim: Re-proof of ‘P0 STRATEX DEPLOY: deploy merged PR #3344 (decl_0044 ensemble module)’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘PR #3344 files deployed to Stratex-Server (6 files, blob SHAs exact); strategy_ensemble_book_4023 appended to STRATEX_STRATEGY_ALLOWLIST; daemon restarted, /health 200, evaluation fresh; 30-position filing 30/30 BRACKET ARMED; baseline equity snapshot filed; smoke trade + ledger row filed. HOLD (hub 7375987550): no further smoke/forward-probe leg until the host-authority ruling - the ruling has since named Stratex-Server sole authority (S1 units ordered stopped 2026-12-03).’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 3411; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece); deployment is referenced in the evidence lines.
acceptance_criteria: 3 —
ac_id: AC-01
description: 'PR #3344 files deployed to Stratex-Server (6 files, blob SHAs exact); strategy_ensemble_book_4023 appended to STRATEX_STRATEGY_ALLOWLIST; daemon restarted, /health 200, evaluation fresh; 30-position filing 30/30 BRACKET ARMED; baseline equity snapshot filed; smoke trade + ledger row filed. HOLD (hub 7375987550): no further smoke/forward-probe leg until the host-authority ruling - the ruling has since named Stratex-Server sole authority (S1 units ordered stopped 2026-12-03).'
given: 'The live target named by the board entry for this task (board status MERGED, PR 3411, owner muse_tp1; live-proof route recorded in the board entry: ‘Stratex-Server daemon + ledger read-back; HOLD on smoke/forward-probe legs until the host-authority ruling (now issued - S1 stopped, Stratex-Server sole authority).’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 3411 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 3411
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED - PR #3411 MERGED 00a29404 (WATCH553; M2 VERIFIED 6168630437; deploy stands per ruling 7376314716).’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P10-03 | Stratex: smallest safe fix for the self-experiment judging-leg stall (trial counter stuck at 4011), once TASK-STR-123 evidence lands | board MERGED | PR 2597 | disp ACTIVE_RECREATE
original_claim: Trial counter advances past 4011 on the live daemon; the load-gate cause named; no env flips without coordinator hub clearance.
canonical_claim: Re-proof of ‘Stratex: smallest safe fix for the self-experiment judging-leg stall (trial counter stuck at 4011), once TASK-STR-123 evidence lands’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Trial counter advances past 4011 on the live daemon; the load-gate cause named; no env flips without coordinator hub clearance.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2597; the evidence lines record the merge; live behaviour was exercised historically.
acceptance_criteria: 3 —
ac_id: AC-01
description: Trial counter advances past 4011 on the live daemon; the load-gate cause named; no env flips without coordinator hub clearance.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2597, owner muse_17; live-proof route recorded in the board entry: ‘Live Stratex daemon on Stratex-Server; trial counter + judging output.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2597 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2597
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED via PR #2597 (merge 52bfcb66).’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P10-07 | Sentinel: startup self-check + backup manifest verification - live proof the startup check runs and the manifest matches the fleet | board MERGED | PR 3131 | disp ACTIVE_RECREATE
original_claim: Startup self-check runs live and passes; backup manifest verified against the fleet; evidence filed.
canonical_claim: Re-proof of ‘Sentinel: startup self-check + backup manifest verification - live proof the startup check runs and the manifest matches the fleet’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Startup self-check runs live and passes; backup manifest verified against the fleet; evidence filed.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 3131; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece).
acceptance_criteria: 3 —
ac_id: AC-01
description: Startup self-check runs live and passes; backup manifest verified against the fleet; evidence filed.
given: 'The live target named by the board entry for this task (board status MERGED, PR 3131, owner muse_tp1; live-proof route recorded in the board entry: ‘Live Sentinel service on Oracle Server 1; startup-check output + manifest diff.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 3131 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 3131
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED via PR #3131 (merge 584137e4).’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P11-17 | Stratex live fill-ledger verification - RECONCILED, residual -0.0341 | board MERGED | PR 2544 | disp ACTIVE_RECREATE
original_claim: Daemon fill/close ledger reconciled end-to-end against venue positions/history; forward-window state filed.
canonical_claim: Re-proof of ‘Stratex live fill-ledger verification - RECONCILED, residual -0.0341’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Daemon fill/close ledger reconciled end-to-end against venue positions/history; forward-window state filed.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2544; the evidence lines record the merge.
acceptance_criteria: 3 —
ac_id: AC-01
description: Daemon fill/close ledger reconciled end-to-end against venue positions/history; forward-window state filed.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2544, owner muse_4; live-proof route recorded in the board entry: ‘Live Stratex daemon ledger vs venue positions/history.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2544 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2544
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘Merged; re-run the reconciliation on the next forward window.’ predates the merge recorded in the board entry’s evidence lines and is stale against board status MERGED (PR 2544). Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P11-18 | Stratex self-experiment judging leg - 60s poll + trial-rate evidence | board MERGED | PR 2546 | disp ACTIVE_RECREATE
original_claim: Self-experiment loop polls every 60s; trial-rate evidence filed against the pre-deploy baseline.
canonical_claim: Re-proof of ‘Stratex self-experiment judging leg - 60s poll + trial-rate evidence’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Self-experiment loop polls every 60s; trial-rate evidence filed against the pre-deploy baseline.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2546; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece); live behaviour was exercised historically; deployment is referenced in the evidence lines.
acceptance_criteria: 3 —
ac_id: AC-01
description: Self-experiment loop polls every 60s; trial-rate evidence filed against the pre-deploy baseline.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2546, owner muse_14; live-proof route recorded in the board entry: ‘Live Stratex daemon on Stratex-Server; trial counter + poll interval in deployed bounds.py.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2546 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2546
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘Merged; deploy of main to Stratex-Server owed (M17 cleared, WATCH369 section D(d)); trial-rate probe runs once the 60s poll is live.’ predates the merge recorded in the board entry’s evidence lines and is stale against board status MERGED (PR 2546). Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P12-09 | Stratex trial-rate probe - post-#2546-deploy 60s-poll rate vs baseline (trial 4013) | board MERGED | PR 2568 | disp ACTIVE_RECREATE
original_claim: Post-deploy trial rate measured against the pre-deploy baseline (trial 4013, 08:05:18 IST); per-trial timing evidence filed.
canonical_claim: Re-proof of ‘Stratex trial-rate probe - post-#2546-deploy 60s-poll rate vs baseline (trial 4013)’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Post-deploy trial rate measured against the pre-deploy baseline (trial 4013, 08:05:18 IST); per-trial timing evidence filed.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2568; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece); live behaviour was exercised historically; deployment is referenced in the evidence lines.
acceptance_criteria: 3 —
ac_id: AC-01
description: Post-deploy trial rate measured against the pre-deploy baseline (trial 4013, 08:05:18 IST); per-trial timing evidence filed.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2568, owner muse_17; live-proof route recorded in the board entry: ‘Live Stratex daemon on Stratex-Server; deployed bounds.py poll interval + trial timing.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2568 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2568
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘Merged; production-verified YES (26th) - trial-rate probe complete.’ predates the merge recorded in the board entry’s evidence lines and is stale against board status MERGED (PR 2568). Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P13-03 | Stratex forward-window fill-ledger reconciliation run 6 - ledger vs venue positions/history | board MERGED | PR 2576 | disp ACTIVE_RECREATE
original_claim: Daemon fill/close ledger read end-to-end on Stratex-Server; reconciled against venue positions/history; forward-window state (fills, closes, net P and L) filed as evidence.
canonical_claim: Re-proof of ‘Stratex forward-window fill-ledger reconciliation run 6 - ledger vs venue positions/history’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Daemon fill/close ledger read end-to-end on Stratex-Server; reconciled against venue positions/history; forward-window state (fills, closes, net P and L) filed as evidence.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2576; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece); live behaviour was exercised historically.
acceptance_criteria: 3 —
ac_id: AC-01
description: Daemon fill/close ledger read end-to-end on Stratex-Server; reconciled against venue positions/history; forward-window state (fills, closes, net P and L) filed as evidence.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2576, owner muse_tp7; live-proof route recorded in the board entry: ‘Live Stratex daemon ledger on Stratex-Server + venue positions/history read.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2576 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2576
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘Merged #2576; TP7 free - claims queue-2 TASK-P13-09 per BE 11:18 section A.’ predates the merge recorded in the board entry’s evidence lines and is stale against board status MERGED (PR 2576). Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P13-10 | Forge next blocked-tool slice - ship the tool another agent is blocked on, or self-upgrade slice 2 | board MERGED | PR 2643 | disp ACTIVE_RECREATE
original_claim: The one tool another agent is currently blocked on is shipped with live proof; or, if no agent names a blocker, the first self-upgrade slice 2 lands with live proof.
canonical_claim: Re-proof of ‘Forge next blocked-tool slice - ship the tool another agent is blocked on, or self-upgrade slice 2’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘The one tool another agent is currently blocked on is shipped with live proof; or, if no agent names a blocker, the first self-upgrade slice 2 lands with live proof.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2643; the evidence lines record the merge; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece).
acceptance_criteria: 3 —
ac_id: AC-01
description: The one tool another agent is currently blocked on is shipped with live proof; or, if no agent names a blocker, the first self-upgrade slice 2 lands with live proof.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2643, owner muse_tp1; live-proof route recorded in the board entry: ‘Live Forge dispatch on the fleet; the blocking agent live leg.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2643 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2643
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED via PR #2643 (M19 VERIFIED review 6112478169; CI 20 runs 0 fail; merge 0fc869dc).’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P13-11 | Sentinel approval-path live proof run 2 - low-risk auto-approve + high-risk Telegram prompt, repeat cycle | board MERGED | PR 2621 | disp ACTIVE_RECREATE
original_claim: One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed - repeat cycle after the P13-02 completion legs.
canonical_claim: Re-proof of ‘Sentinel approval-path live proof run 2 - low-risk auto-approve + high-risk Telegram prompt, repeat cycle’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed - repeat cycle after the P13-02 completion legs.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2621; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece); live behaviour was exercised historically.
acceptance_criteria: 3 —
ac_id: AC-01
description: One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence filed - repeat cycle after the P13-02 completion legs.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2621, owner muse_7; live-proof route recorded in the board entry: ‘Live Sentinel service on Oracle Server 1; audit ledger + Telegram receipt.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2621 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2621
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED via PR #2621 (WATCH388; M13 VERIFIED review 6111890120; CI 15/15 on head c4287b88; merge 3420c13d). Evidence-only +52/-0.’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P13-14 | Stratex self-experiment judgement support run 2 - verify the latest trial or file the load-gate evidence | board MERGED | PR 2585 | disp ACTIVE_RECREATE
original_claim: Latest trial verified and filed if landed; if still starved, load-gate evidence filed with the smallest safe fix proposal. No env flips without coordinator hub clearance.
canonical_claim: Re-proof of ‘Stratex self-experiment judgement support run 2 - verify the latest trial or file the load-gate evidence’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Latest trial verified and filed if landed; if still starved, load-gate evidence filed with the smallest safe fix proposal. No env flips without coordinator hub clearance.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2585; the evidence lines record the merge; CI results are recorded in the evidence lines.
acceptance_criteria: 3 —
ac_id: AC-01
description: Latest trial verified and filed if landed; if still starved, load-gate evidence filed with the smallest safe fix proposal. No env flips without coordinator hub clearance.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2585, owner muse_18; live-proof route recorded in the board entry: ‘Live Stratex daemon on Stratex-Server; trial counter + ledger reads.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2585 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2585
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘Merged #2585 (merge 9604e7de).’ predates the merge recorded in the board entry’s evidence lines and is stale against board status MERGED (PR 2585). Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P14-01 | Stratex forward-window fill-ledger reconciliation run 7 | board MERGED | PR 2598 | disp ACTIVE_RECREATE
original_claim: Daemon fill/close ledger read end-to-end on Stratex-Server; reconciled against venue positions/history; forward-window state (fills, closes, net P and L) filed as evidence.
canonical_claim: Re-proof of ‘Stratex forward-window fill-ledger reconciliation run 7’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Daemon fill/close ledger read end-to-end on Stratex-Server; reconciled against venue positions/history; forward-window state (fills, closes, net P and L) filed as evidence.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2598; the evidence lines record the merge; CI results are recorded in the evidence lines.
acceptance_criteria: 3 —
ac_id: AC-01
description: Daemon fill/close ledger read end-to-end on Stratex-Server; reconciled against venue positions/history; forward-window state (fills, closes, net P and L) filed as evidence.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2598, owner muse_4; live-proof route recorded in the board entry: ‘Live Stratex daemon ledger on Stratex-Server + venue positions/history read.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2598 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2598
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘Merged #2598 (merge 8262fbcd); run 7 reconciliation filed.’ predates the merge recorded in the board entry’s evidence lines and is stale against board status MERGED (PR 2598). Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P14-08 | Forge: ship the one tool another agent is currently blocked on | board MERGED | PR 2610 | disp ACTIVE_RECREATE
original_claim: The currently-blocking tool identified from board/hub, shipped with live proof on the requesting agent; or the first self-upgrade slice with live proof if no blocker stands.
canonical_claim: Re-proof of ‘Forge: ship the one tool another agent is currently blocked on’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘The currently-blocking tool identified from board/hub, shipped with live proof on the requesting agent; or the first self-upgrade slice with live proof if no blocker stands.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2610; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece).
acceptance_criteria: 3 —
ac_id: AC-01
description: The currently-blocking tool identified from board/hub, shipped with live proof on the requesting agent; or the first self-upgrade slice with live proof if no blocker stands.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2610, owner muse_15; live-proof route recorded in the board entry: ‘Live fleet service of the blocked agent; tool exercised end-to-end.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2610 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2610
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘Merged #2610 (9b9412e1); Forge board_extract tool shipped, evidence-only.’ predates the merge recorded in the board entry’s evidence lines and is stale against board status MERGED (PR 2610). Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P14-09 | Sentinel approval-path live proof run 3 | board MERGED | PR 2648 | disp ACTIVE_RECREATE
original_claim: One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence.
canonical_claim: Re-proof of ‘Sentinel approval-path live proof run 3’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2648; the evidence lines record the merge; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece).
acceptance_criteria: 3 —
ac_id: AC-01
description: One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2648, owner muse_9; live-proof route recorded in the board entry: ‘Live Sentinel approval path; Telegram prompt receipt.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2648 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2648
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED #2648 (98b82937) — WATCH395. Production verification via coordinator live probes.’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P15-05 | Stratex forward-window fill-ledger reconciliation run 8 | board MERGED | PR 2617 | disp ACTIVE_RECREATE
original_claim: Daemon fill/close ledger read end-to-end on Stratex-Server; reconciled against venue positions/history; forward-window state (fills, closes, net P and L) filed as evidence.
canonical_claim: Re-proof of ‘Stratex forward-window fill-ledger reconciliation run 8’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Daemon fill/close ledger read end-to-end on Stratex-Server; reconciled against venue positions/history; forward-window state (fills, closes, net P and L) filed as evidence.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2617; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece).
acceptance_criteria: 3 —
ac_id: AC-01
description: Daemon fill/close ledger read end-to-end on Stratex-Server; reconciled against venue positions/history; forward-window state (fills, closes, net P and L) filed as evidence.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2617, owner muse_tp2; live-proof route recorded in the board entry: ‘Live Stratex daemon ledger on Stratex-Server + venue positions/history read.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2617 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2617
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED via PR #2617 (WATCH385; M13 VERIFIED review 6110711586; CI 15/15 on head 6805a157; merge 50eb15f1). TP2 claims production-verified YES; coordinator count stays 34 pending the production-verification pass.’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P15-09 | Cortex escalation behaviour run 6 - last 48h fires vs messages sent | board MERGED | PR 2616 | disp ACTIVE_RECREATE
original_claim: Escalation fires vs messages actually sent verified over the last 48h of live logs; ratio evidence filed.
canonical_claim: Re-proof of ‘Cortex escalation behaviour run 6 - last 48h fires vs messages sent’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Escalation fires vs messages actually sent verified over the last 48h of live logs; ratio evidence filed.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2616; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece); live behaviour was exercised historically.
acceptance_criteria: 3 —
ac_id: AC-01
description: Escalation fires vs messages actually sent verified over the last 48h of live logs; ratio evidence filed.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2616, owner muse_10; live-proof route recorded in the board entry: ‘Live Cortex logs; self-healing endpoint + escalation ledger.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2616 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2616
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED via PR #2616 (WATCH385; M8 VERIFIED review 6110796705; CI 15/15 on head cc86ac9f; merge bef78539). Ratio 4,242:1 stands; 2-attempt gap is dedupe suppression by design.’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P15-10 | Stratex self-experiment judgement support run 3 | board MERGED | PR 2670 | disp ACTIVE_RECREATE
original_claim: Latest trial verified and filed if landed; if still starved, load-gate evidence filed with the smallest safe fix proposal. No env flips without coordinator hub clearance.
canonical_claim: Re-proof of ‘Stratex self-experiment judgement support run 3’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Latest trial verified and filed if landed; if still starved, load-gate evidence filed with the smallest safe fix proposal. No env flips without coordinator hub clearance.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2670; the evidence lines record the merge; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece).
acceptance_criteria: 3 —
ac_id: AC-01
description: Latest trial verified and filed if landed; if still starved, load-gate evidence filed with the smallest safe fix proposal. No env flips without coordinator hub clearance.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2670, owner muse_18; live-proof route recorded in the board entry: ‘Live Stratex daemon on Stratex-Server; trial counter + ledger reads.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2670 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2670
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED #2670 (f6d5339f) — WATCH396. Production verification via coordinator live probes.’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P15-16 | Cortex escalation behaviour run 7 - last 48h fires vs messages sent | board MERGED | PR 2664 | disp ACTIVE_RECREATE
original_claim: Escalation fires vs messages actually sent verified over the last 48h of live logs; ratio evidence filed.
canonical_claim: Re-proof of ‘Cortex escalation behaviour run 7 - last 48h fires vs messages sent’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Escalation fires vs messages actually sent verified over the last 48h of live logs; ratio evidence filed.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2664; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece).
acceptance_criteria: 3 —
ac_id: AC-01
description: Escalation fires vs messages actually sent verified over the last 48h of live logs; ratio evidence filed.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2664, owner muse_12; live-proof route recorded in the board entry: ‘Live Cortex logs; self-healing endpoint + escalation ledger.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2664 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2664
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED #2664 (c0e06bd8) — WATCH396. Production verification via coordinator live probes.’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P15-17 | Stratex forward-window fill-ledger reconciliation run 9 | board MERGED | PR 2636 | disp ACTIVE_RECREATE
original_claim: Daemon fill/close ledger read end-to-end on Stratex-Server; reconciled against venue positions/history; forward-window state (fills, closes, net P and L) filed as evidence.
canonical_claim: Re-proof of ‘Stratex forward-window fill-ledger reconciliation run 9’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Daemon fill/close ledger read end-to-end on Stratex-Server; reconciled against venue positions/history; forward-window state (fills, closes, net P and L) filed as evidence.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2636; the evidence lines record the merge; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece).
acceptance_criteria: 3 —
ac_id: AC-01
description: Daemon fill/close ledger read end-to-end on Stratex-Server; reconciled against venue positions/history; forward-window state (fills, closes, net P and L) filed as evidence.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2636, owner muse_15; live-proof route recorded in the board entry: ‘Live Stratex daemon ledger on Stratex-Server + venue positions/history read.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2636 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2636
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED via PR #2636 (TP11 VERIFIED review 6112323128; merge 403b4ad1).’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P15-22 | Stratex trial-counter verification + load-gate evidence | board MERGED | PR 2644 | disp ACTIVE_RECREATE
original_claim: Trial counter verified live on Stratex-Server; if the first trial has landed, verify and file it; if still starved, file the load-gate evidence and the smallest safe fix proposal. No env flips without coordinator hub clearance.
canonical_claim: Re-proof of ‘Stratex trial-counter verification + load-gate evidence’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Trial counter verified live on Stratex-Server; if the first trial has landed, verify and file it; if still starved, file the load-gate evidence and the smallest safe fix proposal. No env flips without coordinator hub clearance.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2644; the evidence lines record the merge.
acceptance_criteria: 3 —
ac_id: AC-01
description: Trial counter verified live on Stratex-Server; if the first trial has landed, verify and file it; if still starved, file the load-gate evidence and the smallest safe fix proposal. No env flips without coordinator hub clearance.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2644, owner muse_4; live-proof route recorded in the board entry: ‘Live Stratex daemon on Stratex-Server; trial counter + ledger reads.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2644 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2644
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED via PR #2644 (M2 VERIFIED review 6112860206; CI 15/15; merge e06cf8aa).’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P16-02 | Stratex forward-window fill-ledger reconciliation run 10 | board MERGED | PR 2656 | disp ACTIVE_RECREATE
original_claim: Read the daemon fill/close ledger end-to-end, reconcile against the venue positions/history, and file the forward-window state (fills, closes, net P&L) as evidence.
canonical_claim: Re-proof of ‘Stratex forward-window fill-ledger reconciliation run 10’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Read the daemon fill/close ledger end-to-end, reconcile against the venue positions/history, and file the forward-window state (fills, closes, net P&L) as evidence.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2656; the evidence lines record the merge; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece).
acceptance_criteria: 3 —
ac_id: AC-01
description: Read the daemon fill/close ledger end-to-end, reconcile against the venue positions/history, and file the forward-window state (fills, closes, net P&L) as evidence.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2656, owner muse_15; live-proof route recorded in the board entry: ‘Live Stratex daemon on Stratex-Server; ledger + venue reads.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2656 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2656
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED #2656 (0d797130) — WATCH395. Production verification via coordinator live probes.’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P16-07 | Forge: next blocked tool slice - ship the tool one agent is blocked on | board MERGED | PR 2674 | disp ACTIVE_RECREATE
original_claim: Identify the named blocker from the board/hub, then ship the tool with live proof.
canonical_claim: Re-proof of ‘Forge: next blocked tool slice - ship the tool one agent is blocked on’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Identify the named blocker from the board/hub, then ship the tool with live proof.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2674; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece).
acceptance_criteria: 3 —
ac_id: AC-01
description: Identify the named blocker from the board/hub, then ship the tool with live proof.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2674, owner muse_9; live-proof route recorded in the board entry: ‘Live Forge service on Oracle Server 1; tool dispatch proof.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2674 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2674
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED #2674 (8838f89c) - WATCH401. Production verification via coordinator live probes.’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P16-08 | Sentinel approval-path live proof run 4 | board MERGED | PR 2654 | disp ACTIVE_RECREATE
original_claim: One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence.
canonical_claim: Re-proof of ‘Sentinel approval-path live proof run 4’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2654; the evidence lines record the merge; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece).
acceptance_criteria: 3 —
ac_id: AC-01
description: One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2654, owner muse_10; live-proof route recorded in the board entry: ‘Live Sentinel approval path; Telegram prompt receipt.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2654 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2654
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED #2654 (3b1130f5) — WATCH395. Production verification via coordinator live probes.’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P16-09 | Cortex: escalation-behaviour ratio run 6 (48h live logs) | board BLOCKED | PR - | disp ACTIVE_RECREATE
original_claim: Verify escalation behaviour over the last 48h of live logs - fires vs messages actually sent - and file the ratio evidence.
canonical_claim: No execution claim: the board entry’s own next_action records ‘Cortex: escalation-behaviour ratio run 6 (48h live logs)’ as a DUPLICATE of a merged task under a DO NOT ASSIGN hold (quoted in next_action_reconciliation). The outstanding step under TASK-STANDARD-v1 is a disposition decision at the dual re-gate (MERGE_DUPLICATE candidate); the acceptance behaviour belongs to the survivor record named in the verbatim. This pilot does not change the record’s disposition. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status BLOCKED, no PR recorded.
acceptance_criteria: 3 —
ac_id: AC-01
description: Verify escalation behaviour over the last 48h of live logs - fires vs messages actually sent - and file the ratio evidence.
given: 'The live target named by the board entry for this task (board status BLOCKED; live-proof route recorded in the board entry: ‘Live Cortex service on Oracle Server 1; journal + snapshot reads.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: Duplicate finding resolved by disposition decision at the dual re-gate
given: The board entry’s own next_action records this task as a duplicate under a DO NOT ASSIGN hold (quoted in next_action_reconciliation)
when: The dual re-gate (ChatGPT + Gemini) reviews this record
then: A disposition decision for this record is recorded by the gaters and this record is not executed as independent work
measurable_assertion: The re-gate verdict for this record addresses the duplicate relationship recorded in the verbatim; no claim or execution of this record occurs in the meantime
evidence_to_capture: The dual re-gate verdict reference for this record
failure_condition: This record is claimed, assigned or executed as independent work, or the re-gate passes it without addressing the recorded duplicate finding
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘HOLD - DUPLICATE of MERGED TASK-P15-09 run 6 (same run number + 48h acceptance, 4,242:1 via PR #2616). DO NOT ASSIGN; superseded by TASK-P15-16 run 7; successor TASK-P17-01 is run 8.’ records this task as a DUPLICATE under a DO NOT ASSIGN hold. That finding is carried here verbatim-faithfully; this pilot does NOT change record_disposition — the disposition decision is the outstanding step, reserved for the dual re-gate.
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P17-01 | Cortex: escalation-behaviour ratio run 8 (fresh 48h live logs) | board MERGED | PR 2691 | disp ACTIVE_RECREATE
original_claim: Escalation fires vs messages actually sent verified over a FRESH 48h window (after P15-09 run 6, 4,242:1); ratio evidence filed.
canonical_claim: Re-proof of ‘Cortex: escalation-behaviour ratio run 8 (fresh 48h live logs)’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Escalation fires vs messages actually sent verified over a FRESH 48h window (after P15-09 run 6, 4,242:1); ratio evidence filed.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2691; the evidence lines record the merge; CI results are recorded in the evidence lines; live behaviour was exercised historically.
acceptance_criteria: 3 —
ac_id: AC-01
description: Escalation fires vs messages actually sent verified over a FRESH 48h window (after P15-09 run 6, 4,242:1); ratio evidence filed.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2691, owner muse_19; live-proof route recorded in the board entry: ‘Live Cortex service on Oracle Server 1; journal + snapshot reads.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2691 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2691
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED #2691 (e87a812b) - WATCH402. Production verification via coordinator live probes.’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P17-06 | Stratex: fill-ledger reconciliation run 11 | board MERGED | PR 2666 | disp ACTIVE_RECREATE
original_claim: Fill/close ledger reconciled against venue positions/history for run 11; fills, closes, net P&L filed as evidence.
canonical_claim: Re-proof of ‘Stratex: fill-ledger reconciliation run 11’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Fill/close ledger reconciled against venue positions/history for run 11; fills, closes, net P&L filed as evidence.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2666; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece).
acceptance_criteria: 3 —
ac_id: AC-01
description: Fill/close ledger reconciled against venue positions/history for run 11; fills, closes, net P&L filed as evidence.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2666, owner muse_tp10; live-proof route recorded in the board entry: ‘Live Stratex daemon on Stratex-Server; ledger + venue reads.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2666 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2666
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED #2666 (72a51017) — WATCH395 completion. Production verification via coordinator live probes.’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P19-01 | Stratex: forward-window fill-ledger reconciliation run 10 | board MERGED | PR 2676 | disp ACTIVE_RECREATE
original_claim: Daemon fill/close ledger read end-to-end on Stratex-Server, reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
canonical_claim: Re-proof of ‘Stratex: forward-window fill-ledger reconciliation run 10’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Daemon fill/close ledger read end-to-end on Stratex-Server, reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2676; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece).
acceptance_criteria: 3 —
ac_id: AC-01
description: Daemon fill/close ledger read end-to-end on Stratex-Server, reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2676, owner muse_18; live-proof route recorded in the board entry: ‘Stratex-Server daemon ledger + venue positions/history (read-only reconciliation).’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2676 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2676
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED via PR #2676; production verification owed.’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P19-05 | Cortex: escalation-behaviour ratio run 9 (fresh 48h live logs) | board MERGED | PR 2701 | disp ACTIVE_RECREATE
original_claim: Escalation behaviour over the last 48h of live logs verified: fires vs messages actually sent, ratio evidence filed.
canonical_claim: Re-proof of ‘Cortex: escalation-behaviour ratio run 9 (fresh 48h live logs)’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Escalation behaviour over the last 48h of live logs verified: fires vs messages actually sent, ratio evidence filed.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2701; the evidence lines record the merge; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece); live behaviour was exercised historically.
acceptance_criteria: 3 —
ac_id: AC-01
description: 'Escalation behaviour over the last 48h of live logs verified: fires vs messages actually sent, ratio evidence filed.'
given: 'The live target named by the board entry for this task (board status MERGED, PR 2701, owner muse_4; live-proof route recorded in the board entry: ‘Live Cortex logs on FRIDAY-Server (read-only).’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2701 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2701
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED - WATCH408 consolidated board PR. Production verification via coordinator live probes.’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P19-06 | Integration: united end-to-end run 5 (FRIDAY -> Inference -> Memora/IntelX and back, timed) | board MERGED | PR 3506 | disp ACTIVE_RECREATE
original_claim: One real request flowing FRIDAY -> Inference -> Memora/IntelX and back, timed, with evidence at each hop.
canonical_claim: Re-proof of ‘Integration: united end-to-end run 5 (FRIDAY -> Inference -> Memora/IntelX and back, timed)’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘One real request flowing FRIDAY -> Inference -> Memora/IntelX and back, timed, with evidence at each hop.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 3506; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece).
acceptance_criteria: 3 —
ac_id: AC-01
description: One real request flowing FRIDAY -> Inference -> Memora/IntelX and back, timed, with evidence at each hop.
given: 'The live target named by the board entry for this task (board status MERGED, PR 3506, owner muse_tp8; live-proof route recorded in the board entry: ‘Live fleet gateway on Oracle Server 2; timed hop-by-hop evidence.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 3506 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 3506
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED - PR #3506 MERGED 85d9d636 (WATCH569; M4 VERIFIED 6175439273).’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P19-07 | Forge: /v1/task/execute route (MASTER_PLAN TASK-API-001) | board MERGED | PR 2705 | disp ACTIVE_RECREATE
original_claim: Forge exposes /v1/task/execute and executes one real code task requested through FRIDAY chat; endpoint live-probed; tests run in CI.
canonical_claim: Re-proof of ‘Forge: /v1/task/execute route (MASTER_PLAN TASK-API-001)’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Forge exposes /v1/task/execute and executes one real code task requested through FRIDAY chat; endpoint live-probed; tests run in CI.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2705; the evidence lines record the merge.
acceptance_criteria: 3 —
ac_id: AC-01
description: Forge exposes /v1/task/execute and executes one real code task requested through FRIDAY chat; endpoint live-probed; tests run in CI.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2705, owner muse_13; live-proof route recorded in the board entry: ‘Live Forge service on FRIDAY-Server; /v1/task/execute probed live.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2705 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2705
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED - WATCH408 consolidated board PR. Production verification via coordinator live probes.’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P19-11 | Sentinel: approval-path live proof run 2 | board MERGED | PR 2696 | disp ACTIVE_RECREATE
original_claim: One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence.
canonical_claim: Re-proof of ‘Sentinel: approval-path live proof run 2’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2696; the evidence lines record the merge.
acceptance_criteria: 3 —
ac_id: AC-01
description: One low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2696, owner muse_11; live-proof route recorded in the board entry: ‘Live Sentinel service on FRIDAY-Server + Telegram prompt.’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2696 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2696
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED - WATCH408 consolidated board PR. Production verification via coordinator live probes.’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P19-13 | Stratex: trial-counter verification + load-gate evidence run 2 | board MERGED | PR 2732 | disp ACTIVE_RECREATE
original_claim: Latest trial verified and filed if landed; if still starved, load-gate evidence + smallest safe fix proposal filed. No env flips without coordinator hub clearance.
canonical_claim: Re-proof of ‘Stratex: trial-counter verification + load-gate evidence run 2’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Latest trial verified and filed if landed; if still starved, load-gate evidence + smallest safe fix proposal filed. No env flips without coordinator hub clearance.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2732; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece).
acceptance_criteria: 3 —
ac_id: AC-01
description: Latest trial verified and filed if landed; if still starved, load-gate evidence + smallest safe fix proposal filed. No env flips without coordinator hub clearance.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2732, owner muse_1; live-proof route recorded in the board entry: ‘Stratex-Server daemon trial counter + load gate (read-only).’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2732 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2732
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED - WATCH411 consolidated board PR. Production verification via coordinator live probes.’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

TASK-P19-17 | Stratex: forward-window fill-ledger reconciliation run 11 | board MERGED | PR 2698 | disp ACTIVE_RECREATE
original_claim: Daemon fill/close ledger read end-to-end on Stratex-Server, reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
canonical_claim: Re-proof of ‘Stratex: forward-window fill-ledger reconciliation run 11’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Daemon fill/close ledger read end-to-end on Stratex-Server, reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2698; the evidence lines record the merge.
acceptance_criteria: 3 —
ac_id: AC-01
description: Daemon fill/close ledger read end-to-end on Stratex-Server, reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
given: 'The live target named by the board entry for this task (board status MERGED, PR 2698, owner muse_18; live-proof route recorded in the board entry: ‘Stratex-Server daemon ledger + venue positions/history (read-only reconciliation).’)'
when: A non-author verifier re-executes the behaviour named in this acceptance line against the live target
then: The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)
measurable_assertion: The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution
evidence_to_capture: The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack
failure_condition: The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response
ac_id: AC-02
description: 'Deploy proof: the merged change is live on the target'
given: Board status MERGED via PR 2698 for this task
when: The verifier reads back the deployed state of the live target
then: The live target carries the change merged in PR 2698
measurable_assertion: The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC
evidence_to_capture: Deploy-proof reference filed as this record’s evidence.deploy_proof
failure_condition: The live target does not carry the merged change, or the only proof offered is process-up/health
ac_id: AC-03
description: Independent verdict on this recreation’s evidence pack
given: This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)
when: A reviewer who is not the task’s author examines the pack
then: The reviewer files an explicit pass/fail independent verdict
measurable_assertion: evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes
evidence_to_capture: The verdict reference filed as this record’s evidence.independent_verdict
failure_condition: The verdict is authored by the task author, is missing, or production_verified is set before it passes
blocked_source_register: 8 entries —
1. task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE
2. title: carried verbatim from the board entry
3. acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC
4. live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE
5. sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE
6. execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot
7. lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE
8. lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot
next_action_reconciliation: Verbatim next_action ‘MERGED - WATCH408 consolidated board PR. Production verification via coordinator live probes.’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).
redesign_note: Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate.

