RETRIEVAL ITEM 7 (RE-SPECIFIED) — 3 truncated certify claims: prove UNRECOVERABLE_TRUNCATED_SOURCE close from repo history
Proof-Route desk. Date: Sat 2026-12-05.
Re-specifies: Item 7 as specified (commands 53–61, timebox 5:00, hard stop 5:00, from reviews/retrieval-probe-commands-2026-12-05.md).
Preserves: commands 53–61 with the substitution rule amended (section 5); the 5:00 hard stop; the read-only global rules; the PASS-means-CLOSE-confirmed semantics; operator caveat (2) (DISCOVERED_EARLIEST_COMMIT is the oldest commit touching DISCOVERED_BOARD_REL_PATH, taken from the git log output — not invented).
Supersedes: operator caveat (1) — the rule that the operator must substitute "the actual 3 claim identifiers from the certify recovery review" before running commands 54–57 and 60–61. That rule cannot be executed as written (section 1).

1. THE ID PROBLEM, STATED PLAINLY, AND THE RESOLUTION BY RULE
The ID problem: the certify recovery review names NO claim IDs. The review (filed reviews/gemini-memora-certify-recovery-2026-12-04.md, coordinator note, NOT verbatim; Gemini conversation e2bf1ef8209d0b16, window ce16d21b, delivered 2026-12-04 ~12:53 IST) states its verdicts by description only — "3 certify claims existing only in a truncated filing: CLOSE as UNRECOVERABLE_TRUNCATED_SOURCE" — and attaches no identifier to any claim. Its full verdict list is reproduced in section 3; no claim ID appears anywhere in it. The premise that the review supplies the actual 3 claim identifiers is NOT sustained. Operator caveat (1) therefore cannot be executed as written: there is nothing to substitute for TRUNCATED_ID_1/2/3, and the placeholders must never be treated as real IDs or replaced with invented ones.
Resolution — option (B) is chosen: the CLOSE is recorded against the truncated filing as a whole, with ids recorded as NOT_RECOVERABLE_FROM_FILED_SOURCES, and the PASS shape is amended to carry the filing path + sha256 + head + the line numbers of the truncated evidence lines instead of claim IDs. No claim IDs are invented under this option.
Justification (one paragraph): Option (A) cannot be executed without invention. The review names no claim IDs and describes no truncation marker, and — decisively — the review counts seven truncated claims in total (3 to CLOSE and 4 more to RECOVER, strictly timeboxed at 45 minutes), so the filing alone cannot distinguish the 3 CLOSE claims from the 4 RECOVER claims: any marker the sweep invented to pick "the 3" would be a guess, which the global rules forbid, and any IDs it assigned would be fabricated. Option (B) records the CLOSE against the evidence that actually exists — the truncated filing itself, identified by path + sha256 + head + the line numbers of its truncated evidence lines (observable facts, not invented IDs) — and records the IDs as NOT_RECOVERABLE_FROM_FILED_SOURCES, which is the true state: the review names none, and the filing's truncated lines carry none. The sweep still proves the CLOSE from repo history (the filing is truncated and no untruncated source exists in any commit), which is the item's purpose, without inventing a single identifier.

2. PURPOSE (UNCHANGED)
Prove, from repo history, that the 3 certify claims exist only in a truncated filing — that the filing's certify-claim evidence is cut off and no untruncated source for those claims exists in any commit — so the CLOSE as UNRECOVERABLE_TRUNCATED_SOURCE is confirmed. PASS means the CLOSE is confirmed, not that the claims were recovered. Nothing is reconstructed.

3. EVIDENCE ALREADY RECOVERED AND PRESERVED
The certify recovery review as filed (reviews/gemini-memora-certify-recovery-2026-12-04.md, coordinator note, NOT verbatim; Gemini conversation e2bf1ef8209d0b16, window ce16d21b, delivered 2026-12-04 ~12:53 IST). Governing rule from the review: a provenance/evidence line is RECOVERABLE iff it is observable in code, git, CI, or the live service today, or re-measurable today with a new timestamp — otherwise reconstructing it would be fabrication. Verdicts from the review:
- Memora 5-key schema: RECOVER from code/DB (~15 min) — unblocks all 7 Memora designs.
- S1:8002 probe (Memora live state): RECOVER (~10 min).
- Forge :8006 endpoint + test paths: RECOVER from repo/OpenAPI (~15 min).
- Pinned Gitleaks command (SEC-002): RECOVER from CI YAML/Makefile; fallback RECONSTRUCT-WITH-LABEL as a new baseline.
- MEM-008-R1: RECONSTRUCT-WITH-LABEL — split core store vs caller integration (it was misclassified as BLOCKED).
- Wrong-target-service record (IG-WEB-03 class): RECOVER via git blame; CLOSE if provenance is lost.
- 3 certify claims existing only in a truncated filing: CLOSE as UNRECOVERABLE_TRUNCATED_SOURCE.
- 4 more truncated claims: RECOVER, strictly timeboxed (45 min), else CLOSE.
- 11 missing original_evidence_summaries: CLOSE unless raw logs survive.
- Sentinel baselines: RECONSTRUCT-WITH-LABEL (NEW_BASELINE_POST_MOVE) or RECOVER from the metrics store.
These verdicts feed the certify + Set 5 recovery execution (bridge retrieval pass) and the REVISE-application completion for the certify group.
Also preserved: the as-specified commands 53–61 (section 5) and the fact that NO claim IDs exist on file for the 3 claims — the review names none, and no other filed source in this material names them. The 4 RECOVER claims keep their RECOVER disposition under the review's separate verdict (45-min timebox, else CLOSE); Item 7-R does not close them.

4. EXACT EVIDENCE FIELDS REQUIRED (RE-SPECIFIED)
- verdict=CLOSE_UNRECOVERABLE_TRUNCATED_SOURCE_CONFIRMED — PASS means the CLOSE is confirmed, not that the claims were recovered.
- ids=NOT_RECOVERABLE_FROM_FILED_SOURCES — no claim IDs are recoverable from any filed source; no IDs are invented.
- filing=DISCOVERED_BOARD_FILE — the truncated filing's path, found by command 53.
- filing_sha256=SHA256_HEX — the 64-hex sha256 of DISCOVERED_BOARD_FILE (command 59).
- head=HEAD_SHA — the deployed HEAD SHA (command 58).
- truncated_lines=DISCOVERED_TRUNCATED_LINES — the line numbers of the truncated certify-claim evidence lines in DISCOVERED_BOARD_FILE (command 54). Line numbers are observable facts in the file, not invented IDs.
- truncated_line_count=<n> — the number of truncated certify-claim evidence lines observed in the filing, recorded as observed, not assumed to be 3.
- earliest_commit=DISCOVERED_EARLIEST_COMMIT — the oldest commit touching DISCOVERED_BOARD_REL_PATH, taken from the git log output (command 60; operator caveat (2) preserved).
- history_hash=SHA256_HEX — the sha256 of the patch history for the first truncated fragment (command 61), or NO_PATCH_HISTORY if command 61's input is empty (section 5).
No field may be guessed. Any value not in the material is DISCOVERED_* / TO_BE_CITED until the sweep records it.

5. EXACT COMMANDS (53–61, SUBSTITUTION RULE AMENDED PER OPTION (B))
Substitute every DISCOVERED_* token only from the discovery step of this item (command 53 and the reading of the filing in command 54). The placeholder tokens TRUNCATED_ID_1/2/3 are SUPERSEDED and must never be used. In their place, the sweep uses DISCOVERED_TRUNCATED_LINES (line numbers) and DISCOVERED_TRUNCATED_FRAGMENTS (verbatim text fragments, one per truncated line, copied exactly from the filing).
(a) Discovery:
53. (unchanged) find DISCOVERED_BOARD_ROOT -maxdepth 4 -type f -iname '*board*' -o -iname '*cert*' -o -iname '*universal*asks*' ! -path '*/.git/*' | sort — finds the board/certify filing. Sets DISCOVERED_BOARD_ROOT, DISCOVERED_BOARD_FILE, DISCOVERED_BOARD_REL_PATH.
54. (amended — replaces the grep for the placeholder IDs) Locate the truncated certify-claim evidence lines in DISCOVERED_BOARD_FILE and record their line numbers as DISCOVERED_TRUNCATED_LINES, with one verbatim text fragment per line as DISCOVERED_TRUNCATED_FRAGMENTS. Method: grep -n -i 'certify' DISCOVERED_BOARD_FILE to locate the certify claims; among those, identify the evidence lines whose text is cut off (incomplete) and record their line numbers. No grep pattern is defined for truncation — the filing's truncation marker is not in the material; the lines are identified by reading the filing, and the line numbers are observable facts. A DISCOVERED_TRUNCATED_FRAGMENT_N is a verbatim substring of the Nth truncated line, copied exactly from the file (including its cut-off ending), used as the search string in commands 55–57, 60–61. If a fragment contains characters that need shell quoting, quote it exactly (single quotes) and record the exact command used. If no truncated evidence lines are found, record NO_TRUNCATED_LINES_FOUND (section 7) and stop; do not proceed to commands 55–57.
55. (amended) git -C DISCOVERED_BOARD_ROOT log --all --oneline -S "DISCOVERED_TRUNCATED_FRAGMENT_1" -- DISCOVERED_BOARD_REL_PATH — history search for the first truncated line's verbatim fragment.
56. (amended) git -C DISCOVERED_BOARD_ROOT log --all --oneline -S "DISCOVERED_TRUNCATED_FRAGMENT_2" -- DISCOVERED_BOARD_REL_PATH — history search for the second truncated line's verbatim fragment.
57. (amended) git -C DISCOVERED_BOARD_ROOT log --all --oneline -S "DISCOVERED_TRUNCATED_FRAGMENT_3" -- DISCOVERED_BOARD_REL_PATH — history search for the third truncated line's verbatim fragment. Rule: one git log -S runs per truncated line recorded in command 54. If more than 3 truncated lines are found, repeat this command for each additional line (recorded as 57a, 57b, ...). If fewer than 3 are found, run one per line found and record the count as observed.
(b) Exact read commands (confirm truncation across earliest and latest commits without inventing text):
58. (unchanged) git -C DISCOVERED_BOARD_ROOT rev-parse HEAD — records head.
59. (unchanged) sha256sum DISCOVERED_BOARD_FILE — records filing_sha256.
60. (amended) git -C DISCOVERED_BOARD_ROOT show DISCOVERED_EARLIEST_COMMIT:DISCOVERED_BOARD_REL_PATH | grep -n -C 5 -E 'DISCOVERED_TRUNCATED_FRAGMENT_1|DISCOVERED_TRUNCATED_FRAGMENT_2|DISCOVERED_TRUNCATED_FRAGMENT_3' — show the earliest commit's version of the board file and grep for the verbatim truncated fragments with 5 lines of context, to confirm the earliest version is also truncated. DISCOVERED_EARLIEST_COMMIT is the oldest commit touching DISCOVERED_BOARD_REL_PATH, taken from the git log output — not invented. Extend the pattern with each additional fragment if more than 3 truncated lines exist; use only the fragments recorded if fewer exist.
61. (amended) git -C DISCOVERED_BOARD_ROOT log -p --all -S "DISCOVERED_TRUNCATED_FRAGMENT_1" -- DISCOVERED_BOARD_REL_PATH | sha256sum — the patch-history hash for the first truncated fragment. If additional fragments were searched, record each one's log -p hash as well (same form). If the log -p output is empty (no patch history for the fragment), record history_hash=NO_PATCH_HISTORY and do NOT file the empty-input hash.

6. ACCEPTANCE CRITERIA FOR ITEM-7-R PASS (PASS MEANS THE CLOSE IS CONFIRMED)
Record: ITEM-7-R PASS | verdict=CLOSE_UNRECOVERABLE_TRUNCATED_SOURCE_CONFIRMED | ids=NOT_RECOVERABLE_FROM_FILED_SOURCES | filing=DISCOVERED_BOARD_FILE | filing_sha256=SHA256_HEX | head=HEAD_SHA | truncated_lines=DISCOVERED_TRUNCATED_LINES | truncated_line_count=<n> | earliest_commit=DISCOVERED_EARLIEST_COMMIT | history_hash=SHA256_HEX.
All of the following must hold: (a) The filing is identified: DISCOVERED_BOARD_FILE found by command 53, filing_sha256 recorded (command 59), head recorded (command 58). (b) The filing contains truncated certify-claim evidence lines: DISCOVERED_TRUNCATED_LINES recorded (command 54), with truncated_line_count recorded as observed, not assumed to be 3. (c) History search completed: git log -S run for each truncated line's verbatim fragment (commands 55–57, plus additional lines if more than 3), and the patch history hashed (command 61). (d) No untruncated source found: every commit listed by the history search, and the earliest commit's version of the filing (command 60), shows only truncated text for those claims — no commit contains the full (untruncated) claim evidence. (e) The CLOSE is recorded against the filing as a whole, with ids=NOT_RECOVERABLE_FROM_FILED_SOURCES. (f) The 4 RECOVER claims are not closed by this item; they keep their RECOVER disposition under the review's separate verdict (45-min timebox, else CLOSE).

7. WHAT STILL COUNTS AS FAIL (SPECIFIC TOKENS REPLACING THE COMBINED TOKEN)
The as-specified FAIL line (ITEM-7 FAIL | reason=UNTRUNCATED_SOURCE_FOUND_REOPEN_REQUIRED_OR_BOARD_FILE_MISSING_OR_TIMEBOX_5M | elapsed=MM_SS) is preserved as the baseline shape; the specific tokens below replace its single combined token. Record: ITEM-7-R FAIL | reason=<token> | filing=<DISCOVERED_BOARD_FILE or NOT_FOUND> | elapsed=MM_SS | last_verified=<last verified discovery path>.
- UNTRUNCATED_SOURCE_FOUND_REOPEN_REQUIRED — an untruncated version of a certify claim's evidence appears in any commit (the CLOSE is not confirmed; the claim must be reopened for recovery).
- BOARD_FILE_MISSING — command 53 finds no board/certify filing under DISCOVERED_BOARD_ROOT (no DISCOVERED_BOARD_FILE can be set).
- NO_TRUNCATED_LINES_FOUND — the filing is found but contains no truncated certify-claim evidence lines (the premise that the filing is truncated is not sustained by the filing itself).
- HISTORY_NOT_SEARCHABLE — the board file's history cannot be searched (the filing is not in git, or no commits touch DISCOVERED_BOARD_REL_PATH, so DISCOVERED_EARLIEST_COMMIT cannot be determined and the history proof cannot be completed).
- TIMEBOX_5M_EXCEEDED — 5:00 elapsed; stop immediately; record the last verified discovery path; advance to Item 8.
A FAIL on Item 7-R files as a blocked_source entry with the exact reason token, never as a guessed value, and the sweep advances to Item 8. No retry in the same sweep.

8. WHAT THE SWEEP MUST NOT DO
- Never grep for the literal placeholder tokens TRUNCATED_ID_1, TRUNCATED_ID_2, TRUNCATED_ID_3 as if they were real IDs. Commands 54–57 and 60–61 as originally written are superseded; the amended commands use verbatim fragments from the filing.
- Never invent claim text.
- Never reconstruct the claims from memory.
- Never treat the placeholders as real IDs or substitute IDs from the certify recovery review (it names none).
- Never invent a truncation marker, a claim ID, or a distinction between the 3 CLOSE claims and the 4 RECOVER claims from the filing alone.
- Never reconstruct the claims from the review's verdicts (the review's "3" is a count, not an identification).
- Never file the empty-input hash e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 as a hash of anything (not as history_hash, not as filing_sha256, not as a response hash). If command 61's input is empty, record history_hash=NO_PATCH_HISTORY.

9. RULES (PRESERVED) AND CONTEXT
- 5:00 hard stop preserved. Stop at 5:00 elapsed, never invent or reconstruct missing claim text; if all commits show only truncated text log ITEM-7-R PASS (CLOSE confirmed); if untruncated text appears log ITEM-7-R FAIL with reason UNTRUNCATED_SOURCE_FOUND_REOPEN_REQUIRED; otherwise log ITEM-7-R FAIL with the specific token and advance to Item 8.
- Read-only global rules: No POST/PUT/DELETE, no disk writes or redirects, no service restarts/reloads, no .env or credential reads, no pytest, no guessing file/table/column names or endpoints. Substitute every DISCOVERED_* token only from the discovery step of this item. Record value + source path + sha256 hash on PASS, or FAIL with the specific reason.
- Sequencing: Item 7 runs after Item 6 and before Item 8; no retry in the same sweep.
- No /health: Item 7 has no live HTTP probe; /health is never PASS evidence and never a probe target for this item.
- Empty-input hash: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 is never filed as a hash of anything.
- Context: Item 3 certified (router-path-only); Items 1/2/4/5 re-specified; Item 6 PASSED; overall STILL NOT CERTIFIED END-TO-END. This re-specification fixes Item 7's ID question by rule for the next sweep; it does not change any other item, and it invents no claim ID, no claim text, and no truncation marker.
