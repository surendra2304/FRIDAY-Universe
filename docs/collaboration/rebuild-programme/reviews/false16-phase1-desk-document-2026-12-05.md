- browser: cloud
- declared sites:
  - https://gemini.google.com/app/e2bf1ef8209d0b16
- environment: Environment 1, the cloud browser environment this run used
- receipts:
  - None
- report:
  - status: completed
  - summary: # FALSE-16 — PHASE 1 DESK WORK: STEP 1 GIT PROVENANCE PER SLOT
    
    **Document:** FALSE-16 Phase 1 Desk Document — Step 1 Git Provenance per Slot
    **Ref:** TASK-AUD-FALSE-16-2026-12 | 16-FALSE demotion audit
    **Combined operation:** COMBINED-STALENESS-FALSE16-AUDIT, ref: staleness-audit-2026-12 &amp; TASK-AUD-FALSE-16-2026-12
    **Date:** 2026-12-05
    **Status:** PHASE 1 DESK DOCUMENT — STEP 1 ONLY. This document pins the provenance chain the squad must establish for each slot, the CURRENT_HOST determination rule, and the demotion-category evidence rule. It does not assign any slot a CURRENT_HOST, a demotion category, a REPROBE wave, or a terminal verdict. No count in this document changes any programme count.
    
    **Sources used — and only these sources:**
    1. `false16-preflight-pinning-2026-12-05.md` — FALSE-16 pre-flight pinning record, filed 2026-12-05 ~09:05 IST (coordinator-continuity run).
    2. `false16-consolidated-execution-document-2026-12-05.md` — FALSE-16 Findings Consolidation, single launch-ready execution document, filed 2026-12-05 ~06:18 IST.
    
    **Supersession applied in this document:** The consolidated execution document §2.1/§6 lines "Demotion commit SHA: TO_BE_PINNED — UNRECOVERED" and "Per-slot task IDs: TO_BE_PINNED — UNRECOVERED" are SUPERSEDED by the pinning record. This document uses the pinned demotion commit, merge, parent, diff sha256, and the 16 slot IDs from the pinning record. The filed documents themselves are not edited. What genuinely remains TO_BE_PINNED in this document is: per-slot CURRENT_HOST, per-slot demotion category (i)/(ii)/(iii), and the full per-slot provenance chain beyond the demotion itself (original claim source, verified merged-PR chain, and deploy evidence). Nothing in this document invents any of those values.
    
    ---
    
    ## 0. GOVERNING RULES — READ FIRST
    
    **Rule 0.1 — No slot is assigned to a REPROBE wave until its CURRENT_HOST is pinned.**
    No FALSE-16 slot is assigned to REPROBE Wave 1, 2, 3, 4, or 5 in this document. No slot is assigned to any wave in Phase 1 desk work. A slot enters a host-batched REPROBE wave only if it is reclassified NEEDS_REPROBE_UNDER_THE_120_PROGRAMME, and only after Phase 2 Step 2 and Step 4, routed by its pinned CURRENT_HOST. A slot restored DEMOTION_WRONG_RESTORE does not enter any REPROBE wave. A slot confirmed DEMOTION_CONFIRMED does not enter any REPROBE wave. The wave follows the host; the host never follows the wave, the wave number, the chat number, or the slot number.
    
    **Rule 0.2 — CURRENT_HOST is determined from provenance, never guessed.**
    CURRENT_HOST is the live production host on which the record's work, if any, runs today. It is determined only by the rule in §2: a merged commit established in Step 1, checked by ancestor test against the deployed SHA on each host in the current host manifest, corroborated by the service/container/route evidence on that host. It is never determined from a task-ID prefix, a board note, an old hostname, a pre-November host, a REPROBE wave, a chat assignment, or an assumption that a task "belongs" to a host. Where the rule produces no host, the answer is recorded as NONE_DEPLOYED or NOT_APPLICABLE (see §2), not as a best guess.
    
    **Rule 0.3 — The WATCH546 board notes are not category grades.**
    The verbatim demotion reason lines in pinning record §3 are WATCH546 board notes. The pinning record §6 expressly warns: they are NOT the audit's per-item category grades; do not read a category off them. In particular, "No merged PR behind this record" does not by itself assign category (i), and "code landed, verification claim withdrawn" does not by itself assign category (ii) or (iii). Every slot's demotion category in this document is therefore UNRESOLVED — TO_BE_PINNED, to be derived only from the Step 1 git provenance evidence and the Step 2 / Step 3 / Step 4 evidence specified in §3.
    
    **Rule 0.4 — A filled field is not a verified outcome.**
    A task ID pinned from the demotion commit proves slot identity and demoted status. It does not prove that the underlying work was merged, deployed, or verified. A merged PR number quoted in a board note proves nothing until the squad verifies it with the git commands in §5. A count never changes on a claim alone, and never changes from Phase 1 desk work alone; a count changes only by CHAT-1's published count-correction line, after the one-line completion post, the YAML board status update, and the ledger row / 5-piece evidence attached.
    
    **Rule 0.5 — Phase 1 desk work does not restore, reclassify, or count anything.**
    Per the consolidated execution document §2.5 and §4: Step 2 (deployment confirmation) must GATE any Step 3 RESTORE — Phase 1 Step 3 is provisional paperwork only. No Step 3 RESTORE is effective until Step 2 passes. No item is restored, reclassified, or counted as restored from Phase 1 paperwork alone. Phase 1 execution order (Steps 1 &amp; 3 desk work before Step 2) does not change protocol order for verdicts, which is 1–2–3–4, stopping as soon as a terminal verdict is forced.
    
    **Rule 0.6 — Launch gating outside this document.**
    This document is Step 1 desk work only. Launch remains gated on the consolidated execution document §2 checklist: §2.1 pinning (closed by the pinning record for IDs and demotion commit; this document closes nothing else), §2.2 live FALSE count = 16 (confirmed by the pinning record §5, zero drift — see §1.4), §2.3 the 6 staleness re-probes FIRST to lock V_BASE, §2.4 the non-author rule, §2.5 Step-2-gates-RESTORE, §2.6 access verification, and §2.7 the hub claim. The 6 staleness re-probes must run FIRST (locking V_BASE) before the FALSE-16 audit launches. V_BASE = 5 after TASK-VYR-034 retirement, and V_BASE = 5 − F if F live re-probes fail. Corrected arithmetic: VERIFIED = V_BASE + R; WEAK = 120 + K; FALSE = 16 − R − K, where R = RESTORED (DEMOTION_WRONG_RESTORE), K = RECLASSIFIED_WEAK (NEEDS_REPROBE_UNDER_THE_120_PROGRAMME), and N + R + K = 16.
    
    ---
    
    ## 1. THE PINNED DEMOTION PROVENANCE — COMMON CHAIN FOR ALL 16 SLOTS
    
    This chain is established from the attached records and is the same for every slot. It is the starting point for per-slot Step 1 work. It is not, by itself, the per-slot provenance chain required in §4.
    
    ### 1.1 Demotion commit
    
    - **Board commit:** `f7592cdbe43eab3fbcd215f1ab7b7841d9611c3a5` — "Board #56 (WATCH546): audit demotions land (16 FALSE off VERIFIED), 6 merges + 4 IN_REVIEW flips boarded, P22-430..446 drafted, pool floor 10."
    - **Merge commit:** `21ae604a43eab3fbcd215f1ab7b7841d9611c3a5` — Merge pull request #3370 from surendra2304/coordinator/board-56-watch546, merged 2026-12-03 13:49:12 IST, author Surendra.
    - **Parent (pre-demotion board):** `1ae923cb2`
    - **File changed:** `docs/collaboration/WORK_BOARD.yaml` only (552 insertions, 90 deletions).
    - **Diff verified from local git objects:** 16 VERIFIED → CLOSED/MERGED flips, 6 MERGED + 10 CLOSED, exactly as the Dec-3 log records.
    - **Diff sha256:** `11704b77301db7fb00ef139a291a7b29b41d44daab80650deafc7b53bdb2a62a` (working copy /tmp/demote_diff.txt; recompute with `git diff 1ae923cb2 f7592cdbe -- docs/collaboration/WORK_BOARD.yaml`).
    - **Not used as evidence:** a raw.githubusercontent fetch of the post-commit file at f7592cdbe returned 404 — not used as evidence; the diff above is the source.
    
    ### 1.2 GitHub demotion log
    
    - **Hub #3204, comment `7371144815`,** posted by surendra2304, 2026-12-03T07:33:40Z — "COORDINATOR ORDER — VERIFIED AUDIT COMPLETE (142/142)".
    - **§1 DEMOTE** lists the same 16 IDs (order differs from the commit diff; the SET is identical — see §1.5).
    - **Comment body sha256:** `4a4020f66ae226ff1671b779833193bee1b0beb656eef7b9265e2cf626af6c4f` (fetched via the public GitHub API, unauthenticated, 2026-12-05 ~09:00 IST).
    
    ### 1.3 Programme-file cross-check
    
    - **Programme file** `UNIVERSAL_TASKS.yaml` (sha256 be805bb4…), section `batch_2_false_16` (lines 20385–20863): exactly 16 legacy audit-FALSE reconciliation records (lines 20421–20561), each carrying an "audit-FALSE" title. The section's other 6 records are the R1 remediation designs, not FALSE slots.
    
    ### 1.4 Live-board count check — PASS, ZERO DRIFT
    
    - Live board read 2026-12-05 ~09:02 IST: `docs/collaboration/WORK_BOARD.yaml` at origin/main `96eaa716817e53cd207031f25405d3f325acc43e` (Merge PR #3781, board #121, WATCH631; snapshot_at 2026-12-05T08:48:00+05:30). File sha256: `1a18933ddd9f9630c7d354c41dc38b6ea68bf377e0d7f58bad9b18ff456c3900`.
    - All 16 IDs present, each with exactly its demoted status from §4. Drift count: 0. No slot re-opened to VERIFIED, none deleted, none silently edited back. Live FALSE count = 16. The pre-flight HALT condition does not trigger.
    - Context (not part of the check): the live board parses 1,646 records, 114 of which currently carry status VERIFIED — those are live board records including newer P22-xxx work, not the audited 142. The audit denominator (142) and the programme counts (6 / 120 / 16) are unchanged by this check.
    
    ### 1.5 Three-way cross-check — 16/16 agree
    
    1. Demotion commit f7592cdbe (diff of WORK_BOARD.yaml): the 16 IDs in §4, 6 MERGED / 10 CLOSED.
    2. GitHub demotion log, hub #3204 comment 7371144815 §1: TASK-SEN-009, TASK-IG2-STR-19, TASK-COR-009, TASK-UI-MINIMAL-001, TASK-CORE-003, TASK-VYR-061, TASK-ORCH-003, TASK-FRD-002, TASK-STR-RD-001, TASK-STR-BT-001, TASK-STR-RD-002, TASK-STR-RD-003, TASK-STR-RD-005, TASK-REL-009, TASK-SEN-014, TASK-FRD-001 — same SET as §4.
    3. Programme file `UNIVERSAL_TASKS.yaml`, section `batch_2_false_16`: TASK-SEN-009, TASK-COR-009, TASK-CORE-003, TASK-VYR-061, TASK-REL-009, TASK-SEN-014, TASK-IG2-STR-19, TASK-STR-RD-001, TASK-STR-RD-002, TASK-STR-RD-003, TASK-STR-RD-005, TASK-STR-BT-001, TASK-UI-MINIMAL-001, TASK-ORCH-003, TASK-FRD-002, TASK-FRD-001 — same SET as §4.
    
    ### 1.6 Slot numbering
    
    Slot numbers FALSE-01 … FALSE-16 are assigned in the pinning record in board-file order (the order the records appear in the demotion diff) for squad tracking. The audit order listed the same set in a different order; no audit-original slot numbering exists. Slot numbers are tracking labels only; they carry no host, category, or verdict meaning.
    
    ---
    
    ## 2. CURRENT_HOST DETERMINATION RULE
    
    **Current host manifest (the only hosts a CURRENT_HOST may be):** Stratex-Server, IntelX-Server, Oracle Server 1, VyralX-Server, FRIDAY-Server. (FRIDAY-Server is also referred to in the consolidated document as "FRIDAY / Voice host" for the staleness re-probe TASK-P12-03. TASK-P14-10 is a staleness re-probe, not a FALSE-16 slot, and its host name is TO_BE_PINNED — UNRECOVERED; it is not a sixth FALSE-16 REPROBE wave and it is not a CURRENT_HOST candidate for any FALSE slot.)
    
    **The rule — apply in this order, for each slot, and record every step:**
    
    **Step H1 — Establish the merged commit (Step 1).** Run the Step 1 searches in §5 for the slot's task ID. If no merged commit exists, STOP: Step 1 forces DEMOTION_CONFIRMED, and CURRENT_HOST is recorded as NOT_APPLICABLE — NO_DEPLOYMENT_TO_MAP. Do not assign a host, do not assign a wave, and do not proceed to host checks for that slot. If a merged commit exists, record its full 40-character SHA, its merge commit, its PR number, and its repository — all four, verbatim from git, not from a board note.
    
    **Step H2 — Obtain the deployed SHA on each host.** On each of the 5 hosts in the manifest, obtain the deployed SHA by `git rev-parse HEAD` and, where the service runs in a container, the container digest. Record host, deployed SHA / digest, and UTC timestamp for each host. A host for which no deployed SHA can be obtained is recorded as UNCHECKED for that slot, with the reason, and is not treated as a pass or a fail.
    
    **Step H3 — Ancestor test on each host.** For each host with a deployed SHA, run `git merge-base --is-ancestor <merged commit SHA> <deployed SHA>`. Record pass / fail per host. A pass means the merged work is an ancestor of what that host is running. A fail means it is not.
    
    **Step H4 — Corroborate the service identity on any passing host.** On each host that passes H3, confirm the service identity by inspecting active `systemctl list-units` / container labels / reverse-proxy routes for the service the ticket claims, including under a renamed service name or a squashed-commit history (see collateral-damage pattern (3) in §3.4). A host passes H4 only if the running service is the service the slot's record claims. An ancestor-test pass for unrelated code on a host does not make that host the CURRENT_HOST.
    
    **Step H5 — Pin CURRENT_HOST.**
    - Exactly one host passes H3 and H4: that host is CURRENT_HOST. Pin it, with the deployed SHA, the ancestor-test result, and the service-identity evidence.
    - No host passes H3 and H4: CURRENT_HOST is NONE_DEPLOYED. Step 2 fails for that slot and forces DEMOTION_CONFIRMED (Stop). A Step 2 failure is DEMOTION_CONFIRMED, not a reclassification to WEAK: WEAK requires code live and passing the Step 4 sanity check, which a not-deployed item cannot satisfy.
    - More than one host passes H3 and H4: do NOT choose one by guess, by alphabetical order, by wave order, or by chat assignment. Record every passing host with its deployed SHA and service evidence, and resolve the single CURRENT_HOST only by the additional live evidence that distinguishes which host actually serves the claimed behaviour (the host whose service answers the Step 4 genuine behavioural probe for the ticket's claimed function). Until that resolution is recorded, CURRENT_HOST remains TO_BE_PINNED — MULTIPLE_CANDIDATES, and the slot is assigned to no wave.
    - The slot's record referenced an old / dead host (pre-November move): that old hostname is evidence of collateral-damage pattern (2), Moved Host (Stale Hostname), and is never itself the CURRENT_HOST. Cross-reference the service name against the current host manifest and run the ancestor test on the current host (H3).
    
    **Step H6 — Record the determination in the ledger.** Ledger row for the slot records TASK_ID | STEP1_GIT | CURRENT_HOST | STEP2_LIVE | STEP3_5PC_CI | STEP4_BEHAV | PATTERN_CLEARED | FINAL_VERDICT (ledger: audit_false_16_ledger_2026-12.md). CURRENT_HOST is entered only when H5 has pinned it, or as NONE_DEPLOYED / NOT_APPLICABLE with the reason. An empty or guessed CURRENT_HOST entry is not a pinned entry.
    
    **What CURRENT_HOST is not:** CURRENT_HOST is not the host named in the original ticket, the host the auditor checked, the host implied by a task-ID prefix (STR, FRD, SEN, VYR, IG2, UI, CORE, ORCH, REL, COR), or the host of the REPROBE wave the squad would prefer. The consolidated document's §3 wave table maps waves by target host — Stratex-Server (Wave 1, CHAT-2), Oracle Server 1 (Wave 2, CHAT-3), IntelX-Server (Wave 3, CHAT-4), FRIDAY-Server (Wave 4, CHAT-5), VyralX-Server (Wave 5, CHAT-6) — and states that if the 120-WEAK programme's own independent Wave 1–5 numbering differs, the target host is authoritative and the wave number is TO_BE_PINNED at pre-flight. Host first, wave second, always.
    
    ---
    
    ## 3. DEMOTION CATEGORIES (i) / (ii) / (iii) — DEFINITIONS AND THE EVIDENCE EACH REQUIRES
    
    Definitions are from the consolidated execution document Scope line and §3: **(i) no proof; (ii) never deployed; (iii) a health check dressed as verification.** No other category exists for a FALSE-16 slot. No slot in this document is assigned any of these categories. A category is assigned to a slot only when the evidence specified below for that category has been established and recorded; otherwise the slot's category is UNRESOLVED — TO_BE_PINNED.
    
    ### 3.1 Category (i) — No proof
    
    **Meaning:** The demoted verification claim had no proof behind it: no merged commit can be established for the record's claimed work, or the 5-piece evidence audit (Step 3) finds no valid proof for the claim on the current host within the 30-day TTL.
    
    **Evidence required to assign (i):**
    - Step 1 searches completed and recorded: `git log --grep="<TASK-ID>"` returns no merged commit for the claimed work, AND `git log -S "<key_symbol>"` (file / symbol search for the claimed fix) returns no merged commit, AND the revert check finds no revert that explains the absence. The key symbol is taken from the slot's original board record / ticket, not invented.
    - OR, where a merged commit exists, Step 3 (5-piece audit) finds the proof pieces invalid or absent on the current host: no valid merged commit, no valid CI run (and no green POST_HOC_CI run on the exact deployed SHA substituting for it), no deploy proof on the CURRENT host, no genuine behavioural probe, or no independent verdict — all within the 30-day TTL (expires 2027-01-03 for the 2026-12-04 re-probes).
    - The absence must be an established absence from the searches above, recorded with the commands run and their outputs. A board note saying "No merged PR behind this record" is not, by itself, evidence for (i). A failed search that was never run is not evidence for (i).
    
    **Terminal consequence if (i) is established at Step 1:** If no merged commit exists, Step 1 forces DEMOTION_CONFIRMED (Stop). The slot does not proceed to Step 2, has no CURRENT_HOST to pin (NOT_APPLICABLE), and enters no REPROBE wave.
    
    ### 3.2 Category (ii) — Never deployed
    
    **Meaning:** The code was merged, but it was never deployed — it is not running on any current production host.
    
    **Evidence required to assign (ii):**
    - Step 1 passes: a merged commit is established (full SHA, merge commit, PR, repository recorded).
    - Step 2 fails on every host in the current host manifest: for each of the 5 hosts, the deployed SHA is obtained (H2) and `git merge-base --is-ancestor <merged SHA> <deployed SHA>` fails, or no deploy proof exists on any current host — including after the Moved Host check (cross-reference the service name against the current host manifest; do not stop at the old / dead hostname the ticket referenced).
    - The Step 2 failure is recorded per host, not as a single assertion.
    
    **Terminal consequence if (ii) is established:** Step 2 failure forces DEMOTION_CONFIRMED (Stop). It is not a reclassification to WEAK.
    
    ### 3.3 Category (iii) — A health check dressed as verification
    
    **Meaning:** The code was merged and deployed, but the "verification" behind the original VERIFIED claim was only a liveness check — a /health check or a 200 OK ping — dressed as verification of the claimed behaviour. No genuine behavioural probe was ever performed.
    
    **Evidence required to assign (iii):**
    - Step 1 passes (merged commit established) AND Step 2 passes (deployed on the pinned CURRENT_HOST, ancestor test passed, service identity corroborated).
    - Step 3 (5-piece audit) finds Piece #4 invalid as verification: the only probe evidence is a /health check or a 200 OK ping, a config grep alone, a CI pass alone, or a service-is-running check alone. A /health check or a 200 OK ping does NOT count as a behavioural probe and is strictly forbidden as Piece #4. The original board record / artifacts must be audited to establish what the probe actually was; the category is not assigned from the slot's status or from the absence of other evidence.
    - Step 4 then decides the slot's terminal verdict, and only Step 4 decides it: if the genuine behavioural probe passes today, the slot is forced to NEEDS_REPROBE_UNDER_THE_120_PROGRAMME (WEAK, not FALSE) — Path B, entering the 120-WEAK programme in the host-batched REPROBE wave for its pinned CURRENT_HOST, and not flipping to VERIFIED until its full host-batched REPROBE wave completes. If the behaviour fails today, the slot is forced to DEMOTION_CONFIRMED — Path C. A category (iii) finding at Step 3 is provisional paperwork only; it restores nothing by itself (see Rule 0.5).
    
    ### 3.4 The 3 collateral-damage patterns — clearing tests (from §4)
    
    A category assignment must survive the clearing test for the pattern that could have produced a wrongful demotion. The 3 patterns, with the specific test clearing each:
    
    1. **Missing / Expired CI Link:** the original auditor saw a dead or missing CI URL and marked "no proof" without checking live behaviour. Clearing test: confirm commit_sha is an ancestor of deployed_sha on the current host, then run a fresh CI workflow on deployed_sha. If green, mark Piece #2 POST_HOC_CI (permanently labelled; a fresh green CI run on the exact deployed SHA substitutes for missing historical CI) and route to Step 4.
    2. **Moved Host (Stale Hostname):** the ticket referenced an old server (pre-November move); the auditor checked the old / dead box and marked "never deployed". Clearing test: cross-reference the service name against the current host manifest and run `git merge-base --is-ancestor` on the current host.
    3. **Renamed Service / Squashed Commit:** the auditor searched for the original PR commit SHA or old systemd unit name, got zero hits, and marked "no proof". Clearing test: search git by file / symbol diff (`git log -S "<key_symbol>"`) and inspect active `systemctl list-units` / container labels / reverse-proxy routes on the current host for the renamed target.
    
    A slot whose category would be (i) or (ii) must first be checked against patterns (1) and (3), and (ii) against pattern (2), with the clearing test recorded. A pattern cleared changes the evidence picture; it does not by itself change the category — the category follows the evidence after the clearing test.
    
    ### 3.5 What does NOT establish a category
    
    - The demoted status (CLOSED or MERGED) does not establish a category. MERGED means code landed and the verification claim was withdrawn; CLOSED means the record was closed as an offline R and D / superseded record per audit wave W1 where applicable, per the board notes. Neither states why the verification failed.
    - The presence or absence of a merged PR number in a board note does not establish a category.
    - A slot's position in the board file, its slot number, or its task-ID prefix does not establish a category.
    - A Step 1 desk finding alone does not establish category (iii); (iii) requires the Step 3 audit of what the original probe actually was, on the pinned CURRENT_HOST.
    
    ---
    
    ## 4. PER-SLOT PROVENANCE CHAINS — FALSE-01 … FALSE-16
    
    **How to read each slot entry.** Each entry gives: (a) the slot identity and demoted status as pinned in the pinning record §3; (b) the record's original claim source — as far as the attached records establish it; (c) the merged PR, if any, with its merge commit — as far as the attached records establish it; (d) the deploy evidence, if any — as far as the attached records establish it; (e) CURRENT_HOST; (f) demotion category; (g) provenance status; (h) the exact git command class that would establish the missing provenance. **For every slot, the full provenance chain is PROVENANCE_NOT_ESTABLISHED from the attached records alone**, because no attached record gives the slot's original claim source (repository, service, claimed behaviour, key symbol) or any deploy evidence on a current host. What the attached records do establish for every slot is the identity/demotion starting point in (a); for the 6 MERGED slots they also establish a starting PR reference in (c), which the squad must verify in git before relying on it.
    
    **Master table**
    
    | Slot | Task ID | Demoted to | Merged PR in pinning record §3 | CURRENT_HOST | Demotion category | Provenance (full chain) |
    |---|---|---|---|---|---|---|
    | FALSE-01 | TASK-UI-MINIMAL-001 | CLOSED | None stated | TO_BE_PINNED | UNRESOLVED — TO_BE_PINNED | PROVENANCE_NOT_ESTABLISHED |
    | FALSE-02 | TASK-CORE-003 | MERGED | PR #44, 8d44659 | TO_BE_PINNED | UNRESOLVED — TO_BE_PINNED | PROVENANCE_NOT_ESTABLISHED |
    | FALSE-03 | TASK-ORCH-003 | CLOSED | None stated | TO_BE_PINNED | UNRESOLVED — TO_BE_PINNED | PROVENANCE_NOT_ESTABLISHED |
    | FALSE-04 | TASK-REL-009 | MERGED | PR #128, 5bbf34ac | TO_BE_PINNED | UNRESOLVED — TO_BE_PINNED | PROVENANCE_NOT_ESTABLISHED |
    | FALSE-05 | TASK-STR-BT-001 | MERGED | PR #180, e840a275 | TO_BE_PINNED | UNRESOLVED — TO_BE_PINNED | PROVENANCE_NOT_ESTABLISHED |
    | FALSE-06 | TASK-STR-RD-001 | CLOSED | None stated | TO_BE_PINNED | UNRESOLVED — TO_BE_PINNED | PROVENANCE_NOT_ESTABLISHED |
    | FALSE-07 | TASK-STR-RD-002 | CLOSED | None stated | TO_BE_PINNED | UNRESOLVED — TO_BE_PINNED | PROVENANCE_NOT_ESTABLISHED |
    | FALSE-08 | TASK-STR-RD-003 | CLOSED | None stated | TO_BE_PINNED | UNRESOLVED — TO_BE_PINNED | PROVENANCE_NOT_ESTABLISHED |
    | FALSE-09 | TASK-FRD-002 | CLOSED | None stated | TO_BE_PINNED | UNRESOLVED — TO_BE_PINNED | PROVENANCE_NOT_ESTABLISHED |
    | FALSE-10 | TASK-STR-RD-005 | CLOSED | None stated | TO_BE_PINNED | UNRESOLVED — TO_BE_PINNED | PROVENANCE_NOT_ESTABLISHED |
    | FALSE-11 | TASK-COR-009 | CLOSED | None stated | TO_BE_PINNED | UNRESOLVED — TO_BE_PINNED | PROVENANCE_NOT_ESTABLISHED |
    | FALSE-12 | TASK-SEN-009 | CLOSED | None stated | TO_BE_PINNED | UNRESOLVED — TO_BE_PINNED | PROVENANCE_NOT_ESTABLISHED |
    | FALSE-13 | TASK-SEN-014 | MERGED | PR #368, 3b7cf71c | TO_BE_PINNED | UNRESOLVED — TO_BE_PINNED | PROVENANCE_NOT_ESTABLISHED |
    | FALSE-14 | TASK-FRD-001 | CLOSED | None stated | TO_BE_PINNED | UNRESOLVED — TO_BE_PINNED | PROVENANCE_NOT_ESTABLISHED |
    | FALSE-15 | TASK-IG2-STR-19 | MERGED | PR #880, 3e92f119 | TO_BE_PINNED | UNRESOLVED — TO_BE_PINNED | PROVENANCE_NOT_ESTABLISHED |
    | FALSE-16 | TASK-VYR-061 | MERGED | PR #1692, 36cde725 | TO_BE_PINNED | UNRESOLVED — TO_BE_PINNED | PROVENANCE_NOT_ESTABLISHED |
    
    **REPROBE wave assignment for every slot in this table: NONE — see Rule 0.1. No slot is assigned to REPROBE Wave 1–5 until its CURRENT_HOST is pinned and, for a wave entry, it has been reclassified NEEDS_REPROBE_UNDER_THE_120_PROGRAMME after Phase 2 Step 2 and Step 4.**
    
    ### FALSE-01 — TASK-UI-MINIMAL-001 — CLOSED
    
    - **Pinned identity/demotion:** Demoted VERIFIED → CLOSED in commit f7592cdbe (merge 21ae604a, PR #3370). Verbatim WATCH546 board note: "No merged PR behind this record; status CLOSED (offline R and D / superseded record per audit wave W1 where applicable)."
    - **Original claim source:** NOT IN ATTACHED RECORDS. Recover from the slot's original board record for TASK-UI-MINIMAL-001 (pre-demotion board, parent 1ae923cb2, `docs/collaboration/WORK_BOARD.yaml`) and its audit-FALSE record in `UNIVERSAL_TASKS.yaml`, section `batch_2_false_16`. Repository, service, claimed behaviour, and key symbol are TO_BE_RECOVERED from that record — do not invent them.
    - **Merged PR, if any:** None stated in the pinning record. The board note is a claim to be verified, not proof. If the Step 1 search confirms no merged commit, Step 1 forces DEMOTION_CONFIRMED (Stop).
    - **Deploy evidence, if any:** NONE IN ATTACHED RECORDS.
    - **CURRENT_HOST:** TO_BE_PINNED. If Step 1 confirms no merged commit, CURRENT_HOST is NOT_APPLICABLE — NO_DEPLOYMENT_TO_MAP, and no host check is run.
    - **Demotion category:** UNRESOLVED — TO_BE_PINNED. Do not read (i) off the board note.
    - **Provenance status:** PROVENANCE_NOT_ESTABLISHED (full chain).
    - **Git command class that would establish it:** `git log --grep="TASK-UI-MINIMAL-001"` (negative search — no merged commit); `git log -S "<key_symbol>"` (file / symbol search, key symbol from the recovered original record); revert check (`git log --all --oneline --grep` for the task ID and for "revert" against any candidate commit). If a merged commit is unexpectedly found, also `git show <full SHA>` and the H2–H4 host checks in §2.
    
    ### FALSE-02 — TASK-CORE-003 — MERGED
    
    - **Pinned identity/demotion:** Demoted VERIFIED → MERGED in commit f7592cdbe (merge 21ae604a, PR #3370). Verbatim WATCH546 board note: "PR #44 MERGED 8d44659 verified first-hand; status MERGED (code landed, verification claim withdrawn)."
    - **Original claim source:** NOT IN ATTACHED RECORDS. Recover from the slot's original board record for TASK-CORE-003 (pre-demotion board, parent 1ae923cb2) and its audit-FALSE record in `UNIVERSAL_TASKS.yaml`, section `batch_2_false_16`. Repository, service, claimed behaviour, and key symbol are TO_BE_RECOVERED from that record — do not invent them.
    - **Merged PR, if any:** PR #44, short SHA `8d44659`, as stated in the pinning record §3 ("verified first-hand" by the coordinator). The full 40-character SHA, the merge commit, and the repository are NOT in the attached records — resolve them in git before relying on the reference.
    - **Deploy evidence, if any:** NONE IN ATTACHED RECORDS.
    - **CURRENT_HOST:** TO_BE_PINNED — to be determined by §2 (H1–H5) from the verified merged commit.
    - **Demotion category:** UNRESOLVED — TO_BE_PINNED. Do not read (ii) or (iii) off the MERGED status or the board note.
    - **Provenance status:** PROVENANCE_NOT_ESTABLISHED (full chain). Starting point only: the PR #44 / 8d44659 reference in the pinning record.
    - **Git command class that would establish it:** `git log --grep="TASK-CORE-003"`; `git show 8d44659` (resolve to full SHA; verify PR #44 merge commit and repository); `git log -S "<key_symbol>"` (renamed-service / squashed-commit check); revert check; then, on each of the 5 hosts, `git rev-parse HEAD` (and container digest) and `git merge-base --is-ancestor <full merged SHA> <deployed SHA>`, with `systemctl list-units` / container-label / reverse-proxy-route corroboration on any passing host.
    
    ### FALSE-03 — TASK-ORCH-003 — CLOSED
    
    - **Pinned identity/demotion:** Demoted VERIFIED → CLOSED in commit f7592cdbe (merge 21ae604a, PR #3370). Verbatim WATCH546 board note: "No merged PR behind this record; status CLOSED (offline R and D / superseded record per audit wave W1 where applicable)."
    - **Original claim source:** NOT IN ATTACHED RECORDS. Recover from the slot's original board record for TASK-ORCH-003 (pre-demotion board, parent 1ae923cb2) and its audit-FALSE record in `UNIVERSAL_TASKS.yaml`, section `batch_2_false_16`. Repository, service, claimed behaviour, and key symbol are TO_BE_RECOVERED.
    - **Merged PR, if any:** None stated in the pinning record. Board note to be verified; if the Step 1 search confirms no merged commit, Step 1 forces DEMOTION_CONFIRMED (Stop).
    - **Deploy evidence, if any:** NONE IN ATTACHED RECORDS.
    - **CURRENT_HOST:** TO_BE_PINNED. If Step 1 confirms no merged commit, CURRENT_HOST is NOT_APPLICABLE — NO_DEPLOYMENT_TO_MAP.
    - **Demotion category:** UNRESOLVED — TO_BE_PINNED. Do not read (i) off the board note.
    - **Provenance status:** PROVENANCE_NOT_ESTABLISHED (full chain).
    - **Git command class that would establish it:** `git log --grep="TASK-ORCH-003"` (negative search); `git log -S "<key_symbol>"` (key symbol from the recovered original record); revert check. If a merged commit is unexpectedly found, also `git show <full SHA>` and the H2–H4 host checks in §2.
    
    ### FALSE-04 — TASK-REL-009 — MERGED
    
    - **Pinned identity/demotion:** Demoted VERIFIED → MERGED in commit f7592cdbe (merge 21ae604a, PR #3370). Verbatim WATCH546 board note: "PR #128 MERGED 5bbf34ac verified first-hand; status MERGED (code landed, verification claim withdrawn)."
    - **Original claim source:** NOT IN ATTACHED RECORDS. Recover from the slot's original board record for TASK-REL-009 (pre-demotion board, parent 1ae923cb2) and its audit-FALSE record in `UNIVERSAL_TASKS.yaml`, section `batch_2_false_16`. Repository, service, claimed behaviour, and key symbol are TO_BE_RECOVERED.
    - **Merged PR, if any:** PR #128, short SHA `5bbf34ac`, as stated in the pinning record §3 ("verified first-hand"). Full 40-character SHA, merge commit, and repository are NOT in the attached records — resolve them in git.
    - **Deploy evidence, if any:** NONE IN ATTACHED RECORDS.
    - **CURRENT_HOST:** TO_BE_PINNED — to be determined by §2 (H1–H5) from the verified merged commit.
    - **Demotion category:** UNRESOLVED — TO_BE_PINNED.
    - **Provenance status:** PROVENANCE_NOT_ESTABLISHED (full chain). Starting point only: the PR #128 / 5bbf34ac reference.
    - **Git command class that would establish it:** `git log --grep="TASK-REL-009"`; `git show 5bbf34ac` (resolve to full SHA; verify PR #128 merge commit and repository); `git log -S "<key_symbol>"`; revert check; then, on each of the 5 hosts, `git rev-parse HEAD` (and container digest) and `git merge-base --is-ancestor <full merged SHA> <deployed SHA>`, with service-identity corroboration on any passing host.
    
    ### FALSE-05 — TASK-STR-BT-001 — MERGED
    
    - **Pinned identity/demotion:** Demoted VERIFIED → MERGED in commit f7592cdbe (merge 21ae604a, PR #3370). Verbatim WATCH546 board note: "PR #180 MERGED e840a275 verified first-hand; status MERGED (code landed, verification claim withdrawn)."
    - **Original claim source:** NOT IN ATTACHED RECORDS. Recover from the slot's original board record for TASK-STR-BT-001 (pre-demotion board, parent 1ae923cb2) and its audit-FALSE record in `UNIVERSAL_TASKS.yaml`, section `batch_2_false_16`. Repository, service, claimed behaviour, and key symbol are TO_BE_RECOVERED.
    - **Merged PR, if any:** PR #180, short SHA `e840a275`, as stated in the pinning record §3 ("verified first-hand"). Full 40-character SHA, merge commit, and repository are NOT in the attached records — resolve them in git.
    - **Deploy evidence, if any:** NONE IN ATTACHED RECORDS.
    - **CURRENT_HOST:** TO_BE_PINNED — to be determined by §2 (H1–H5) from the verified merged commit.
    - **Demotion category:** UNRESOLVED — TO_BE_PINNED.
    - **Provenance status:** PROVENANCE_NOT_ESTABLISHED (full chain). Starting point only: the PR #180 / e840a275 reference.
    - **Git command class that would establish it:** `git log --grep="TASK-STR-BT-001"`; `git show e840a275` (resolve to full SHA; verify PR #180 merge commit and repository); `git log -S "<key_symbol>"`; revert check; then, on each of the 5 hosts, `git rev-parse HEAD` (and container digest) and `git merge-base --is-ancestor <full merged SHA> <deployed SHA>`, with service-identity corroboration on any passing host.
    
    ### FALSE-06 — TASK-STR-RD-001 — CLOSED
    
    - **Pinned identity/demotion:** Demoted VERIFIED → CLOSED in commit f7592cdbe (merge 21ae604a, PR #3370). Verbatim WATCH546 board note: "No merged PR behind this record; status CLOSED (offline R and D / superseded record per audit wave W1 where applicable)."
    - **Original claim source:** NOT IN ATTACHED RECORDS. Recover from the slot's original board record for TASK-STR-RD-001 (pre-demotion board, parent 1ae923cb2) and its audit-FALSE record in `UNIVERSAL_TASKS.yaml`, section `batch_2_false_16`. Repository, service, claimed behaviour, and key symbol are TO_BE_RECOVERED.
    - **Merged PR, if any:** None stated in the pinning record. Board note to be verified; if the Step 1 search confirms no merged commit, Step 1 forces DEMOTION_CONFIRMED (Stop).
    - **Deploy evidence, if any:** NONE IN ATTACHED RECORDS.
    - **CURRENT_HOST:** TO_BE_PINNED. If Step 1 confirms no merged commit, CURRENT_HOST is NOT_APPLICABLE — NO_DEPLOYMENT_TO_MAP.
    - **Demotion category:** UNRESOLVED — TO_BE_PINNED. Do not read (i) off the board note.
    - **Provenance status:** PROVENANCE_NOT_ESTABLISHED (full chain).
    - **Git command class that would establish it:** `git log --grep="TASK-STR-RD-001"` (negative search); `git log -S "<key_symbol>"` (key symbol from the recovered original record); revert check. If a merged commit is unexpectedly found, also `git show <full SHA>` and the H2–H4 host checks in §2.
    
    ### FALSE-07 — TASK-STR-RD-002 — CLOSED
    
    - **Pinned identity/demotion:** Demoted VERIFIED → CLOSED in commit f7592cdbe (merge 21ae604a, PR #3370). Verbatim WATCH546 board note: "No merged PR behind this record; status CLOSED (offline R and D / superseded record per audit wave W1 where applicable)."
    - **Original claim source:** NOT IN ATTACHED RECORDS. Recover from the slot's original board record for TASK-STR-RD-002 (pre-demotion board, parent 1ae923cb2) and its audit-FALSE record in `UNIVERSAL_TASKS.yaml`, section `batch_2_false_16`. Repository, service, claimed behaviour, and key symbol are TO_BE_RECOVERED.
    - **Merged PR, if any:** None stated in the pinning record. Board note to be verified; if the Step 1 search confirms no merged commit, Step 1 forces DEMOTION_CONFIRMED (Stop).
    - **Deploy evidence, if any:** NONE IN ATTACHED RECORDS.
    - **CURRENT_HOST:** TO_BE_PINNED. If Step 1 confirms no merged commit, CURRENT_HOST is NOT_APPLICABLE — NO_DEPLOYMENT_TO_MAP.
    - **Demotion category:** UNRESOLVED — TO_BE_PINNED. Do not read (i) off the board note.
    - **Provenance status:** PROVENANCE_NOT_ESTABLISHED (full chain).
    - **Git command class that would establish it:** `git log --grep="TASK-STR-RD-002"` (negative search); `git log -S "<key_symbol>"` (key symbol from the recovered original record); revert check. If a merged commit is unexpectedly found, also `git show <full SHA>` and the H2–H4 host checks in §2.
    
    ### FALSE-08 — TASK-STR-RD-003 — CLOSED
    
    - **Pinned identity/demotion:** Demoted VERIFIED → CLOSED in commit f7592cdbe (merge 21ae604a, PR #3370). Verbatim WATCH546 board note: "No merged PR behind this record; status CLOSED (offline R and D / superseded record per audit wave W1 where applicable)."
    - **Original claim source:** NOT IN ATTACHED RECORDS. Recover from the slot's original board record for TASK-STR-RD-003 (pre-demotion board, parent 1ae923cb2) and its audit-FALSE record in `UNIVERSAL_TASKS.yaml`, section `batch_2_false_16`. Repository, service, claimed behaviour, and key symbol are TO_BE_RECOVERED.
    - **Merged PR, if any:** None stated in the pinning record. Board note to be verified; if the Step 1 search confirms no merged commit, Step 1 forces DEMOTION_CONFIRMED (Stop).
    - **Deploy evidence, if any:** NONE IN ATTACHED RECORDS.
    - **CURRENT_HOST:** TO_BE_PINNED. If Step 1 confirms no merged commit, CURRENT_HOST is NOT_APPLICABLE — NO_DEPLOYMENT_TO_MAP.
    - **Demotion category:** UNRESOLVED — TO_BE_PINNED. Do not read (i) off the board note.
    - **Provenance status:** PROVENANCE_NOT_ESTABLISHED (full chain).
    - **Git command class that would establish it:** `git log --grep="TASK-STR-RD-003"` (negative search); `git log -S "<key_symbol>"` (key symbol from the recovered original record); revert check. If a merged commit is unexpectedly found, also `git show <full SHA>` and the H2–H4 host checks in §2.
    
    ### FALSE-09 — TASK-FRD-002 — CLOSED
    
    - **Pinned identity/demotion:** Demoted VERIFIED → CLOSED in commit f7592cdbe (merge 21ae604a, PR #3370). Verbatim WATCH546 board note: "No merged PR behind this record; status CLOSED (offline R and D / superseded record per audit wave W1 where applicable)."
    - **Original claim source:** NOT IN ATTACHED RECORDS. Recover from the slot's original board record for TASK-FRD-002 (pre-demotion board, parent 1ae923cb2) and its audit-FALSE record in `UNIVERSAL_TASKS.yaml`, section `batch_2_false_16`. Repository, service, claimed behaviour, and key symbol are TO_BE_RECOVERED.
    - **Merged PR, if any:** None stated in the pinning record. Board note to be verified; if the Step 1 search confirms no merged commit, Step 1 forces DEMOTION_CONFIRMED (Stop).
    - **Deploy evidence, if any:** NONE IN ATTACHED RECORDS.
    - **CURRENT_HOST:** TO_BE_PINNED. If Step 1 confirms no merged commit, CURRENT_HOST is NOT_APPLICABLE — NO_DEPLOYMENT_TO_MAP.
    - **Demotion category:** UNRESOLVED — TO_BE_PINNED. Do not read (i) off the board note.
    - **Provenance status:** PROVENANCE_NOT_ESTABLISHED (full chain).
    - **Git command class that would establish it:** `git log --grep="TASK-FRD-002"` (negative search); `git log -S "<key_symbol>"` (key symbol from the recovered original record); revert check. If a merged commit is unexpectedly found, also `git show <full SHA>` and the H2–H4 host checks in §2.
    
    ### FALSE-10 — TASK-STR-RD-005 — CLOSED
    
    - **Pinned identity/demotion:** Demoted VERIFIED → CLOSED in commit f7592cdbe (merge 21ae604a, PR #3370). Verbatim WATCH546 board note: "No merged PR behind this record; status CLOSED (offline R and D / superseded record per audit wave W1 where applicable)."
    - **Original claim source:** NOT IN ATTACHED RECORDS. Recover from the slot's original board record for TASK-STR-RD-005 (pre-demotion board, parent 1ae923cb2) and its audit-FALSE record in `UNIVERSAL_TASKS.yaml`, section `batch_2_false_16`. Repository, service, claimed behaviour, and key symbol are TO_BE_RECOVERED.
    - **Merged PR, if any:** None stated in the pinning record. Board note to be verified; if the Step 1 search confirms no merged commit, Step 1 forces DEMOTION_CONFIRMED (Stop).
    - **Deploy evidence, if any:** NONE IN ATTACHED RECORDS.
    - **CURRENT_HOST:** TO_BE_PINNED. If Step 1 confirms no merged commit, CURRENT_HOST is NOT_APPLICABLE — NO_DEPLOYMENT_TO_MAP.
    - **Demotion category:** UNRESOLVED — TO_BE_PINNED. Do not read (i) off the board note.
    - **Provenance status:** PROVENANCE_NOT_ESTABLISHED (full chain).
    - **Git command class that would establish it:** `git log --grep="TASK-STR-RD-005"` (negative search); `git log -S "<key_symbol>"` (key symbol from the recovered original record); revert check. If a merged commit is unexpectedly found, also `git show <full SHA>` and the H2–H4 host checks in §2.
    
    ### FALSE-11 — TASK-COR-009 — CLOSED
    
    - **Pinned identity/demotion:** Demoted VERIFIED → CLOSED in commit f7592cdbe (merge 21ae604a, PR #3370). Verbatim WATCH546 board note: "No merged PR behind this record; status CLOSED (offline R and D / superseded record per audit wave W1 where applicable)."
    - **Original claim source:** NOT IN ATTACHED RECORDS. Recover from the slot's original board record for TASK-COR-009 (pre-demotion board, parent 1ae923cb2) and its audit-FALSE record in `UNIVERSAL_TASKS.yaml`, section `batch_2_false_16`. Repository, service, claimed behaviour, and key symbol are TO_BE_RECOVERED.
    - **Merged PR, if any:** None stated in the pinning record. Board note to be verified; if the Step 1 search confirms no merged commit, Step 1 forces DEMOTION_CONFIRMED (Stop).
    - **Deploy evidence, if any:** NONE IN ATTACHED RECORDS.
    - **CURRENT_HOST:** TO_BE_PINNED. If Step 1 confirms no merged commit, CURRENT_HOST is NOT_APPLICABLE — NO_DEPLOYMENT_TO_MAP.
    - **Demotion category:** UNRESOLVED — TO_BE_PINNED. Do not read (i) off the board note.
    - **Provenance status:** PROVENANCE_NOT_ESTABLISHED (full chain).
    - **Git command class that would establish it:** `git log --grep="TASK-COR-009"` (negative search); `git log -S "<key_symbol>"` (key symbol from the recovered original record); revert check. If a merged commit is unexpectedly found, also `git show <full SHA>` and the H2–H4 host checks in §2.
    
    ### FALSE-12 — TASK-SEN-009 — CLOSED
    
    - **Pinned identity/demotion:** Demoted VERIFIED → CLOSED in commit f7592cdbe (merge 21ae604a, PR #3370). Verbatim WATCH546 board note: "No merged PR behind this record; status CLOSED (offline R and D / superseded record per audit wave W1 where applicable)."
    - **Original claim source:** NOT IN ATTACHED RECORDS. Recover from the slot's original board record for TASK-SEN-009 (pre-demotion board, parent 1ae923cb2) and its audit-FALSE record in `UNIVERSAL_TASKS.yaml`, section `batch_2_false_16`. Repository, service, claimed behaviour, and key symbol are TO_BE_RECOVERED.
    - **Merged PR, if any:** None stated in the pinning record. Board note to be verified; if the Step 1 search confirms no merged commit, Step 1 forces DEMOTION_CONFIRMED (Stop).
    - **Deploy evidence, if any:** NONE IN ATTACHED RECORDS.
    - **CURRENT_HOST:** TO_BE_PINNED. If Step 1 confirms no merged commit, CURRENT_HOST is NOT_APPLICABLE — NO_DEPLOYMENT_TO_MAP.
    - **Demotion category:** UNRESOLVED — TO_BE_PINNED. Do not read (i) off the board note.
    - **Provenance status:** PROVENANCE_NOT_ESTABLISHED (full chain).
    - **Git command class that would establish it:** `git log --grep="TASK-SEN-009"` (negative search); `git log -S "<key_symbol>"` (key symbol from the recovered original record); revert check. If a merged commit is unexpectedly found, also `git show <full SHA>` and the H2–H4 host checks in §2.
    
    ### FALSE-13 — TASK-SEN-014 — MERGED
    
    - **Pinned identity/demotion:** Demoted VERIFIED → MERGED in commit f7592cdbe (merge 21ae604a, PR #3370). Verbatim WATCH546 board note: "PR #368 MERGED 3b7cf71c verified first-hand; status MERGED (code landed, verification claim withdrawn)."
    - **Original claim source:** NOT IN ATTACHED RECORDS. Recover from the slot's original board record for TASK-SEN-014 (pre-demotion board, parent 1ae923cb2) and its audit-FALSE record in `UNIVERSAL_TASKS.yaml`, section `batch_2_false_16`. Repository, service, claimed behaviour, and key symbol are TO_BE_RECOVERED.
    - **Merged PR, if any:** PR #368, short SHA `3b7cf71c`, as stated in the pinning record §3 ("verified first-hand"). Full 40-character SHA, merge commit, and repository are NOT in the attached records — resolve them in git.
    - **Deploy evidence, if any:** NONE IN ATTACHED RECORDS.
    - **CURRENT_HOST:** TO_BE_PINNED — to be determined by §2 (H1–H5) from the verified merged commit.
    - **Demotion category:** UNRESOLVED — TO_BE_PINNED.
    - **Provenance status:** PROVENANCE_NOT_ESTABLISHED (full chain). Starting point only: the PR #368 / 3b7cf71c reference.
    - **Git command class that would establish it:** `git log --grep="TASK-SEN-014"`; `git show 3b7cf71c` (resolve to full SHA; verify PR #368 merge commit and repository); `git log -S "<key_symbol>"`; revert check; then, on each of the 5 hosts, `git rev-parse HEAD` (and container digest) and `git merge-base --is-ancestor <full merged SHA> <deployed SHA>`, with service-identity corroboration on any passing host.
    
    ### FALSE-14 — TASK-FRD-001 — CLOSED
    
    - **Pinned identity/demotion:** Demoted VERIFIED → CLOSED in commit f7592cdbe (merge 21ae604a, PR #3370). Verbatim WATCH546 board note: "No merged PR behind this record; status CLOSED (offline R and D / superseded record per audit wave W1 where applicable)."
    - **Original claim source:** NOT IN ATTACHED RECORDS. Recover from the slot's original board record for TASK-FRD-001 (pre-demotion board, parent 1ae923cb2) and its audit-FALSE record in `UNIVERSAL_TASKS.yaml`, section `batch_2_false_16`. Repository, service, claimed behaviour, and key symbol are TO_BE_RECOVERED.
    - **Merged PR, if any:** None stated in the pinning record. Board note to be verified; if the Step 1 search confirms no merged commit, Step 1 forces DEMOTION_CONFIRMED (Stop).
    - **Deploy evidence, if any:** NONE IN ATTACHED RECORDS.
    - **CURRENT_HOST:** TO_BE_PINNED. If Step 1 confirms no merged commit, CURRENT_HOST is NOT_APPLICABLE — NO_DEPLOYMENT_TO_MAP.
    - **Demotion category:** UNRESOLVED — TO_BE_PINNED. Do not read (i) off the board note.
    - **Provenance status:** PROVENANCE_NOT_ESTABLISHED (full chain).
    - **Git command class that would establish it:** `git log --grep="TASK-FRD-001"` (negative search); `git log -S "<key_symbol>"` (key symbol from the recovered original record); revert check. If a merged commit is unexpectedly found, also `git show <full SHA>` and the H2–H4 host checks in §2.
    
    ### FALSE-15 — TASK-IG2-STR-19 — MERGED
    
    - **Pinned identity/demotion:** Demoted VERIFIED → MERGED in commit f7592cdbe (merge 21ae604a, PR #3370). Verbatim WATCH546 board note: "PR #880 MERGED 3e92f119 verified first-hand; status MERGED (code landed, verification claim withdrawn)."
    - **Original claim source:** NOT IN ATTACHED RECORDS. Recover from the slot's original board record for TASK-IG2-STR-19 (pre-demotion board, parent 1ae923cb2) and its audit-FALSE record in `UNIVERSAL_TASKS.yaml`, section `batch_2_false_16`. Repository, service, claimed behaviour, and key symbol are TO_BE_RECOVERED.
    - **Merged PR, if any:** PR #880, short SHA `3e92f119`, as stated in the pinning record §3 ("verified first-hand"). Full 40-character SHA, merge commit, and repository are NOT in the attached records — resolve them in git.
    - **Deploy evidence, if any:** NONE IN ATTACHED RECORDS.
    - **CURRENT_HOST:** TO_BE_PINNED — to be determined by §2 (H1–H5) from the verified merged commit.
    - **Demotion category:** UNRESOLVED — TO_BE_PINNED.
    - **Provenance status:** PROVENANCE_NOT_ESTABLISHED (full chain). Starting point only: the PR #880 / 3e92f119 reference.
    - **Git command class that would establish it:** `git log --grep="TASK-IG2-STR-19"`; `git show 3e92f119` (resolve to full SHA; verify PR #880 merge commit and repository); `git log -S "<key_symbol>"`; revert check; then, on each of the 5 hosts, `git rev-parse HEAD` (and container digest) and `git merge-base --is-ancestor <full merged SHA> <deployed SHA>`, with service-identity corroboration on any passing host.
    
    ### FALSE-16 — TASK-VYR-061 — MERGED
    
    - **Pinned identity/demotion:** Demoted VERIFIED → MERGED in commit f7592cdbe (merge 21ae604a, PR #3370). Verbatim WATCH546 board note: "PR #1692 MERGED 36cde725 verified first-hand; status MERGED (code landed, verification claim withdrawn)."
    - **Original claim source:** NOT IN ATTACHED RECORDS. Recover from the slot's original board record for TASK-VYR-061 (pre-demotion board, parent 1ae923cb2) and its audit-FALSE record in `UNIVERSAL_TASKS.yaml`, section `batch_2_false_16`. Repository, service, claimed behaviour, and key symbol are TO_BE_RECOVERED.
    - **Merged PR, if any:** PR #1692, short SHA `36cde725`, as stated in the pinning record §3 ("verified first-hand"). Full 40-character SHA, merge commit, and repository are NOT in the attached records — resolve them in git.
    - **Deploy evidence, if any:** NONE IN ATTACHED RECORDS.
    - **CURRENT_HOST:** TO_BE_PINNED — to be determined by §2 (H1–H5) from the verified merged commit.
    - **Demotion category:** UNRESOLVED — TO_BE_PINNED.
    - **Provenance status:** PROVENANCE_NOT_ESTABLISHED (full chain). Starting point only: the PR #1692 / 36cde725 reference.
    - **Git command class that would establish it:** `git log --grep="TASK-VYR-061"`; `git show 36cde725` (resolve to full SHA; verify PR #1692 merge commit and repository); `git log -S "<key_symbol>"`; revert check; then, on each of the 5 hosts, `git rev-parse HEAD` (and container digest) and `git merge-base --is-ancestor <full merged SHA> <deployed SHA>`, with service-identity corroboration on any passing host.
    
    **Split check (from the pinning record, for reference only — it is not a category or host finding):** 10 CLOSED (all "No merged PR") + 6 MERGED (all with a first-hand-verified merged PR in the pinning record) = 16. The reason text and the status agree on every row — no row contradicts its own demotion line. That agreement is a consistency check on the board notes; it does not establish any slot's provenance chain, CURRENT_HOST, or category.
    
    ---
    
    ## 5. STEP 1 EXECUTION CHECKLIST — COMMAND CLASSES
    
    For each slot, the squad records the command, the repository it was run in, and the verbatim output (or "no output"). A Step 1 result is not recorded from memory or from a board note.
    
    **5.1 Identity / demotion (already established — verify, do not re-derive):**
    `git diff 1ae923cb2 f7592cdbe -- docs/collaboration/WORK_BOARD.yaml` (diff sha256 11704b77…); confirm the slot's task ID and demoted status in that diff.
    
    **5.2 Merged-commit search (every slot):**
    `git log --grep="<TASK-ID>"` — search programme repos for the task ID.
    `git log -S "<key_symbol>"` — file / symbol search for the claimed fix, using the key symbol from the recovered original board record / ticket. This is the check that clears the Renamed Service / Squashed Commit pattern.
    Revert check — `git log --all --oneline --grep="<TASK-ID>"` and a revert search against any candidate commit, to establish whether a merged commit was later reverted.
    
    **5.3 Merged-commit verification (only where a merged commit is found — the 6 MERGED slots, and any CLOSED slot where the search unexpectedly finds one):**
    `git show <full merged SHA>` — record the full 40-character SHA, the merge commit, the PR number, and the repository. Short SHAs from the pinning record (8d44659, 5bbf34ac, e840a275, 3b7cf71c, 3e92f119, 36cde725) must be resolved to full SHAs here.
    
    **5.4 Deployment check (only where Step 1 passes — feeds Step 2 and the CURRENT_HOST rule in §2):**
    On each host in the manifest: `git rev-parse HEAD` and, where applicable, the container digest.
    On each host: `git merge-base --is-ancestor <merged commit SHA> <deployed SHA>`.
    On any passing host: active `systemctl list-units` / container labels / reverse-proxy routes, to corroborate the service identity (including under a renamed service name).
    
    **5.5 Step 1 terminal rule (consolidated document §4, Step 1):**
    If no merged commit exists, force DEMOTION_CONFIRMED (Stop). Items failing Step 1 are DEMOTION_CONFIRMED. They do not proceed to Step 2, Step 3, or Step 4, and they enter no REPROBE wave.
    
    **5.6 What Step 1 does not do:**
    Step 1 does not pin CURRENT_HOST by itself (that requires §2 H2–H5, which are live-host checks). Step 1 does not assign a demotion category (that requires §3 evidence, including Step 3 for category (iii)). Step 1 does not restore, reclassify, or change any count.
    
    ---
    
    ## 6. REPROBE WAVE MAPPING — NOTHING ASSIGNED IN THIS DOCUMENT
    
    Per the consolidated execution document §3, the REPROBE wave mapping by target host is:
    
    | REPROBE Wave | 120-WEAK Wave | Target host(s) | Phase 2 chat | FALSE slots covered, by category |
    |---|---|---|---|---|
    | Wave 1 | Wave 1 | Stratex-Server | CHAT-2 | TO_BE_PINNED — UNRECOVERED |
    | Wave 2 | Wave 2 | Oracle Server 1 | CHAT-3 | TO_BE_PINNED — UNRECOVERED |
    | Wave 3 | Wave 3 | IntelX-Server | CHAT-4 | TO_BE_PINNED — UNRECOVERED |
    | Wave 4 | Wave 4 | FRIDAY-Server / FRIDAY / Voice host | CHAT-5 | TO_BE_PINNED — UNRECOVERED |
    | Wave 5 | Wave 5 | VyralX-Server | CHAT-6 | TO_BE_PINNED — UNRECOVERED |
    
    **Do not assign a slot to a REPROBE wave until its CURRENT_HOST is pinned.** That rule is restated here because it is the rule this document exists to enforce: the wave table above stays TO_BE_PINNED until Phase 1 desk work pins each slot's CURRENT_HOST and the Phase 2 Step 2 / Step 4 gates reclassify it NEEDS_REPROBE_UNDER_THE_120_PROGRAMME. Only K reclassified slots enter the waves above, and only after Phase 2 Step 2 and Step 4. A reclassified item does not flip to VERIFIED until its full host-batched REPROBE wave completes. If the 120-WEAK programme's own independent Wave 1–5 numbering differs from the CHAT-2 to CHAT-6 host order above, the target host is authoritative and the wave number is TO_BE_PINNED at pre-flight.
    
    ---
    
    ## 7. WHAT REMAINS AFTER THIS DOCUMENT — HANDOFF
    
    **Established by this document:**
    - The 16 slot identities and demoted statuses, from the pinned demotion commit f7592cdbe (merge 21ae604a via PR #3370, parent 1ae923cb2, diff sha256 11704b77…), cross-checked against hub #3204 comment 7371144815 and `UNIVERSAL_TASKS.yaml` section `batch_2_false_16`; live FALSE count = 16, zero drift (pinning record §5).
    - The CURRENT_HOST determination rule (§2), the demotion-category definitions and evidence rules (§3), and the per-slot Step 1 command classes (§4–§5).
    
    **Still TO_BE_PINNED after this document — to be resolved by the squad's Phase 1 desk work (Step 1 git provenance per item), then Phase 2 live checks:**
    - Per-slot CURRENT_HOST for all 16 slots: TO_BE_PINNED (or NONE_DEPLOYED / NOT_APPLICABLE where §2 so determines, with the reason recorded).
    - Per-slot demotion category (i) / (ii) / (iii) for all 16 slots: UNRESOLVED — TO_BE_PINNED.
    - Per-slot full provenance chain for all 16 slots: PROVENANCE_NOT_ESTABLISHED (full chain) — original claim source, verified full merged SHA / merge commit / repository, and deploy evidence on the current host are all to be established by the command classes in §5.
    - Per-wave slot IDs and per-category counts for REPROBE Waves 1–5: TO_BE_PINNED — UNRECOVERED.
    - P14-10 host name (staleness re-probe, not a FALSE-16 slot): TO_BE_PINNED — UNRECOVERED.
    - 120-WEAK programme Wave 1–5 numbering, if different from the CHAT-2 to CHAT-6 host order in §6: TO_BE_PINNED — UNRECOVERED.
    
    **Next steps in execution order (consolidated document §4):**
    - Phase 1 Desk Work (Steps 1 &amp; 3), T+0 to T+15m, CHAT-1..4: 3 items each, CHAT-5..6: 2 items each. Items failing Step 1 are DEMOTION_CONFIRMED. Step 3 in Phase 1 is provisional paperwork only (see Rule 0.5); its 5 pieces are (1) merged commit; (2) CI run, with POST_HOC_CI substitution allowed if historical CI is missing / expired; (3) deploy proof on the CURRENT host; (4) a genuine behavioural probe, not a /health or 200 OK ping; (5) independent verdict — all valid on the current host and within the 30-day TTL.
    - Sync Barrier, T+15m to T+17m: CHAT-1 collects all Step 1 survivors (about 6–8 items) and routes them by CURRENT_HOST using the active host manifest.
    - Phase 2 Host-Batched Live Checks (Steps 2 &amp; 4 + POST_HOC_CI), T+17m to T+35m: CHAT-2 Stratex-Server; CHAT-3 Oracle Server 1; CHAT-4 IntelX-Server; CHAT-5 FRIDAY-Server; CHAT-6 VyralX-Server; CHAT-1 triggers any needed POST_HOC_CI workflow runs on deployed SHAs.
    - Phase 3 Board Update &amp; Count Post, T+35m to T+40m: CHAT-1 commits YAML board updates (audit_confirmed_2026-12-04 locks, restorations, reclassifications), files the 5-piece audit completion post, and posts the aggregate count-correction line. Verdict labels: CONFIRMED-FALSE = DEMOTION_CONFIRMED; PARTIALLY-SUPPORTED = NEEDS_REPROBE_UNDER_THE_120_PROGRAMME (WEAK); CLAIM-STANDS = DEMOTION_WRONG_RESTORE (restore directly to VERIFIED). Restoration paths: Path A (DEMOTION_WRONG_RESTORE), Path B (NEEDS_REPROBE_UNDER_THE_120_PROGRAMME), Path C (DEMOTION_CONFIRMED, locked with audit_confirmed_2026-12-04).
    
    **Non-author rule (§2.4):** A chat may claim an item only if it did not author that task. A chat can never verify its own earlier verification or audit its own prior work. Enforce non-author eligibility at claim time. No solo runs: all work routes through CHAT-1 as hub; the 6 chats are isolated, with no access to other squads' work.
    
    ---
    
    ## 8. EVIDENCE INDEX
    
    - Demotion diff: `git diff 1ae923cb2 f7592cdbe -- docs/collaboration/WORK_BOARD.yaml` (sha256 11704b77…; working copy /tmp/demote_diff.txt).
    - Demotion-log comment: GitHub API `/repos/surendra2304/FRIDAY-Universe/issues/comments/7371144815` (body sha256 4a4020f6…; working copy /tmp/demote_comment_body.txt).
    - Pre-demotion board: parent commit 1ae923cb2 (sha256 6ff8c713…; /tmp/board_pre56.yaml).
    - Live board: origin/main 96eaa7168, WORK_BOARD.yaml (sha256 1a18933d…; /tmp/board_main.yaml).
    - Programme file: UNIVERSAL_TASKS.yaml sha256 be805bb4… (section `batch_2_false_16`, lines 20385–20863; the 16 audit-FALSE records at lines 20421–20561).
    - Internal tracking ledger: audit_false_16_ledger_2026-12.md, with columns TASK_ID | STEP1_GIT | CURRENT_HOST | STEP2_LIVE | STEP3_5PC_CI | STEP4_BEHAV | PATTERN_CLEARED | FINAL_VERDICT.
    - Probe-as-code Step 4 specification: consolidated execution document §5 — probes are read-only / non-destructive, executed via probes/&lt;TASK-ID&gt;.sh through probe-runner.sh where applicable; a /health check or 200 OK ping does NOT count as a behavioural probe.
    
    **End of Phase 1 desk document — Step 1 git provenance per slot. No slot has a pinned CURRENT_HOST, a pinned demotion category, a REPROBE wave assignment, or a terminal verdict in this document. All three remain TO_BE_PINNED until the squad establishes them with the git evidence specified above.**