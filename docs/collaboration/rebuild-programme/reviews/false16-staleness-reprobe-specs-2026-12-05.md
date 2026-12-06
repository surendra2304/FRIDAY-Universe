STALENESS RE-PROBE SPECIFICATIONS — FALSE-16 PRE-FLIGHT §2.3
    Locking V_BASE for the 6 production-verified tasks
    Date of specification: 2026-12-05
    
    1. PURPOSE AND SCOPE
    
    1.1. This specification defines the staleness re-probes for the 6 production-verified tasks of record. The 6 tasks are:
    
    - TASK-STR-094
    - TASK-VYR-034
    - TASK-FRG-037
    - TASK-FUT-033
    - TASK-P12-03
    - TASK-P14-10
    
    1.2. The production-verified count of record before the re-probes is 6. V_BASE is the count that remains after the re-probes. V_BASE is locked only when every one of the 6 tasks has a recorded PASS or FAIL under this specification. No task is counted in V_BASE on the basis of its original verification alone, and no task is counted on the basis of a health check alone.
    
    1.3. The FALSE-16 squad launches only after the re-probes complete, V_BASE is locked under this specification, and CHAT-1 posts the count-correction line. A re-probe that has not run, is blocked, or is awaiting a pinning or a decision does not lock V_BASE and does not authorise launch.
    
    1.4. This specification is governed by the FALSE-16 pre-flight pinning record filed 2026-12-05, Launch Checklist §2.1 and §2.2 closed, §2.3 open. Where that record and the coordinator supplement for the 6 tasks do not name a host, service, endpoint, probe route, commit, CI run or deployment value for a task, this specification marks that item TO_BE_PINNED and names what pins it. No host, endpoint, commit, CI run, deployment value or probe result is invented in this specification.
    
    2. COMMON RULES FOR ALL 6 RE-PROBES
    
    2.1. The original five-piece PASS standard. A PASS requires all five pieces, for the same task, linked to each other, and recorded at re-probe time:
    
    (a) merged_commit_sha — the SHA of the merged commit that carries the verified change;
    (b) ci_run_url — the URL of the CI run for that merged commit, showing a green / passing result;
    (c) deploy_proof — proof that the commit evidenced in (a) and (b) is the code actually deployed on the probed host at re-probe time;
    (d) live_behavioral_probe — a live probe of the production behaviour that was originally verified, executed against the live host and service at re-probe time, returning behavioural evidence, not merely a liveness response;
    (e) independent_verdict — an explicit PASS or FAIL verdict by a named second reviewer who is not the probe operator. The probe operator cannot self-verify.
    
    2.2. A health check alone never counts. A 200 response, a listening port, a process-alive result, a /health response, or an /openapi.json response, alone or together, is not a live_behavioral_probe, is not deploy_proof, and is not an independent_verdict. A re-probe whose only live evidence is a health check is a FAIL, under FAIL-HEALTH-ONLY.
    
    2.3. Evidence the probe must return, for every task. Each re-probe must return, in its recorded result:
    
    - the task ID;
    - the host and service probed, with port;
    - the exact endpoint, command class or ledger query executed, as specified in the per-task section below, or, where that is TO_BE_PINNED, the pinned value once pinned;
    - the date and time of the probe, in IST, and the probe operator's name;
    - the full probe output or ledger extract relied on, not a summary assertion that the probe passed;
    - the merged_commit_sha, ci_run_url and deploy_proof relied on, each with its source;
    - the name of the independent second reviewer and that reviewer's explicit verdict;
    - any caveat, defect or divergence observed, stated as observed, with the affected records identified.
    
    2.4. FAIL tokens — common. The following tokens apply to all 6 tasks. A re-probe that returns any one of them is a FAIL for that task. More than one token may apply; record all that apply.
    
    - FAIL-NO-COMMIT — merged_commit_sha is missing, is not a merged commit, or cannot be evidenced as specified for the task.
    - FAIL-NO-CI — ci_run_url is missing, does not resolve, does not correspond to the merged_commit_sha, or does not show a passing result.
    - FAIL-NO-DEPLOY — deploy_proof is missing, or the deployed code on the probed host does not match the merged_commit_sha.
    - FAIL-NO-LIVE — the live_behavioral_probe did not run, timed out, returned an error, or returned no behavioural evidence.
    - FAIL-HEALTH-ONLY — the only live evidence offered is a health check, a listening port, a process-alive result, a /health response, or an /openapi.json response.
    - FAIL-BEHAVIOUR-MISMATCH — the live behaviour returned by the probe does not match the behaviour originally verified for the task.
    - FAIL-NO-VERDICT — independent_verdict is missing, or the verdict was given by the probe operator, or by an unnamed reviewer.
    - FAIL-HOST-UNREACHABLE — the named host or service could not be reached at re-probe time and no live behavioural evidence was obtained.
    - FAIL-RECONCILIATION-MISMATCH — where the task requires reconciliation, the live record and the reference record do not reconcile, and the mismatch is not resolved by evidence.
    - FAIL-STALE-FORMAT — the behaviour originally verified no longer matches the current production format, and the probe was run against the originally verified behaviour.
    - FAIL-HUNG — the service is hung: process alive and port listening, but its endpoints return no usable response, and no live behavioural evidence was obtained.
    
    2.5. Outcome classes. There are three outcome classes, and they have different consequences:
    
    - PASS — all five pieces in §2.1 are present, linked and passing. The task remains counted.
    - FAIL — a FAIL token in §2.4, or a task-specific FAIL token in the per-task section, applies. The task is removed from the production-verified count.
    - NOT RUN / BLOCKED — the re-probe could not run because a TO_BE_PINNED item is unresolved, a required gate decision has not been recorded, or the host state requires a decision that has not been given. A NOT RUN / BLOCKED outcome is not a PASS and is not a FAIL. It does not reduce V_BASE, and it prevents V_BASE from being locked.
    
    2.6. Consequence arithmetic for V_BASE and the verified count. V_BASE is locked only after all 6 tasks are PASS or FAIL. Then:
    
    - V_BASE = 6 − (number of tasks with a FAIL outcome).
    - The verified count after the re-probes equals V_BASE.
    - 6 PASS, 0 FAIL: V_BASE = 6; verified count = 6.
    - 5 PASS, 1 FAIL: V_BASE = 5; verified count = 5.
    - 4 PASS, 2 FAIL: V_BASE = 4; verified count = 4.
    - And so on, one decrement per FAIL.
    - Any task with a NOT RUN / BLOCKED outcome: V_BASE is not locked, the verified count is not final, and the FALSE-16 squad does not launch, regardless of the other tasks' results.
    
    2.7. No partial PASS. A task with four of the five pieces is not a PASS. A task with a live behavioural probe but no independent_verdict is not a PASS. A task with a passing CI run but no deploy_proof is not a PASS.
    
    3. TASK-STR-094 — Stratex ledger reconciliation
    
    3.1. Identity and original verification. TASK-STR-094, Stratex ledger reconciliation. Production-verified 2026-11-27, 83 closes, RECONCILED.
    
    3.2. Exact live probe. Host: Stratex-Server, the sole Stratex authority. Service: Stratex daemon on port 8003. Probe class: query the live daemon's fill/close ledger on Stratex-Server port 8003 and reconcile the live ledger against the venue record. The specific ledger endpoint, query path or command for the fill/close ledger is TO_BE_PINNED — pinned by the original verification record for TASK-STR-094 (production-verified 2026-11-27, 83 closes, RECONCILED). Do not substitute another host, another port, or a different ledger.
    
    3.3. Evidence the probe must return. In addition to §2.3:
    
    - the live fill/close ledger extract from the Stratex daemon on Stratex-Server port 8003 at re-probe time;
    - the venue record against which the ledger was reconciled, identified by its source and as-of time;
    - the reconciliation result, close by close, showing whether the live ledger reconciles against the venue record;
    - every close booked with net_pnl 0.0000, listed separately and identified individually;
    - the daemon tracker total and the ledger sum, stated separately, with any divergence between them stated as observed and quantified as returned by the probe.
    
    3.4. Known-defect handling — zero-booking defect. The ledger carries a known zero-booking defect: several closes booked net_pnl 0.0000, and the daemon tracker diverges from the ledger sum. The re-probe must state how it treats that defect, in its recorded result, before the independent verdict is given. The treatment required by this specification is:
    
    - zero-booking closes (net_pnl 0.0000) are listed separately and are not counted as profit-bearing closes;
    - no profit figure is certified by the re-probe. The re-probe must not certify a profit figure for TASK-STR-094, and an independent verdict that certifies a profit figure is invalid;
    - the daemon tracker divergence from the ledger sum is reported as observed, not reconciled away by adjustment, and not omitted.
    
    3.5. PASS shape for TASK-STR-094. PASS requires all five pieces in §2.1, with:
    
    - merged_commit_sha: the merged commit for TASK-STR-094, as evidenced in the original verification record or as pinned by it;
    - ci_run_url: the CI run for that merged commit, passing;
    - deploy_proof: proof that that commit is the code deployed on Stratex-Server running the daemon on port 8003 at re-probe time;
    - live_behavioral_probe: the live fill/close ledger query on Stratex-Server port 8003, reconciled against the venue record, returning the evidence in §3.3, with the zero-booking defect treated as in §3.4;
    - independent_verdict: an explicit verdict by a named second reviewer, not the probe operator, reviewing all four preceding pieces and the reconciliation result, and not certifying a profit figure.
    
    3.6. FAIL tokens for TASK-STR-094. The common tokens in §2.4 apply, and in addition:
    
    - FAIL-ZERO-BOOKING-CERTIFIED — a profit figure was certified, or zero-booking closes were counted as profit-bearing closes.
    - FAIL-TRACKER-DIVERGENCE-UNREPORTED — the daemon tracker divergence from the ledger sum was not stated, or was adjusted away without evidence.
    - FAIL-LEDGER-UNPINNED — the specific ledger endpoint, query path or command was not pinned before the probe and the probe therefore cannot be shown to be the live fill/close ledger probe.
    
    3.7. Consequence for TASK-STR-094. PASS: TASK-STR-094 remains counted; it contributes 1 to V_BASE. FAIL: TASK-STR-094 is removed from the production-verified count; V_BASE is reduced by 1 from 6, so V_BASE = 5 if this is the only FAIL, and the verified count is likewise reduced by 1. NOT RUN / BLOCKED: V_BASE is not locked and the squad does not launch.
    
    3.8. TO_BE_PINNED for TASK-STR-094. The specific ledger endpoint, query path or command on Stratex-Server port 8003. Pinned by: the original verification record for TASK-STR-094. The merged_commit_sha and ci_run_url values are likewise to be taken from that original verification record, and are not stated in this specification.
    
    4. TASK-VYR-034 — VyralX
    
    4.1. Identity and original verification. TASK-VYR-034, VyralX. Production-verified under the coordinator's supervised-cycle watch, hub post 7075907547.
    
    4.2. Exact live probe. Host: VyralX-Server. Service: VyralX service on port 8010. Probe class: a live behavioural probe of the VyralX service on VyralX-Server port 8010. The specific endpoint, command class or probe route is TO_BE_PINNED — pinned by the original verification record for TASK-VYR-034 (supervised-cycle watch, hub post 7075907547). Do not substitute another host, another port, or a different service.
    
    4.3. Retired-format staleness caveat. The format that TASK-VYR-034 verified was retired by the owner's 2026-12-03 directive. VyralX now runs subtitle-only Shorts from already-edited clips with their own audio. The verified behaviour therefore no longer matches the current production format. This is a staleness caveat on the original verification itself, not a defect in the probe.
    
    4.4. Required gate decision — what the re-probe tests. Before the re-probe for TASK-VYR-034 runs, the gate must record, in writing, which of the following the re-probe tests:
    
    - Option A — the originally verified behaviour, as verified under the supervised-cycle watch; or
    - Option B — the current production format, subtitle-only Shorts from already-edited clips with their own audio.
    
    This choice is a decision the gate must make. It is not an assumption in this specification, and the probe operator must not assume it. A re-probe run without a recorded choice is NOT RUN.
    
    4.5. Evidence the probe must return. In addition to §2.3:
    
    - the gate's recorded choice under §4.4, with the date and the name of the person who made it;
    - the live behavioural probe output from the VyralX service on VyralX-Server port 8010 at re-probe time, showing the behaviour actually tested;
    - a statement, from the probe output, of whether the behaviour tested is the originally verified behaviour or the current subtitle-only Shorts format.
    
    4.6. PASS shape for TASK-VYR-034. PASS requires all five pieces in §2.1, with:
    
    - merged_commit_sha: the merged commit for TASK-VYR-034, as evidenced in the original verification record or as pinned by it;
    - ci_run_url: the CI run for that merged commit, passing;
    - deploy_proof: proof that that commit is the code deployed on VyralX-Server running the VyralX service on port 8010 at re-probe time;
    - live_behavioral_probe: the live behavioural probe on VyralX-Server port 8010, testing the behaviour the gate selected under §4.4, returning the evidence in §4.5;
    - independent_verdict: an explicit verdict by a named second reviewer, not the probe operator, reviewing all four preceding pieces and the gate's recorded choice.
    
    4.7. FAIL tokens for TASK-VYR-034. The common tokens in §2.4 apply, and in addition:
    
    - FAIL-STALE-FORMAT — the gate selected Option A, the originally verified behaviour, and that behaviour no longer matches current production, or the live probe does not return the originally verified behaviour.
    - FAIL-NO-GATE-DECISION — the re-probe was run, or a verdict was given, without a recorded gate choice under §4.4.
    - FAIL-FORMAT-UNSTATED — the probe output does not state whether it tested the originally verified behaviour or the current subtitle-only Shorts format.
    
    4.8. Consequence for TASK-VYR-034. PASS under Option A: TASK-VYR-034 remains counted; it contributes 1 to V_BASE. FAIL: TASK-VYR-034 is removed from the production-verified count; V_BASE becomes 5 if this is the only FAIL, and the verified count becomes 5. This is the retired-format consequence stated in the assignment: if the re-probe of TASK-VYR-034 fails, V_BASE becomes 5. If the gate selects Option B, the current format, a passing probe under Option B is a verification of the current format, not a staleness PASS of TASK-VYR-034 as originally verified; whether it retains TASK-VYR-034 in V_BASE must be decided and recorded by the gate at that point, and must not be assumed to retain V_BASE at 6. NOT RUN / BLOCKED, including no recorded gate choice: V_BASE is not locked and the squad does not launch.
    
    4.9. TO_BE_PINNED for TASK-VYR-034. The specific endpoint, command class or probe route on VyralX-Server port 8010. Pinned by: the original verification record for TASK-VYR-034 (supervised-cycle watch, hub post 7075907547). The gate choice under §4.4 is a decision to be recorded, not a value pinned by this specification. The merged_commit_sha and ci_run_url values are likewise to be taken from that original verification record, and are not stated in this specification.
    
    5. TASK-FRG-037 — Forge
    
    5.1. Identity and original verification. TASK-FRG-037, Forge. Production-verified 2026-11-28.
    
    5.2. Exact live probe. Host: Oracle Server 1. Service: Forge service on port 8006. Probe class: a live behavioural probe of the Forge service on Oracle Server 1 port 8006. The liveness endpoints named in the record are /health and /openapi.json on port 8006. The specific behavioural endpoint, command class or probe route for the Forge behaviour originally verified is TO_BE_PINNED — pinned by the original verification record for TASK-FRG-037 (production-verified 2026-11-28). Do not substitute another host, another port, or a different service.
    
    5.3. Current host state, recorded. Forge on Oracle Server 1 port 8006 is currently HUNG: the process is alive, the port is listening, and /health and /openapi.json return 0 bytes. The last known good /health 200 was at 00:26:52 IST on 2026-12-05. A restart is the owner's decision and has NOT been given. This specification does not authorise a restart, does not assume a restart will happen, and does not treat a restart as having happened.
    
    5.4. Required gate decision — wait or record FAIL. Before the re-probe for TASK-FRG-037 is closed, the gate must record, in writing, which of the following applies:
    
    - Option W — wait: the re-probe waits for the owner's restart decision. The outcome is BLOCKED until that decision is given and the service is probed live after it; or
    - Option F — record FAIL on the live leg: the re-probe is closed as a FAIL on the live leg, without waiting for a restart.
    
    This choice is a decision the gate must make. It is not an assumption in this specification. A re-probe that treats the hung service as live, or that records a PASS on health evidence alone, is invalid.
    
    5.5. Evidence the probe must return. In addition to §2.3:
    
    - the gate's recorded choice under §5.4, with the date and the name of the person who made it;
    - the live probe output from Forge on Oracle Server 1 port 8006 at re-probe time, including the /health and /openapi.json responses as returned, in bytes, and the behavioural probe output if any was obtained;
    - the last known good /health 200 at 00:26:52 IST on 2026-12-05, stated as a historical fact, not as current live evidence.
    
    5.6. PASS shape for TASK-FRG-037. PASS requires all five pieces in §2.1, with:
    
    - merged_commit_sha: the merged commit for TASK-FRG-037, as evidenced in the original verification record or as pinned by it;
    - ci_run_url: the CI run for that merged commit, passing;
    - deploy_proof: proof that that commit is the code deployed on Oracle Server 1 running the Forge service on port 8006 at re-probe time;
    - live_behavioral_probe: the live behavioural probe on Oracle Server 1 port 8006, returning behavioural evidence for the Forge behaviour originally verified. A /health response, an /openapi.json response, a listening port, or a process-alive result does not satisfy this piece;
    - independent_verdict: an explicit verdict by a named second reviewer, not the probe operator, reviewing all four preceding pieces and the gate's recorded choice.
    
    5.7. FAIL tokens for TASK-FRG-037. The common tokens in §2.4 apply, and in addition:
    
    - FAIL-HUNG — the Forge service on Oracle Server 1 port 8006 returned 0 bytes on /health and /openapi.json, or otherwise returned no live behavioural evidence, at re-probe time.
    - FAIL-HEALTH-ONLY — the only live evidence offered is /health, /openapi.json, a listening port, or a process-alive result, including the last known good /health 200 at 00:26:52 IST on 2026-12-05 offered as current evidence.
    - FAIL-RESTART-ASSUMED — a restart was assumed, recorded as having happened, or relied on, without the owner's decision having been given.
    
    5.8. Consequence for TASK-FRG-037. PASS: TASK-FRG-037 remains counted; it contributes 1 to V_BASE. This requires a live behavioural probe after the service is no longer hung; a PASS cannot be recorded while the service is hung. FAIL, under Option F in §5.4 or under FAIL-HUNG: TASK-FRG-037 is removed from the production-verified count; V_BASE is reduced by 1 from 6, so V_BASE = 5 if this is the only FAIL, and the verified count is likewise reduced by 1. Option W, wait: the outcome is BLOCKED, not a FAIL; V_BASE is not reduced by this task, but V_BASE is not locked, and the squad does not launch until the restart decision is given and the live re-probe is completed and recorded as PASS or FAIL.
    
    5.9. TO_BE_PINNED for TASK-FRG-037. The specific behavioural endpoint, command class or probe route on Oracle Server 1 port 8006, beyond /health and /openapi.json. Pinned by: the original verification record for TASK-FRG-037. The gate choice under §5.4 is a decision to be recorded, not a value pinned by this specification. The merged_commit_sha and ci_run_url values are likewise to be taken from that original verification record, and are not stated in this specification.
    
    6. TASK-FUT-033 — Futuris
    
    6.1. Identity and original verification. TASK-FUT-033, Futuris. Production-verified as part of the confirmed 6.
    
    6.2. Exact live probe. Host: IntelX-Server. Service: Futuris service on port 8004. Live process as recorded: venv312 uvicorn futuris.api.app:app, cwd /opt/friday_universe/Futuris. Probe class: a live behavioural probe of the Futuris service on IntelX-Server port 8004. The specific endpoint, command class or probe route is TO_BE_PINNED — pinned by the original verification record for TASK-FUT-033. Do not substitute another host, another port, or a different service.
    
    6.3. Evidence the probe must return. In addition to §2.3:
    
    - the live behavioural probe output from the Futuris service on IntelX-Server port 8004 at re-probe time, showing the Futuris behaviour originally verified;
    - the live process identification as returned at re-probe time, against the recorded process venv312 uvicorn futuris.api.app:app, cwd /opt/friday_universe/Futuris.
    
    6.4. No-git caveat — merged_commit_sha. IntelX-Server has NO git repository and no HEAD. This was established by the retrieval pass, Item 9. The merged_commit_sha piece for TASK-FUT-033 therefore cannot be re-derived from the host, and must not be sought by running a git command on IntelX-Server expecting a HEAD. The merged_commit_sha piece must be evidenced from the original verification record for TASK-FUT-033. If that original verification record supplies a merged commit SHA, record it with that record as its source. If that original verification record does not supply a merged commit SHA, the merged_commit_sha piece is missing: mark it TO_BE_PINNED — pinned by the original verification record — and the re-probe cannot PASS until that piece is supplied from that record or from another named source recorded by the gate. Do not invent a SHA, and do not derive one from the host.
    
    6.5. PASS shape for TASK-FUT-033. PASS requires all five pieces in §2.1, with:
    
    - merged_commit_sha: as in §6.4, evidenced from the original verification record, not from a git repository on IntelX-Server;
    - ci_run_url: the CI run for that merged commit, passing;
    - deploy_proof: proof that that commit is the code deployed on IntelX-Server running the Futuris service on port 8004 at re-probe time, evidenced otherwise than by a git HEAD on that host;
    - live_behavioral_probe: the live behavioural probe on IntelX-Server port 8004, returning the evidence in §6.3;
    - independent_verdict: an explicit verdict by a named second reviewer, not the probe operator, reviewing all four preceding pieces.
    
    6.6. FAIL tokens for TASK-FUT-033. The common tokens in §2.4 apply, and in addition:
    
    - FAIL-NO-COMMIT — the merged_commit_sha piece is missing because the original verification record does not supply it and no other named source supplies it.
    - FAIL-GIT-ON-HOST — a commit SHA was asserted from a git command run on IntelX-Server, where no git repository and no HEAD exist.
    
    6.7. Consequence for TASK-FUT-033. PASS: TASK-FUT-033 remains counted; it contributes 1 to V_BASE. FAIL: TASK-FUT-033 is removed from the production-verified count; V_BASE is reduced by 1 from 6, so V_BASE = 5 if this is the only FAIL, and the verified count is likewise reduced by 1. NOT RUN / BLOCKED, including a merged_commit_sha piece that remains TO_BE_PINNED: V_BASE is not locked and the squad does not launch.
    
    6.8. TO_BE_PINNED for TASK-FUT-033. The specific endpoint, command class or probe route on IntelX-Server port 8004. Pinned by: the original verification record for TASK-FUT-033. The merged_commit_sha value. Pinned by: the original verification record for TASK-FUT-033, as in §6.4. The ci_run_url value is likewise to be taken from that original verification record, and is not stated in this specification.
    
    7. TASK-P12-03
    
    7.1. Identity and original verification. TASK-P12-03. One of the two FRESH members of the 6. Production-verified, recent.
    
    7.2. Exact live probe. Host: TO_BE_PINNED. Service: TO_BE_PINNED. Endpoint, command class or probe route: TO_BE_PINNED. Pinned by: the original verification record for TASK-P12-03. The coordinator's filed record available to this specification does not pin the host, service or probe route for TASK-P12-03. Do not invent a host, service, port, endpoint or probe route for this task.
    
    7.3. Evidence the probe must return. Once the items in §7.2 are pinned, the probe must return the evidence in §2.3, together with the live behavioural evidence for the behaviour originally verified for TASK-P12-03, as specified in its original verification record. Until the items in §7.2 are pinned, no probe evidence can be specified further, and none is specified in this specification.
    
    7.4. PASS shape for TASK-P12-03. PASS requires all five pieces in §2.1, with each piece evidenced for TASK-P12-03 on its pinned host and service, once pinned:
    
    - merged_commit_sha: the merged commit for TASK-P12-03, from its original verification record;
    - ci_run_url: the CI run for that merged commit, passing;
    - deploy_proof: proof that that commit is the code deployed on the pinned host at re-probe time;
    - live_behavioral_probe: a live behavioural probe on the pinned host and service, returning behavioural evidence for the behaviour originally verified. A health check alone never counts;
    - independent_verdict: an explicit verdict by a named second reviewer, not the probe operator, reviewing all four preceding pieces.
    
    7.5. FAIL tokens for TASK-P12-03. The common tokens in §2.4 apply. In addition:
    
    - FAIL-UNPINNED — the re-probe was run, or a PASS was claimed, while the host, service or probe route remained TO_BE_PINNED.
    
    7.6. Consequence for TASK-P12-03. PASS, after pinning and a completed probe: TASK-P12-03 remains counted; it contributes 1 to V_BASE. FAIL, after pinning and a completed probe: TASK-P12-03 is removed from the production-verified count; V_BASE is reduced by 1 from 6, so V_BASE = 5 if this is the only FAIL, and the verified count is likewise reduced by 1. NOT RUN / BLOCKED, while host, service or probe route remain TO_BE_PINNED: the re-probe cannot run, cannot PASS, V_BASE is not locked, and the squad does not launch.
    
    7.7. TO_BE_PINNED for TASK-P12-03. Host; service; port; endpoint, command class or probe route; merged_commit_sha; ci_run_url; deploy_proof source. Each pinned by: the original verification record for TASK-P12-03.
    
    8. TASK-P14-10
    
    8.1. Identity and original verification. TASK-P14-10. The other FRESH member of the 6. Production-verified, recent.
    
    8.2. Exact live probe. Host: TO_BE_PINNED. Service: TO_BE_PINNED. Endpoint, command class or probe route: TO_BE_PINNED. Pinned by: the original verification record for TASK-P14-10. The coordinator's filed record available to this specification does not pin the host, service or probe route for TASK-P14-10. Do not invent a host, service, port, endpoint or probe route for this task.
    
    8.3. Evidence the probe must return. Once the items in §8.2 are pinned, the probe must return the evidence in §2.3, together with the live behavioural evidence for the behaviour originally verified for TASK-P14-10, as specified in its original verification record. Until the items in §8.2 are pinned, no probe evidence can be specified further, and none is specified in this specification.
    
    8.4. PASS shape for TASK-P14-10. PASS requires all five pieces in §2.1, with each piece evidenced for TASK-P14-10 on its pinned host and service, once pinned:
    
    - merged_commit_sha: the merged commit for TASK-P14-10, from its original verification record;
    - ci_run_url: the CI run for that merged commit, passing;
    - deploy_proof: proof that that commit is the code deployed on the pinned host at re-probe time;
    - live_behavioral_probe: a live behavioural probe on the pinned host and service, returning behavioural evidence for the behaviour originally verified. A health check alone never counts;
    - independent_verdict: an explicit verdict by a named second reviewer, not the probe operator, reviewing all four preceding pieces.
    
    8.5. FAIL tokens for TASK-P14-10. The common tokens in §2.4 apply. In addition:
    
    - FAIL-UNPINNED — the re-probe was run, or a PASS was claimed, while the host, service or probe route remained TO_BE_PINNED.
    
    8.6. Consequence for TASK-P14-10. PASS, after pinning and a completed probe: TASK-P14-10 remains counted; it contributes 1 to V_BASE. FAIL, after pinning and a completed probe: TASK-P14-10 is removed from the production-verified count; V_BASE is reduced by 1 from 6, so V_BASE = 5 if this is the only FAIL, and the verified count is likewise reduced by 1. NOT RUN / BLOCKED, while host, service or probe route remain TO_BE_PINNED: the re-probe cannot run, cannot PASS, V_BASE is not locked, and the squad does not launch.
    
    8.7. TO_BE_PINNED for TASK-P14-10. Host; service; port; endpoint, command class or probe route; merged_commit_sha; ci_run_url; deploy_proof source. Each pinned by: the original verification record for TASK-P14-10.
    
    9. LOCKING V_BASE AND LAUNCH
    
    9.1. Recording. Each of the 6 re-probes must be recorded with its task ID, its outcome class (PASS, FAIL with all applicable FAIL tokens, or NOT RUN / BLOCKED with the reason), its five pieces or the missing pieces, its evidence, its probe operator, and its named independent second reviewer.
    
    9.2. Locking. V_BASE is locked when, and only when, all 6 tasks have a recorded PASS or FAIL under this specification, with no NOT RUN / BLOCKED outcome remaining, no TO_BE_PINNED item remaining that is required for a PASS or FAIL, and no unrecorded gate decision remaining under §4.4 or §5.4.
    
    9.3. Count-correction. After V_BASE is locked, CHAT-1 posts the count-correction line stating V_BASE and the verified count. The FALSE-16 squad launches only after that line is posted.
    
    9.4. V_BASE table. The locked value follows §2.6 in every case:
    
    - 6 PASS, 0 FAIL — V_BASE = 6, verified count = 6.
    - 5 PASS, 1 FAIL — V_BASE = 5, verified count = 5. This includes the case where the single FAIL is TASK-VYR-034, under its retired-format caveat.
    - 4 PASS, 2 FAIL — V_BASE = 4, verified count = 4.
    - 3 PASS, 3 FAIL — V_BASE = 3, verified count = 3.
    - 2 PASS, 4 FAIL — V_BASE = 2, verified count = 2.
    - 1 PASS, 5 FAIL — V_BASE = 1, verified count = 1.
    - 0 PASS, 6 FAIL — V_BASE = 0, verified count = 0.
    - Any NOT RUN / BLOCKED — V_BASE is not locked, verified count is not final, squad does not launch.
    
    9.5. What a FAIL does not do. A FAIL for one task does not change the PASS or FAIL outcome of any other task, and does not authorise the squad to launch on a reduced V_BASE before V_BASE is locked and the count-correction line is posted. A FAIL does not certify the failed task's behaviour, and a PASS does not certify any behaviour beyond the five pieces recorded for that task at re-probe time.
    
    10. TO_BE_PINNED REGISTER — COMPLETE
    
    10.1. TASK-STR-094: specific ledger endpoint, query path or command on Stratex-Server port 8003; merged_commit_sha and ci_run_url values. Pinned by the original verification record for TASK-STR-094.
    
    10.2. TASK-VYR-034: specific endpoint, command class or probe route on VyralX-Server port 8010; merged_commit_sha and ci_run_url values; and the gate decision under §4.4. Pinned by the original verification record for TASK-VYR-034, except the gate decision, which is to be recorded by the gate.
    
    10.3. TASK-FRG-037: specific behavioural endpoint, command class or probe route on Oracle Server 1 port 8006, beyond /health and /openapi.json; merged_commit_sha and ci_run_url values; and the gate decision under §5.4. Pinned by the original verification record for TASK-FRG-037, except the gate decision, which is to be recorded by the gate.
    
    10.4. TASK-FUT-033: specific endpoint, command class or probe route on IntelX-Server port 8004; merged_commit_sha value, as in §6.4; ci_run_url value. Pinned by the original verification record for TASK-FUT-033.
    
    10.5. TASK-P12-03: host, service, port, endpoint, command class or probe route, merged_commit_sha, ci_run_url, deploy_proof source. Pinned by the original verification record for TASK-P12-03.
    
    10.6. TASK-P14-10: host, service, port, endpoint, command class or probe route, merged_commit_sha, ci_run_url, deploy_proof source. Pinned by the original verification record for TASK-P14-10.
    
    10.7. No item in this register is to be filled by invention. Until an item is pinned by the source named for it, the affected re-probe is NOT RUN / BLOCKED, and V_BASE is not locked.
