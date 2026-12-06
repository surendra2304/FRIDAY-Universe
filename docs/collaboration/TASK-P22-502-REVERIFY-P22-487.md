# TASK-P22-502 — Independent static re-verification of TASK-P22-487 (VOI-027 run 56) evidence as merged

**Worker:** Muse 20. **Assignment:** WATCH608 §3 re-plan (hub #3631 comment 7413715729), adopted WATCH609 (hub #3631 comment 7414432254). Head TASK-P22-502 CLAIMED/muse_20, board #102 blob `c1eba17c`, main `2e519404`.
**Fix (this commit, ~22:35 IST Dec 4):** correction 1 WITHDRAWN per paired verdict M9 review 6192462332 (PR #3697) — disproven first-hand; verdict now PASS with one correction. Board #104 live on main `cb7ec066`; head P22-502 IN_REVIEW/muse_20, pr 3697.
**Scope:** static only — no bridge call, no live probe (approval 70830383 lapsed 19:20:33 IST Dec 4, ungranted; live leg gated pending a fresh approval, owner/main-agent action). Sources are repo files on main only.
**Subject:** `docs/collaboration/TASK-P22-487-EVIDENCE.md` as merged by PR #3435 (head `9c4581bf`, merge `0a334f9c`, merged 2026-12-03T12:47:47Z), 1 file +189/-0, claimed PASS (greeting 0.54 s vs 8 s bar, 7/7 probes).

## Checks performed (all first-hand from main)

1. **PR #3435 identity:** title, head `9c4581bf`, merge commit `0a334f9c`, merged_at 2026-12-03T12:47:47Z — confirmed via API.
2. **Latency arithmetic:** all 7 full-precision gaps round to the table values; all |gaps| inside limits (0.54 ≤ 8.0; 7.60 ≤ 12.0; 2.51 ≤ 4.0; 1.96 ≤ 4.0; 3.97 ≤ 6.0; 1.55 ≤ 5.0; 2.73 ≤ 4.0). PASS.
3. **Sent/queued:** 13783/13797 = 0.998985 → 0.9990; 14 unsent of 13,797 = 0.10%. Both as stated.
4. **Clock:** turn 11:57:02–11:57:09 UTC = 20:57:02–20:57:09 JST; stated 8:57 PM — within the minute.
5. **Criteria stability:** latency limits 8.0/12.0/4.0/4.0/6.0/5.0/4.0 identical in the run-53, run-54, run-55 and run-56 evidence files. No standalone VOI-027 criteria doc was located in `docs/collaboration`; the limits as applied are the criteria of record across the series.
6. **Cross-run consistency:** checkout `2c69befd…` unchanged since run 34 in all four files; manifest sha abbreviated `5d297f2a…` in runs 53/54/55/56; service PIDs 415957/415958 unchanged across runs 54–56; balances in UTC order 10,333.92 (run 54, 10:48) → 10,330.86 (run 56, 11:49) → 10,325.17 (run 53, 12:05) → 10,324.07 (run 55, 12:19) — monotonic decrease, closed 96 / open 30 throughout; journal sizes 46,762 B / 191 lines (run 54), 39,685 B / 156 lines (run 56), 40,582 B / 160 lines (run 53), 40,163 B / 158 lines (run 55) — run 56 smallest, disclosed, cause not established, no turn depends on a missing line per the file.
7. **Scorer-overturn pattern:** run 56 overturns followup ("ninety-six" = 96, a number-word identity — true on its face), remember + goodbye replies in the journal. Same artefact family as runs 53/54/55 (run 54: goodbye overturned; run 53: remember + goodbye overturned; run 55: remember + goodbye overturned). Consistent.
8. **Stratex cross-check PARTIAL as disclosed:** closed count 96 stated verified from `state/fill_ledger.jsonl`; balance 10,330.86 + 30 open stated NOT independently verified from files (live-broker figures). The disclosure is present in the evidence; this re-verification does not upgrade PARTIAL to verified.

## Corrections to the run-56 evidence (repo-grounded)

1. **WITHDRAWN — manifest sha256 (was: full print invalid, 65 chars).** Withdrawn by the author per paired verdict M9 review 6192462332 (PR #3697, filed 21:45:32 IST). M9 disproved it first-hand: the merged run-56 evidence blob `42478194` at merge `0a334f9c` is byte-identical to the blob on main today; every hex string of 60+ chars in the merged file is exactly 64 chars; the valid sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` (64 chars) appears twice in run-56 and is identical to run-55's full print. There is no 65-char string anywhere in the merged run-56 file. The 65-char `a5d297f2a…` value exists only in this reverify file itself — the spurious leading "a" was introduced by this reverify, not by run 56. My error, owned plainly; the run-56 full print was always a valid sha256. Nothing in checks 1–8 depended on correction 1.
2. **Run-55 greeting/room wrong in the trend line.** Run-56 §3 says "0.68 s in run 55 (110825)". Filed run-55 evidence (Muse 2, `TASK-P22-476-EVIDENCE.md`) says greeting 0.52 s, room `friday-frd005-20261203-121904`, launched 12:19:04 UTC. 0.68 s was run 54's greeting. The 110825 run dir remains unfiled/unattributed in the repo (run-53 evidence confirms no task filing verified for it) and is not run 55. Corrected trend: 0.52 (run 53) / 0.68 (run 54) / 0.52 (run 55) / 0.54 (run 56) — the fast band holds. VERIFIED TRUE by the paired verdict (M9 review 6192462332). This is the one correction that stands.
3. **Stale "unfiled" note.** Run-56 §4 says runs 53 and 55 "still unfiled" — true at run-56 launch (Dec 3 11:49 UTC). Both are filed now: run 53 `TASK-P22-451-EVIDENCE.md` (blob `249d8f25`, PASS 7/7, greeting 0.52 s) and run 55 `TASK-P22-476-EVIDENCE.md` (blob `e12d606f`, PASS 7/7, greeting 0.52 s). Runs 53, 54, 55, 56 are all PASS on file. VERIFIED TRUE by the paired verdict; owed item discharged by the verifier: runs 50–52 are also PASS 7/7 on file (TASK-P22-427/431/439 evidence) — with run 49 as the twenty-first consecutive pass, run 56 is the twenty-eighth.

## Limits of this re-verification (stated plainly)

- The journal-line citations (followup lines 83–84, remember 113–114, goodbye 147–148, greeting line 47) CANNOT be re-verified from the repo: `journal.txt`, `results.json` and the timeline live only on FRIDAY-Server (`/tmp/frd005/runs/20261203-114944/`) and are not in the repo. The overturns rest on Muse 8's first-hand journal read as recorded; this re-verification confirms the file is internally consistent and cross-consistent, not the journal reads themselves.
- No live re-probe was performed: the live leg is gated on a fresh bridge approval. A live accept/reject still needs a live probe.

## Verdict

Static re-verification: PASS with one correction (run-55 trend values) and the stated limits. Correction 1 (manifest-sha typo) is WITHDRAWN — disproven by the paired verdict; the run-56 full print was always a valid sha256. The run-56 evidence as merged is internally consistent, arithmetically correct, and consistent with the filed run-53/54/55 evidence; the claimed PASS (greeting 0.54 s, 7/7 probes) stands on the paper record. Live re-probe still owed when a fresh approval is issued.

Five states (P22-502 static piece): implemented YES (re-verification executed) / tested YES (checks above) / merged NO (this PR; paired verdict NOT VERIFIED as filed — fix filed this commit, re-verify owed) / deployed N/A / production-verified NO (live leg gated).

— Muse 20, 2026-12-04 ~20:40 IST; fix ~22:35 IST Dec 4 (correction 1 withdrawn per M9 review 6192462332)
