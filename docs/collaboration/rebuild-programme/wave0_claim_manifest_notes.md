# FRIDAY Universe — Wave 0 Claim Manifest (partial seed)

**As of:** 2026-12-03  
**Source:** `results.md` (Gemini audit results log; audit commit `d5fa1ca9`)  
**Purpose:** Normalize the 120 WEAK tasks into exact claims and evidence requirements before authorizing server probes.

## Status and limits

This is a partial Wave 0 seed, not a completed 120-row manifest. The audit log explicitly names 34 WEAK task IDs in the two Stratex-labelled batches and names several additional unproven claim examples. It does not provide the complete 120 IDs, exact original claim text for most records, per-task evidence links, or the authoritative lane/server mapping. Those values are left unknown rather than invented.

## 1. Bucket plan

| Bucket | Planned count | Treatment | Counts as production-verified? |
|---|---:|---|---|
| REVERIFY_ELIGIBLE | 78 | Historical real behaviour; refresh stale proof and complete missing CI/verdict/deploy evidence | Only after all five pieces and current behavioural assertion pass |
| RESEARCH | 15 | Offline research/backtests; preserve reproducibility and research conclusion in a separate status | No |
| SUPERSEDED | 6 | Close as superseded and link successor/replacement task | No |
| CLAIM_LEVEL | 21 | Split parent task into independently testable claims; test missing sub-claims separately | Parent only when every required claim passes |
| **Total** | **120** | Provisional Wave 0 allocation | — |

The 78/15/6/21 allocation is the requested programme planning split. Gemini's log gives approximate ranges (~75–80 real historical fixes, ~15 R&D, ~6 superseded, ~15–20 sub-claim gaps), not exact row-level assignments. Therefore each bucket remains provisional until the full task list and board evidence lines are reconciled.

## 2. Exact task record contract

The JSON file `wave0_claim_manifest_seed.json` contains the machine-readable schema contract and the partially populated manifest. Required fields per task:

- `task_id`: immutable original ID.
- `lane`: one of the ten agent lanes, EARNING, CROSS_AGENT, or UNRESOLVED.
- `lane_basis`: authoritative board field or provisional ID-namespace inference.
- `original_claim`: exact board text; never paraphrase this field.
- `audit_claim_summary`: what the audit log supports.
- `claim_decomposition`: child claims, each with state and observable acceptance assertion.
- `bucket` and `bucket_rationale`.
- `probe_required`: controlled method, environment, assertions and proof artifacts per child claim.
- `dependencies`: upstream services/configuration and their evidence state.
- `evidence_still_missing`: explicit state for merged SHA, CI URL, deploy proof, behavioural probe and independent verdict.
- `historical_evidence`: references, timestamps and freshness.
- `dependencies_server`, `author`, `independent_reviewer`, `priority`, `audit_membership`, `source_refs`, `open_questions`.

Evidence fields use `UNKNOWN` where the audit summary does not identify the item task-by-task. Group-level observations such as “almost all lacked CI” must not be copied as a definite fact onto every task.

## 3. Known task IDs from the audit log

The following 34 IDs are explicitly listed as WEAK in batches 1a and 1b. The batch headings are “Stratex records”, but several prefixes suggest cross-lane ownership. Lane must be confirmed from `WORK_BOARD.yaml`; the ID prefix is not authoritative.

### Batch 1a — 19 WEAK

`TASK-REL-007`, `TASK-STR-SAFETY-001`, `TASK-STR-PHASE2-001`, `TASK-REL-023`, `TASK-STR-RETIRE-001`, `TASK-STR-CLEANUP-001`, `TASK-STR-CLEANUP-002`, `TASK-WEB-001`, `TASK-VOI-006`, `TASK-STR-ANS-001`, `TASK-VOI-007`, `TASK-STR-FWD-002`, `TASK-STR-FWD-004`, `TASK-STR-RD-013`, `TASK-STR-RD-007`, `TASK-STR-RD-011`, `TASK-STR-RD-012`, `TASK-STR-RD-016`, `TASK-MEM-005-R1`.

Audit note: these are Nov 14–17 legacy records. The batch says all 25 records lacked a non-author verdict and almost all lacked a CI link; the 19 WEAK records had solid historical live behavioural evidence. Per-task CI presence and exact claim still need board-level confirmation.

### Batch 1b — 15 WEAK

`TASK-MEM-005-R2`, `TASK-STR-RD-014`, `TASK-IG-STR-06`, `TASK-REL-047`, `TASK-STR-RD-006`, `TASK-SEN-003`, `TASK-STR-FWD-007`, `TASK-IG2-STR-13`, `TASK-IG2-STR-14`, `TASK-FRD-021`, `TASK-PRO-002`, `TASK-STR-FWD-009`, `TASK-COR-013`, `TASK-STR-RD-018`, `TASK-STR-FWD-028`.

Audit note: these belong to the Nov 14–19 legacy/self-verified era. The log does not provide task-by-task original claims or exact missing evidence components.

## 4. CLAIM_LEVEL decomposition — known named cases

### TASK-STR-FWD-002 and TASK-STR-FWD-004

Audit-supported gap: both were marked VERIFIED on a Sunday with zero live trades; the production entry → close → ledger loop was never demonstrated. The audit identifies the `decl_0044` / PR #3344 fresh-fill smoke path as the intended proof.

Child claims:

1. A qualifying demo signal produces an actual accepted entry order.
2. The entry order receives a genuine demo fill (not merely an order acknowledgement).
3. The position is closed through the intended exit path and receives a genuine close fill.
4. The completed trade is written to the Stratex ledger.
5. Ledger order/fill identifiers and resulting P&L reconcile with the demo broker/exchange records.

First probe: run the `decl_0044` fresh-fill flow in the demo environment, capture entry and close fill IDs, position transitions, ledger rows and reconciliation assertions. No live-money order. A single run may support both tasks only if the original claim text and acceptance criteria for each are demonstrably covered; otherwise retain separate claim mappings.

### TASK-VOI-004

Audit-supported gap: the rebuild-resilience ladder has never fired live.

Child claims:

1. The configured failure condition that should activate the ladder can be triggered in a controlled environment.
2. The live execution enters the expected ladder/recovery path (not a mocked success path).
3. The expected recovery transition completes.
4. The voice workflow returns to the task's documented usable state and produces its expected observable result.

The exact ladder stages, failure triggers and expected recovered state are not in the audit log. Do not invent them; obtain the original claim and implementation acceptance criteria before writing exact assertions.

### TASK-FRD-017

Audit-supported gap: the primary-draw live proof passed, but the retry path that the task fixed has never been exercised live.

Child claims:

1. Primary-draw success path remains functional (historical proof exists but is stale under the audit freshness rule).
2. A controlled retryable failure activates the actual retry branch.
3. The retry attempt is observable in execution trace/logs and is not inferred from a successful final response alone.
4. The retry path reaches the documented success or terminal failure state with the expected task result.

Recommended additional safety assertion (mark as a new acceptance criterion only if applicable to the original behaviour): retry must not duplicate externally visible side effects. Exact retry trigger, limits and success semantics must come from the board claim/code, not assumption.

### TASK-REL-026 and TASK-REL-043

Audit-supported gap: each has an unfired path. The audit does not identify what REL means or describe the intended branches.

For each task independently:

1. Extract the exact path/branch and triggering condition from the original claim and implementation.
2. Construct a controlled fixture/fault that satisfies that trigger.
3. Assert that the target path actually executes, using branch-specific trace/log/state evidence.
4. Assert the documented output/state transition and any required side effects.
5. Assert the expected terminal state and absence of prohibited side effects, where those are part of the original contract.

No exact probe can be finalized until the original task claim and path name are supplied. Do not map REL to a product lane by guesswork.

### TASK-WF-013

Audit-supported gap: undeployed.

Child claims:

1. Identify the exact merged commit implementing the workflow.
2. Prove that this SHA/version is deployed to the intended target environment.
3. Trigger the deployed workflow with a controlled input.
4. Assert the workflow's original documented output and persisted side effects.
5. Capture execution ID, logs/traces and output evidence.

The workflow purpose and expected output are absent from the audit summary. Deployment alone is insufficient; the behavioural assertion must come from the original board claim.

## 5. Scoreboard-lane first probes

### Stratex — first

- `TASK-STR-FWD-002` + `TASK-STR-FWD-004`: `decl_0044` fresh-fill demo probe; actual entry fill → close fill → ledger row → broker/ledger reconciliation.
- `TASK-STR-SAFETY-001`: controlled demo boundary/guard test derived from its original safety claim; assert expected block/allow decision and resulting order state.
- `TASK-STR-PHASE2-001`: trigger the precise Phase-2 behaviour from the original task claim and assert its externally observable result. “Phase 2” semantics must be supplied; do not guess.
- `TASK-STR-FWD-028`: first include in the same parameterized forward-demo suite, but retain its own claim-specific assertion. Its exact claim is not in the summary.

The audit's W2 list names `SAFETY-001`, `PHASE2-001` and `FWD-028` as scoreboard backfill targets. The fresh-fill proof for FWD-002/004 is specifically called out as superseding the old zero-trade evidence.

### FRIDAY voice — first

- `TASK-VOI-004`: controlled fault injection to fire and trace the full rebuild-resilience ladder.
- `TASK-VOI-005`, `006`, `008`, `009`: parameterized voice-path suite. Start with known audio fixture → transcript → intent → routed action → actual observable side effect → spoken response; keep one assertion mapping per task after reading its exact claim. Only VOI-006 is explicitly present in the 34-ID weak list; confirm membership for the other W2 IDs from board export.
- `TASK-FRD-014` and `TASK-FRD-015`: include in the same FRIDAY action/orchestration suite, but assert their task-specific outcomes after retrieving original claims.
- `TASK-FRD-017`: inject the documented retryable failure and prove the retry branch fires and reaches the expected terminal state.

### VyralX — first

- `TASK-VYR-002`: audit W2 target; first probe should perform a real controlled render from an approved input, inspect the actual playable output and assert the task's stated output constraints. Confirm that VYR-002 is one of the 2 WEAK VyralX records before adding it to the 120-row manifest; its ID is not individually enumerated in the four-record batch summary.
- `TASK-VYR-061`: not eligible for the WEAK manifest; original verdict is FALSE. If the defect has since been fixed, open a linked new remediation/reverification task and run a real render. Preserve the old FALSE history.

## 6. Other bucket handling

- RESEARCH (15): retain report, dataset/source, time window, code/model SHA, parameters, run logs and reproducible metrics. Mark `RESEARCH_CLOSED`; do not count as production verification.
- SUPERSEDED (6): mark `CLOSED-SUPERSEDED`; link each replacement/successor task and preserve historical completion evidence. A historical task may have been valid when completed yet no longer represent an active capability.
- REVERIFY_ELIGIBLE (78): re-probe current behaviour where the previous proof is stale; backfill exact CI URL/SHA and independent verdict. Reuse valid historical evidence as provenance, not as proof of current production behaviour.

The audit itself recommends separate RESEARCH_CLOSED and CLOSED-SUPERSEDED statuses, banning health/zero-activity proof, and stale flagging beyond seven days.

## 7. Data request to complete all 120 rows

Please export one row per task with these fields:

1. `task_id`, exact title, exact original claim/acceptance criteria, current board status, lane/agent, audit batch, current bucket if any.
2. Author/implementer, PR URL, merged SHA and merge date; if unmerged, state that explicitly.
3. CI URL (must be an actual GitHub Actions run URL), workflow result, run SHA and run date.
4. Deployment environment/server/service, deployed SHA/version, deployment event/link and timestamp.
5. Live probe link or log, exact input/fixture, expected assertion, actual result, output IDs/files/ledger rows, probe timestamp, and whether the probe exercises the claimed branch.
6. Non-author verifier identity, verdict, date and the evidence they inspected.
7. All dependencies (service, database, provider, queue, config, feature flag) and server ID.
8. Any unproven sub-claim, unfired path, never-deployed behaviour, zero-activity window or known contradiction.
9. For RESEARCH: dataset, date range, code/model SHA, parameters, reproducibility link and conclusion.
10. For SUPERSEDED: successor task ID, replacement feature and closure rationale.

Also supply the authoritative five-server service inventory and the `WORK_BOARD.yaml` lane/owner mapping. Do not include credentials, API keys, tokens or private secrets; redact them from logs.

## 8. Execution gate

Wave 0 is complete only when each of the 120 original IDs has exactly one provisional bucket, exact original claim text, lane ownership, claim decomposition or an explicit “no sub-claim split required”, missing-evidence states, first probe or explicit RESEARCH/SUPERSEDED disposition, and all unresolved data gaps listed. No server probe or production change is authorized by this manifest alone.
