# GATE CERTIFY — REVISION APPLICATION (2026-12-04)

Applied from: `GATE_CERTIFY.md` (Gemini gate, 3 lanes, delivered 2026-12-04; verdicts 0/24 READY — 17 REVISE + 7 BLOCKED_SOURCE)
Applied to: `UNIVERSAL_TASKS.yaml`, sub-slice `certify_designs` (24 records)
Backup: `UNIVERSAL_TASKS.yaml.pre-certify-revise-20261204-064518` · Baselines: `baseline_hashes_gate_certify_revapp.json` · Apply script: `apply_certify_revapp.py`

## Outcome counts

- **Fully applied: 0.** Every REVISE record carries at least one source-recovery item, so all 17 are PARTIAL by the Batch 2 convention.
- **PARTIAL (REVISE records): 17** — every modification fully specified in GATE_CERTIFY.md's own text is applied; the remainder is named per record under `revision_application.pending_source_recovery`.
- **PARTIAL_BLOCKED_SOURCE: 5** (REL-011, REL-028, FRG-010, SEN-010, SEN-003) — non-source-dependent field fixes applied; `design_status` unchanged.
- **Untouched: 2** (SEN-015, SEN-017) — see below.
- No `design_status` changed anywhere; `claimable` stays `false` on all 24 records. Gemini confirmation of the applied edits is owed at re-gate.

## What was already in place before this application

The gate application (2026-12-04 ~00:35 IST) had already set, on all 24 records: `lane`, `legacy_id`, `source_record_url` (`WORK_BOARD.yaml@8a5d0c52`); `proof_mode` PRODUCTION_LIVE on 22 records and REPRODUCIBLE_ARTIFACT on REL-052 + SEC-002 (rulings R3/R4); gate-named hours on the 11 Forge records (total 90.5h); `original_status: VERIFIED` on the 11 Forge records (lanes 2/3 named no original status — still owed at re-gate, not invented); Sentinel host attributions per ruling R2; and the ops_only / ci_only N/A exemption notes for SEN-015, SEN-017, MEM-005-R3, REL-052, SEC-002. This application verified those in place and recorded them in each record's `revision_application.changes`.

## Per record

### Lane 1 — Forge (8 REVISE, all PARTIAL)

Common pending item for all 11 Forge records (incl. the 3 BLOCKED ones): **original_evidence_summary text** — GATE_CERTIFY.md R11 named the field for all 11 but supplied no summary text; recover from the original task evidence packs. Never invented.

- **TASK-REL-019-CERTIFY-R1** — Applied: `entrypoint` at gate-named operations level (plan_only / verify_only / status polling / cancel on S1:8006); `cleanup_procedure` ("Remove synthetic test task workspaces after capture"). Pending: literal URL paths for the four endpoints — not in GATE_CERTIFY.md or CERTIFY_DESIGNS.md; recover from the deployed Forge API / route definitions on Oracle Server 1:8006. + common Forge item.
- **TASK-FRG-012-CERTIFY-R1** — Applied: `entrypoint` (gate-named level); `input_fixture` (">4 KB CLOB large graph + zero-node empty graph", gate text); `cleanup_procedure` ("Delete synthetic large/empty test graph rows & scratch dirs after verification"). Noted: the R10 "narrowed verdict invariant only" typo never existed in this YAML record (it is in the CERTIFY_DESIGNS.md Group 1 summary table; stripped at board entry per the gate) — nothing to remove. Pending: literal entrypoint invocation path (Forge API on S1:8006). + common Forge item.
- **TASK-FRG-011-CERTIFY-R1** — Applied: `entrypoint` (execute_now / status / verify routes, gate-named level); `cleanup_procedure` ("Remove synthetic verdict-probe task records/workspaces"). Pending: literal route paths (Forge API on S1:8006). + common Forge item.
- **TASK-WF-011-CERTIFY-R1** — Applied: `cleanup_procedure` ("Clean up synthetic debugger-repair workspace"). Pending: exact immutable test file path (AC-2) and exact guarded API endpoint (AC-3) — both unnamed in the gate and designs; recover from the TASK-WF-011 evidence pack / Forge codebase. + common Forge item.
- **TASK-WF-012-CERTIFY-R1** — Applied: `entrypoint` (task-execution + report-readback endpoints, gate-named level); `cleanup_procedure` ("Remove synthetic test task workspace after verifying artifact path exists"). Pending: literal endpoint paths (Forge API on S1:8006). + common Forge item.
- **TASK-WF-013-CERTIFY-R1** — Applied: `cleanup_procedure` ("Remove synthetic repair scratch workspace"). Pending: exact repaired Forge path/entrypoint (AC-1) and exact test file compared before/after (AC-3) — recover from the TASK-WF-013 evidence pack. + common Forge item.
- **TASK-WF-014-CERTIFY-R1** — Applied: `entrypoint` (delegate/receipt endpoints + SHA-256 byte-comparison step, gate-named level); `cleanup_procedure` ("Remove synthetic project workspace after SHA-256 receipt audit"). Pending: literal endpoint paths (Forge API on S1:8006). + common Forge item.
- **TASK-FRG-003-CERTIFY-R1** — Applied: `entrypoint` (5-goal acceptance battery on S1:8006, gate-named level); `cleanup_procedure` ("Remove all 5 battery scratch workspaces after evidence capture"). Pending: exact battery script/fixture path and the five goal names (AC-1) — recover from the TASK-FRG-003 evidence pack. + common Forge item.

### Lane 2 — Memora (7 REVISE, all PARTIAL)

- **TASK-REL-013-CERTIFY-R1** — Applied: `canonical_claim` REWRITTEN per ruling R8 (the gate ordered this rewrite of a defective claim; the old claim is preserved verbatim inside `revision_application.changes`); AC-02 replacement recorded in `acceptance_criteria_note` (/health = preflight only; replacement AC-02 asserts behavioural vector-search/three-section recall — CERTIFY_DESIGNS.md verbatim text not edited); `cleanup_procedure` added. Pending: exact recall query trigger/payload (deployed Memora recall path, S1:8002); five-key population (full SHA for 3058b718, ci_run_url, deploy_proof, live probe, named non-author verdict).
- **TASK-REL-015-CERTIFY-R1** — Applied: `entrypoint` (read-only schema/log inspection, gate-named level); `cleanup_procedure` (read-only safety + rollback/recovery on drift). Pending: five-key population (full SHA for d7625d6b, ci_run_url, deploy_proof, live probe incl. MEM-009 lag closure, named verdict).
- **TASK-REL-024-CERTIFY-R1** — Applied: `entrypoint` (three-section search probe vs search_service.py damping); `cleanup_procedure` (+ rollback). Pending: five-key population (full SHA for b9a33fb8; deploy ID 43616544913 → clickable URL or CI validate-pair re-run; deploy_proof; probe; verdict).
- **TASK-MEM-005-R3-CERTIFY-R1** — Applied: `live_proof_route` amended with the gate-specified fields (expected rows futuris / sentinel / cortex; verification = raw read-only row-check output with timestamps); ops_only exemption confirmed JUSTIFIED by the gate (already recorded). Pending (execution evidence): verified deploy_proof incl. the Nov 17 403→200 probe record; raw row-check output; named independent_verdict.
- **TASK-IG2-MEM-01-CERTIFY-R1** — Applied: `entrypoint` ("Memora /v1/capture/* + promotion sweep on Oracle Server 1:8002"); `cleanup_procedure` (purge synthetic records, real memories untouched, + rollback). Pending: PR #829 full merge SHA; CI validate-pair re-run (prior flake); rest of five keys.
- **TASK-IG2-MEM-02-CERTIFY-R1** — Applied: `entrypoint` ("Memora /v1/skills/* on Oracle Server 1:8002"); `cleanup_procedure` (+ rollback). Pending: PR #819 full merge SHA; CI re-run; rest of five keys.
- **TASK-MEM-009-CERTIFY-R1** — Applied: `entrypoint` (mem009.conf ExecStartPre + alembic_version head check steps); `cleanup_procedure` (safe restart/rollback, restore prior config on failure). Pending: five-key population (full SHA for eb6d74ca, ci_run_url, deploy_proof, probe, verdict).

### Lane 3 — REL-052 + SEC-002 (REVISE, PARTIAL)

- **TASK-REL-052-CERTIFY-R1** — Applied: full structured `proof_route` mapping populated verbatim from GATE_CERTIFY.md lane 3 (proof_route_id CI-REL-052-01; REPRODUCIBLE_ARTIFACT; GitHub-CI; entrypoint runs 44028593923 / 44028593961 or re-run; fixture PR #871 merge commit + main head b6accdf15246d67ec4f292bec7c04e39152cc187; evidence destination docs/collaboration/TASK-REL-052-CERTIFY-R1-EVIDENCE.md); prose `live_proof_route` replaced with a summary of the gate route (replaced narrative preserved in the gate record / CERTIFY_DESIGNS.md). **canonical_claim NOT applied** — the gate's "restored" sentence is Gemini-composed (`gemini_composed_claim_flag`); the record keeps its truncated claim. Pending: un-truncated claim from the full source text (ChatGPT lane 2 certify job); execution confirmations (PR #871 merge SHA + ancestry, current-main head currency, run mappings, named non-author sign-off).
- **TASK-SEC-002-CERTIFY-R1** — Applied: full structured `proof_route` mapping verbatim from the gate (proof_route_id OPS-SEC-002-01; REPRODUCIBLE_ARTIFACT; GitHub-CI; isolated read-only scan runner /tmp/FRIDAY-Universe; strictly read-only safety — never git-filter-repo / force-push / history rewrite; cleanup removes the temp clone); `scan_target: https://github.com/surendra2304/FRIDAY-Universe.git` recorded per ruling R6; prose `live_proof_route` replaced with a summary of the gate route. **canonical_claim NOT applied** (Gemini-composed; truncated claim kept). Pending: un-truncated claim + exact pinned Gitleaks command/version (both from the full source text); execution items (git-filter-repo operation ID, post-rewrite ref manifest, redacted report, named verifier neither Claude nor Zai).

### BLOCKED_SOURCE (7) — design_status unchanged everywhere

- **TASK-REL-011-CERTIFY-R1** — PARTIAL_BLOCKED_SOURCE. Applied: literal `entrypoint` exactly as given by the gate (`POST http://127.0.0.1:8006/api/v1/forge/delegate`); `cleanup_procedure`. Pending: complete un-truncated claim verbatim (full source text, ChatGPT lane 2 certify job); exact READY→running timeout threshold value (stated nowhere in gate/designs); common Forge evidence-summary item.
- **TASK-REL-028-CERTIFY-R1** — PARTIAL_BLOCKED_SOURCE. Applied: `cleanup_procedure`; functional `entrypoint`. Pending (BLOCKING): exact three sibling-seam names + assertions from TASK-REL-028's original evidence pack (AC-3/dependencies UNKNOWN until recovered); literal entrypoint path; common Forge item.
- **TASK-FRG-010-CERTIFY-R1** — PARTIAL_BLOCKED_SOURCE. Applied: `cleanup_procedure`; functional `entrypoint`. Sequencing confirmed per gate ruling R1: stays BLOCKED until TASK-FRG-013 / TASK-FRG-014 / TASK-FRG-016 each settle (merged + deployed to S1:8006, or formally withdrawn/superseded). Pending: companion settlement; literal entrypoint path; common Forge item.
- **TASK-SEN-010-CERTIFY-R1** — PARTIAL_BLOCKED_SOURCE. Applied: `cleanup_procedure` from gate text ("No service restarts during --status; restore any temporary monitoring config; preserve logs"). Pending: un-truncated claim; full SHA for c42c8a3b; canonical --status/spam baseline; passing CI validation pair; five-key population.
- **TASK-SEN-003-CERTIFY-R1** — PARTIAL_BLOCKED_SOURCE. Applied: `cleanup_procedure` from gate text ("Delete only disposable test records/fixtures and verify no residual test or orphan rows"). Pending: un-truncated claim; PR #633/#654/#657 merge SHAs; e631c2e4 full SHA; exact 13-case fixture; named verifier replacing unnamed sen003-reverify3; five-key population.
- **TASK-SEN-015-CERTIFY-R1** — UNTOUCHED. Why: every gate-specified field fix (proof_mode PRODUCTION_LIVE, R2 host attribution to Oracle Server 1, ops_only N/A exemption entries) was already applied at gate application; all remaining modifications are source recovery (un-truncated claim, 403→200 baseline, structured route values the gate never supplied).
- **TASK-SEN-017-CERTIFY-R1** — UNTOUCHED. Why: same as SEN-015 — gate-specified field items (proof_mode, R2 host attribution to Oracle Server 2, ops_only N/A entries) already applied at gate application; the rest is source recovery (un-truncated claim, deployment-time baseline, pre-truncation ACs).

## Verification (2026-12-04, first-hand)

- `yaml.safe_load` passes; strict duplicate-key loader passes on the edited file.
- All 31 non-certify sub-slices are parsed-identical to the pre-edit SHA-256 baselines (`baseline_hashes_gate_certify_revapp.json`) — NONE changed. Raw diff vs the backup is confined to old-file lines 14031–16076, entirely inside the certify span (14029–16076).
- 24 records, IDs identical to before; `design_status` unchanged on all 24; `claimable: false` on all 24.
- `revision_application` blocks present on 22 records: 17 × PARTIAL + 5 × PARTIAL_BLOCKED_SOURCE; SEN-015 / SEN-017 parsed-identical to before (untouched).
- REL-052 and SEC-002 `canonical_claim` values are byte-identical to before — the Gemini-composed sentences were NOT applied. REL-013's claim is the only claim changed (gate-ordered R8 rewrite; old text preserved in its revision_application block).
- Field-level audit of edited records: no field changed outside the intended set (entrypoint / input_fixture / cleanup_procedure / proof_route / scan_target / revision_application / canonical_claim (REL-013 only) / live_proof_route (MEM-005-R3, REL-052, SEC-002) / acceptance_criteria_note (REL-013 only)).

## Exact source-recovery list (for the re-gate)

1. Un-truncated canonical_claim texts: REL-011, REL-052, SEC-002, SEN-010, SEN-003, SEN-015, SEN-017 — from the full source texts (ChatGPT lane 2 certify job / original records). Gemini-composed sentences must never be used.
2. TASK-REL-028 original evidence pack: the exact three sibling-seam names + assertions (BLOCKING for AC-3).
3. SEC-002: exact pinned Gitleaks history-scan command + version (full source text).
4. Forge literal paths (deployed Forge API / route definitions on Oracle Server 1:8006 + evidence packs): REL-019 four endpoint paths; FRG-012 invocation path; FRG-011 route paths; WF-011 immutable test file path + guarded endpoint; WF-012 endpoint paths; WF-013 repaired path/entrypoint + before/after test file; WF-014 delegate/receipt paths; FRG-003 battery script/fixture path + five goal names; REL-028 synthesis entrypoint path; FRG-010 build/create-route path; REL-011 READY→running timeout threshold value.
5. original_evidence_summary texts for all 11 Forge records (original evidence packs; gate R11 named the field, supplied no text).
6. Memora evidence population: full SHAs (3058b718, d7625d6b, b9a33fb8, eb6d74ca; PR #829, PR #819 merge SHAs), CI validate-pair re-runs (REL-024 deploy ID 43616544913 → URL or re-run; IG2-MEM-01/02 prior flakes), deploy proofs, live probes, named non-author verdicts; REL-013 exact recall query trigger/payload (deployed Memora, S1:8002).
7. Sentinel evidence: SEN-010 c42c8a3b full SHA + --status/spam baseline + CI pair; SEN-003 PR #633/#654/#657 merge SHAs + e631c2e4 full SHA + 13-case fixture + named verifier; SEN-015/SEN-017 baselines.
8. REL-052 execution confirmations: PR #871 merge SHA + ancestry, current-main head currency, run 44028593923/44028593961 mappings, named non-author sign-off.
9. FRG-010 sequencing: FRG-013 / FRG-014 / FRG-016 settlement.
10. Lanes 2/3 records carry no `original_status` (the gate named none) — owed at re-gate, not invented here.
