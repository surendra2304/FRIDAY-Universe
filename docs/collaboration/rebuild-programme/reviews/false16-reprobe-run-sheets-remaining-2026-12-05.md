RUN SHEET: TASK-STR-094

Task ID: TASK-STR-094

Target Service: Stratex-Server (daemon port 8003)

Original Verification Context: Production-verified 2026-11-27, 83 closes, RECONCILED.

Gate-Decision Line: NO gate decision is required by the specification.

Pin List (Named Source + Blank):

Specific ledger endpoint/query/command — Source: Original verification record | Pin: [ _______________ ]

merged_commit_sha — Source: Original verification record | Pin: [ _______________ ]

ci_run_url — Source: Original verification record | Pin: [ _______________ ]

Ordered Probe Steps (Run only once pins are filled):

Pin the three required values (endpoint/query/command, merged_commit_sha, ci_run_url).

Record deploy_proof.

Execute the live fill/close ledger query on port 8003.

Reconcile close-by-close against the venue record (source + as-of time stated).

List every net_pnl 0.0000 close separately.

State daemon tracker total and ledger sum separately with divergence as observed (Note: Never certify a profit figure).

Five Evidence Pieces:

Pinned ledger endpoint/query/command reference.

Pinned merged_commit_sha.

Pinned ci_run_url.

Recorded deploy_proof.

Live fill/close ledger query output and close-by-close reconciliation log with standalone daemon tracker total and ledger sum divergence.

PASS/FAIL Recording Lines & V_BASE Consequences:

PASS: All closes reconciled accurately, tracker total and ledger sum stated with observed divergence, no profit figure certified. -> V_BASE consequence: Validated re-probe state.

FAIL Token: FAIL-ZERO-BOOKING-CERTIFIED -> V_BASE consequence: Certification violation halt.

FAIL Token: FAIL-TRACKER-DIVERGENCE-UNREPORTED -> V_BASE consequence: Discrepancy reporting failure halt.

FAIL Token: FAIL-LEDGER-UNPINNED -> V_BASE consequence: Unpinned ledger execution halt.

NOT RUN / BLOCKED Line: NOT RUN / BLOCKED: Pending pin resolution and execution of live ledger query. (A health check alone never counts).

RUN SHEET: TASK-FUT-033

Task ID: TASK-FUT-033

Target Service: IntelX-Server (Futuris port 8004; recorded process venv312 uvicorn futuris.api.app:app, cwd /opt/friday_universe/Futuris)

Original Verification Context: IntelX-Server has NO git repo and no HEAD; never derive a SHA from the host.

Gate-Decision Line: NO gate decision is required by the specification.

Pin List (Named Source + Blank):

Endpoint/route — Source: Original verification record | Pin: [ _______________ ]

merged_commit_sha — Source: Original verification record ONLY | Pin: [ _______________ ]

ci_run_url — Source: Original verification record | Pin: [ _______________ ]

Ordered Probe Steps (Run only once pins are filled):

Pin the endpoint/route, merged_commit_sha (from original verification record only), and ci_run_url.

Record deploy_proof evidenced otherwise than by a git HEAD.

Execute probe verification against Futuris port 8004 using the pinned endpoint/route.

Five Evidence Pieces:

Pinned endpoint/route.

Pinned merged_commit_sha from record (verified non-derived from host).

Pinned ci_run_url.

Non-git-HEAD deploy_proof evidence.

Live service response log from Futuris port 8004.

PASS/FAIL Recording Lines & V_BASE Consequences:

PASS: Validated via non-git-HEAD deploy proof and record-pinned SHA. -> V_BASE consequence: Validated re-probe state.

FAIL Token: FAIL-NO-COMMIT -> V_BASE consequence: Missing commit pin halt.

FAIL Token: FAIL-GIT-ON-HOST -> V_BASE consequence: Host git repository derivation violation halt.

NOT RUN / BLOCKED Line: NOT RUN / BLOCKED: Pending pin resolution and non-git deployment proof validation. (A health check alone never counts).

RUN SHEET: TASK-P12-03

Task ID: TASK-P12-03 (FRESH member of the 6)

Target Service: Unpinned fresh task

Gate-Decision Line: TO_BE_RECORDED.

Pin List (Named Source + Blank):

Host — Source: Original verification record | Pin: [ _______________ ]

Service — Source: Original verification record | Pin: [ _______________ ]

Port — Source: Original verification record | Pin: [ _______________ ]

Endpoint/route — Source: Original verification record | Pin: [ _______________ ]

merged_commit_sha — Source: Original verification record | Pin: [ _______________ ]

ci_run_url — Source: Original verification record | Pin: [ _______________ ]

deploy_proof source — Source: Original verification record | Pin: [ _______________ ]

Ordered Probe Steps (Run only once pins are filled):

Extract and pin all seven required parameters from the task's own original verification record (nothing pinned yet).

Confirm source attribution for each pin.

Execute probe against the target service, host, and port using the pinned endpoint/route.

Record deploy proof from the designated source.

Five Evidence Pieces:

Pinned Host, Service, and Port.

Pinned Endpoint/route.

Pinned merged_commit_sha.

Pinned ci_run_url.

Verified deploy_proof source artifact.

PASS/FAIL Recording Lines & V_BASE Consequences:

PASS: All pins resolved from original verification record and probe executed successfully. -> V_BASE consequence: Validated re-probe state.

FAIL Token: FAIL-UNPINNED -> V_BASE consequence: Unpinned baseline execution halt.

NOT RUN / BLOCKED Line: NOT RUN / BLOCKED: All pins currently unpinned; awaiting original verification record extraction. (A health check alone never counts).

RUN SHEET: TASK-P14-10

Task ID: TASK-P14-10 (FRESH member of the 6)

Target Service: Unpinned fresh task

Gate-Decision Line: TO_BE_RECORDED.

Pin List (Named Source + Blank):

Host — Source: Original verification record | Pin: [ _______________ ]

Service — Source: Original verification record | Pin: [ _______________ ]

Port — Source: Original verification record | Pin: [ _______________ ]

Endpoint/route — Source: Original verification record | Pin: [ _______________ ]

merged_commit_sha — Source: Original verification record | Pin: [ _______________ ]

ci_run_url — Source: Original verification record | Pin: [ _______________ ]

deploy_proof source — Source: Original verification record | Pin: [ _______________ ]

Ordered Probe Steps (Run only once pins are filled):

Extract and pin all seven required parameters from the task's own original verification record (nothing pinned yet).

Confirm source attribution for each pin.

Execute probe against the target service, host, and port using the pinned endpoint/route.

Record deploy proof from the designated source.

Five Evidence Pieces:

Pinned Host, Service, and Port.

Pinned Endpoint/route.

Pinned merged_commit_sha.

Pinned ci_run_url.

Verified deploy_proof source artifact.

PASS/FAIL Recording Lines & V_BASE Consequences:

PASS: All pins resolved from original verification record and probe executed successfully. -> V_BASE consequence: Validated re-probe state.

FAIL Token: FAIL-UNPINNED -> V_BASE consequence: Unpinned baseline execution halt.

NOT RUN / BLOCKED Line: NOT RUN / BLOCKED: All pins currently unpinned; awaiting original verification record extraction. (A health check alone never counts).

End of remaining run sheets.
