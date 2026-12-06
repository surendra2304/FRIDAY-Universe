TASK-STR-094 — AMENDED PROOF ROUTE
    
    Document status: NEWLY AUTHORED
    Authoring date: 2026-12-05
    Source: Gemini 4 (G4) Proof-Route Audit, dated 2026-12-05
    Route status: AMENDED ROUTE — EXECUTION BLOCKED PENDING ALL REQUIRED PINS, DEPLOYMENT PROOF, AND PRE-PROBE GATES
    Task status: STR-094 is NOT RUN / BLOCKED.
    
    This document is newly authored on 2026-12-05 from the Gemini 4 audit. It is not a recovered original, reconstructed original, or recovered copy of the original STR-094 verification record. The earlier regenerated paraphrase that failed fidelity is not an authoritative source and must not be used.
    
    Profit and reconciliation authority: No figure in this document is a verified profit figure. Binance demo venue records govern every close. The ledger, daemon tracker, their arithmetic difference, and any derived totals are not verified P&L. No reconciliation or profit certification may be inherited from the original verification record.
    
    1. PURPOSE, SCOPE AND GOVERNING STATUS
    
    This route specifies the amended procedure for a future STR-094 proof attempt following G1's FALSE-16 desk review and the G4 proof-route audit.
    
    The route must establish, through pinned evidence and an independently reviewed evidence set, whether the specified deployed Stratex system produced live fills and closes that can be reconciled against authoritative Binance demo venue records.
    
    It does not authorize an operator to:
    
    Invent or substitute a ledger endpoint, query, command, window, or source.
    
    Treat a repository HEAD as proof of the code loaded by a running daemon.
    
    Treat a successful query as proof of new trading activity.
    
    Treat the daemon tracker or ledger as the governing venue record.
    
    Treat a ledger sum, tracker total, or their arithmetic difference as verified P&L.
    
    Carry forward the original record's reconciliation status to the live re-probe.
    
    Mark STR-094 PASS when no new live activity has been demonstrated and reconciled.
    
    Stretch a prescribed FAIL token to cover a state it does not represent.
    
    The original record is described in the assignment as production-verified on 2026-11-27, covering 83 closes and carrying the word RECONCILED. That is historical information about the original record only. It does not certify the live ledger, deployed code, or re-probe.
    
    1.1 Known facts from the G4 audit
    
    The following are audit-supplied figures, not results produced by this amended route.
    
    Daemon tracker total: +24.10 — NOT verified P&L
    
    Ledger forward-window sum: −110.7691 — NOT verified P&L
    
    Observed arithmetic difference between those two unverified sums: 134.8691 — NOT verified P&L; arithmetic difference only, not a profit, loss, or corrected figure.
    
    Zero-booking closes: 5 of 6 closes on 2026-12-03 at net_pnl 0.0000. Each zero-booking close must be identified separately and must never be counted as profit-bearing.
    
    The ledger, identified as fill_ledger.jsonl, was reported FROZEN at 116 rows across four consecutive probes on 2026-12-05. The daemon was reported up as PID 276918, the sole authority on Stratex-Server.
    
    The deployed repository HEAD is reported as 7a602bee, dated 2026-12-03.
    
    These are known facts supplied to the audit. They must not be represented as newly captured probe results. A future probe must capture its own contemporaneous evidence and as-of times.
    
    Certification prohibition: No combined, net, or corrected figure is certified. No combined, net, or corrected profit figure may be calculated or presented in the probe record, evidence inventory, summary, or reviewer verdict.
    
    2. PRE-PROBE READINESS GATES
    
    The seven steps below must be followed in their prescribed order, subject to the explicit amendment-driven frozen-ledger check inserted after Step 3 and before Step 4.
    
    Before execution begins, all of the following must be available:
    
    The original STR-094 verification record, accessible for direct inspection.
    
    The exact ledger endpoint, query, command, time window, and as-of rule pinned from the original record or an authoritative record-bound specification.
    
    The exact merged_commit_sha and passing ci_run_url from the original record.
    
    The exact tracker source, command, time window, and as-of rule, pinned from an authoritative daemon interface or configuration.
    
    A defined deployment-proof evidence source.
    
    A named second reviewer, appointed before the probe, who is not the probe operator.
    
    A completed execution record identifying the operator, reviewer, probe date, time basis, and evidence location.
    
    The assignment and G4 audit do not supply the literal ledger query, literal tracker command, merged commit SHA, CI URL, or second reviewer's name. These values must be obtained and recorded from their authoritative sources. This document deliberately does not fabricate them.
    
    No probe may begin while any mandatory pin, source definition, or reviewer appointment remains unknown.
    
    STEP 1 — PIN THE ORIGINAL VERIFICATION RECORD AND EXACT LEDGER SPECIFICATION
    
    Amendment 1 applies here: The exact ledger query, window, and as-of rule must be pinned in Step 1. This is a mandatory execution prerequisite, not an informal detail to be completed during the probe.
    
    1.1 Retrieve the original record
    
    Retrieve the original TASK-STR-094 verification record directly.
    
    Preserve the original record without rewriting its contents. Extract the following pins exactly as recorded:
    
    Ledger endpoint: Exact endpoint on Stratex-Server, port 8003
    Ledger query: Complete literal query, including filters and parameters
    Ledger command: Exact command used to execute the query
    Ledger window: Exact start and end, with timezone and boundary semantics
    Ledger as-of rule: Exact rule defining the data snapshot and its as-of time
    Merged commit: Exact merged_commit_sha
    CI evidence: Exact passing ci_run_url
    Original verification date: 2026-11-27
    Original close count: 83 closes
    Original reconciliation status: RECONCILED, historical record only
    
    The endpoint/query/command must remain record-bound. The operator must not guess a route, improvise a query, substitute a different ledger, or silently change the filters.
    
    1.2 Pin the exact ledger query
    
    Record all of the following before execution:
    
    The exact ledger endpoint and connection destination, including Stratex-Server port 8003.
    
    The complete executable query or request, preserved as a literal string.
    
    All query parameters, filters, sorting rules, and row-selection criteria.
    
    The exact start and end of the query window.
    
    The timezone and whether each boundary is inclusive or exclusive.
    
    The exact meaning of a qualifying fill or close row.
    
    The rule for identifying duplicate rows and close identities.
    
    The as-of rule, including the timestamp of the returned snapshot and the timestamp at which the query was executed.
    
    The expected output fields, including close identity, fill identity where available, net_pnl, row timestamp, and any other fields required for venue reconciliation.
    
    The output format and the location where the unmodified query output will be preserved.
    
    Use absolute timestamps, not rolling or ambiguous expressions such as "recent", "latest", or "last window".
    
    The query must have a deterministic, auditable window. A query without a defined window can return different totals depending on whether it means all ledger rows, a forward window, or activity since a previous probe. It cannot be accepted as the exact live query.
    
    If the original record does not contain the literal query, its command, or the exact endpoint, the operator must stop. No alternative query may be substituted merely to continue.
    
    1.3 Pin the exact as-of rule
    
    For the ledger query, record:
    
    The timestamp immediately before execution.
    
    The timestamp at which the ledger snapshot is obtained.
    
    The timestamp immediately after execution.
    
    The time basis and timezone for all timestamps.
    
    The ledger's latest recorded row timestamp.
    
    The snapshot or query identifier, where available.
    
    The captured output must identify which ledger state it represents. A query completion time must not silently be treated as the underlying data's creation time.
    
    All query output must be preserved in its original form.
    
    1.4 Pin the original verification commit and CI evidence
    
    Record the exact merged_commit_sha and passing ci_run_url from the original verification record.
    
    The SHA must be copied exactly. It must not be inferred from the current repository HEAD.
    
    The CI URL must point to the actual passing run associated with the pinned commit. A general CI dashboard or a passing run for another commit is not an acceptable substitute.
    
    1.5 Step 1 failure gate
    
    If the original record does not provide the exact ledger endpoint, query, command, or required commit SHA, Step 1 fails and execution stops.
    
    Prescribed token:
    
    FAIL-LEDGER-UNPINNED
    
    This token applies when the ledger endpoint/query/command or the required SHA has not been pinned in Step 1.
    
    A missing CI reference or any other missing mandatory input also blocks execution. Do not invent another FAIL token to describe such a missing input.
    
    Step 1 output: A complete, immutable pin register containing the original record reference, ledger endpoint/query/command/window/as-of specification, merged commit SHA, and passing CI URL.
    
    No later step may be used to repair a missing Step 1 pin informally.
    
    STEP 2 — ESTABLISH DEPLOYMENT PROOF FOR THE PINNED COMMIT
    
    Amendment 3 applies here: Define deploy_proof through actual running-code evidence and explicitly apply Case A and Case B from the G4 audit.
    
    2.1 Deployment-proof objective
    
    Step 2 must establish that the code associated with the pinned merged_commit_sha is the code actually deployed and loaded by the running Stratex daemon at re-probe time.
    
    A repository HEAD is not running code.
    
    A git rev-parse HEAD result alone does not prove what code the daemon executes. The daemon may have started before HEAD moved, may be running another checkout, may be using an older binary, or may not have been restarted following deployment.
    
    Therefore, repository HEAD output by itself cannot satisfy deploy_proof.
    
    2.2 Mandatory definition of deploy_proof
    
    The deployment evidence must include all of the following:
    
    Exact pinned commit hash: The merged_commit_sha from Step 1.
    
    Exact deployed commit hash: The commit that was actually deployed to Stratex-Server.
    
    Daemon identity: The process identity, including PID, with PID 276918 recorded as the known audit reference.
    
    Daemon start time: The actual process start time, captured from the running process.
    
    Deployment time: The recorded deployment time for the deployed code.
    
    Checkout or binary hash: A hash identifying the deployed checkout, executable, binary, or other authoritative running-code artifact.
    
    Deployment record: The deployment log, release record, or equivalent authoritative evidence showing which commit and artifact were deployed.
    
    Restart record: The daemon restart record or equivalent evidence showing whether the running process loaded the deployed artifact.
    
    Temporal continuity: Evidence that the daemon start/restart occurred after the relevant deployment and that no intervening change invalidated the claimed deployed artifact before the re-probe.
    
    Re-probe timestamp: The timestamp at which the running-code identity was checked.
    
    The evidence must connect the pinned commit to the deployed artifact and connect that artifact to the running daemon.
    
    A repository HEAD, a commit label in a dashboard, or a successful health check does not independently prove this chain.
    
    2.3 Known deployed HEAD
    
    The G4 audit records the deployed repository HEAD as:
    
    7a602bee — dated 2026-12-03.
    
    The original verification record is dated 2026-11-27.
    
    The assignment does not state the exact value of the original merged_commit_sha. It must be obtained from Step 1 and compared against the known deployed HEAD.
    
    2.4 Case A — pinned merged_commit_sha is not 7a602bee
    
    If the Step 1 merged_commit_sha is not 7a602bee, the deployed HEAD does not match the pinned commit.
    
    In this case:
    
    The currently identified deployed repository HEAD is not the pinned commit.
    
    Deployment proof for the pinned commit has not been established.
    
    The operator must not treat the live ledger as the output of the code verified in the original record.
    
    The operator must stop the proof route.
    
    The operator must not proceed to the live proof on the assumption that the deployed code is equivalent.
    
    The discrepancy must be recorded explicitly, with both hashes and their evidence sources.
    
    The route cannot resume until the required deployed-code continuity is established for the exact pinned commit and the running daemon.
    
    2.5 Case B — pinned merged_commit_sha is 7a602bee
    
    If the Step 1 merged_commit_sha equals 7a602bee, the commit dated 2026-12-03 postdates the original production verification dated 2026-11-27.
    
    Consequently, the original verification cannot have production-verified that later commit.
    
    In this case:
    
    The original 2026-11-27 production verification cannot be used to vouch for the 2026-12-03 commit.
    
    A passing CI run for 7a602bee does not cure this discontinuity.
    
    CI passing is not production verification on 2026-11-27.
    
    CI passing does not prove that the commit was the deployed code at the time of the original verification.
    
    Fresh production re-verification of the deployed commit is required before any live proof may rest on that commit.
    
    The operator must stop the route pending that re-verification.
    
    The new verification must establish the production behaviour of the actual deployed commit. It must not be backdated or represented as part of the original 2026-11-27 verification.
    
    2.6 Step 2 decision
    
    Both branches block Step 2 on the facts supplied by G4.
    
    The operator must record which case applies after the SHA has been pinned. The operator must not choose whichever branch appears more convenient.
    
    Even after the correct case is identified, the structural deployment-proof requirements in Section 2.2 remain mandatory.
    
    Step 2 output: A deployment evidence package or an explicit deployment-proof failure/blocker record.
    
    A Step 2 assertion without the running-code evidence is not deploy_proof.
    
    No Step 3 live query may be treated as proof for the pinned commit until this step's deployment continuity requirement has been satisfied.
    
    STEP 3 — EXECUTE THE PINNED LIVE LEDGER QUERY
    
    Amendment 1 applies here through the Step 1 pins. Amendment 7 also applies here: Every sum must be labelled at the point of statement as NOT verified P&L.
    
    3.1 Pre-execution capture
    
    Before executing the pinned query, capture:
    
    Current ledger row count.
    
    Identity of the last ledger row.
    
    Last-row timestamp.
    
    Last-row content hash.
    
    Daemon process identity and PID.
    
    Daemon status.
    
    Daemon start time.
    
    Probe start timestamp.
    
    Ledger query window and as-of specification from Step 1.
    
    The known audit reference is 116 rows and PID 276918. These values must be verified from the actual system rather than assumed to be current merely because the audit recorded them.
    
    3.2 Execute only the pinned query
    
    Execute the exact Step 1 query and command against the pinned endpoint on Stratex-Server port 8003.
    
    Do not:
    
    Change the query window during execution.
    
    Substitute a different endpoint.
    
    Change row definitions.
    
    Remove zero-booking closes from the returned data.
    
    Filter out inconvenient rows.
    
    Substitute tracker totals for ledger results.
    
    Interpret a successful query response as new trading activity.
    
    Preserve the raw output and record the query execution time, result count, and snapshot as-of time.
    
    3.3 Label every sum at its point of statement
    
    Any sum returned or calculated from the ledger must carry the label:
    
    NOT verified P&L
    
    For example, a ledger output may be identified as a ledger sum, but it must not be described as verified profit or loss.
    
    The required label must appear inside the captured output or evidence artefact itself. A label in a separate covering note does not satisfy this requirement.
    
    3.4 Distinguish successful query execution from successful live proof
    
    A query can execute successfully and return rows while the ledger remains unchanged.
    
    The fact that rows were returned does not establish live fills or closes.
    
    The query result must therefore be followed by the frozen-ledger check in the next subsection before Step 4 is permitted.
    
    STEP 3A — AMENDMENT-DRIVEN FROZEN-LEDGER CHECK
    
    Amendment 6 applies here. This is an explicit amendment-driven insertion after Step 3 and before Step 4. The original prescribed seven-step route did not contain this check. It is added here because the G4 audit requires the frozen-ledger state to produce a specific NOT RUN / BLOCKED outcome rather than an invented PASS or FAIL.
    
    3A.1 Frozen-ledger definition
    
    For the known audit condition, the ledger is frozen when the following remain unchanged across the probe:
    
    The row count remains 116 rows.
    
    The identity and content of the last row remain the same.
    
    The last-row timestamp remains the same.
    
    The last-row content hash remains the same.
    
    Daemon PID 276918 is confirmed up.
    
    PID 276918 is confirmed as the sole authority on Stratex-Server.
    
    The probe times are recorded so that the before-and-after comparison is auditable.
    
    All these items must be captured.
    
    A mere row-returning query is not movement.
    
    A successful query that returns the same 116 rows, the same last row, the same timestamp, and the same content hash is a successful query and a failed live-proof attempt: the query worked, but no new live fill/close activity was demonstrated.
    
    3A.2 Frozen-ledger decision
    
    If the before-and-after evidence satisfies the frozen-ledger definition, the probe must be recorded:
    
    NOT RUN / BLOCKED — NOT-RUN-LEDGER-FROZEN
    
    This outcome means that the live proof did not run successfully on new activity.
    
    It is not PASS.
    
    It is not FAIL of the strategy's profit, fills, or execution quality.
    
    The fact that the daemon is up makes the frozen observation material. It establishes a liveness observation requiring investigation, not evidence of profit-bearing activity.
    
    3A.3 Required frozen-state record
    
    The frozen-state record must contain:
    
    Ledger row count before the probe.
    
    Ledger row count after the probe.
    
    Explicit confirmation of whether both counts are 116.
    
    Last-row identity before and after.
    
    Last-row timestamp before and after.
    
    Last-row content hash before and after.
    
    Confirmation of whether the last row is unchanged.
    
    Daemon PID, with 276918 recorded if confirmed.
    
    Daemon status.
    
    Confirmation that the PID is the sole authority on Stratex-Server.
    
    Daemon start time.
    
    Probe start time.
    
    Probe completion time.
    
    Pinned ledger endpoint, query, command, and window.
    
    Ledger snapshot as-of time.
    
    Tracker total, if captured through the pinned tracker source.
    
    Ledger sum, with its exact window and as-of time.
    
    The arithmetic difference between the two sums, identified only as the observed difference between unverified sums.
    
    Zero-booking closes, each identified separately.
    
    The explicit statement that new-activity live reconciliation in Steps 4 and 5 did not run.
    
    The outcome NOT RUN / BLOCKED — NOT-RUN-LEDGER-FROZEN.
    
    For this frozen-state report, capture the tracker total and ledger sum separately, on separate lines, with their respective windows and as-of times. Label every sum NOT verified P&L.
    
    The known audit figures may be included as historical audit context but must not be silently reused as current probe measurements.
    
    3A.4 Step 5 reporting while frozen
    
    The frozen outcome does not permit the operator to omit the tracker, ledger, or zero-booking observations.
    
    Where the required pinned sources are available, the operator must capture the static observations needed for the frozen-state record.
    
    However:
    
    These captures do not turn the frozen probe into live reconciliation.
    
    Step 4 has not reconciled new activity.
    
    Step 5's live-reconciliation portion has not run on new activity.
    
    Any tracker or ledger values remain separately labelled NOT verified P&L.
    
    No result may be presented as a live trading-performance result.
    
    If the exact tracker source or command is unavailable, record that missing input and keep the probe blocked. Do not invent it.
    
    3A.5 No inappropriate FAIL token
    
    None of the three prescribed FAIL tokens applies merely because the ledger is frozen.
    
    FAIL-LEDGER-UNPINNED is not a frozen-ledger token. It applies when the required endpoint/query/command or SHA was not pinned in Step 1.
    
    FAIL-ZERO-BOOKING-CERTIFIED applies when a zero-booking close is certified or counted as profit-bearing. Correctly recording a frozen probe as NOT RUN certifies nothing.
    
    FAIL-TRACKER-DIVERGENCE-UNREPORTED applies when the tracker/ledger divergence is not reported. The separate sums and their observed arithmetic difference must still be reported in the frozen-state record where the required data is available.
    
    Do not stretch any of these tokens to cover the frozen state.
    
    3A.6 Mandatory stop
    
    When the frozen condition is established:
    
    Record NOT RUN / BLOCKED.
    
    Record NOT-RUN-LEDGER-FROZEN.
    
    Complete the frozen-state record.
    
    Do not proceed to Step 4 as though new closes were available.
    
    Do not produce a live reconciliation verdict.
    
    Do not issue PASS.
    
    Do not issue a strategy FAIL based on untested activity.
    
    Do not turn the frozen observation into a profit or loss figure.
    
    Persistent freezing across further probes is a separate liveness and investigation matter for the Head Manager to escalate. It does not, by itself, turn a single frozen probe into a FAIL of the strategy within this proof route.
    
    Step 3A output: Either a documented frozen-state NOT RUN / BLOCKED record, or evidence that the ledger advanced and that the live proof may proceed to Step 4.
    
    STEP 4 — RECONCILE EVERY LIVE CLOSE AGAINST BINANCE DEMO VENUE RECORDS
    
    Amendment 2 applies here: The G4 audit requires the Binance demo venue hierarchy to be prescribed directly in this step. Identifying a source is not sufficient; the source hierarchy is mandatory and must be followed.
    
    This step is permitted only if:
    
    Step 1 has passed.
    
    Step 2's deployment-proof and verification gates have been resolved.
    
    Step 3 has executed the pinned query.
    
    Step 3A has established that the ledger is not frozen and that new activity exists to reconcile.
    
    4.1 Governing venue hierarchy
    
    Binance demo venue records govern every close.
    
    The mandatory source hierarchy is:
    
    VWAP/userTrades is the primary venue source.
    
    The income endpoint is the fallback venue source, and may be used only for closes where VWAP/userTrades is unavailable.
    
    If neither source yields a venue record for a close, that close is UNRECONCILABLE.
    
    The operator must follow this hierarchy for every close individually.
    
    The ledger, daemon tracker, a calculated sum, or a derived internal record must never substitute for the Binance demo venue record.
    
    4.2 Mandatory rules (a)–(e)
    
    (a) Primary-source attempt
    
    Attempt VWAP/userTrades first for each close. Record the query or retrieval result and whether the authoritative venue record was available.
    
    (b) Conditional fallback
    
    Use the income endpoint only for closes where VWAP/userTrades is unavailable.
    
    Every close reconciled using the income endpoint must be explicitly tagged as FALLBACK-SOURCED.
    
    The operator must not use the income endpoint as a convenient alternative when the primary source is available.
    
    (c) No venue record
    
    If neither VWAP/userTrades nor the income endpoint yields a venue record for a close:
    
    Record that close as UNRECONCILABLE.
    
    Do not estimate the venue value.
    
    Do not carry forward the ledger value as the venue value.
    
    Do not substitute a tracker value.
    
    Do not omit the close from the total close count.
    
    Preserve its close identity and the failed source-attempt evidence.
    
    (d) Source and as-of records
    
    Record the venue source and as-of time for each close or for a clearly identified batch whose membership is explicitly enumerated.
    
    Where a batch-level source or timestamp is used, every close assigned to that batch must be identifiable.
    
    Do not provide one general source label or timestamp for the entire reconciliation when individual closes came from different sources or were retrieved at different times.
    
    (e) Reconciliation status
    
    A reconciliation containing even one UNRECONCILABLE close is not a RECONCILED reconciliation.
    
    The route must preserve the unreconciled close in the count and report the reconciliation as incomplete.
    
    4.3 Per-close reconciliation record
    
    For every close, record:
    
    Immutable ledger close identity.
    
    Associated fill identity, where available.
    
    Ledger row reference.
    
    Ledger close timestamp.
    
    Ledger net_pnl booking value.
    
    VWAP/userTrades retrieval attempt and outcome.
    
    Primary-source venue record or explicit unavailability.
    
    Income-endpoint retrieval attempt where permitted.
    
    Fallback venue record or explicit unavailability.
    
    Governing venue source actually used.
    
    Source classification: PRIMARY, FALLBACK-SOURCED, or UNRECONCILABLE.
    
    Venue source as-of time.
    
    Any venue-side fee, funding, or other relevant record required by the reconciliation specification.
    
    The comparison outcome.
    
    Any unresolved discrepancy or missing field.
    
    A source must never be assigned retroactively merely to make the result reconciled.
    
    4.4 Original reconciliation status cannot be inherited
    
    The original record's status RECONCILED, associated with the 2026-11-27 verification and 83 closes, describes that original record only.
    
    It must not be carried forward to the live re-probe.
    
    The new live reconciliation must be based exclusively on the closes actually captured by the new Step 3 query and reconciled under the hierarchy in this Step 4.
    
    Every close must have its own evidenced source classification.
    
    A close that cannot be reconciled must remain UNRECONCILABLE.
    
    4.5 Step 4 outcome
    
    Record one of the following:
    
    All applicable live closes reconciled using the prescribed Binance demo source hierarchy, with no UNRECONCILABLE closes.
    
    Reconciliation incomplete because one or more closes are UNRECONCILABLE.
    
    Step 4 NOT RUN because the ledger was frozen or a mandatory upstream gate failed.
    
    Do not use RECONCILED for a reconciliation containing any UNRECONCILABLE close.
    
    Do not state or imply that the original 83-close record automatically validates the new close set.
    
    Step 4 output: A per-close venue reconciliation register, with source, status, and as-of evidence for every close.
    
    STEP 5 — CAPTURE ZERO-BOOKING CLOSES, TRACKER TOTAL, LEDGER SUM AND OBSERVED DIVERGENCE
    
    Amendment 1 applies here: The exact tracker source, command, window, and as-of rule must be pinned.
    Amendment 7 applies here: Profit non-certification safeguards are mandatory at every point of statement.
    
    5.1 Pin the authoritative tracker source before execution
    
    Before capturing the tracker, record:
    
    The exact authoritative tracker source.
    
    The exact location or interface from which it is read.
    
    The exact command, API call, or documented retrieval operation.
    
    Its exact time window.
    
    Its start and end timestamps.
    
    Its timezone and boundary semantics.
    
    Its as-of rule.
    
    The capture execution timestamp.
    
    The raw output and its preservation location.
    
    The identity of the daemon/process whose tracker is being read.
    
    The tracker value must come from the authoritative daemon tracker source. It must not be inferred from the ledger.
    
    The tracker query must use a pinned window and an explicit as-of rule. The comparison scope must be stated alongside the corresponding ledger window and as-of time. Where the two sources do not provide directly comparable windows or snapshots, report the separate observations without claiming that they constitute a like-for-like reconciliation.
    
    The audit does not supply the literal tracker command or source identifier. The operator must obtain these from the authoritative daemon interface/configuration and pin them before execution.
    
    If no authoritative tracker source or reproducible capture command can be established, Step 5 is blocked. Do not invent one.
    
    5.2 Capture the tracker total and ledger sum separately
    
    The daemon tracker total and ledger sum must appear on separate lines.
    
    Each line must include:
    
    Source.
    
    Exact time window.
    
    As-of timestamp.
    
    Capture timestamp.
    
    Numeric result.
    
    The label NOT verified P&L.
    
    The route forbids presenting the figures as if either were verified venue P&L.
    
    The known audit figures are:
    
    Daemon tracker total: +24.10 — NOT verified P&L
    
    Ledger forward-window sum: −110.7691 — NOT verified P&L
    
    Observed arithmetic difference between those two unverified sums: 134.8691 — NOT verified P&L; arithmetic difference only, not a profit, loss, or corrected figure.
    
    These numbers must not be used to infer a corrected value.
    
    5.3 Mandatory divergence reporting
    
    Record the difference between the tracker total and the ledger sum as an observed arithmetic difference only.
    
    Record each source's window and as-of time next to its own value. Do not conceal a difference by adjusting, normalizing, or substituting either source.
    
    The record must state whether the two captures use identical or otherwise directly comparable windows and as-of boundaries.
    
    If the windows or as-of boundaries differ, preserve that fact explicitly. Do not represent the arithmetic difference as a like-for-like trading-performance reconciliation.
    
    The operator must not omit the observed difference merely because the live proof is blocked or the reconciliation is incomplete.
    
    If the tracker/ledger difference is not reported, the prescribed token is:
    
    FAIL-TRACKER-DIVERGENCE-UNREPORTED
    
    5.4 Zero-booking close treatment
    
    Every close with net_pnl 0.0000 must be listed individually and separately.
    
    For each one, record:
    
    Immutable close identity.
    
    Associated fill identity, where available.
    
    Ledger timestamp.
    
    Recorded net_pnl 0.0000.
    
    Query window.
    
    Source row reference.
    
    The G4 audit identifies the following known fact:
    
    Zero-booking closes: 5 of 6 closes on 2026-12-03 at net_pnl 0.0000.
    
    This is a count of zero-booking records, not a count of profit-bearing closes.
    
    The actual five close identities must be extracted from the ledger and listed on five separate lines in the probe record. The audit brief does not supply those identities, so they must not be invented.
    
    A zero-booking close:
    
    Must never be described as profit-bearing.
    
    Must never be included in a profitable-close count.
    
    Must never be represented as a verified zero-profit close.
    
    Must not be counted as evidence of realized profit.
    
    Must remain visible in the raw close count and the separately itemized zero-booking register.
    
    If any record, table, summary, evidence item, or verdict counts a zero-booking close as profit-bearing, whether deliberately or through careless wording, record:
    
    FAIL-ZERO-BOOKING-CERTIFIED
    
    This token applies even if the certification occurs indirectly through summary language.
    
    5.5 Frozen-ledger exception
    
    Where Step 3A produces NOT RUN / BLOCKED — NOT-RUN-LEDGER-FROZEN, Step 5 may capture the pinned static tracker and ledger observations required by the frozen-state record.
    
    It must explicitly state that live reconciliation on new activity did not run.
    
    This reporting does not satisfy a live reconciliation requirement and cannot change the NOT RUN / BLOCKED status.
    
    5.6 Mandatory non-certification safeguards
    
    At every point where a sum is stated:
    
    Label it NOT verified P&L.
    
    Keep tracker and ledger figures on separate lines.
    
    State their respective windows and as-of times.
    
    State the arithmetic difference only as the observed difference between unverified sums.
    
    Never adjust away the divergence.
    
    Never present a combined, net, or corrected figure as certified.
    
    Never derive or state a new profit figure by combining the tracker and ledger values.
    
    Never count zero-booking closes as profit-bearing.
    
    The evidence artefacts themselves must carry these labels. A covering note cannot repair an unlabeled captured sum.
    
    Step 5 output: A separately sourced tracker capture, separately sourced ledger sum, explicitly reported observed difference, and a close-by-close zero-booking register.
    
    STEP 6 — CAPTURE AND SEAL THE COMPLETE EVIDENCE SET
    
    Amendment 4 applies here: The complete evidence set is explicitly enumerated below.
    Amendment 7 applies here: Every captured sum must carry its non-certification label in the evidence artefact itself.
    
    Step 6 is not satisfied by a folder containing selected screenshots, a health check, or a summary written by the probe operator.
    
    The complete evidence inventory must be present, identifiable, timestamped, and reviewable.
    
    6.1 Required evidence inventory
    
    A. Original verification and pin evidence
    
    1. Original STR-094 verification record.
    2. Evidence of its 2026-11-27 date.
    3. Original 83-close reference.
    4. Original RECONCILED wording, preserved as historical evidence only.
    5. Pinned ledger endpoint on Stratex-Server port 8003.
    6. Exact ledger query.
    7. Exact ledger command.
    8. Exact ledger window and timezone.
    9. Exact ledger as-of rule.
    10. Pinned merged_commit_sha.
    11. Pinned passing ci_run_url.
    
    B. Deployment and running-code evidence
    
    12. Exact pinned commit hash.
    13. Exact deployed commit hash.
    14. Repository HEAD evidence, explicitly distinguished from running code.
    15. Actual daemon process identity and PID.
    16. Daemon start time.
    17. Deployment time.
    18. Deployed checkout or binary hash.
    19. Deployment log or release record.
    20. Restart log or equivalent evidence.
    21. Evidence that the daemon loaded the deployed artifact.
    22. Evidence that no intervening change invalidated the code identity before re-probe time.
    23. Step 2 Case A / Case B decision and supporting evidence.
    24. Any fresh production re-verification required under Case B.
    
    C. Live ledger query evidence
    
    25. Pre-query row count.
    26. Post-query row count.
    27. Raw ledger query output.
    28. Query execution command and result.
    29. Query start, completion, and snapshot timestamps.
    30. Exact query window and as-of time.
    31. Ledger row definitions and close identities.
    32. Last-row identity before and after the probe.
    33. Last-row timestamp before and after the probe.
    34. Last-row content hash before and after the probe.
    35. Evidence of whether the ledger advanced or remained frozen.
    
    D. Frozen-ledger evidence, where applicable
    
    36. Before-and-after row counts, including the 116-row comparison where observed.
    37. Before-and-after last-row identity.
    38. Before-and-after last-row timestamp.
    39. Before-and-after last-row content hash.
    40. PID 276918 status and sole-authority confirmation, where that is the observed process identity.
    41. Daemon start time.
    42. Probe start and completion times.
    43. The frozen-state decision.
    44. The explicit result NOT RUN / BLOCKED — NOT-RUN-LEDGER-FROZEN.
    45. The explicit statement that Steps 4 and 5 live reconciliation did not run on new activity.
    
    E. Binance demo venue reconciliation evidence
    
    46. Binance demo venue identification.
    47. VWAP/userTrades primary-source requests and responses.
    48. Evidence of primary-source availability or unavailability for every close.
    49. Income-endpoint fallback requests and responses, where permitted.
    50. Evidence that fallback was used only when VWAP/userTrades was unavailable.
    51. Per-close source tags.
    52. Per-close or clearly enumerated per-batch as-of timestamps.
    53. Per-close venue record references.
    54. Per-close ledger references.
    55. The list of every UNRECONCILABLE close.
    56. Evidence that no unreconcilable close was omitted from the total count.
    57. The final reconciliation status, explicitly withholding RECONCILED if any close is UNRECONCILABLE.
    
    F. Zero-booking and numerical evidence
    
    58. Individually identified zero-booking closes.
    59. Each corresponding net_pnl 0.0000 ledger row.
    60. Tracker source and exact tracker capture command.
    61. Tracker window and as-of time.
    62. Raw tracker output.
    63. Ledger sum and its exact window and as-of time.
    64. Raw ledger sum output.
    65. The observed arithmetic difference between the two unverified sums.
    66. The explicit non-certification label on every sum in every relevant artefact.
    67. Evidence that no zero-booking close was counted as profit-bearing.
    68. Evidence that no combined, net, or corrected figure was certified.
    
    G. Final route and independent-review evidence
    
    69. The completed seven-step route record.
    70. Any blocked-step records and their reasons.
    71. The named second reviewer and the time of pre-probe appointment.
    72. Evidence of the reviewer's independence from the probe operator.
    73. The evidence package supplied to the reviewer.
    74. The reviewer's independent checks.
    75. The prescribed reviewer verdict.
    76. The final evidence inventory and preservation reference.
    
    6.2 Evidence integrity
    
    Every evidence item must be associated with its source and capture time.
    
    Preserve raw command outputs, raw responses, original records, logs, and relevant hashes. Do not replace raw evidence with rewritten summaries.
    
    For any sum, its NOT verified P&L label must be embedded in the captured artefact or presented immediately alongside the value in that artefact.
    
    The observed tracker/ledger difference must remain an arithmetic difference between separately identified unverified sums.
    
    The original historical RECONCILED status must remain clearly separated from the live reconciliation result.
    
    6.3 Evidence completeness gate
    
    Step 6 is complete only when every applicable evidence item in the inventory has been captured and can be located by the independent reviewer.
    
    For an item that is not applicable because a preceding step was blocked, preserve the explicit reason and the corresponding NOT RUN / BLOCKED state. Do not mark missing evidence as captured.
    
    A frozen probe must preserve the frozen-state evidence and its blocker record. It must not manufacture the venue reconciliation evidence that could only have been obtained from new activity.
    
    Step 6 output: A complete, immutable evidence package with an indexed inventory, raw artefacts, source information, timestamps, hashes, and explicit non-certification labels.
    
    STEP 7 — OBTAIN THE INDEPENDENT REVIEWER'S VERDICT
    
    Amendment 5 applies here: The reviewer must be named before the probe, independence must be defined, and the reviewer must use the prescribed verdict form.
    Amendment 7 applies here: The reviewer must repeat the non-certification requirement and must not issue a profit-certifying verdict.
    
    7.1 Pre-probe appointment requirement
    
    The second reviewer must be named and appointed before the probe begins.
    
    The appointment record must contain:
    
    Full name.
    
    Role or organizational responsibility.
    
    Date and time of appointment.
    
    Confirmation that the person is not the probe operator.
    
    Confirmation that the person will independently inspect the evidence package.
    
    Confirmation that the person understands the non-certification requirement.
    
    Reviewer name: [Must be completed with an actual named reviewer before probe execution.]
    
    The name cannot be fabricated or supplied after the result is known as a retroactive compliance step.
    
    Because the audit brief does not identify an actual second reviewer, this appointment remains a mandatory unresolved pre-probe gate until the Head Manager records the real person's name.
    
    No probe may begin without this appointment.
    
    7.2 Independence definition
    
    The reviewer must be a second person who is not the probe operator.
    
    The reviewer may inspect the same evidence artefacts and may use the same source systems or tools needed to verify them. Sharing the evidence does not remove the independence requirement.
    
    However, the reviewer must independently inspect the underlying evidence and reach their own conclusion.
    
    The reviewer must not merely copy, endorse, or repeat the operator's summary or conclusion.
    
    At minimum, the reviewer must independently check:
    
    Step 1 pins and their connection to the original verification record.
    
    The deployed-code evidence and the Case A / Case B decision.
    
    The live ledger query and its exact window/as-of specification.
    
    The frozen-ledger decision, if applicable.
    
    The Binance demo venue hierarchy and per-close source tagging.
    
    The zero-booking close list and its treatment.
    
    The tracker source, ledger source, separate sums, windows, as-of times, and observed difference.
    
    The completeness of the evidence inventory.
    
    The absence of any combined, net, or corrected figure being certified.
    
    The correctness of the final NOT RUN / BLOCKED or route-step verification status.
    
    7.3 What the reviewer is permitted to verify
    
    The reviewer verifies whether the route steps were carried out and whether their required evidence is present and internally consistent.
    
    The reviewer does not certify a profit figure.
    
    The review must distinguish between:
    
    A step verified by sufficient evidence.
    
    A step not verified because its evidence is missing, contradictory, or incomplete.
    
    A step not run because an upstream gate or the frozen-ledger condition blocked execution.
    
    The reviewer must not convert a blocked or unrun step into a successful step by assumption.
    
    A frozen-ledger observation must remain NOT RUN / BLOCKED. It cannot become PASS through an independent review of the same unchanged rows.
    
    An incomplete reconciliation containing any UNRECONCILABLE close must not be described as RECONCILED.
    
    7.4 Mandatory reviewer verdict form
    
    The reviewer must use one of these forms:
    
    Where the route steps are verified:
    
    route steps verified; no profit figure certified
    
    Where the route steps are not verified:
    
    route steps not verified; no profit figure certified
    
    The required verdict expresses route-step verification only.
    
    The reviewer must not include a numeric profit figure or use any of the following expressions:
    
    profit verified
    
    P&L confirmed
    
    Any equivalent wording that implies a profit figure or trading-performance result has been certified.
    
    The reviewer must not issue a bare PASS as a substitute for the prescribed verdict.
    
    The reviewer's verdict must explicitly repeat:
    
    no profit figure certified
    
    It must not omit the non-certification statement.
    
    7.5 Required review record
    
    Preserve:
    
    Reviewer name and role.
    
    Pre-probe appointment record.
    
    Evidence package reference.
    
    Review date and time.
    
    Steps reviewed.
    
    Steps verified.
    
    Steps not verified.
    
    Steps not run.
    
    Missing or contradictory evidence.
    
    Independent review observations.
    
    The prescribed verdict, exactly in the required form.
    
    Confirmation that no profit figure was certified.
    
    Step 7 output: A named second reviewer's independently supported route-step verdict, without any profit-certifying language.
    
    3. PRESCRIBED FAIL TOKENS AND THEIR MEANINGS
    
    Only apply the prescribed tokens to the conditions they actually represent.
    
    FAIL-LEDGER-UNPINNED: The required ledger endpoint/query/command or merged commit SHA was not pinned in Step 1.
    
    FAIL-ZERO-BOOKING-CERTIFIED: Any zero-booking close with net_pnl 0.0000 is certified or counted as profit-bearing, whether deliberately or through summary language.
    
    FAIL-TRACKER-DIVERGENCE-UNREPORTED: The observed tracker/ledger divergence is omitted or not reported as required.
    
    The tokens do not replace explanatory evidence.
    
    A frozen ledger is recorded as:
    
    NOT RUN / BLOCKED — NOT-RUN-LEDGER-FROZEN
    
    It is not one of the three FAIL tokens.
    
    Do not use a prescribed FAIL token to represent the absence of new live activity.
    
    Do not use a NOT RUN / BLOCKED result to conceal an actual prescribed FAIL condition. Where a prescribed FAIL condition independently occurs, document it explicitly and preserve the underlying evidence.
    
    4. FINAL ROUTE DECISION RULES
    
    The route's final disposition must be determined by the evidence, not by the operator's expectation or the existence of an earlier record.
    
    4.1 NOT RUN / BLOCKED
    
    Use NOT RUN / BLOCKED where:
    
    A mandatory Step 1 pin is unavailable.
    
    The exact Step 2 deployment-proof chain is not established.
    
    Case A applies and the deployed commit does not match the pinned commit.
    
    Case B applies and fresh production re-verification of the later commit has not been completed.
    
    A required tracker source or command is unavailable.
    
    The second reviewer has not been named before the probe.
    
    The ledger is frozen under Step 3A.
    
    A live proof cannot be conducted because a required input or source is unavailable.
    
    For the known frozen-ledger condition, use the exact outcome:
    
    NOT RUN / BLOCKED — NOT-RUN-LEDGER-FROZEN
    
    4.2 Incomplete reconciliation
    
    A live reconciliation is not RECONCILED if it contains one or more UNRECONCILABLE closes.
    
    Preserve all affected close identities and the failed source-attempt evidence.
    
    The reviewer must not treat an incomplete reconciliation as complete.
    
    4.3 Route-step verification
    
    A route-step verification verdict can establish only whether the required procedure and evidence were verified.
    
    It cannot certify profit, P&L, profitability, or trading performance.
    
    The second reviewer must use the prescribed verdict form in Step 7.
    
    4.4 No inheritance from the original record
    
    The original 2026-11-27 record and its 83-close RECONCILED status remain historical evidence only.
    
    A new live proof must stand on its own.
    
    No original verification label, old close count, prior passing CI record, or previously recorded status may substitute for evidence required by this amended route.
    
    5. NON-NEGOTIABLE NON-CERTIFICATION RULES
    
    These rules apply to every step, raw artefact, summary, table, evidence inventory, reviewer report, and final record.
    
    Binance demo venue records govern every close.
    
    VWAP/userTrades is the primary venue source.
    
    The income endpoint is used only as a fallback for closes where VWAP/userTrades is unavailable.
    
    Where neither source yields a venue record, the close is UNRECONCILABLE.
    
    Every close remains represented in the close count, including unreconcilable and zero-booking closes.
    
    Every sum is labelled NOT verified P&L at the point of statement.
    
    The daemon tracker total and ledger sum remain separate.
    
    The window and as-of time for each source are recorded separately.
    
    The arithmetic difference is reported only as the observed difference between two unverified sums.
    
    Every net_pnl 0.0000 close is separately identified.
    
    Zero-booking closes are never counted as profit-bearing.
    
    No combined, net, or corrected figure is certified.
    
    The original RECONCILED label is not transferred to the re-probe.
    
    A frozen ledger produces NOT RUN / BLOCKED, not PASS and not FAIL.
    
    The independent reviewer verifies the route steps, not a profit figure.
    
    6. EXECUTION STATUS AND AUTHORIZATION
    
    Current TASK-STR-094 status: NOT RUN / BLOCKED.
    
    The G4 audit establishes that the original seven-step route was not executable in order and required explicit amendment.
    
    This document supplies the amended procedure, including all seven mandatory amendments:
    
    Amendment 1: Exact ledger query, window, and as-of rule in Step 1; exact tracker source, command, window, and as-of rule in Step 5.
    
    Amendment 2: Binance demo venue hierarchy in Step 4, including VWAP/userTrades primary, income endpoint fallback, otherwise UNRECONCILABLE, and rules (a)–(e) with per-close source tagging.
    
    Amendment 3: Defined deployment proof in Step 2, including commit hash, daemon start time, deployed hash, deployment/restart record, and Case A / Case B rules. Repository HEAD is explicitly distinguished from running code.
    
    Amendment 4: Enumerated complete evidence inventory in Step 6, with non-certification labels on every sum.
    
    Amendment 5: Named second reviewer required before the probe, independence defined, and prescribed verdict form included in Step 7.
    
    Amendment 6: Frozen-ledger check inserted after Step 3 and before Step 4, with the required NOT RUN / BLOCKED outcome, frozen-state record, and prohibition against stretching FAIL tokens.
    
    Amendment 7: Profit non-certification safeguards inserted into Steps 3, 5, 6, and 7.
    
    The amendment-driven insertion of Step 3A is the only change to the original numbered seven-step execution sequence. Steps 1, 2, 3, 4, 5, 6, and 7 retain their prescribed relative order.
    
    Authoring this amended route does not execute the probe, establish deployment proof, establish a new live reconciliation, appoint a reviewer, or change TASK-STR-094's status.
    
    Before a future probe can begin, every unresolved pin and appointment identified in this route must be completed from an authoritative source. The Step 2 deployment discontinuity must be resolved under the applicable Case A or Case B rule. No operator may waive those gates.
    
    Final current disposition: STR-094 remains NOT RUN / BLOCKED.
    
    No figure in this route is a verified profit figure. Binance demo venue records govern every close. No combined, net, or corrected figure is certified.
    
    End of STR-094 amended route (authored 2026-12-05).