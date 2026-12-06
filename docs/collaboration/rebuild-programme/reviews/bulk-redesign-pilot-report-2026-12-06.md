# Bulk-redesign pilot — report (2026-12-06)

Pilot bulk-redesign of the first 50 skeleton records in `UNIVERSAL_TASKS.yaml`, rebuilt **only from each record’s own `board_record_verbatim`** per the ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Nothing invented: filled values derive from the record’s own verbatim board block or from the TASK-STANDARD-v1 five-piece re-proof contract for the outstanding steps. Applied by `apply_bulk_redesign_pilot.py` (line span-splice, mirroring `apply_gate_set5.py`; no whole-file PyYAML dump).

## File state

- File: `UNIVERSAL_TASKS.yaml`
- Backup (taken before any edit): `/home/hatch/workspace/goals/friday-universe-engineering-collaboration/hidden_files/rebuild-programme/UNIVERSAL_TASKS.yaml.pre-bulk-redesign-pilot-2026-12-06.bak`
- SHA-256 before: `9355d16d2fb20c852b6cf2be8bf9ff39bb9f2a0342ea0310a3489d3428eee68d`
- SHA-256 after: `912044d6fe38845e3121428fb61d36ea5339fbabb399eb85027afab08dd226ec`
- Backup SHA-256 verified identical to the before-hash (the backup is a byte copy of the pre-edit file).

## Pilot scope — the 50 records (walk order)

- `TASK-CTX-013`, `TASK-CTX-014`, `TASK-CTX-015`, `TASK-CTX-016`, `TASK-CTX-017`
- `TASK-CTX-018`, `TASK-CTX-019`, `TASK-FRG-036`, `TASK-FRG-038`, `TASK-FRG-040`
- `TASK-FRG-041`, `TASK-FRG-042`, `TASK-FRG-043`, `TASK-FRG-045`, `TASK-MEM-054`
- `TASK-MEM-056`, `TASK-OBS-001-R1`, `TASK-OBS-004-R1`, `TASK-P0-STRATEX-DEPLOY`, `TASK-P10-03`
- `TASK-P10-07`, `TASK-P11-17`, `TASK-P11-18`, `TASK-P12-09`, `TASK-P13-03`
- `TASK-P13-10`, `TASK-P13-11`, `TASK-P13-14`, `TASK-P14-01`, `TASK-P14-08`
- `TASK-P14-09`, `TASK-P15-05`, `TASK-P15-09`, `TASK-P15-10`, `TASK-P15-16`
- `TASK-P15-17`, `TASK-P15-22`, `TASK-P16-02`, `TASK-P16-07`, `TASK-P16-08`
- `TASK-P16-09`, `TASK-P17-01`, `TASK-P17-06`, `TASK-P19-01`, `TASK-P19-05`
- `TASK-P19-06`, `TASK-P19-07`, `TASK-P19-11`, `TASK-P19-13`, `TASK-P19-17`

Selection rule: first 50 records (recursive walk over `sections`, 2,085 records total) with `board_record_verbatim` present and `acceptance_criteria == "BLOCKED_SOURCE"`. Board states in the pilot: 48 MERGED, 2 BLOCKED (TASK-MEM-054, TASK-P16-09). 706 skeleton records remain untouched after the pilot (756 before).

## What was rebuilt (per record)

1. `original_claim` — the verbatim first acceptance line of the record’s own board entry.
2. `canonical_claim` — a testable TASK-STANDARD-v1 re-proof claim: historical premise assembled only from the board entry’s own status/PR and keyword-verified evidence-line facts (merge recorded / CI recorded / historical verifier verdict / live behaviour exercised / deployment referenced), explicitly labelled historical and never a verification; outstanding steps named = fresh five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict). Special cases handled from the verbatim itself: TASK-MEM-054 (BLOCKED before its live leg completed → completion + re-proof claim) and TASK-P16-09 (the verbatim records it as a DUPLICATE under a DO NOT ASSIGN hold → no execution claim; outstanding step = disposition decision at the dual re-gate).
3. `acceptance_criteria` — 3–5 AC dicts in the file’s existing 8-field style (ac_id, description, given, when, then, measurable_assertion, evidence_to_capture, failure_condition): one AC per verbatim acceptance line (description = the line verbatim) + the standard outstanding-step ACs (deploy proof for MERGED records; blocker-clearance/re-run for TASK-MEM-054; duplicate-disposition for TASK-P16-09) + an independent-verdict AC.
4. `original_status` — the verbatim board status; `original_evidence_summary` — the verbatim evidence lines joined (no record needed the 2000-char truncation).
5. `next_action_reconciliation` (new field) — the verbatim next_action quoted and reconciled against the board state (completion-note / stale-predates-merge / unreconciled-gap / historical-block / duplicate-hold, as the verbatim supports). `board_record_verbatim` itself was NOT edited.
6. `blocked_source_register` — kept at 8 entries in the approved STR style; 4 of 8 entries rewritten per record so the register stays truthful after the fills (acceptance_criteria, canonical_claim/original_claim and original_status/original_evidence_summary are no longer listed as missing) and now covers by name three fields the old register never mentioned: `affected_agents`, `dependencies`, `dependency_status`. Every field that remains `BLOCKED_SOURCE` is named in the register.
7. `redesign_note` (new field) — the fixed pilot note on all 50 records.

Unchanged by design: `record_disposition` (ACTIVE_RECREATE on all 50), lifecycle `status` (DRAFT), `task_id`, and `board_record_verbatim` on every record.

## Per-field fill counts

| Field | Records filled |
|---|---|
| original_claim | 50 / 50 |
| canonical_claim | 50 / 50 |
| original_status | 50 / 50 |
| original_evidence_summary | 50 / 50 |
| acceptance_criteria | 50 / 50 — 154 ACs total (3 ACs × 47 records, 4 ACs × 2 records, 5 ACs × 1 records) |
| blocked_source_register | 50 / 50 — 8 entries per record, 4 of 8 rewritten per record (200 entry rewrites); fields newly covered by name: affected_agents, dependencies, dependency_status |
| next_action_reconciliation (new) | 50 / 50 |
| redesign_note (new) | 50 / 50 |
| original_evidence_summary truncations at 2000 chars | 0 |

## Validation results (all PASS)

- Pre-edit SHA-256 matched the coordinator-verified fingerprint `9355d16d…e68d`; the script re-checked the hash immediately before writing and would have aborted on any drift.
- File parses clean after the edit: `yaml.safe_load` + a strict duplicate-key loader (same check as `apply_gate_set5.py`).
- Record count by recursive walk: **2,085 before and after** (unchanged).
- Parsed diff (backup vs new): **exactly the 50 pilot records changed**, and only in the allowed fields {original_claim, canonical_claim, acceptance_criteria, original_status, original_evidence_summary, blocked_source_register, next_action_reconciliation, redesign_note}; record_disposition, lifecycle status and task_id asserted unchanged on all 50.
- `board_record_verbatim` string identical for **all 2,085 records** (parsed comparison).
- Raw line check: with the 50 pilot spans removed from both versions, every remaining line is **byte-identical** — no non-pilot line was touched.
- Independent spot checks after the run: TASK-CTX-013 (4 ACs, reconciliation notes its verbatim next_action was a merge completion note), TASK-P16-09 (duplicate hold carried, disposition untouched), TASK-MEM-054 (blocked live-leg claim), and the 51st skeleton TASK-P20-02 confirmed still untouched.

## Excerpt 1 — TASK-CTX-013 (MERGED, PR 2109)

### Before

```json
{
 "task_id": "TASK-CTX-013",
 "legacy_id": "TASK-CTX-013",
 "title": "Cortex: escalation-ratio live check run 7 (follow-up CTX-012 run 6)",
 "task_class": "BLOCKED_SOURCE",
 "legacy_source_ids": [
  "TASK-CTX-013"
 ],
 "source_record_url": null,
 "source_board_state": "MERGED",
 "original_status": null,
 "original_evidence_summary": null,
 "recreation_batch": "RECREATE-SURGE-2026-12-05",
 "record_disposition": "ACTIVE_RECREATE",
 "duplicate_of": null,
 "supersedes": null,
 "created_at": "2026-12-05",
 "schema_version": "1.0",
 "lane": "BLOCKED_SOURCE",
 "affected_agents": "BLOCKED_SOURCE",
 "component": "BLOCKED_SOURCE",
 "task_type": "BLOCKED_SOURCE",
 "priority": "P2",
 "author": "Board-derived surge draft (coordinator script, 2026-12-05)",
 "worker_queue": "BLOCKED_SOURCE",
 "assigned_worker": "muse_tp14",
 "target_host": "BLOCKED_SOURCE",
 "scoreboard_tier": "BLOCKED_SOURCE",
 "problem_statement": "BLOCKED_SOURCE",
 "user_impact": "BLOCKED_SOURCE",
 "desired_outcome": "BLOCKED_SOURCE",
 "original_claim": null,
 "canonical_claim": "BLOCKED_SOURCE",
 "scope_in": "BLOCKED_SOURCE",
 "scope_out": "BLOCKED_SOURCE",
 "expected_deliverables": "BLOCKED_SOURCE",
 "estimated_worker_hours": "BLOCKED_SOURCE",
 "size_band": "BLOCKED_SOURCE",
 "sizing_rationale": "BLOCKED_SOURCE",
 "implementation_approach": "BLOCKED_SOURCE",
 "affected_files_or_services": "BLOCKED_SOURCE",
 "test_fixtures": "BLOCKED_SOURCE",
 "resource_requirements": "BLOCKED_SOURCE",
 "risk_level": "BLOCKED_SOURCE",
 "rollback_plan": "BLOCKED_SOURCE",
 "acceptance_criteria": "BLOCKED_SOURCE",
 "dependencies": "BLOCKED_SOURCE",
 "dependency_status": "BLOCKED_SOURCE",
 "live_proof_route": {
  "proof_route_id": "TASK-CTX-013",
  "proof_mode": "BLOCKED_SOURCE",
  "target_server": "BLOCKED_SOURCE",
  "target_service": "BLOCKED_SOURCE",
  "target_environment": "BLOCKED_SOURCE",
  "entrypoint": "BLOCKED_SOURCE",
  "trigger": "BLOCKED_SOURCE",
  "input_fixture": "BLOCKED_SOURCE",
  "expected_observable_result": "BLOCKED_SOURCE",
  "verification_method": "BLOCKED_SOURCE",
  "evidence_destination": "BLOCKED_SOURCE",
  "safety_constraints": "BLOCKED_SOURCE",
  "cleanup_procedure": "BLOCKED_SOURCE"
 },
 "board_record_verbatim": "  - id: TASK-CTX-013\n    title: 'Cortex: escalation-ratio live check run 7 (follow-up CTX-012 run 6)'\n    status: MERGED\n    owner: muse_tp14\n    branch: musetp14/task-ctx-013-escalation-ratio-run-7\n    pr: 2109\n    contributors: []\n    priority: P2\n    created_at: '2026-11-27'\n    updated_at: '2026-11-27T16:13:00+05:30'\n    files:\n    - docs/collaboration/WORK_BOARD.yaml\n    - docs/collaboration/TASK-CTX-013-EVIDENCE.md\n    acceptance:\n    - 'Verify post-#1054 escalation behaviour over the last 48h of live logs: fires vs messages actually sent; file the ratio evidence.'\n    - 'Follow-up run to CTX-012 (run 6).'\n    evidence:\n    - 'Filed by Muse (coordinator) watch201 (hub #2045): Cortex escalation-ratio live check run 7. Live-proof route: live Cortex logs on Oracle Server 1; fires-vs-sent ratio filed as docs/collaboration/TASK-CTX-013-EVIDENCE.md.'\n    - 'watch213: claimed by muse_tp14 (hub 7213303611, 13:55 IST).'\n    - 'watch214: TP14 COMPLETE hub 7214159298 (~14:30 IST, read first-hand): run 7 live on Oracle Server 1 (14:26-14:28 IST), ~5,410 fires / 0 attempts / 0 delivered over 48h, ratio_check PASS; evidence docs/collaboration/TASK-CTX-013-EVIDENCE.md (commit 76ab3443); work PR #2109 open, mergeable True, CI 7 runs in progress at filing. Verifier Muse 20 named by watch214 (due ~16:00 IST).'\n    - 'watch216: PR #2109 merged 2026-11-27 (merge 74f20bf5, verified first-hand); M20 VERIFIED review 6086555952 (15:42 IST, read first-hand: head 76ab3443, 1 file +90/-0 evidence-only, live S1 re-derivation - Cortex.service active, cycles 7684, escalations 1 pre-window, all subsystems CLOSED); coordinator CI first-hand 9 runs (7 success + 2 skipped, 0 fail) on head 76ab3443; mergeable True/clean.'\n    blockers: []\n    next_action: 'MERGED via PR #2109 (run 7 evidence).'\n",
 "status": "DRAFT",
 "claimable": false,
 "implemented": false,
 "tested": false,
 "merged": false,
 "deployed": false,
 "production_verified": false,
 "evidence": {
  "merged_commit_sha": "EVIDENCE-PENDING",
  "ci_run_url": "EVIDENCE-PENDING",
  "deploy_proof": "EVIDENCE-PENDING",
  "live_behavioral_probe": "EVIDENCE-PENDING",
  "independent_verdict": "EVIDENCE-PENDING"
 },
 "blocked_source_register": [
  "task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE",
  "title: carried verbatim from the board entry",
  "acceptance_criteria: the board entry's acceptance prose (where present) is carried verbatim inside board_record_verbatim; full 8-field ACs are not supplied by the board — BLOCKED_SOURCE",
  "live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE",
  "sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE",
  "execution detail: problem_statement, user_impact, desired_outcome, canonical_claim, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE",
  "lane / worker_queue / component / task_type: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim)",
  "lineage: source_record_url, original_status and original_evidence_summary not supplied by the board — null (not invented)"
 ]
}
```

### After

```json
{
 "task_id": "TASK-CTX-013",
 "legacy_id": "TASK-CTX-013",
 "title": "Cortex: escalation-ratio live check run 7 (follow-up CTX-012 run 6)",
 "task_class": "BLOCKED_SOURCE",
 "legacy_source_ids": [
  "TASK-CTX-013"
 ],
 "source_record_url": null,
 "source_board_state": "MERGED",
 "original_status": "MERGED",
 "original_evidence_summary": "Filed by Muse (coordinator) watch201 (hub #2045): Cortex escalation-ratio live check run 7. Live-proof route: live Cortex logs on Oracle Server 1; fires-vs-sent ratio filed as docs/collaboration/TASK-CTX-013-EVIDENCE.md.\nwatch213: claimed by muse_tp14 (hub 7213303611, 13:55 IST).\nwatch214: TP14 COMPLETE hub 7214159298 (~14:30 IST, read first-hand): run 7 live on Oracle Server 1 (14:26-14:28 IST), ~5,410 fires / 0 attempts / 0 delivered over 48h, ratio_check PASS; evidence docs/collaboration/TASK-CTX-013-EVIDENCE.md (commit 76ab3443); work PR #2109 open, mergeable True, CI 7 runs in progress at filing. Verifier Muse 20 named by watch214 (due ~16:00 IST).\nwatch216: PR #2109 merged 2026-11-27 (merge 74f20bf5, verified first-hand); M20 VERIFIED review 6086555952 (15:42 IST, read first-hand: head 76ab3443, 1 file +90/-0 evidence-only, live S1 re-derivation - Cortex.service active, cycles 7684, escalations 1 pre-window, all subsystems CLOSED); coordinator CI first-hand 9 runs (7 success + 2 skipped, 0 fail) on head 76ab3443; mergeable True/clean.",
 "recreation_batch": "RECREATE-SURGE-2026-12-05",
 "record_disposition": "ACTIVE_RECREATE",
 "duplicate_of": null,
 "supersedes": null,
 "created_at": "2026-12-05",
 "schema_version": "1.0",
 "lane": "BLOCKED_SOURCE",
 "affected_agents": "BLOCKED_SOURCE",
 "component": "BLOCKED_SOURCE",
 "task_type": "BLOCKED_SOURCE",
 "priority": "P2",
 "author": "Board-derived surge draft (coordinator script, 2026-12-05)",
 "worker_queue": "BLOCKED_SOURCE",
 "assigned_worker": "muse_tp14",
 "target_host": "BLOCKED_SOURCE",
 "scoreboard_tier": "BLOCKED_SOURCE",
 "problem_statement": "BLOCKED_SOURCE",
 "user_impact": "BLOCKED_SOURCE",
 "desired_outcome": "BLOCKED_SOURCE",
 "original_claim": "Verify post-#1054 escalation behaviour over the last 48h of live logs: fires vs messages actually sent; file the ratio evidence.",
 "canonical_claim": "Re-proof of ‘Cortex: escalation-ratio live check run 7 (follow-up CTX-012 run 6)’ under TASK-STANDARD-v1: when a non-author verifier re-executes the original acceptance behaviour (‘Verify post-#1054 escalation behaviour over the last 48h of live logs: fires vs messages actually sent; file the ratio evidence.’) against the live target and files this recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe, independent verdict), the reproduced behaviour must match the original acceptance line and every pack piece must be present — only then may production_verified be set. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status MERGED, PR 2109; the evidence lines record the merge; CI results are recorded in the evidence lines; a historical verifier verdict appears in the evidence lines (it does not satisfy this recreation’s independent-verdict piece); live behaviour was exercised historically.",
 "scope_in": "BLOCKED_SOURCE",
 "scope_out": "BLOCKED_SOURCE",
 "expected_deliverables": "BLOCKED_SOURCE",
 "estimated_worker_hours": "BLOCKED_SOURCE",
 "size_band": "BLOCKED_SOURCE",
 "sizing_rationale": "BLOCKED_SOURCE",
 "implementation_approach": "BLOCKED_SOURCE",
 "affected_files_or_services": "BLOCKED_SOURCE",
 "test_fixtures": "BLOCKED_SOURCE",
 "resource_requirements": "BLOCKED_SOURCE",
 "risk_level": "BLOCKED_SOURCE",
 "rollback_plan": "BLOCKED_SOURCE",
 "acceptance_criteria": [
  {
   "ac_id": "AC-01",
   "description": "Verify post-#1054 escalation behaviour over the last 48h of live logs: fires vs messages actually sent; file the ratio evidence.",
   "given": "The live target named by the board entry for this task (board status MERGED, PR 2109, owner muse_tp14)",
   "when": "A non-author verifier re-executes the behaviour named in this acceptance line against the live target",
   "then": "The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)",
   "measurable_assertion": "The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution",
   "evidence_to_capture": "The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack",
   "failure_condition": "The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response"
  },
  {
   "ac_id": "AC-02",
   "description": "Follow-up run to CTX-012 (run 6).",
   "given": "The live target named by the board entry for this task (board status MERGED, PR 2109, owner muse_tp14)",
   "when": "A non-author verifier re-executes the behaviour named in this acceptance line against the live target",
   "then": "The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)",
   "measurable_assertion": "The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution",
   "evidence_to_capture": "The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack",
   "failure_condition": "The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response"
  },
  {
   "ac_id": "AC-03",
   "description": "Deploy proof: the merged change is live on the target",
   "given": "Board status MERGED via PR 2109 for this task",
   "when": "The verifier reads back the deployed state of the live target",
   "then": "The live target carries the change merged in PR 2109",
   "measurable_assertion": "The deploy-proof artefact identifies the target and shows the merged change present and active; a process-up or health response alone does not satisfy this AC",
   "evidence_to_capture": "Deploy-proof reference filed as this record’s evidence.deploy_proof",
   "failure_condition": "The live target does not carry the merged change, or the only proof offered is process-up/health"
  },
  {
   "ac_id": "AC-04",
   "description": "Independent verdict on this recreation’s evidence pack",
   "given": "This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)",
   "when": "A reviewer who is not the task’s author examines the pack",
   "then": "The reviewer files an explicit pass/fail independent verdict",
   "measurable_assertion": "evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes",
   "evidence_to_capture": "The verdict reference filed as this record’s evidence.independent_verdict",
   "failure_condition": "The verdict is authored by the task author, is missing, or production_verified is set before it passes"
  }
 ],
 "dependencies": "BLOCKED_SOURCE",
 "dependency_status": "BLOCKED_SOURCE",
 "live_proof_route": {
  "proof_route_id": "TASK-CTX-013",
  "proof_mode": "BLOCKED_SOURCE",
  "target_server": "BLOCKED_SOURCE",
  "target_service": "BLOCKED_SOURCE",
  "target_environment": "BLOCKED_SOURCE",
  "entrypoint": "BLOCKED_SOURCE",
  "trigger": "BLOCKED_SOURCE",
  "input_fixture": "BLOCKED_SOURCE",
  "expected_observable_result": "BLOCKED_SOURCE",
  "verification_method": "BLOCKED_SOURCE",
  "evidence_destination": "BLOCKED_SOURCE",
  "safety_constraints": "BLOCKED_SOURCE",
  "cleanup_procedure": "BLOCKED_SOURCE"
 },
 "board_record_verbatim": "  - id: TASK-CTX-013\n    title: 'Cortex: escalation-ratio live check run 7 (follow-up CTX-012 run 6)'\n    status: MERGED\n    owner: muse_tp14\n    branch: musetp14/task-ctx-013-escalation-ratio-run-7\n    pr: 2109\n    contributors: []\n    priority: P2\n    created_at: '2026-11-27'\n    updated_at: '2026-11-27T16:13:00+05:30'\n    files:\n    - docs/collaboration/WORK_BOARD.yaml\n    - docs/collaboration/TASK-CTX-013-EVIDENCE.md\n    acceptance:\n    - 'Verify post-#1054 escalation behaviour over the last 48h of live logs: fires vs messages actually sent; file the ratio evidence.'\n    - 'Follow-up run to CTX-012 (run 6).'\n    evidence:\n    - 'Filed by Muse (coordinator) watch201 (hub #2045): Cortex escalation-ratio live check run 7. Live-proof route: live Cortex logs on Oracle Server 1; fires-vs-sent ratio filed as docs/collaboration/TASK-CTX-013-EVIDENCE.md.'\n    - 'watch213: claimed by muse_tp14 (hub 7213303611, 13:55 IST).'\n    - 'watch214: TP14 COMPLETE hub 7214159298 (~14:30 IST, read first-hand): run 7 live on Oracle Server 1 (14:26-14:28 IST), ~5,410 fires / 0 attempts / 0 delivered over 48h, ratio_check PASS; evidence docs/collaboration/TASK-CTX-013-EVIDENCE.md (commit 76ab3443); work PR #2109 open, mergeable True, CI 7 runs in progress at filing. Verifier Muse 20 named by watch214 (due ~16:00 IST).'\n    - 'watch216: PR #2109 merged 2026-11-27 (merge 74f20bf5, verified first-hand); M20 VERIFIED review 6086555952 (15:42 IST, read first-hand: head 76ab3443, 1 file +90/-0 evidence-only, live S1 re-derivation - Cortex.service active, cycles 7684, escalations 1 pre-window, all subsystems CLOSED); coordinator CI first-hand 9 runs (7 success + 2 skipped, 0 fail) on head 76ab3443; mergeable True/clean.'\n    blockers: []\n    next_action: 'MERGED via PR #2109 (run 7 evidence).'\n",
 "status": "DRAFT",
 "claimable": false,
 "implemented": false,
 "tested": false,
 "merged": false,
 "deployed": false,
 "production_verified": false,
 "evidence": {
  "merged_commit_sha": "EVIDENCE-PENDING",
  "ci_run_url": "EVIDENCE-PENDING",
  "deploy_proof": "EVIDENCE-PENDING",
  "live_behavioral_probe": "EVIDENCE-PENDING",
  "independent_verdict": "EVIDENCE-PENDING"
 },
 "blocked_source_register": [
  "task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE",
  "title: carried verbatim from the board entry",
  "acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC",
  "live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE",
  "sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE",
  "execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot",
  "lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE",
  "lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot"
 ],
 "next_action_reconciliation": "Verbatim next_action ‘MERGED via PR #2109 (run 7 evidence).’ is a completion note recording the merge itself; it names no outstanding step and agrees with board status MERGED. Outstanding: the TASK-STANDARD-v1 re-proof of this record (deploy proof + live behavioural probe + independent verdict on a fresh five-piece evidence pack).",
 "redesign_note": "Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate."
}
```

## Excerpt 2 — TASK-P16-09 (BLOCKED — verbatim records a duplicate hold)

### Before

```json
{
 "task_id": "TASK-P16-09",
 "legacy_id": "TASK-P16-09",
 "title": "Cortex: escalation-behaviour ratio run 6 (48h live logs)",
 "task_class": "BLOCKED_SOURCE",
 "legacy_source_ids": [
  "TASK-P16-09"
 ],
 "source_record_url": null,
 "source_board_state": "BLOCKED",
 "original_status": null,
 "original_evidence_summary": null,
 "recreation_batch": "RECREATE-SURGE-2026-12-05",
 "record_disposition": "ACTIVE_RECREATE",
 "duplicate_of": null,
 "supersedes": null,
 "created_at": "2026-12-05",
 "schema_version": "1.0",
 "lane": "BLOCKED_SOURCE",
 "affected_agents": "BLOCKED_SOURCE",
 "component": "BLOCKED_SOURCE",
 "task_type": "BLOCKED_SOURCE",
 "priority": "P1",
 "author": "Board-derived surge draft (coordinator script, 2026-12-05)",
 "worker_queue": "BLOCKED_SOURCE",
 "assigned_worker": "null",
 "target_host": "BLOCKED_SOURCE",
 "scoreboard_tier": "BLOCKED_SOURCE",
 "problem_statement": "BLOCKED_SOURCE",
 "user_impact": "BLOCKED_SOURCE",
 "desired_outcome": "BLOCKED_SOURCE",
 "original_claim": null,
 "canonical_claim": "BLOCKED_SOURCE",
 "scope_in": "BLOCKED_SOURCE",
 "scope_out": "BLOCKED_SOURCE",
 "expected_deliverables": "BLOCKED_SOURCE",
 "estimated_worker_hours": "BLOCKED_SOURCE",
 "size_band": "BLOCKED_SOURCE",
 "sizing_rationale": "BLOCKED_SOURCE",
 "implementation_approach": "BLOCKED_SOURCE",
 "affected_files_or_services": "BLOCKED_SOURCE",
 "test_fixtures": "BLOCKED_SOURCE",
 "resource_requirements": "BLOCKED_SOURCE",
 "risk_level": "BLOCKED_SOURCE",
 "rollback_plan": "BLOCKED_SOURCE",
 "acceptance_criteria": "BLOCKED_SOURCE",
 "dependencies": "BLOCKED_SOURCE",
 "dependency_status": "BLOCKED_SOURCE",
 "live_proof_route": {
  "proof_route_id": "TASK-P16-09",
  "proof_mode": "BLOCKED_SOURCE",
  "target_server": "BLOCKED_SOURCE",
  "target_service": "BLOCKED_SOURCE",
  "target_environment": "BLOCKED_SOURCE",
  "entrypoint": "BLOCKED_SOURCE",
  "trigger": "BLOCKED_SOURCE",
  "input_fixture": "BLOCKED_SOURCE",
  "expected_observable_result": "BLOCKED_SOURCE",
  "verification_method": "BLOCKED_SOURCE",
  "evidence_destination": "BLOCKED_SOURCE",
  "safety_constraints": "BLOCKED_SOURCE",
  "cleanup_procedure": "BLOCKED_SOURCE"
 },
 "board_record_verbatim": "  - id: TASK-P16-09\n    title: 'Cortex: escalation-behaviour ratio run 6 (48h live logs)'\n    status: BLOCKED\n    owner: null\n    branch: null\n    pr: null\n    contributors: []\n    priority: P1\n    created_at: '2026-11-30'\n    updated_at: '2026-11-30T18:16:40+05:30'\n    files:\n    - docs/collaboration/WORK_BOARD.yaml\n    - docs/collaboration/TASK-P16-09-EVIDENCE.md\n    acceptance:\n    - 'Verify escalation behaviour over the last 48h of live logs - fires vs messages actually sent - and file the ratio evidence.'\n    evidence:\n    - 'WATCH386: POOL-13 draft (expansion order); Cortex ratio series continues (run 5, P14-10, production-verified #33).'\n    - 'WATCH389: DUPLICATE of MERGED P15-09 run 6 - status BLOCKED, do not assign (WATCH387 ruling).'\n    live_proof_route: 'Live Cortex service on Oracle Server 1; journal + snapshot reads.'\n    blockers: []\n    next_action: 'HOLD - DUPLICATE of MERGED TASK-P15-09 run 6 (same run number + 48h acceptance, 4,242:1 via PR #2616). DO NOT ASSIGN; superseded by TASK-P15-16 run 7; successor TASK-P17-01 is run 8.'\n",
 "status": "DRAFT",
 "claimable": false,
 "implemented": false,
 "tested": false,
 "merged": false,
 "deployed": false,
 "production_verified": false,
 "evidence": {
  "merged_commit_sha": "EVIDENCE-PENDING",
  "ci_run_url": "EVIDENCE-PENDING",
  "deploy_proof": "EVIDENCE-PENDING",
  "live_behavioral_probe": "EVIDENCE-PENDING",
  "independent_verdict": "EVIDENCE-PENDING"
 },
 "blocked_source_register": [
  "task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE",
  "title: carried verbatim from the board entry",
  "acceptance_criteria: the board entry's acceptance prose (where present) is carried verbatim inside board_record_verbatim; full 8-field ACs are not supplied by the board — BLOCKED_SOURCE",
  "live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE",
  "sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE",
  "execution detail: problem_statement, user_impact, desired_outcome, canonical_claim, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE",
  "lane / worker_queue / component / task_type: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim)",
  "lineage: source_record_url, original_status and original_evidence_summary not supplied by the board — null (not invented)"
 ]
}
```

### After

```json
{
 "task_id": "TASK-P16-09",
 "legacy_id": "TASK-P16-09",
 "title": "Cortex: escalation-behaviour ratio run 6 (48h live logs)",
 "task_class": "BLOCKED_SOURCE",
 "legacy_source_ids": [
  "TASK-P16-09"
 ],
 "source_record_url": null,
 "source_board_state": "BLOCKED",
 "original_status": "BLOCKED",
 "original_evidence_summary": "WATCH386: POOL-13 draft (expansion order); Cortex ratio series continues (run 5, P14-10, production-verified #33).\nWATCH389: DUPLICATE of MERGED P15-09 run 6 - status BLOCKED, do not assign (WATCH387 ruling).",
 "recreation_batch": "RECREATE-SURGE-2026-12-05",
 "record_disposition": "ACTIVE_RECREATE",
 "duplicate_of": null,
 "supersedes": null,
 "created_at": "2026-12-05",
 "schema_version": "1.0",
 "lane": "BLOCKED_SOURCE",
 "affected_agents": "BLOCKED_SOURCE",
 "component": "BLOCKED_SOURCE",
 "task_type": "BLOCKED_SOURCE",
 "priority": "P1",
 "author": "Board-derived surge draft (coordinator script, 2026-12-05)",
 "worker_queue": "BLOCKED_SOURCE",
 "assigned_worker": "null",
 "target_host": "BLOCKED_SOURCE",
 "scoreboard_tier": "BLOCKED_SOURCE",
 "problem_statement": "BLOCKED_SOURCE",
 "user_impact": "BLOCKED_SOURCE",
 "desired_outcome": "BLOCKED_SOURCE",
 "original_claim": "Verify escalation behaviour over the last 48h of live logs - fires vs messages actually sent - and file the ratio evidence.",
 "canonical_claim": "No execution claim: the board entry’s own next_action records ‘Cortex: escalation-behaviour ratio run 6 (48h live logs)’ as a DUPLICATE of a merged task under a DO NOT ASSIGN hold (quoted in next_action_reconciliation). The outstanding step under TASK-STANDARD-v1 is a disposition decision at the dual re-gate (MERGE_DUPLICATE candidate); the acceptance behaviour belongs to the survivor record named in the verbatim. This pilot does not change the record’s disposition. Historical premise (from the board entry’s own evidence lines; historical only, not a verification of this record): board status BLOCKED, no PR recorded.",
 "scope_in": "BLOCKED_SOURCE",
 "scope_out": "BLOCKED_SOURCE",
 "expected_deliverables": "BLOCKED_SOURCE",
 "estimated_worker_hours": "BLOCKED_SOURCE",
 "size_band": "BLOCKED_SOURCE",
 "sizing_rationale": "BLOCKED_SOURCE",
 "implementation_approach": "BLOCKED_SOURCE",
 "affected_files_or_services": "BLOCKED_SOURCE",
 "test_fixtures": "BLOCKED_SOURCE",
 "resource_requirements": "BLOCKED_SOURCE",
 "risk_level": "BLOCKED_SOURCE",
 "rollback_plan": "BLOCKED_SOURCE",
 "acceptance_criteria": [
  {
   "ac_id": "AC-01",
   "description": "Verify escalation behaviour over the last 48h of live logs - fires vs messages actually sent - and file the ratio evidence.",
   "given": "The live target named by the board entry for this task (board status BLOCKED; live-proof route recorded in the board entry: ‘Live Cortex service on Oracle Server 1; journal + snapshot reads.’)",
   "when": "A non-author verifier re-executes the behaviour named in this acceptance line against the live target",
   "then": "The re-executed behaviour produces the outcome stated in the acceptance line, shown directly by captured evidence (a health or status response is not evidence of it)",
   "measurable_assertion": "The captured evidence demonstrates the outcome stated in the acceptance line; every measurable quantity the acceptance line names is reported by the re-execution",
   "evidence_to_capture": "The re-execution’s probe output and/or filed evidence artefact for this acceptance line, with timestamp and target identity, filed into this record’s evidence pack",
   "failure_condition": "The re-executed behaviour does not produce the stated outcome, cannot be re-executed, or is supported only by a health/status response"
  },
  {
   "ac_id": "AC-02",
   "description": "Duplicate finding resolved by disposition decision at the dual re-gate",
   "given": "The board entry’s own next_action records this task as a duplicate under a DO NOT ASSIGN hold (quoted in next_action_reconciliation)",
   "when": "The dual re-gate (ChatGPT + Gemini) reviews this record",
   "then": "A disposition decision for this record is recorded by the gaters and this record is not executed as independent work",
   "measurable_assertion": "The re-gate verdict for this record addresses the duplicate relationship recorded in the verbatim; no claim or execution of this record occurs in the meantime",
   "evidence_to_capture": "The dual re-gate verdict reference for this record",
   "failure_condition": "This record is claimed, assigned or executed as independent work, or the re-gate passes it without addressing the recorded duplicate finding"
  },
  {
   "ac_id": "AC-03",
   "description": "Independent verdict on this recreation’s evidence pack",
   "given": "This recreation’s five-piece evidence pack (merged_commit_sha + ci_run_url for the evidence filing, deploy proof, live behavioural probe)",
   "when": "A reviewer who is not the task’s author examines the pack",
   "then": "The reviewer files an explicit pass/fail independent verdict",
   "measurable_assertion": "evidence.independent_verdict names a non-author reviewer and an explicit outcome; production_verified remains false until the verdict passes",
   "evidence_to_capture": "The verdict reference filed as this record’s evidence.independent_verdict",
   "failure_condition": "The verdict is authored by the task author, is missing, or production_verified is set before it passes"
  }
 ],
 "dependencies": "BLOCKED_SOURCE",
 "dependency_status": "BLOCKED_SOURCE",
 "live_proof_route": {
  "proof_route_id": "TASK-P16-09",
  "proof_mode": "BLOCKED_SOURCE",
  "target_server": "BLOCKED_SOURCE",
  "target_service": "BLOCKED_SOURCE",
  "target_environment": "BLOCKED_SOURCE",
  "entrypoint": "BLOCKED_SOURCE",
  "trigger": "BLOCKED_SOURCE",
  "input_fixture": "BLOCKED_SOURCE",
  "expected_observable_result": "BLOCKED_SOURCE",
  "verification_method": "BLOCKED_SOURCE",
  "evidence_destination": "BLOCKED_SOURCE",
  "safety_constraints": "BLOCKED_SOURCE",
  "cleanup_procedure": "BLOCKED_SOURCE"
 },
 "board_record_verbatim": "  - id: TASK-P16-09\n    title: 'Cortex: escalation-behaviour ratio run 6 (48h live logs)'\n    status: BLOCKED\n    owner: null\n    branch: null\n    pr: null\n    contributors: []\n    priority: P1\n    created_at: '2026-11-30'\n    updated_at: '2026-11-30T18:16:40+05:30'\n    files:\n    - docs/collaboration/WORK_BOARD.yaml\n    - docs/collaboration/TASK-P16-09-EVIDENCE.md\n    acceptance:\n    - 'Verify escalation behaviour over the last 48h of live logs - fires vs messages actually sent - and file the ratio evidence.'\n    evidence:\n    - 'WATCH386: POOL-13 draft (expansion order); Cortex ratio series continues (run 5, P14-10, production-verified #33).'\n    - 'WATCH389: DUPLICATE of MERGED P15-09 run 6 - status BLOCKED, do not assign (WATCH387 ruling).'\n    live_proof_route: 'Live Cortex service on Oracle Server 1; journal + snapshot reads.'\n    blockers: []\n    next_action: 'HOLD - DUPLICATE of MERGED TASK-P15-09 run 6 (same run number + 48h acceptance, 4,242:1 via PR #2616). DO NOT ASSIGN; superseded by TASK-P15-16 run 7; successor TASK-P17-01 is run 8.'\n",
 "status": "DRAFT",
 "claimable": false,
 "implemented": false,
 "tested": false,
 "merged": false,
 "deployed": false,
 "production_verified": false,
 "evidence": {
  "merged_commit_sha": "EVIDENCE-PENDING",
  "ci_run_url": "EVIDENCE-PENDING",
  "deploy_proof": "EVIDENCE-PENDING",
  "live_behavioral_probe": "EVIDENCE-PENDING",
  "independent_verdict": "EVIDENCE-PENDING"
 },
 "blocked_source_register": [
  "task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE",
  "title: carried verbatim from the board entry",
  "acceptance_criteria: rebuilt in the 2026-12-06 bulk-redesign pilot from the board entry’s own acceptance prose plus the TASK-STANDARD-v1 five-piece evidence contract for the outstanding re-proof steps; any AC sub-field the prose cannot support is marked BLOCKED_SOURCE inside the AC",
  "live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE",
  "sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE",
  "execution detail: problem_statement, user_impact, desired_outcome, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE; canonical_claim and original_claim are no longer in this group — both rebuilt from the board entry’s acceptance prose in the 2026-12-06 bulk-redesign pilot",
  "lane / worker_queue / component / task_type / affected_agents: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim); dependencies / dependency_status: not stated in the board entry — BLOCKED_SOURCE",
  "lineage: source_record_url not supplied by the board — null (not invented); original_status and original_evidence_summary are now carried from the board entry (status + evidence lines, verbatim) by the 2026-12-06 bulk-redesign pilot"
 ],
 "next_action_reconciliation": "Verbatim next_action ‘HOLD - DUPLICATE of MERGED TASK-P15-09 run 6 (same run number + 48h acceptance, 4,242:1 via PR #2616). DO NOT ASSIGN; superseded by TASK-P15-16 run 7; successor TASK-P17-01 is run 8.’ records this task as a DUPLICATE under a DO NOT ASSIGN hold. That finding is carried here verbatim-faithfully; this pilot does NOT change record_disposition — the disposition decision is the outstanding step, reserved for the dual re-gate.",
 "redesign_note": "Bulk redesign pilot 2026-12-06: rebuilt from own board_record_verbatim per ChatGPT+Gemini gate defects (skeleton fields, stale next_action, register completeness). Awaiting dual re-gate."
}
```

## Next step

The 50 redesigned records await the dual re-gate (ChatGPT + Gemini). If the pilot passes, the same script pattern extends to the remaining 706 skeleton records.
