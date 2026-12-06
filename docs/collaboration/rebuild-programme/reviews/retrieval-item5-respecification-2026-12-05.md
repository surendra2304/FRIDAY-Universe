# Retrieval Item 5 — Re-specification (2026-12-05)

Coordinator header (filed 2026-12-05 ~07:00 IST from the Gemini 4 browser handoff body):
- Source: Gemini 4, Set 4 classification / certify recovery conversation
  (gemini.google.com/app/e2bf1ef8209d0b16). Delivered as the task's final output
  06:54–06:57 IST (run 06:54–06:57 IST, 3m harness-measured). Filed verbatim below.
- Decision: (A) RE-SPECIFY Item 5 to accept the GitHub Actions run summary as the
  evidence source. (B) CLOSE as HOST_EVIDENCE_BY_DESIGN_ABSENT was NOT chosen.
- Coordinator verification (first-hand, against the filed result
  hidden_files/coordinator-continuity-20261205-0625/RETRIEVAL_ITEM5_RESULT.md,
  sha ba4884fd): config sha256 310debc8e3fb2794eb4f09f7210a7a1d258e43b32fe1bcd657d9bb3aef32dd4f
  matches; workflow secret-scan.yml (gitleaks-action v3, 8.30.1) matches; head
  d0c08f2d373110c25d51a217651ae5a8559ff6ae matches; BS-RET-ITEM5-01 matches; executed
  ~06:29–06:32 IST, elapsed 02:41 matches. No value in the re-specification is invented:
  run_id / run_head_sha / run_conclusion / ci_url / summary fields are fields to be
  filled by the next sweep, not values. The as-specified FAIL and BS-RET-ITEM5-01 are
  preserved on file; nothing is deleted or rewritten.
- Next: the re-specified fetch commands R1–R5 ride the next retrieval sweep, with the
  Item 2 empirical confirmation D1–D15 and Item 6. No credentials at any step.

RETRIEVAL ITEM 5 (RE-SPECIFIED) — Gitleaks / secrets-scan configuration + last run evidence

DECISION: (A) RE-SPECIFY Item 5 to accept the GitHub Actions run summary as the evidence source.
Outcome (B) — CLOSE as HOST_EVIDENCE_BY_DESIGN_ABSENT — was not chosen, because the last-run evidence exists in its designed channel. Closing would leave a recoverable last run unproven. The re-specification below changes only where the evidence is taken from; it does not lower what must be proven.

1. WHY THE ITEM IS RE-SPECIFIED
Item 5 as specified (commands 34–43) required Gitleaks / secrets-scan configuration and last run evidence for the FRIDAY Universe repo on the host. Executed 2026-12-05 ~06:29–06:32 IST, bridge run_shell server 1 (Oracle Server 1), read-only, elapsed 02:41 inside the 10:00 timebox. Verdict: ITEM-5 FAIL | reason=no_host_run_evidence_found. Filed result: hidden_files/coordinator-continuity-20261205-0625/RETRIEVAL_ITEM5_RESULT.md, sha ba4884fd. Blocked-source entry filed: BS-RET-ITEM5-01, status NO_HOST_RUN_EVIDENCE_FOUND.
The filed result proves the host has no last-run evidence: no gitleaks report / *.json / *.sarif / secret-scan*.log anywhere under /var/log or /opt/friday_universe (maxdepth 4, supplementary hunt maxdepth 6, same result); no gitleaks binary on the host; no matching git log commits. The absence is by design, not by loss: the workflow runs in GitHub Actions (gitleaks/gitleaks-action v3, GITLEAKS_VERSION 8.30.1), publishes its result as a run summary (GITLEAKS_ENABLE_SUMMARY "true"), and uploads no artifacts (GITLEAKS_ENABLE_UPLOAD_ARTIFACT "false"). The scan never runs on the host, so host-side run evidence cannot exist. The item as specified was wrong about where the evidence lives, not about what evidence is needed. The evidence source is therefore re-specified to the GitHub Actions run summary. The as-specified FAIL and BS-RET-ITEM5-01 are preserved as the record of the as-specified attempt; they are not deleted or rewritten.

2. PURPOSE (UNCHANGED)
Prove, for the FRIDAY Universe repo at the deployed head, the Gitleaks configuration in force and the last secrets-scan run and its outcome.

3. EVIDENCE ALREADY RECOVERED AND PRESERVED (DO NOT RE-COLLECT AS NEW)
Config: /opt/friday_universe/.gitleaks.toml, sha256 310debc8e3fb2794eb4f09f7210a7a1d258e43b32fe1bcd657d9bb3aef32dd4f; [extend] useDefault = true; allowlist regexTarget "line", exactly 3 entries (labeled SHA-256 digest regex; TASK-FRG-028 fake test-credential fixture literal; TASK-SEN-039 classifier-label fragment "credential_change, hard_bound=True").
Workflow: /opt/friday_universe/.github/workflows/secret-scan.yml — gitleaks/gitleaks-action v3, GITLEAKS_VERSION 8.30.1; runs on PRs (non-docs paths) + pushes to main; scans the changed-commit range only (base^..head), NOT full history (legacy leak commit 46034a4 tracked separately by TASK-SEC-002); GITLEAKS_ENABLE_UPLOAD_ARTIFACT "false"; GITLEAKS_ENABLE_SUMMARY "true"; GITLEAKS_ENABLE_COMMENTS "false".
Head: d0c08f2d373110c25d51a217651ae5a8559ff6ae — matches Items 1–4.
The re-specified item re-confirms these three (command R2) and adds the run evidence below; it does not re-derive the config or workflow.

4. EXACT EVIDENCE FIELDS REQUIRED (RE-SPECIFIED)
run_id — the database id of the latest run of secret-scan.yml.
run_head_sha — the head SHA that run scanned.
run_conclusion — the run conclusion from the API (success, failure, cancelled, skipped, or as returned).
ci_url — the run page URL (html_url) for that run id.
summary_text — the run summary text for that run id, captured verbatim.
summary_sha256 — sha256 of the captured summary text.
summary_first200 — first 200 bytes of the captured summary text.
workflow_file — /opt/friday_universe/.github/workflows/secret-scan.yml, with workflow_sha256 recorded.
config_path — /opt/friday_universe/.gitleaks.toml, with config_sha256 = 310debc8e3fb2794eb4f09f7210a7a1d258e43b32fe1bcd657d9bb3aef32dd4f.
head — d0c08f2d373110c25d51a217651ae5a8559ff6ae.
No field may be guessed, carried from another workflow, or taken from a different run.

5. EXACT FETCH COMMANDS (NEXT RETRIEVAL SWEEP)
Host steps are read-only on Oracle Server 1. Fetch steps present no credentials and no token. DISCOVERED_* values are substituted only from that step's own discovery; no repo slug, run id, or CI URL is invented.
R1 — Discover the GitHub remote: git -C /opt/friday_universe remote get-url origin — record the output as DISCOVERED_GITHUB_REMOTE. Derive DISCOVERED_REPO_SLUG (owner/repo) from that URL only.
R2 — Re-confirm the host evidence: sha256sum /opt/friday_universe/.gitleaks.toml — expect 310debc8e3fb2794eb4f09f7210a7a1d258e43b32fe1bcd657d9bb3aef32dd4f; sha256sum /opt/friday_universe/.github/workflows/secret-scan.yml — record workflow_sha256; git -C /opt/friday_universe rev-parse HEAD — expect d0c08f2d373110c25d51a217651ae5a8559ff6ae.
R3 — List the latest run of secret-scan.yml for the discovered slug: curl -s --max-time 30 "https://api.github.com/repos/DISCOVERED_REPO_SLUG/actions/workflows/secret-scan.yml/runs?per_page=1" — record run id, head_sha, conclusion, and html_url (ci_url) from the first workflow_runs entry. If gh is installed, the equivalent is: gh run list --workflow secret-scan.yml --repo DISCOVERED_REPO_SLUG --limit 1 --json databaseId,headSha,conclusion,url. Use one method; record which was used. If the API returns 401, 403, or 404 without credentials, record the status and stop — do not present credentials.
R4 — Capture the run summary text for DISCOVERED_RUN_ID from the run page at DISCOVERED_CI_URL, using gh run view DISCOVERED_RUN_ID --repo DISCOVERED_REPO_SLUG if gh is available, otherwise the summary as displayed on the run page. Capture the summary text verbatim; record summary_sha256 (sha256 of the captured text) and summary_first200 (first 200 bytes). Record the capture method used. If the summary text cannot be retrieved without credentials, record that and stop — do not present credentials.
R5 — Record the evidence line (see section 6). Stop at the 10:00 timebox; any field not obtained is recorded as NOT OBTAINED, never guessed.

6. ACCEPTANCE CRITERIA (PASS)
All of the following must hold. Record: ITEM-5-R PASS | run_id=<id> | run_head_sha=<sha> | run_conclusion=<conclusion> | ci_url=<url> | summary_sha256=<hex> | config_sha256=310debc8e3fb2794eb4f09f7210a7a1d258e43b32fe1bcd657d9bb3aef32dd4f | workflow_sha256=<hex> | head=d0c08f2d373110c25d51a217651ae5a8559ff6ae.
(a) Config sha256 is 310debc8e3fb2794eb4f09f7210a7a1d258e43b32fe1bcd657d9bb3aef32dd4f and workflow file is /opt/friday_universe/.github/workflows/secret-scan.yml.
(b) A run of secret-scan.yml exists for the discovered repo slug, with run id, run_head_sha, run_conclusion, and ci_url recorded.
(c) The summary text captured in R4 belongs to that run id, its sha256 is recorded, and the summary records a completed gitleaks scan (not skipped, not cancelled) for the changed-commit range.
(d) The run's head_sha is recorded; the summary, the run id, the workflow, and the config are bound together by that run.
A summary that records findings (leaks found) still meets the evidence requirement — the run is proven and its outcome is recorded — but the findings must be recorded verbatim and escalated; a finding is never hidden and never converts the item to a FAIL.

7. WHAT STILL COUNTS AS FAIL
Record: ITEM-5-R FAIL | reason=<exact reason token> | head=d0c08f2d373110c25d51a217651ae5a8559ff6ae. FAIL if any of these holds: no run of secret-scan.yml found for the discovered slug; the run list or the summary is not retrievable without credentials (401, 403, or 404) — do not present credentials; the summary text cannot be retrieved; the run conclusion is skipped or cancelled; the summary does not record a completed scan; the summary belongs to a different run id or a different workflow; the config sha256 does not match 310debc8e3fb2794eb4f09f7210a7a1d258e43b32fe1bcd657d9bb3aef32dd4f; any required field is missing at the timebox. The host-side absence (no report / .json / .sarif / log on the host) is NOT a FAIL under this re-specification — it is the design, already proven by the filed result — and it must not be re-proven by another host hunt.

8. RULES
No fresh scan is ever run to manufacture evidence. This item retrieves the existing run summary only; no gitleaks scan is executed on the host or in CI for this item. No credentials are presented at any step. No report, .json, .sarif, or log is written to the host to satisfy this item. Scope: the workflow scans the changed-commit range only (base^..head), not full history; this evidence covers that range only and claims no full-history coverage; the legacy leak commit 46034a4 remains tracked separately by TASK-SEC-002. Timebox 10:00 in the next retrieval sweep, hard stop. The as-specified FAIL (ITEM-5 FAIL | reason=no_host_run_evidence_found) and BS-RET-ITEM5-01 remain on file as the record of the as-specified attempt.
Context: Items 1–5 status — Item 1 executed earlier; Item 2 FAIL AUTH_REQUIRED (its discovery step says close as AUTH_REQUIRED_BY_DESIGN, subject to the empirical 11-candidate confirmation D1–D15, which is bridge work for the next retrieval sweep, not this job); Item 3 FAIL (Forge :8006 /openapi.json hung); Item 4 FAIL (Forge worker hung); Item 5 FAIL (no host run evidence) — now re-specified as above.
