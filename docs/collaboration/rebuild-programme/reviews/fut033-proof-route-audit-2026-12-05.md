G4 FUT-033 PROOF-ROUTE AUDIT
    Lane: Gemini G4 — Proof-Route Audit
    Job: NEW JOB — G4 FUT-033 PROOF-ROUTE AUDIT
    From: Muse (Head Manager), 2026-12-05
    Task: TASK-FUT-033
    Subject: IntelX-Server, Futuris, port 8004
    Date of audit: 2026-12-05
    Basis: G1's FALSE-16 desk review, which ruled TASK-FUT-033 NOT RUN / BLOCKED and prescribed probe steps (1) to (7); the FAIL tokens FAIL-NO-COMMIT and FAIL-GIT-ON-HOST; and the known live facts supplied with this job.
    
    Scope and limits of this audit
    This is an audit of the proof route itself, not a re-execution of TASK-FUT-033. This audit did not execute the live probe, did not contact IntelX-Server port 8004, did not run any git command on the host, did not attempt any Google sign-in, did not invent a commit SHA, a ci_run_url, a deploy_proof value, an endpoint, or a behavioural result, and did not inspect the original verification record for FUT-033, which was not supplied to this lane. Every ruling below is therefore conditional on what that record does or does not contain, and is stated in a form that can be applied directly when the record is opened. Where the record is silent, the ruling is that the route stops; it is not that a value may be supplied from another source.
    
    The prescribed route, as supplied, is:
    (1) Pin the endpoint/route on IntelX-Server port 8004 from FUT-033's original verification record.
    (2) Evidence merged_commit_sha FROM THAT RECORD ONLY. IntelX-Server has NO git repository and no HEAD, so the commit cannot be re-derived from the host and no git command may be run on the host expecting a HEAD. If the record does not supply a SHA, the piece stays TO_BE_PINNED and the task cannot PASS.
    (3) Record the passing ci_run_url for that commit.
    (4) Record deploy_proof that that commit is the deployed code on IntelX-Server, evidenced otherwise than by a git HEAD, although the specification names NO alternative deploy_proof method.
    (5) Execute the live behavioural probe on port 8004 showing the originally verified Futuris behaviour, recording the live process identification — recorded process: venv312 uvicorn futuris.api.app:app, cwd /opt/friday_universe/Futuris. Process identification alone is not a behavioural probe.
    (6) Capture the evidence set.
    (7) Obtain an independent verdict from a named second reviewer, not the probe operator.
    
    Known live facts supplied: Futuris on IntelX-Server:8004 has returned /health 503 persistently while its process (PID 304513, up since 2026-12-03) is alive. The 503 is a health-endpoint state, not a dead process.
    
    Executive verdict
    As written, the route is NOT executable in order to a PASS. It is executable in order only as a diagnostic that will stop, correctly, at a blocked step and produce a NOT RUN / BLOCKED record. Three inputs that later steps depend on are produced by no step in the route: (a) a full merged_commit_sha, (b) a method for locating the passing CI run for that commit, and (c) a deploy_proof method and acceptance criterion. Step (5), the behavioural probe, can be executed as an observation in isolation, but its result cannot be attributed to any commit, and cannot support a PASS, until (a) to (c) are supplied. Step (7) cannot cure any of those gaps. No step may be skipped, reordered to hide a gap, or completed by inventing a value at runtime. The route must be amended before it can be a PASS-capable proof route. The required amendments are set out in Section 6.
    
    1. Is the route executable in order once the endpoint is pinned? Which steps depend on inputs no step produces?
    
    No. Pinning the endpoint does not unblock the route. Step (1) produces only the endpoint/route, and only if the original verification record states it exactly. It does not produce a SHA, a CI-run locator, a deploy_proof method, or a behavioural oracle. Each later step must therefore be judged against the inputs it needs, not against the fact that step (1) succeeded.
    
    Dependency map:
    
    Step (1) — Pin endpoint/route. Input needed: the original verification record, stating the endpoint/route exactly. Produced by: the record, not by any step. Executable if, and only if, the record states the endpoint. If the record does not state it, step (1) itself is TO_BE_PINNED and the route stops here; no endpoint may be guessed from a live port scan, from /health, or from the process command line.
    
    Step (2) — merged_commit_sha from the record only. Input needed: a full SHA stated in the record. Produced by: no step. Step (1) does not produce it. The host cannot produce it, because IntelX-Server has no git repository and no HEAD, and no git command may be run on the host expecting a HEAD. There is no prescribed remote lookup, CI lookup, or expansion step that produces it. If the record does not contain a full SHA, step (2) is not executable to a value. See Section 3 for the exact recording.
    
    Step (3) — Passing ci_run_url for that commit. Inputs needed: (i) the full SHA from step (2); (ii) a named CI system and a prescribed method for finding the run for that exact SHA, and for confirming that the run passed for that SHA. Produced by: no step. Step (2) produces only the SHA, if it produces anything. The route names no CI provider, no repository, no run-search method, and no rule for what counts as "passing" — for example, whether the whole run, or only a named job, must have passed, and whether the run must show the full SHA. If step (2) is TO_BE_PINNED, step (3) cannot be executed at all: a CI run found by date, by title, by branch, or by an abbreviated SHA cannot be recorded as the run "for that commit", because there is no pinned commit to match it against. If step (2) succeeds, step (3) is still underspecified until the CI locator method is prescribed.
    
    Step (4) — deploy_proof that that commit is the deployed code. Inputs needed: (i) the full SHA from step (2); (ii) a prescribed deploy_proof method and acceptance criterion. Produced by: no step. The specification expressly names no alternative to a git HEAD, and step (1) to (3) do not supply one. This is the route's central gap. An operator who reaches step (4) has nothing to execute except an invented method, and inventing a method at runtime is not execution of the route. Step (4) is therefore not executable as written. See Section 2 for what could count, and what the route must prescribe.
    
    Step (5) — Live behavioural probe. Inputs needed: (i) the pinned endpoint from step (1); (ii) the originally verified behaviour stated as an exact oracle in the record — the exact request, including method, path, headers, and payload where relevant, and the exact expected response, including status, body or schema, and any tolerances. Produced by: no step, except insofar as the record supplies the oracle. If the record supplies the endpoint but not an exact oracle, step (5) is not executable as a proof probe; an operator may observe the endpoint, but may not judge the observation against an unstated expectation. If the oracle is supplied, step (5) is executable as an observation independently of steps (2) to (4). That independence is limited: a passing probe proves only that the code currently deployed on port 8004 behaved that way at that time. It does not prove that the code is the pinned commit, and it does not cure a missing SHA, CI run, or deploy_proof. The probe must therefore be recorded under a separate verdict from the commit-specific verdict. See Section 4.
    
    Step (6) — Capture the evidence set. Input needed: the completed outputs of steps (1) to (5), plus a prescribed evidence template. Produced by: no step. No template is prescribed. Step (6) can be executed as a capture of whatever exists, including gaps, but it cannot manufacture missing evidence, and it cannot be recorded as complete while any of steps (2) to (4) is TO_BE_PINNED. An incomplete evidence set must be recorded as incomplete, with each gap named.
    
    Step (7) — Independent verdict from a named second reviewer, not the probe operator. Inputs needed: (i) the evidence set from step (6); (ii) a named reviewer who is not the probe operator. Produced by: no step. No reviewer is named in the route, so the reviewer must be named before execution, not chosen after the result is known. Step (7) is executable as a review of an incomplete set, and its verdict in that case is NOT RUN / BLOCKED, not PASS. A second reviewer cannot supply a missing SHA, a missing CI run, or a missing deploy_proof method, and cannot convert TO_BE_PINNED into a pass by judgement. The reviewer's independence is a condition of the verdict's validity, not a substitute for evidence.
    
    Conclusion on Question (1): the route is a sequence of attempts that will halt at the first unproduced input. In the case supplied by G1 — no SHA in the record — it halts at step (2), and steps (3) and (4) are not reached as proof steps. Step (5) may still be run as a live observation, and steps (6) and (7) may still be run as a record and a review of the blocked state, but none of those steps makes the route executable to a PASS.
    
    2. The deploy_proof problem: with no git repo on the host and no alternative method named, what COULD count as deploy_proof?
    
    Nothing that is merely on the host, merely about the process, or merely about a version string can count on its own. Deploy_proof must establish identity between two things: the code at the pinned commit, and the code actually loaded or present on IntelX-Server for the service on port 8004. A method counts only if it compares an authoritative, commit-bound representation of the first with a measured representation of the second, through a verifiable chain. A method that measures only one side, or that asserts identity without comparison, does not count.
    
    Candidate methods, ruled on:
    
    (a) Deployed-file hashes against the record or against a CI artefact — SOUND, subject to conditions, and the only primary method this audit recommends. Method: obtain from the CI run recorded in step (3) — or, if the route is amended to allow it, from the authoritative remote repository archive for the pinned commit — a manifest listing the tracked source files and their SHA-256 hashes, or an archive whose hash is recorded in that CI run; on the host, compute SHA-256 over the same files in the deployed tree, using a recorded file list, a recorded command, and a recorded time; compare the two lists exactly. Sound only if: the expected hashes come from a source independent of the host and bound to the pinned full SHA; the file list is the same on both sides; generated files, caches such as __pycache__, compiled .pyc files, logs, and local configuration that is not part of the commit are excluded by a prescribed rule, and any exclusion is recorded; and the comparison is exact, with every mismatch listed. Hashing the host files alone, with no expected hashes to compare against, proves nothing: it measures the host, it does not identify the commit. A manifest that is itself only on the host is self-asserting and does not count.
    
    (b) Service start records — NOT SOUND as deploy_proof on their own. This covers systemd or supervisor records, journal entries, uvicorn start logs, process start time, PID, command line, and working directory. These records show that a process was started, when, from where, and with which module. They do not show which commit's files were read at start, whether files were changed after start, or whether the files on disk now are the files that were loaded. The recorded facts — PID 304513, up since 2026-12-03, venv312 uvicorn futuris.api.app:app, cwd /opt/friday_universe/Futuris — are consistent with many different commits. A start record is admissible only as corroboration: it may show continuity of the process that was probed, and it may link a deployment event to a process start, but it cannot be the proof of deployed code. Exception, narrow: a start or deployment record that itself embeds a verifiable artefact digest, and where that digest is independently matched to the CI artefact for the pinned commit, is not a bare start record; the proof in that case is the artefact-digest match, and the start record is only the link to the running process. The digest match must still be recorded.
    
    (c) Package and version artefacts — CONDITIONALLY SOUND, and only as part of a verifiable chain. This covers a version file, a build stamp, a wheel or sdist, a container image digest, a deployment manifest, a release tag, a __version__ value, and a build-time file that records a commit SHA. A bare version string, a release tag, or a human-readable build stamp is NOT SOUND: it can be edited, it is not necessarily unique to a commit, and it is not a measurement of the deployed files. A build-time SHA file on the host alone is also NOT SOUND on its own, for the same reason as (a): it asserts a SHA, it does not prove it. Such an artefact counts only if: it was produced by the CI run for the pinned commit; its digest or its recorded SHA is stated in that CI run; the same artefact, by digest, is present on the host; and the host digest is measured and compared, not merely read from a label. In that case the artefact is a link in the chain in (a), not a replacement for it. Where the artefact is a container image or a packaged archive, the prescribed comparison is of the image or archive digest and, where the route requires it, of the file hashes inside it.
    
    (d) Deployment pipeline or CI deployment log showing a deploy to IntelX-Server:8004 — CONDITIONALLY SOUND as a link, NOT SOUND alone. A log that a deployment ran, at a time, for a commit, is evidence that a deployment was attempted or reported. It does not prove that the files now on the host are those files, that the deploy succeeded on this host, or that the running process loaded them. It counts only when combined with (a): the log identifies the artefact and the target, and the host file-hash comparison confirms the artefact is the code present. The log alone must be recorded as deployment history, not as deploy_proof.
    
    (e) File modification times, directory listings, and file presence — NOT SOUND. Times can be set, listings show presence not content, and presence of a file named for a feature does not show that its content is the committed content.
    
    (f) Live behaviour matching the expected behaviour — NOT SOUND as deploy_proof. Correct behaviour corroborates that the deployed code behaves as verified, but the same behaviour can be produced by other commits, by an earlier or later version, or by different code that happens to satisfy the probe. Behaviour is the subject of step (5), not a substitute for step (4). It must never be recorded under deploy_proof.
    
    (g) Process identification — NOT SOUND as deploy_proof. See Section 5. PID, command line, interpreter path, module name, and cwd identify a running process, not a commit.
    
    What the route must prescribe
    The route must prescribe, before execution, a single primary method, and must not leave the operator to choose among the candidates above at runtime. This audit prescribes the following method for adoption by the task owner; it is a prescription of a method, not a value, and no value is invented here:
    
    (i) Primary proof is (a): SHA-256 file-hash comparison of the deployed tracked source files against the authoritative manifest for the pinned full commit, obtained from the passing CI run in step (3) or from the authoritative remote archive for that commit, as the amended route specifies.
    (ii) The amended route must state: the exact deployed root to be hashed; the exact file list or the exact rule for deriving it from the manifest; the files to be excluded and why; the hash algorithm, SHA-256; the command or tool to be used on the host; and that the comparison is exact, with zero unexplained mismatches required for deploy_proof to pass.
    (iii) Corroboration, required but not sufficient: the deployment or start record linking the artefact or deployment event to the running process on port 8004, including the process identification at the time of the probe, must be recorded alongside the hash comparison, and must be labelled corroboration.
    (iv) Acceptance criterion: deploy_proof PASSES only on an exact hash match for every file in the prescribed list, with both the expected and the measured lists preserved in the evidence set. Any mismatch, any missing expected file, any file that cannot be hashed, or any missing manifest is a deploy_proof FAIL or TO_BE_PINNED as follows: missing manifest or missing expected hashes — TO_BE_PINNED, NOT RUN / BLOCKED; measured mismatch against a complete manifest — deploy_proof FAIL, and the task does not PASS.
    (v) If no CI artefact or manifest exists for the pinned commit, the route must stop at step (4) as TO_BE_PINNED / NOT RUN / BLOCKED. It must not fall back to a weaker candidate — a version string, a start time, or process identification — and call that deploy_proof.
    
    3. The SHA problem: if the original verification record states the SHA only in abbreviated form, or not at all, what exactly is recorded and under which token?
    
    Record exactly what the record says, in a separate field from the pinned SHA, and do not expand, pad, guess, or derive a full SHA.
    
    Case A — The record states no SHA at all.
    Record:
    merged_commit_sha: TO_BE_PINNED
    sha_as_recorded: [none stated in the original verification record]
    ci_run_url: TO_BE_PINNED
    deploy_proof: TO_BE_PINNED
    Token: FAIL-NO-COMMIT.
    Status: NOT RUN / BLOCKED, as ruled by G1. The task cannot PASS. This token is a provenance and blocking token, not a behavioural FAIL. It means: no commit is pinned, so no commit-specific claim can be tested, and no CI run or deploy_proof can be attributed to a commit. Do not record a SHA from memory, from a branch name, from a date, from a CI run found by other means, or from any git command on the host. Do not run a git command on the host to fill the gap; if any git command is run on the host expecting a HEAD, that is a separate route violation, recorded under FAIL-GIT-ON-HOST, and its output must not be used.
    
    Case B — The record states the SHA only in abbreviated form, for example 7, 8, or 12 hexadecimal characters.
    Record:
    merged_commit_sha: TO_BE_PINNED
    sha_as_recorded: [the abbreviated string exactly as stated, verbatim, with its length in characters and the place in the record where it appears]
    ci_run_url: TO_BE_PINNED
    deploy_proof: TO_BE_PINNED
    Token: FAIL-NO-COMMIT.
    Status: NOT RUN / BLOCKED. The task cannot PASS.
    An abbreviated SHA is not a pinned full merged_commit_sha. It is ambiguous for the purposes of this route: it does not uniquely identify a commit for CI-run matching or for file-hash comparison under the route as written, and the route prescribes no method for expanding it. The abbreviated string must be preserved verbatim as evidence of what the record did say, but it must not be recorded in the merged_commit_sha field, must not be treated as if it were a 40-character SHA, must not be padded, and must not be expanded by a remote lookup unless and until the route is amended to prescribe that lookup, including a uniqueness check and a rule for recording the full SHA as derived by that amended method rather than as stated in the record. Until such an amendment, the correct recording is TO_BE_PINNED under FAIL-NO-COMMIT, exactly as in Case A, with the abbreviated string preserved alongside it. The fact that an abbreviated SHA is present does not change the token: the token records that no full commit is pinned.
    
    Case C — The record states a full 40-character hexadecimal SHA, labelled as the merged commit.
    Record:
    merged_commit_sha: [the full string exactly as stated, verbatim]
    sha_as_recorded: [same string, with its source in the record cited by section and date where available]
    Token: none. Proceed to steps (3) and (4) on that SHA, subject to the CI-locator and deploy_proof amendments in Sections 1 and 2.
    If the record states a full SHA but does not label it as the merged commit, or states more than one SHA without identifying which is the merged commit, record each string verbatim with its label and context, record merged_commit_sha as TO_BE_PINNED, and use FAIL-NO-COMMIT until the ambiguity is resolved by the task owner from the record, not by operator choice.
    
    Token discipline
    FAIL-NO-COMMIT is the token for a missing or abbreviated SHA, that is, for no full commit being pinned. FAIL-GIT-ON-HOST is a different token, for a different event: any attempt to run git on the host expecting a HEAD, or to re-derive the commit from the host. The two tokens must not be confused, and neither token is a behavioural token. A behavioural probe result must never be recorded under either token. See Section 4.
    
    4. The 503 problem: the behavioural probe targets the originally verified behaviour while /health returns 503.
    
    First, fix the terms. /health is a health endpoint. Its 503 is a health-endpoint state. It is not, on its own, a behavioural result, a deploy_proof result, or a verdict on the originally verified behaviour. The known facts — persistent /health 503, process PID 304513 alive, up since 2026-12-03 — establish only that the process is alive and that /health is returning 503. They do not establish that any other endpoint will pass or fail. A health check alone never counts in either direction: a /health 200 would not prove the verified behaviour, and a /health 503 does not prove the verified behaviour has failed. The behavioural probe must be executed against the pinned behavioural endpoint, with the exact oracle from the record, and judged only on the response to that probe.
    
    Decision rules, to be applied exactly as written:
    
    Rule 1 — Behavioural endpoint answers correctly while /health returns 503.
    Record two separate lines, and do not merge them:
    Live behavioural probe: PASS — for the pinned endpoint and the exact oracle, at the recorded time, with the request and the full response preserved.
    Health endpoint: /health 503 — observed at the recorded time, preserved as a separate observation.
    Overall task: still NOT PASS unless steps (2) to (4) have also passed. A behavioural PASS does not cure a missing SHA, a missing CI run, or a missing deploy_proof, and it does not prove that the deployed code is the pinned commit. The /health 503 must not be suppressed, and must not be recorded as a PASS. It must be recorded as a separate defect or incident for follow-up, with its own status. If, and only if, steps (2) to (4) have passed and the originally verified behaviour did not include /health, then the task may PASS for the behaviour it verified, with the /health 503 disclosed as a separate, unresolved health defect. If /health was part of the originally verified behaviour, then Rule 4 applies instead.
    
    Rule 2 — Behavioural endpoint also fails, on a validly executed probe.
    This is a FAIL of the live behavioural probe, not a NOT RUN, provided that: the endpoint was pinned in step (1); the request was formed exactly as the oracle requires; the service on port 8004 was reached; and the response was a wrong status, a wrong body or schema, an error status from the behavioural endpoint itself including a 503 from that endpoint, or no correct response within the prescribed timeout. Record:
    Live behavioural probe: FAIL — with the request, the response or timeout, the expected response, and the time preserved.
    Token: none of the prescribed FAIL tokens applies. Do NOT record this as FAIL-NO-COMMIT, which is a missing-SHA token, and do NOT record it as FAIL-GIT-ON-HOST, which is a host-git token. The prescribed token set contains no behavioural FAIL token. Record it in plain words as "FAIL — live behavioural probe", and note the absence of a prescribed behavioural token as a gap in the route to be closed by the task owner.
    Overall task: NOT PASS. The commit-specific claim remains NOT RUN / BLOCKED if the SHA or deploy_proof is unpinned, but that does not downgrade the live probe FAIL to NOT RUN. Two verdicts must be kept side by side: (i) commit-specific verification: NOT RUN / BLOCKED, for lack of a pinned commit or deploy_proof; (ii) live service as found on port 8004: FAIL for the probed behaviour. Hiding the live FAIL behind the blocked commit claim would misrepresent the evidence. Conversely, the live FAIL must not be presented as proof that the pinned commit failed, because the deployed code has not been proved to be that commit.
    
    Rule 3 — Behavioural endpoint is not probed, or cannot validly be probed, and only /health 503 is known.
    Record: NOT RUN / BLOCKED, with the cause stated. This covers: endpoint not pinned; oracle missing; request cannot be formed; service unreachable in a way that prevents a probe, such as connection refused, no route, or DNS failure, where no request reached the endpoint; or the probe was not attempted. Do NOT record a behavioural FAIL from /health 503 alone. Do NOT infer that the behavioural endpoint would have failed, and do NOT infer that it would have passed. A timeout or a 5xx response from the behavioural endpoint itself, after a well-formed request reached a listening service, is Rule 2, not Rule 3. A failure to reach the service at all is Rule 3, and the cause must be named so that it can be distinguished from a behavioural failure.
    
    Rule 4 — The pinned behavioural endpoint IS /health, or /health is part of the originally verified behaviour.
    Then the 503 is not a separate health observation. It is the behavioural result. Record: Live behavioural probe: FAIL — /health returned 503 against an expected 200, or against the exact expected response in the record, at the recorded time. This is the one case in which /health counts, and it counts because it is the probed behaviour, not because it is a health check. The distinction must be stated in the record, so that a later reader does not mistake a general health-check rule for this case.
    
    Rule 5 — No other inference from /health.
    A persistent /health 503 does not prove the process is dead, does not prove the deployed code is wrong, does not prove the deployed code is right, and does not excuse skipping the behavioural probe. The probe must still be executed. Likewise, a later /health 200 would not prove the verified behaviour, and would not cure a missing SHA or deploy_proof.
    
    5. Does any step risk treating process identification (PID, cmdline, cwd) as behavioural evidence?
    
    Yes. Step (5) as worded creates the risk, and steps (4) and (6) can inherit it if the evidence is not separated.
    
    What process identification proves, and what it does not prove:
    PID 304513, up since 2026-12-03, venv312 uvicorn futuris.api.app:app, cwd /opt/friday_universe/Futuris, proves only that a process with that PID, command line, interpreter, module, working directory, and start time exists and is alive. It does not prove: which commit's files were loaded; whether files on disk have changed since the process started; whether any endpoint returns a correct response; whether the originally verified behaviour is present; or whether the deployed code is the pinned commit. The module name futuris.api.app:app and the cwd are consistent with many commits, and process longevity is not code freshness. A process that has been up since 2026-12-03 may be running code that predates, or differs from, the pinned commit, and Python code loaded at start is not re-read from disk on every request.
    
    Where the risk arises:
    (a) Step (5) places process identification and the behavioural probe in the same step, without a firewall between them. A reader, or an operator under pressure to show progress, can treat "process alive, correct cmdline, correct cwd" as a pass, or as partial credit toward a pass, especially when /health is 503 and the behavioural probe is difficult.
    (b) Step (4), with no deploy_proof method prescribed, invites substitution: in the absence of a method, process identification is the most available host fact, and it can be presented as deploy_proof by default. That substitution must be expressly forbidden.
    (c) Step (6), with no evidence template prescribed, invites misfiling: process facts can be listed under a "behaviour" or "deploy_proof" heading, where their presence implies a verdict they do not support.
    (d) The known live fact — process alive despite /health 503 — can be misread in either direction: as "the service is up, therefore the behaviour is present", or as "the process is alive, therefore the 503 is not serious". Neither follows.
    
    Required separation, to be written into the route:
    Process identification must be recorded in its own section, labelled "Process identification — context and liveness only. Not behavioural evidence. Not deploy_proof." The behavioural probe must be recorded in its own section, labelled "Behavioural probe — request and response only", and its verdict must cite only the request and the response. Deploy_proof must be recorded in its own section, labelled "Deploy_proof — file-hash or artefact comparison only", and its verdict must cite only that comparison. No verdict may cite a section other than its own. The step (5) record must carry the explicit disclaimer: "Process identification is recorded for correlation with the probe at the time it was run. It is not a behavioural result." The PID at the time of the probe may be recorded alongside the probe for correlation, but the probe's PASS or FAIL must be decided from the response alone. Any evidence set that lists process facts as, or under, behavioural or deploy_proof evidence is to be returned by the second reviewer as improperly filed, not accepted as proof.
    
    6. Amendments required before the route can be a PASS-capable proof route
    
    The route must be amended by the task owner, before re-execution, to prescribe:
    (i) The exact contents required of the original verification record for steps (1) and (5): the endpoint, and the exact behavioural oracle.
    (ii) The full-SHA rule in Section 3, including the treatment of abbreviated and absent SHAs, and, if a remote expansion of an abbreviated SHA is to be allowed, the exact remote method, uniqueness check, and recording rule for it. Until then, no expansion is permitted.
    (iii) The CI-run locator method for step (3): the CI system, the repository, the search by full SHA, and the definition of "passing".
    (iv) The deploy_proof method in Section 2, with the SHA-256 file-hash comparison as primary proof, the deployed root, the file list and exclusions, and the exact-match acceptance criterion, plus the corroboration rule for start and deployment records.
    (v) The verdict taxonomy in Section 4: separate verdicts for the commit-specific claim, the live behavioural probe, and /health; the plain-words FAIL for a live behavioural failure, with no prescribed FAIL token reused for it; and the rule that a health check alone never counts in either direction, except where /health is itself the pinned behaviour.
    (vi) The evidence template for step (6), with the three separated sections required by Section 5, and a named second reviewer for step (7), named before execution.
    (vii) A prohibition, already in the route and to be retained, on running any git command on the host expecting a HEAD, with FAIL-GIT-ON-HOST as the token for any violation.
    
    Until those amendments are made, the only correct outcome of executing the route is the diagnostic outcome already ruled by G1: NOT RUN / BLOCKED, with each gap recorded as TO_BE_PINNED under its correct token, and with any live behavioural observation recorded separately under its own verdict.
    
    Closing verdict
    The FUT-033 proof route, as prescribed, is not executable in order to a PASS. It is executable as an audit that identifies, in order, a missing full SHA, a missing CI-run locator, and a missing deploy_proof method. The SHA, if absent or abbreviated, is recorded as merged_commit_sha: TO_BE_PINNED under FAIL-NO-COMMIT. Deploy_proof must be prescribed as a SHA-256 file-hash comparison against a CI or authoritative manifest for the pinned commit, with start records, version strings, and process identification as corroboration only, never as proof. A behavioural PASS alongside a /health 503 is a live-probe PASS with a separate health failure, not a task PASS while the commit remains unpinned. A behavioural failure on a valid probe is a live-probe FAIL, under no prescribed FAIL token, and must not be downgraded to NOT RUN; a failure inferred from /health alone is NOT RUN. Process identification — PID 304513, venv312 uvicorn futuris.api.app:app, cwd /opt/friday_universe/Futuris, up since 2026-12-03 — is liveness and correlation only, and must never be treated as behavioural evidence or as deploy_proof.
    
    End of FUT-033 proof-route audit.
