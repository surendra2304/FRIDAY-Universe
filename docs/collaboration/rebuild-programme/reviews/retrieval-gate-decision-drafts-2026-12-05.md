RETRIEVAL GATE — DECISION DRAFTS FOR ITEMS 5-R, 8 AND 9

Draft date: 5 December 2026
Gate: certification gate sha ebe3b140, as amended by amendment #1 (8f994109) and amendment #2 (84fd32f4)
Overall gate status: STILL NOT CERTIFIED END-TO-END
Status of these drafts: DRAFT — RECOMMENDED RULINGS FOR ADOPTION BY THE FINAL CERTIFICATION. These drafts do not certify the overall gate, do not certify any item by themselves, and do not amend the gate. Item 10 is the only unexecuted item. When the retrieval pass completes and Item 10 has executed, the final certification may rule immediately on Items 5-R, 8 and 9 by adopting the rulings below, subject to the outcome of Item 10.

GOVERNING PRINCIPLES FOR ALL THREE DECISIONS

1. The as-executed FAILs stand as the record of those probes in every case. No FAIL is erased, overwritten, relabelled as a PASS of the probe as executed, or backdated. A change in an item's disposition under a decision below is a separate gate act, recorded alongside the FAIL, with its basis stated.
2. Substitute evidence is accepted only in the exact shape stated for that item. A near-equivalent, a paraphrase, or a stronger-sounding claim that omits a required element is not accepted.
3. No fact is transferred across hosts, repositories, runs, or services by assumption. In particular, a HEAD, run, or identity proven on one host is not proof for another host.
4. A decision that closes an item, or accepts substitute evidence for it, does not prove more than it states. The final certification must not cite any of these items for a proposition the decision expressly does not accept.

SUMMARY OF RECOMMENDED RULINGS

| Item | As-executed result | Recommended ruling |
|---|---|---|
| 5-R | FAIL — SUMMARY_NOT_RETRIEVABLE_WITHOUT_SIGNIN | ACCEPT the run-plus-step evidence as satisfying the evidence requirement. Signed-in read of the summary text is NOT required. |
| 8 | FAIL — AUTH_REQUIRED | CLOSE as AUTH_REQUIRED_BY_DESIGN. No public no-auth behavioural endpoint is designated. This is not a PASS on threat-match behaviour. |
| 9 | FAIL — HEAD_NOT_OBTAINABLE_ON_HOST | ACCEPT, ON A LIMITED BASIS, the two file shas plus the __version__ label as deployed-content identity proof for the Futuris code on IntelX-Server. This is NOT acceptance of a HEAD, and HEAD remains NOT PROVEN. |

---

DECISION 5-R — SECRET SCAN: RUN-PLUS-STEP EVIDENCE IN PLACE OF THE RUN SUMMARY TEXT

Question owed
Whether the run-plus-step evidence already retrieved satisfies the evidence requirement for Item 5-R, or whether a signed-in read of the run summary text is required.

Executed record, as filed
- secret-scan.yml exists.
- Latest run id 47470601078, completed, success.
- The Gitleaks step succeeded.
- ci_url: https://github.com/surendra2304/FRIDAY-Universe/actions/runs/47470601078
- NOT proven: the wording of the run summary, which was the evidence source accepted by re-spec decision A. The check-runs API returned empty; the run-page HTML is a JavaScript shell containing no 'gitleaks' strings; the live browser showed 'Sign in to view logs'.
- Blocked source: BS-RET-ITEM5R-01.

Recommended ruling: ACCEPT
The run-plus-step evidence satisfies the evidence requirement for Item 5-R. A signed-in read of the summary text is not required, and the item is not held open for one.

Reasoning
The summary is a derivative rendering of the run and its steps, not an independent measurement. The operative facts for a secret scan — that the scan workflow ran, that the run completed with conclusion success, and that the Gitleaks step itself succeeded — are attested in machine-readable form by the run and step records, which were retrieved without sign-in. Requiring sign-in to read a prose restatement of those same attestations would add an access barrier without adding a distinct factual proposition, and would leave the item blocked on a source that is not needed to establish that the scan ran and passed on that run.

Exact evidence shape accepted
All of the following, conjunctively, and only in this combination:
1. secret-scan.yml exists in the repository;
2. Run id 47470601078;
3. Run status completed, with conclusion success;
4. The Gitleaks step in that run, with conclusion success;
5. ci_url https://github.com/surendra2304/FRIDAY-Universe/actions/runs/47470601078, as the locator for that run.
The accepted proposition is narrow: the secret-scan workflow ran on run 47470601078 and the Gitleaks step in that run succeeded. That, and only that, is what the accepted evidence proves for Item 5-R.

What it does NOT accept
- The existence of secret-scan.yml alone, without the run and step records, as proof that a scan ran or passed.
- Any paraphrase, recollection, or reconstruction of the run summary's wording as if it were the summary text. The summary wording remains NOT RETRIEVED and must not be quoted, paraphrased as a quotation, or treated as read.
- The run's success alone, without the Gitleaks step's success, as proof that the Gitleaks step passed.
- Any other run, any later run, or any claim that later runs pass, as covered by this decision. This decision covers run 47470601078 only.
- Any inference from this evidence about the contents, scope, or findings of the scan beyond the pass recorded by the step's success, or about any finding the scan was not configured to detect.

Consequence for the item's recorded state, on adoption
- The as-executed FAIL (reason SUMMARY_NOT_RETRIEVABLE_WITHOUT_SIGNIN) stands in the record as the record of that probe, including blocked source BS-RET-ITEM5R-01.
- The item's disposition becomes SATISFIED BY DECISION 5-R, on the substitute evidence stated above. The FAIL is not converted into a PASS of the probe as executed; the disposition changes only by this gate decision, and the decision must be cited alongside the disposition.
- The final certification must record the summary wording as NOT RETRIEVED, must not claim the summary was read, and must cite run 47470601078, its completed-success conclusion, the Gitleaks step success, and the ci_url above as the evidence for Item 5-R.
- No reopening condition is imposed. A later signed-in read of the summary, if obtained, is supplementary corroboration only; it is not required, and a discrepancy between any later summary read and the run-plus-step record, if one were found, would require a fresh gate decision and would reopen Item 5-R.

---

DECISION 8 — SENTINEL THREAT-MATCH STATS: AUTH-GATED ROUTE

Question owed
Whether to designate a public no-auth behavioural endpoint on Sentinel :8008 by name from the 274-path OpenAPI, under the Item 2-R named-endpoint precedent, or to close Item 8 as AUTH_REQUIRED_BY_DESIGN.

Executed record, as filed
- Sentinel :8008 is up (PID 2689443).
- baseline.py recovered in full (sha 567495d1; AnomalyBaseline.threshold 3.0 stddevs, detect_anomalies 2.0, cert-expiry <=7d CRITICAL / <=14d HIGH, SEVERITY_RANK, ALERT_SEVERITIES {HIGH, CRITICAL}).
- OpenAPI at /api/v1/openapi.json returns 200 with 274 paths.
- The target route GET /api/v1/sentinel/threat-match/stats IS registered (threat_matcher_router mounted twice), but returns HTTP 401 {"error":"unauthorized","detail":"An API key is required."} — API-key gated.
- No credential was presented at any step.

Recommended ruling: CLOSE AS AUTH_REQUIRED_BY_DESIGN
Item 8 is closed as AUTH_REQUIRED_BY_DESIGN. No public no-auth behavioural endpoint is designated by this decision.

Reasoning
The 401 is the expected response of an API-key-gated route when no credential is presented; it is evidence that the route is gated, not evidence that Sentinel or threat matching fails. Designating a substitute endpoint would require naming a specific path from the OpenAPI, and verifying, by an executed unauthenticated probe, that it returns a behavioural (not merely descriptive) response without authentication. No such endpoint was named and verified in the executed probe, and none is named here: to name one now, without that executed verification, would be to designate on the basis of a listing alone, which is exactly what the Item 2-R precedent does not permit. The OpenAPI listing proves registration and availability of the specification; it does not prove that any particular listed path is unauthenticated, nor what any path does when called.

Exact evidence shape accepted
For the closure itself, and only for the closure:
1. GET /api/v1/sentinel/threat-match/stats is registered; and
2. It returns HTTP 401 {"error":"unauthorized","detail":"An API key is required."} when called without an API key; and
3. No credential was presented at any step of the probe.
The accepted proposition is narrow: unauthenticated access to the target threat-match stats route is refused by design, by API-key gating. That, and only that, is what the accepted evidence proves for Item 8.

What it does NOT accept
- The OpenAPI 200 response, the count of 274 paths, or the registration of the target route, as proof of threat-match behaviour.
- The double mounting of threat_matcher_router as proof of behaviour, of duplication of function, or of any defect. It is recorded as an observation only.
- Sentinel being up (PID 2689443), or baseline.py having been recovered in full with the thresholds and severities stated above, as proof of threat-match behaviour. Those facts remain proven as facts about the service and its baseline configuration; they are not behavioural proof of the threat-match route.
- The HTTP 401 as a failure of Sentinel, of threat matching, or of the service. It is a refusal of unauthenticated access.
- Any endpoint named from the OpenAPI listing alone, without an executed unauthenticated probe showing a behavioural response, as a designated substitute endpoint. In particular, /api/v1/openapi.json itself is not designated: it is a specification document, not a behavioural endpoint for threat matching.

Consequence for the item's recorded state, on adoption
- The as-executed FAIL (reason AUTH_REQUIRED) stands in the record as the record of that probe.
- The item's disposition becomes CLOSED — AUTH_REQUIRED_BY_DESIGN. This is not a PASS, not a SATISFIED, and not a behavioural finding. It records that the unauthenticated probe is not the applicable test for an API-key-gated route, and that no unauthenticated behavioural finding was made.
- The final certification must not cite Item 8 as proof that threat matching works, that threat-match stats are correct, or that any Sentinel behaviour was observed through the target route. It may cite Item 8 only for the propositions in the accepted shape above: the route is registered and is API-key gated.
- Reopening condition: Item 8 may be reopened only by a fresh executed probe that (a) names a specific endpoint by path from the OpenAPI, (b) calls it without authentication, (c) records an HTTP 200 with a behavioural response payload, and (d) is filed as a new executed result. A listing, a registration, or a naming without that executed call does not reopen it. An authenticated probe of the target route is a different item and would require its own gate decision and credential authority; this decision does not authorise one.

---

DECISION 9 — FUTURIS ON INTELX-SERVER: FILE SHAS PLUS VERSION LABEL AS IDENTITY PROOF

Question owed
Whether to accept the two file shas (db.py 4d945dcd, models.py 16794c0f) plus the __version__ label as the identity proof for Item 9, or to designate a HEAD source.

Executed record, as filed
- Futuris is live on IntelX-Server (PID 304513, venv312 uvicorn futuris.api.app:app --port 8004, cwd /opt/friday_universe/Futuris, running since Dec 03).
- The database identity and all 13 tables were recovered (db.py sha 4d945dcd — Oracle ADB only, fail-closed; models.py sha 16794c0f; scoring table forecast_scores, ForecastScoreModel line 363).
- HEAD is unobtainable on that host: no git repository exists on that host (find /opt /home -maxdepth 4 -name '.git' returned zero hits), and no revision/sha marker file was found.
- futuris/__init__.py:3 carries only __version__ = "2.0.0", a release label, not a commit SHA.
- The Oracle Server 1 HEAD (d0c08f2d) was NOT assumed for IntelX-Server.

Recommended ruling: ACCEPT, ON A LIMITED BASIS
The two file shas plus the __version__ label are accepted as deployed-content identity proof for the Futuris code on IntelX-Server. They are NOT accepted as HEAD, and no HEAD source is designated by this decision, because no HEAD source exists on that host to designate.

Reasoning
Item 9's underlying question is what code is actually deployed and live on IntelX-Server. Content hashes of the files that define the database connection and the models answer that question directly for the files hashed: they identify the exact file contents present at probe time, tied to the live process in the stated working directory. A commit SHA would answer a different question — provenance and lineage — and no such SHA is obtainable on that host. Accepting the file hashes as a substitute for a HEAD would conflate content with provenance; refusing them altogether would discard the strongest identity evidence actually available for the deployed code. The correct ruling is therefore limited acceptance: content identity is proven, HEAD is not.

Exact evidence shape accepted
All of the following, conjunctively, and only in this combination, for the Futuris deployment on IntelX-Server:
1. db.py sha 4d945dcd, as filed for the file on IntelX-Server (Oracle ADB only, fail-closed);
2. models.py sha 16794c0f, as filed for the file on IntelX-Server (scoring table forecast_scores, ForecastScoreModel line 363);
3. futuris/__init__.py:3, __version__ = "2.0.0", as a release label only;
4. Live-process corroboration: PID 304513, venv312 uvicorn futuris.api.app:app --port 8004, cwd /opt/friday_universe/Futuris, running since Dec 03.
The database identity and all 13 tables recovered are accepted as corroboration that the live service is the Futuris service described, not as identity proof by themselves.
The accepted proposition is narrow: the deployed Futuris code on IntelX-Server is identified, as content, by the two file shas above, labelled with release version "2.0.0", and is the code of the live process stated above. That, and only that, is what the accepted evidence proves for Item 9.

What it does NOT accept
- __version__ = "2.0.0" as a commit SHA, as a HEAD, or as evidence of any commit, branch, or lineage. It is a release label only.
- The Oracle Server 1 HEAD (d0c08f2d) as the HEAD for IntelX-Server, by assumption, by analogy, or by any transfer across hosts. That HEAD was not assumed, and this decision does not assume it.
- The two file shas as proof of HEAD, of provenance, of which commit the files came from, or of the contents of any file other than the two files hashed.
- File existence, process liveness, or the recovery of the database identity and tables, alone and without the two file shas, as identity proof.
- Any HEAD value invented, inferred, or supplied from another host, repository, or record as the HEAD for IntelX-Server.

Consequence for the item's recorded state, on adoption
- The as-executed FAIL (reason HEAD_NOT_OBTAINABLE_ON_HOST) stands in the record as the record of that probe, including the zero-hit search for '.git' under /opt and /home to maxdepth 4 and the absence of a revision/sha marker file.
- The item's disposition becomes SATISFIED BY DECISION 9 — LIMITED, as to deployed-content identity only. The FAIL is not converted into a PASS of the probe as executed; the disposition changes only by this gate decision, and the decision must be cited alongside the disposition.
- HEAD for the Futuris deployment on IntelX-Server is recorded as NOT OBTAINABLE / NOT PROVEN. The final certification must record it in exactly those terms, must not record d0c08f2d or any other SHA as the IntelX-Server HEAD, and must not describe "2.0.0" as a commit SHA.
- The final certification may cite Item 9 for the deployed-content identity stated above — the two file shas, the "2.0.0" release label, and the live process — and for no broader identity or provenance proposition.
- Reopening condition: if a HEAD source for IntelX-Server is later found (a git repository, a revision/sha marker file, or an authoritative deployment record for that host), it must be filed as a new executed result and Item 9 must be re-ruled on that result. Until then, the limited acceptance above is the item's standing disposition, and no HEAD is to be supplied by inference.

---

WHAT REMAINS

- Item 10 is the only unexecuted item. These drafts do not execute it, do not prejudge it, and do not certify the overall gate.
- On adoption by the final certification, Items 5-R, 8 and 9 are ruled as above, and the final certification may proceed immediately on them when the retrieval pass completes — that is, when Item 10 has executed — subject to the outcome of Item 10 and to no other outstanding item.
- No other item is reopened, re-ruled, or altered by these drafts. Blocked source BS-RET-ITEM5R-01 remains on the record for Item 5-R as the record of the source that could not be retrieved without sign-in.
- If the final certification does not adopt a ruling above, that item remains in its as-executed FAIL state and must be ruled afresh; adoption is the act that changes a disposition, and these drafts alone do not change one.
