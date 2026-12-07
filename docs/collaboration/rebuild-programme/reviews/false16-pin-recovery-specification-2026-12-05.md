PIN-RECOVERY SPECIFICATION — ALL SIX STALENESS RE-PROBES
    Gemini lane G4 (Proof-Route Audit)
    Date: 2026-12-05
    Source: Filed re-probe specification §10 (governing register); coordinator-recorded gate decisions, 2026-12-05
    Status: Specification only. No probe is authorised to run under this specification until its pins have been recovered and recorded as specified below. No Google sign-in was attempted.
    
    1. PURPOSE AND SCOPE
    
    1.1 This specification defines how to recover, for each of the six staleness re-probes — STR-094, VYR-034, FRG-037, FUT-033, P12-03 and P14-10 — the pins that the probe must be judged against.
    1.2 A pin is an exact value taken from the task's original verification record. A probe run against any other value — a current endpoint, a current commit, a guessed route, a live /health response, or a value borrowed from another task — is not a re-probe of the originally verified behaviour.
    1.3 This specification does not run any probe, does not sign in to any service, and does not supply any pin value. Where a value is not stated in the governing register, this specification marks it TO_BE_PINNED. TO_BE_PINNED means: to be supplied only from the original verification record named for that task, and never invented, inferred, guessed, or taken from a live service, a current repository state, or another task.
    
    2. GOVERNING REGISTER (FROM FILED RE-PROBE SPECIFICATION §10)
    
    2.1 STR-094: ledger endpoint/query/command on Stratex-Server:8003 + merged_commit_sha + ci_run_url, pinned by STR-094's original verification record.
    2.2 VYR-034: endpoint/route on VyralX-Server:8010 + merged_commit_sha + ci_run_url, pinned by its original verification record (supervised-cycle watch, hub post 7075907547); gate decision now recorded (Option A).
    2.3 FRG-037: behavioural endpoint beyond /health and /openapi.json on Oracle Server 1:8006 + merged_commit_sha + ci_run_url, pinned by its original verification record (production-verified 2026-11-28); gate decision now recorded (behavioural probe now, under the express amendment recorded 2026-12-05 displacing §5.4).
    2.4 FUT-033: endpoint/route on IntelX-Server:8004 + merged_commit_sha (from the record only — IntelX-Server has NO git repo) + ci_run_url, pinned by its original verification record.
    2.5 P12-03: host, service, port, endpoint/route, merged_commit_sha, ci_run_url, deploy_proof source, each pinned by its own original verification record.
    2.6 P14-10: host, service, port, endpoint/route, merged_commit_sha, ci_run_url, deploy_proof source, each pinned by its own original verification record.
    2.7 No other pin, host, port, endpoint, commit, URL, record location, or record identifier is stated in the governing register for any task. Any such value not stated above is TO_BE_PINNED.
    
    3. RECORDED GATE DECISIONS AND CAVEATS
    
    3.1 VYR-034 — Option A ADOPTED. The probe is judged against the originally verified behaviour. If that behaviour is not exhibited, the outcome is FAIL-STALE-FORMAT.
    3.2 FRG-037 — Behavioural probe now, under the express amendment recorded 2026-12-05 displacing §5.4. Option W is displaced by that amendment.
    3.3 FRG-037 caveat, recorded: the cause of the 2026-12-05 06:19 IST restart is unestablished. The restart is not evidence for or against the task. The probe result itself — not the restart — is what settles the task. No retrieval under this specification may quote, imply, or rely on a cause for that restart.
    3.4 These gate decisions do not supply any pin. A gate decision authorises the probe to proceed once pinned; it does not replace a missing pin.
    
    4. COMMON RETRIEVAL RULES (ALL SIX TASKS)
    
    4.1 Retrieve only from the original verification record for that task. Do not retrieve a pin from a live server, a current deployment, a repository HEAD, a branch, a later commit, a later CI run, a later verification, or another task's record.
    4.2 Quote verbatim, in full, exactly as the record states it: every endpoint/route, every ledger endpoint/query/command, every merged_commit_sha, every ci_run_url, every host, service, port, and every deploy_proof source. Do not truncate a commit SHA, do not shorten a URL, do not normalise a path, and do not convert one form into another (for example, do not convert a recorded query into an endpoint, or a recorded command into a query).
    4.3 Cite by reference only: the task identifier, the server and port as stated in §10, the gate decision for VYR-034 and FRG-037, the FRG-037 production-verified date 2026-11-28, the VYR-034 identifier (supervised-cycle watch, hub post 7075907547), and the fact that IntelX-Server has NO git repo. A citation by reference is not a substitute for a verbatim pin.
    4.4 Record the source for every retrieved pin as: task identifier + original verification record identifier as stated in this specification (or TO_BE_PINNED where this specification states no identifier) + the verbatim value. If the record gives a value in more than one place and the values differ, record both verbatim, mark the pin CONFLICTED, and treat the task as BLOCKED until the conflict is resolved from the record; do not choose one value.
    4.5 If any required pin is absent from the record, do not run the probe. Record the failure exactly as specified in §5 to §10 for that task, and stop that task at the retrieval stage.
    4.6 Retrieval order is given in §11. Order does not change any gate decision, any pin, or any failure token.
    
    5. STR-094
    
    5.1 Exact items to retrieve:
    (a) ledger endpoint/query/command on Stratex-Server:8003 — whichever form the original verification record states: an endpoint, a query, or a command;
    (b) merged_commit_sha;
    (c) ci_run_url.
    5.2 Where the original verification record lives / how it is identified: pinned by STR-094's original verification record. No record location, record identifier, date, post number, or repository is stated in the governing register. Record location: TO_BE_PINNED. Identification is by task identifier STR-094 and by the record being STR-094's original verification record, and by nothing else stated here.
    5.3 Quote verbatim vs cite by reference:
    — Quote verbatim, in full: the ledger endpoint/query/command exactly as recorded (including its exact path, query text, or command text, as applicable); the full merged_commit_sha; the full ci_run_url.
    — Cite by reference only: STR-094; Stratex-Server:8003.
    — Do not convert the recorded form: if the record states a query, quote the query; if it states a command, quote the command; if it states an endpoint, quote the endpoint. Do not supply a form the record does not state.
    5.4 Failure mode if the record does not contain the item:
    — Ledger endpoint/query/command absent: FAIL-LEDGER-UNPINNED. Probe BLOCKED; do not substitute any other ledger access method.
    — merged_commit_sha absent: FAIL-NO-COMMIT. Probe BLOCKED.
    — ci_run_url absent: FAIL-UNPINNED (ci_run_url unpinned). Probe BLOCKED.
    — Original verification record itself cannot be located or identified as STR-094's original verification record: BLOCKED — PIN RECORD NOT LOCATED. No FAIL token is recorded, because no probe was run.
    5.5 Retrieval note: the ledger item is the item that makes this probe runnable. Its exact recorded form controls what is executed; no live ledger, current endpoint, or inferred query may replace it.
    
    6. VYR-034
    
    6.1 Exact items to retrieve:
    (a) endpoint/route on VyralX-Server:8010;
    (b) merged_commit_sha;
    (c) ci_run_url.
    6.2 Where the original verification record lives / how it is identified: pinned by its original verification record, identified as the supervised-cycle watch, hub post 7075907547. No other record location, URL, date, or repository is stated in the governing register. Record location beyond that identifier: TO_BE_PINNED.
    6.3 Quote verbatim vs cite by reference:
    — Quote verbatim, in full: the endpoint/route exactly as recorded; the full merged_commit_sha; the full ci_run_url.
    — Cite by reference only: VYR-034; VyralX-Server:8010; supervised-cycle watch, hub post 7075907547; gate decision Option A.
    — The originally verified behaviour against which the probe is judged under Option A must also be quoted verbatim from the same original verification record. Do not restate it from memory or from a later description.
    6.4 Failure mode if the record does not contain the item:
    — Endpoint/route absent: FAIL-UNPINNED. Probe BLOCKED.
    — merged_commit_sha absent: FAIL-NO-COMMIT. Probe BLOCKED.
    — ci_run_url absent: FAIL-UNPINNED (ci_run_url unpinned). Probe BLOCKED.
    — Original verification record itself cannot be located or identified as the supervised-cycle watch, hub post 7075907547, record: BLOCKED — PIN RECORD NOT LOCATED. No FAIL token is recorded, because no probe was run.
    — If all pins are recovered and the probe runs under Option A, and the originally verified behaviour is not exhibited: FAIL-STALE-FORMAT. This is a probe outcome, not a retrieval failure, and it applies only after successful pin recovery.
    6.5 Retrieval note: VYR-034 is the most precisely identified record in the register, because it carries a hub post number. That identification is to be used to locate the record; it does not itself supply the endpoint, commit, or CI URL.
    
    7. FRG-037
    
    7.1 Exact items to retrieve:
    (a) behavioural endpoint beyond /health and /openapi.json on Oracle Server 1:8006;
    (b) merged_commit_sha;
    (c) ci_run_url.
    7.2 Where the original verification record lives / how it is identified: pinned by its original verification record, identified as production-verified 2026-11-28. No other record location, URL, post number, or repository is stated in the governing register. Record location beyond that identifier: TO_BE_PINNED.
    7.3 Quote verbatim vs cite by reference:
    — Quote verbatim, in full: the behavioural endpoint exactly as recorded; the full merged_commit_sha; the full ci_run_url.
    — Cite by reference only: FRG-037; Oracle Server 1:8006; production-verified 2026-11-28; gate decision (behavioural probe now, under the express amendment recorded 2026-12-05 displacing §5.4); the 2026-12-05 06:19 IST restart caveat in §3.3.
    — /health and /openapi.json are not the behavioural endpoint. They must not be quoted, cited, or used as the behavioural endpoint, and a probe against them alone is not the FRG-037 behavioural probe. The retrieved endpoint must be an endpoint beyond those two, as stated in the record.
    7.4 Failure mode if the record does not contain the item:
    — Behavioural endpoint absent, or the record states only /health and /openapi.json: FAIL-UNPINNED. Probe BLOCKED; do not probe /health or /openapi.json as a substitute.
    — merged_commit_sha absent: FAIL-NO-COMMIT. Probe BLOCKED.
    — ci_run_url absent: FAIL-UNPINNED (ci_run_url unpinned). Probe BLOCKED.
    — Original verification record itself cannot be located or identified as the production-verified 2026-11-28 record: BLOCKED — PIN RECORD NOT LOCATED. No FAIL token is recorded, because no probe was run.
    — The 2026-12-05 06:19 IST restart, whose cause is unestablished, is not a failure token and is not a pass. It does not produce FAIL-STALE-FORMAT, FAIL-UNPINNED, or any other outcome. Only the probe result, after pin recovery, settles the task.
    7.5 Retrieval note: the retrieval must establish, from the record, what behaviour the endpoint was originally verified to exhibit. Quote that behaviour verbatim from the same record; do not infer it from the endpoint name alone.
    
    8. FUT-033
    
    8.1 Exact items to retrieve:
    (a) endpoint/route on IntelX-Server:8004;
    (b) merged_commit_sha — from the record only;
    (c) ci_run_url.
    8.2 Where the original verification record lives / how it is identified: pinned by its original verification record. No record location, record identifier, date, post number, or repository is stated in the governing register. Record location: TO_BE_PINNED. Identification is by task identifier FUT-033 and by the record being FUT-033's original verification record, and by nothing else stated here.
    8.3 Quote verbatim vs cite by reference:
    — Quote verbatim, in full: the endpoint/route exactly as recorded; the full merged_commit_sha exactly as recorded; the full ci_run_url.
    — Cite by reference only: FUT-033; IntelX-Server:8004; the fact that IntelX-Server has NO git repo.
    — merged_commit_sha may be taken from the record only. IntelX-Server has NO git repo, so there is no git log, HEAD, branch, remote, or repository lookup to consult, cross-check, or fall back to. Do not derive, expand, or verify the SHA from any git source. If the record states the SHA in abbreviated form, quote it exactly as stated and flag it as ABBREVIATED AS RECORDED; do not expand it by guessing.
    8.4 Failure mode if the record does not contain the item:
    — Endpoint/route absent: FAIL-UNPINNED. Probe BLOCKED.
    — merged_commit_sha absent: FAIL-NO-COMMIT. Probe BLOCKED. There is no git-repo fallback for this task.
    — ci_run_url absent: FAIL-UNPINNED (ci_run_url unpinned). Probe BLOCKED.
    — Original verification record itself cannot be located or identified as FUT-033's original verification record: BLOCKED — PIN RECORD NOT LOCATED. No FAIL token is recorded, because no probe was run.
    8.5 Retrieval note: this is a single-source pin task for the commit. The absence of a git repo is a constraint on retrieval, not a reason to substitute a current deployment commit.
    
    9. P12-03
    
    9.1 Exact items to retrieve:
    (a) host;
    (b) service;
    (c) port;
    (d) endpoint/route;
    (e) merged_commit_sha;
    (f) ci_run_url;
    (g) deploy_proof source.
    9.2 Where the original verification record lives / how it is identified: pinned by its own original verification record. No host, service, port, record location, record identifier, date, or post number is stated in the governing register for P12-03. Record location: TO_BE_PINNED. Host, service, and port: TO_BE_PINNED, to be supplied only from P12-03's own original verification record. Identification is by task identifier P12-03 and by the record being P12-03's own original verification record, and by nothing else stated here.
    9.3 Quote verbatim vs cite by reference:
    — Quote verbatim, in full: host; service; port; endpoint/route; full merged_commit_sha; full ci_run_url; deploy_proof source (the source identifier or location exactly as recorded).
    — Cite by reference only: P12-03.
    — Do not borrow any of (a) to (g) from P14-10, STR-094, VYR-034, FRG-037, or FUT-033, even if a value looks the same. Each value must be shown to come from P12-03's own record.
    9.4 Failure mode if the record does not contain the item:
    — Any of host, service, port, endpoint/route, ci_run_url, or deploy_proof source absent: FAIL-UNPINNED, naming the absent item (for example, FAIL-UNPINNED — deploy_proof source unpinned). Probe BLOCKED.
    — merged_commit_sha absent: FAIL-NO-COMMIT. Probe BLOCKED.
    — Original verification record itself cannot be located or identified as P12-03's own original verification record: BLOCKED — PIN RECORD NOT LOCATED. No FAIL token is recorded, because no probe was run.
    9.5 Retrieval note: P12-03 has the widest pin set in the register (seven items, including host, service, port, and deploy_proof source, none of which is stated in §10). All seven must be recovered before the probe is runnable; a partial set does not unblock a partial probe.
    
    10. P14-10
    
    10.1 Exact items to retrieve:
    (a) host;
    (b) service;
    (c) port;
    (d) endpoint/route;
    (e) merged_commit_sha;
    (f) ci_run_url;
    (g) deploy_proof source.
    10.2 Where the original verification record lives / how it is identified: pinned by its own original verification record. No host, service, port, record location, record identifier, date, or post number is stated in the governing register for P14-10. Record location: TO_BE_PINNED. Host, service, and port: TO_BE_PINNED, to be supplied only from P14-10's own original verification record. Identification is by task identifier P14-10 and by the record being P14-10's own original verification record, and by nothing else stated here.
    10.3 Quote verbatim vs cite by reference:
    — Quote verbatim, in full: host; service; port; endpoint/route; full merged_commit_sha; full ci_run_url; deploy_proof source (the source identifier or location exactly as recorded).
    — Cite by reference only: P14-10.
    — Do not borrow any of (a) to (g) from P12-03, STR-094, VYR-034, FRG-037, or FUT-033, even if a value looks the same. Each value must be shown to come from P14-10's own record. P12-03 and P14-10 are separate tasks with separate records, even though their pin lists are identical in form.
    10.4 Failure mode if the record does not contain the item:
    — Any of host, service, port, endpoint/route, ci_run_url, or deploy_proof source absent: FAIL-UNPINNED, naming the absent item (for example, FAIL-UNPINNED — deploy_proof source unpinned). Probe BLOCKED.
    — merged_commit_sha absent: FAIL-NO-COMMIT. Probe BLOCKED.
    — Original verification record itself cannot be located or identified as P14-10's own original verification record: BLOCKED — PIN RECORD NOT LOCATED. No FAIL token is recorded, because no probe was run.
    10.5 Retrieval note: as for P12-03, all seven items must be recovered before the probe is runnable; a partial set does not unblock a partial probe.
    
    11. RETRIEVAL ORDER ACROSS THE SIX TASKS — WHICH UNBLOCKS A RUNNABLE PROBE SOONEST
    
    11.1 Order is by identifiability of the original verification record and readiness of the gate decision, not by task number. A task whose record can be located from a stated identifier, and whose gate decision is already recorded, can be retrieved and made runnable sooner than a task whose record has no stated identifier or whose pin set is widest.
    11.2 Order:
    1. VYR-034 — first. Its record is the most precisely identified in the register (supervised-cycle watch, hub post 7075907547), its server and port are stated (VyralX-Server:8010), and its gate decision is recorded (Option A). Retrieval can start immediately from that identifier, and a successful retrieval unblocks the first runnable probe.
    2. FRG-037 — second. Its gate decision is recorded (probe now), its server and port are stated (Oracle Server 1:8006), and its record is identified by a date (production-verified 2026-11-28). Retrieval is next soonest, subject to finding, in that record, a behavioural endpoint beyond /health and /openapi.json; that search is the only step that makes it slower than VYR-034.
    3. STR-094 — third. Its server and port are stated (Stratex-Server:8003), but its record carries no date, post number, or other identifier in the register, so locating the record takes longer than for VYR-034 or FRG-037. Its ledger item must also be recovered in the exact form the record states (endpoint, query, or command).
    4. FUT-033 — fourth. Its server and port are stated (IntelX-Server:8004), but its record carries no date, post number, or other identifier in the register, and its merged_commit_sha is single-source (from the record only; IntelX-Server has NO git repo). Retrieval therefore cannot be cross-checked or completed from any other source, and a missing SHA ends in FAIL-NO-COMMIT with no fallback.
    5. P12-03 — fifth. Its pin set is the widest (seven items, including host, service, port, and deploy_proof source), and none of those values, and no record identifier, is stated in the register. Retrieval must locate its own record and recover all seven items before any probe is runnable.
    6. P14-10 — sixth. Same pin set and same lack of stated values or record identifier as P12-03, and it must be retrieved from its own record, not from P12-03's. It is placed after P12-03 only by task order; there is no stated basis in the register to prioritise P14-10 over P12-03, and no basis to run them in parallel from a shared record.
    11.3 A task later in this order is not deprioritised as unimportant. The order states only which retrieval is expected to unblock a runnable probe soonest. If retrieval for an earlier task returns BLOCKED — PIN RECORD NOT LOCATED, or any FAIL token in §5 to §10, work proceeds to the next task in the order; the blocked task is not retried by substituting a pin from another task or from a live service.
    11.4 No probe is runnable until its own pins are recovered and recorded verbatim as specified. A runnable probe is one whose endpoint/route (or ledger item, or behavioural endpoint), merged_commit_sha, and ci_run_url — and, for P12-03 and P14-10, host, service, port, and deploy_proof source — are all present, quoted verbatim, and sourced to that task's own original verification record.
    
    12. PIN-RECOVERY RECORD (TO BE COMPLETED PER TASK)
    
    For each task, record: task; record identifier as stated in this specification (or TO_BE_PINNED); each pin, quoted verbatim; source (original verification record); verbatim vs reference, per §5 to §10; outcome (PINS RECOVERED — PROBE RUNNABLE, or the applicable FAIL token, or BLOCKED — PIN RECORD NOT LOCATED, or CONFLICTED). Do not record a probe outcome in this record until the pins in it are complete.
    
    End of pin-recovery specification.
