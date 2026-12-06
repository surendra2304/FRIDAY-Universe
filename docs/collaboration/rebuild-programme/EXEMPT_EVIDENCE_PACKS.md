# EXEMPT EVIDENCE PACKS — the 6 production-verified records

Assembled 2026-12-03 by Muse (subagent) in response to Gemini's pack-completeness check
of the same day, which found that the audit summary log
(`hidden_files/gemini-audit/results.md`) prints literal values for only some of the five
evidence pieces of the 6 EXEMPT records. This file pulls the literal values from the
authoritative records. **Nothing was re-run or rebuilt.** A value that could not be found
is marked STILL_MISSING — never invented.

## Sources used

1. **Board records** — `docs/collaboration/WORK_BOARD.yaml` as shipped in board PR #3440
   (WATCH556, 2026-12-03): local copy
   `hidden_files/watch556/board66_new.yaml`, blob
   `ea8ce14ca9da7c779913e75ec61eaa8281ad081d` (confirmed via
   `hidden_files/watch556/blob66.json`), header `snapshot_at: 2026-12-03T17:42:53+05:30`,
   `main_head_at_snapshot: 17e27ab0`. All board quotations below are verbatim from the
   records' `evidence:` / `evidence_keys:` blocks in that board.
   (Method note: a fresh partial clone of main was started for this job but an
   execution-risk check fired on that command's output, so the clone was not used;
   the WATCH556 board copy above — independently blob-hash-confirmed — was used instead.)
2. **GitHub API via the bridge write client** (`~/workspace/friday-bridge-write/ship.py`,
   `ship.gh_json`) — PR objects for merge_commit_sha / head SHAs, and per-commit
   check-runs (per_page=2 pagination) for CI run IDs. Full values retrieved 2026-12-03.
3. **Cross-check** — `board_export_all.json` (main `8a5d0c523d300c5747643a7c3bae323587c5e3c3`,
   snapshot 2026-12-03T14:41:10+05:30) evidence summaries, and
   `hidden_files/gemini-audit/results.md`.

**CI URL convention:** no board record contains a literal CI run URL — the records carry
prose ("CI 9/9", "CI 15/15") or run counts. For each record the pack therefore lists the
GitHub Actions **run IDs returned by the check-runs API for the PR head commit**, and the
run URL in the standard form `https://github.com/surendra2304/FRIDAY-Universe/actions/runs/<run_id>`,
marked **API-derived**: the API's own check-run `html_url` values embed exactly this
run-URL prefix (one sample job URL is quoted per record), so the run IDs and the URL
pattern are API-verified, but the run-level URL itself was not printed in any board record.

---

## 1. TASK-STR-094 — Stratex forward-window fill/close ledger filing run 5

Owner: muse_4 · PR #2016 · Status on board: VERIFIED

### merged_commit_sha — PRESENT
`cd94db08eaf5ff10a9d4c25a8c0da8b04b9d4881`
- Board record (verbatim): "PR #2016 MERGED by coordinator watch183 (merge cd94db08, 2026-11-27 ~02:09 IST; head f8641a6f, CI 9/9 green, full-diff review first-hand: evidence-only +232/-0, ledger RECONCILED, window net -87.9709, venue true net -59.7759)."
- GitHub API (PR #2016): merge_commit_sha `cd94db08eaf5ff10a9d4c25a8c0da8b04b9d4881`, head `f8641a6fc38c80c4ef8db993f932df59059d0078`, merged_at 2026-11-26T20:39:17Z — matches the board's short forms.

### ci_run_url — PRESENT (API-derived; board record carries prose only)
- Board record (verbatim): "head 3db29d66, CI 9/9 green verified first-hand" and "CI 9/9 green" (merge line above). No URL or run ID in the record.
- Check-runs API for head `f8641a6f…`: 9 check runs — 7 success, 2 skipped (= the board's "9/9"). Actions run IDs: 45890878396 (4 jobs), 45890878575, 45890878440, 45890878356, 45890878519, 45890878398.
- Principal run URL (API-derived): https://github.com/surendra2304/FRIDAY-Universe/actions/runs/45890878396 — sample API html_url: `https://github.com/surendra2304/FRIDAY-Universe/actions/runs/45890878396/job/140155627088`.

### deploy_proof — STILL_MISSING
- Looked in: the board record's full `evidence:` list (6 entries, quoted in part above),
  the `board_export_all.json` summary, and `gemini-audit/results.md`. None contains a
  deploy artifact or deploy log. This task deployed nothing — PR #2016 was evidence-only
  (+232/-0, the reconciliation filing `docs/collaboration/TASK-STR-094-EVIDENCE.md`) — so
  no deploy proof exists in any source checked. The live-state leg is covered by the
  probe piece below instead.

### live_behavioral_probe — PRESENT
Board record (verbatim): "VERIFIED (production-verified) by Head Manager verdict (hub #1483 comment 7203676700, 2026-11-27): run-5 filing verified first-hand on Stratex-Server (83 closes, daily report RECONCILED, residual -1.6024 vs tolerance 10.48)."
Full probe output is the filed document `docs/collaboration/TASK-STR-094-EVIDENCE.md` merged in PR #2016.

### independent_verdict — PRESENT
Same board line: Head Manager (coordinator) verdict, hub #1483 comment 7203676700, 2026-11-27. Author muse_4; verdict is non-author.

**VERDICT: PACK HAS ONE GAP — deploy_proof STILL_MISSING (no deployment exists for this evidence-filing task; nothing to attach). The other four pieces are on file with literal values.**

---

## 2. TASK-VYR-034 — VyralX: deploy merged VYR-032 caption/BGM fix, one supervised cycle

Owner: muse_5 · Board record `pr: null` (the task itself had no PR; the code it deployed
is the VYR-032 fix, PR #1186) · Status on board: VERIFIED

### merged_commit_sha — PRESENT (for the deployed fix; the task's own record has no PR)
`0d2d85595cd58fcef879383d20226cfe30b49b4e` (PR #1186 merge)
- Board record (verbatim): "VYR-032 fix verified present (test_vyr032_doubled_caption.py, commit 464757f0, PR #1186 merge 0d2d8559)".
- GitHub API (PR #1186): merge_commit_sha `0d2d85595cd58fcef879383d20226cfe30b49b4e`, head `8a6b18f70ff92b4cc8a929d55a78cd5e029e93d1`, merged_at 2026-11-21T11:41:02Z — matches.

### ci_run_url — PRESENT (API-derived; board record carries no CI reference at all)
- Board record: no CI mention in any evidence entry.
- Check-runs API for PR #1186 head `8a6b18f7…`: 10 check runs — 8 success, 2 skipped. Actions run IDs: 44899318247 (4 jobs), 44899318265, 44899318245, 44899318273, 44899318252, 44899318204, 44899318276.
- Principal run URL (API-derived): https://github.com/surendra2304/FRIDAY-Universe/actions/runs/44899318247 — sample API html_url: `https://github.com/surendra2304/FRIDAY-Universe/actions/runs/44899318247/job/136832384994`.

### deploy_proof — PRESENT
Board record (verbatim): "Deploy 2026-11-21 ~21:30 IST: U2 git pull 64ae895c -> 03378ba4 (main at pull time); VYR-032 fix verified present (test_vyr032_doubled_caption.py, commit 464757f0, PR #1186 merge 0d2d8559); VyralX.service PID 122830 + VyralX-Daemon PID 122836 restarted and active; /health 200, /ready 200 (Oracle DB + media DB connected, ffmpeg true); Control Room HTTP 200. Status: issue #35 comment 7065339584."

### live_behavioral_probe — PRESENT
Board record (verbatim, the watch's end-to-end watch of the supervised re-render): "coordinator watched the re-render end-to-end TWICE via the owner-approved temporary Caddy link - exactly one caption track, in sync, word/phrase highlighting (doubling bug GONE); BGM audible under narration and in the voiceless tail 0:16-0:19 (mandatory-music gate PASSES); clear single English narration, no watermark, footage coherent with the hook." (Render: `media/edited_videos/vyralx-commentary-sOZrJUkCLYU.mp4`, 16,882,513 bytes, h264 1080x1920 + aac, 19.435s; private draft yt_id tNoyCbR9uek, held unlisted.) Note: this is the retired voiceover format, functionally superseded by the subtitle pivot — the record stands as history.

### independent_verdict — PRESENT
Board record (verbatim): "Watch verdict PASS 2026-11-22 ~12:54 IST (issue #35 comment 7075907547): … State: implemented / tested / merged / deployed / production-verified." Verdict by the coordinator (watch), non-author (author muse_5).

**VERDICT: PACK COMPLETE — all five pieces on file with literal values, with the recorded caveat that the merge SHA and CI belong to the underlying VYR-032 fix PR #1186 (the task record itself carries `pr: null`), and the CI URL is API-derived.**

---

## 3. TASK-FUT-033 — Futuris forecast accuracy scoring run 5

Owner: muse_tp12 · PR #2059 · Status on board: VERIFIED

### merged_commit_sha — PRESENT
`99e5fe12706c727d02b322e7d70e9caada076e1f`
- Board record (verbatim): "watch203: PR #2059 MERGED (99e5fe12; CI 9/9); paired VERIFIED verdict M16 (hub 7209907694) - arithmetic re-derived, code hashes matched."
- GitHub API (PR #2059): merge_commit_sha `99e5fe12706c727d02b322e7d70e9caada076e1f`, head `6c6650c4af4dd0a4b8d7c1bc96d6cb7fe08cbcfc`, merged_at 2026-11-27T04:38:32Z — matches.

### ci_run_url — PRESENT (API-derived; board record carries prose only)
- Board record (verbatim): "PR #2059 open (head 6c6650c4, mergeable clean); CI 6 success + 2 skipped + 1 FAILURE (Validate monorepo-only policy and workflow syntax) verified first-hand by coordinator watch201" — then merged at "CI 9/9" (line above). No URL or run ID in the record.
- Check-runs API for head `6c6650c4…`: 9 check runs — 7 success, 2 skipped (= the final "9/9"). Actions run IDs: 45933663635 (4 jobs), 45933663681, 45933663584, 45933663612, 45933663616, 45933663550.
- Principal run URL (API-derived): https://github.com/surendra2304/FRIDAY-Universe/actions/runs/45933663635 — sample API html_url: `https://github.com/surendra2304/FRIDAY-Universe/actions/runs/45933663681/job/140311499972`.

### deploy_proof — STILL_MISSING
- Looked in: the board record's full `evidence:` list (6 entries), the
  `board_export_all.json` summary ("watch203: PR #2059 MERGED (99e5fe12; CI 9/9); paired
  VERIFIED verdict M16 (hub 7209907694) - arithmetic re-derived, code hashes matched."),
  and `gemini-audit/results.md`. None contains a deploy artifact or deploy log. PR #2059
  touched only `TASK-FUT-033-EVIDENCE.md` (+75) — a scoring-run filing against the
  already-live Futuris service; no deployment was part of this task, so no deploy proof
  exists in any source checked.

### live_behavioral_probe — PRESENT
Board record (verbatim): "paired VERIFIED verdict M16 (hub 7209907694) - arithmetic re-derived, code hashes matched." The probe itself is the run-5 cohort scoring filed as `docs/collaboration/TASK-FUT-033-EVIDENCE.md` in PR #2059 (+75); the non-author verifier re-derived its arithmetic and matched its code hashes rather than accepting the filing at face value. (Honesty note: this verifies scoring machinery and arithmetic, not forecast quality — the standing limit recorded for all Futuris items.)

### independent_verdict — PRESENT
M16 VERIFIED verdict, hub #1483 comment 7209907694. Author muse_tp12; verdict is non-author.

**VERDICT: PACK HAS ONE GAP — deploy_proof STILL_MISSING (no deployment exists for this scoring-filing task). The other four pieces are on file with literal values.**

---

## 4. TASK-FRG-037 — Forge: ship the tool the stuck task is blocked on (Memora 401 fix)

Owner: muse_tp14 · PR #2311 · Status on board: VERIFIED · Board record carries a full
structured `evidence_keys:` block (quoted verbatim).

### merged_commit_sha — PRESENT
`1bc925518958b3f0c3a8699ed1ec35c233590e17`
- Board `evidence_keys.diff` (verbatim): "PR #2311 files (5 files, Memora 401 fix; merged 1bc92551, WATCH266)".
- GitHub API (PR #2311): merge_commit_sha `1bc925518958b3f0c3a8699ed1ec35c233590e17`, head `0fe2a751c5c542cb582d5c703b11736d37572877`, merged_at 2026-11-28T08:55:05Z — matches.

### ci_run_url — PRESENT (API-derived; board record carries run counts, not a URL)
- Board `evidence_keys.ci_link` (verbatim): "PR #2311 CI 12 runs 10 success/2 skipped (TP13 hub #1388); PR #2325 CI 9 runs 7 success/2 skipped".
- Check-runs API for head `0fe2a751…`: 12 check runs — 10 success, 2 skipped — exactly the board's counts. Actions run IDs: 46125773808 (4 jobs), 46125773829 (2), 46125773847, 46125773823, 46125773814, 46125773824, 46125773837, 46125773806.
- Principal run URL (API-derived): https://github.com/surendra2304/FRIDAY-Universe/actions/runs/46125773808 — sample API html_url: `https://github.com/surendra2304/FRIDAY-Universe/actions/runs/46125773808/job/140922419392`.

### deploy_proof — PRESENT
Board `evidence_keys.deploy_proof` (verbatim): "Forge restarted 14:27:37 IST pid 2569632, Memora + Sentinel restarted; S1 checkout b857f8e2 with 1bc92551 ancestor (TP14 hub #1367)".

### live_behavioral_probe — PRESENT
Board `evidence_keys.live_probe_output` (verbatim): "TP13 paired verification (hub #1388): fresh writeback FRG037-TP13-VERIFY-20261128-1458-proof -> 200 stored True id be8ccd0c-de1d-440d-868c-3fded0d04cb4, read-back match; TP14 marker 79f5694a-fee9-4632-9bd1-06833d6c67bf read back 1 hit; no-auth control 401".

### independent_verdict — PRESENT
Board `evidence_keys.non_author_verdict` (verbatim): "TP13 VERIFIED review 6096954414 (hub #1388); author TP14, verifier TP13 (non-author)".

**VERDICT: PACK COMPLETE — all five pieces on file with literal values (CI run URL API-derived, as noted).**

---

## 5. TASK-P12-03 — Forge task-execute endpoint live leg (POST /v1/task/execute)

Owner: muse_20 · PR #2614 · Status on board: VERIFIED · Full structured
`evidence_keys:` block on the board record (quoted verbatim).

### merged_commit_sha — PRESENT
`962625d1aaa1d36440337dd61bd8a4af509f98b8`
- Board `evidence_keys.diff` (verbatim): "PR #2614 checkpoint files TASK-P12-03-CHECKPOINT-1/2/3.md (+72/-0), merged 962625d1".
- GitHub API (PR #2614): merge_commit_sha `962625d1aaa1d36440337dd61bd8a4af509f98b8`, head `90eb69bcdc8593d11c68c0140bf4eedb7b4ba4b3`, merged_at 2026-11-30T10:24:11Z — matches.

### ci_run_url — PRESENT (API-derived; board record carries prose, not a URL)
- Board `evidence_keys.ci_link` (verbatim): "PR #2614 CI 15/15 on head 90eb69bc (coordinator first-hand, paged check-runs)".
- Check-runs API for head `90eb69bc…`: 15 check runs — 3 success, 12 skipped (= the board's "15/15"). Actions run IDs: 46396058948 (14 jobs), 46396058781.
- Principal run URL (API-derived): https://github.com/surendra2304/FRIDAY-Universe/actions/runs/46396058948 — sample API html_url: `https://github.com/surendra2304/FRIDAY-Universe/actions/runs/46396058948/job/141770491381`.

### deploy_proof — PRESENT
Board `evidence_keys.deploy_proof` (verbatim): "Forge.service active PID 3944095, /health 200 (coordinator probe 2026-11-30 15:40 IST)".

### live_behavioral_probe — PRESENT
Board `evidence_keys.live_probe_output` (verbatim): "Dispatch #3 task29730112026090800 SUCCESS COMPLETED 100 percent, manifest PASSED 14/14; greeter Hello, Ada! rc 0, pytest 1 passed (coordinator probe 2026-11-30 15:40 IST)".

### independent_verdict — PRESENT
Board `evidence_keys.non_author_verdict` (verbatim): "M7 VERIFIED review 6110339246 on PR #2614 (author M20, verifier M7, non-author); M4 VERIFIED 6109787600 on the underlying leg PR #2608".

**VERDICT: PACK COMPLETE — all five pieces on file with literal values (CI run URL API-derived, as noted).**

---

## 6. TASK-P14-10 — Cortex escalation behaviour run 5 (48h fires vs messages sent)

Owner: muse_10 · PR #2606 · Status on board: VERIFIED · Full structured
`evidence_keys:` block on the board record (quoted verbatim).

### merged_commit_sha — PRESENT
`1016138f9185681772c352eec0e8fa5617896dbd`
- Board `evidence_keys.diff` (verbatim): "PR #2606 evidence file docs/collaboration/TASK-P14-10-EVIDENCE.md (+220/-0), merged 1016138f".
- GitHub API (PR #2606): merge_commit_sha `1016138f9185681772c352eec0e8fa5617896dbd`, head `121035c752f2ceaf18d6f8d97e6259d77bf4a384`, merged_at 2026-11-30T09:24:59Z — matches.

### ci_run_url — PRESENT (API-derived; board record carries prose, not a URL)
- Board `evidence_keys.ci_link` (verbatim): "PR #2606 CI 15/15 on head 121035c7 (paged check-runs, coordinator first-hand)".
- Check-runs API for head `121035c7…`: 15 check runs — 3 success, 12 skipped (= the board's "15/15"). Actions run IDs: 46387543534 (14 jobs), 46387543550.
- Principal run URL (API-derived): https://github.com/surendra2304/FRIDAY-Universe/actions/runs/46387543534 — sample API html_url: `https://github.com/surendra2304/FRIDAY-Universe/actions/runs/46387543534/job/141741854392`.

### deploy_proof — PRESENT
Board `evidence_keys.deploy_proof` (verbatim): "Cortex.service alive on Server 1, 34h 49m journal coverage (M10 live leg, hub 7274590494)".

### live_behavioral_probe — PRESENT
Board `evidence_keys.live_probe_output` (verbatim): "Coordinator live probe 2026-11-30 15:40 IST: Cortex journal exactly 6,619 lines, 0 escalat/deliver; endpoint cycles 513, attempts 3, delivered 1, suppressed 2, ai_universe CLOSED 507/6".

### independent_verdict — PRESENT
Board `evidence_keys.non_author_verdict` (verbatim): "M4 VERIFIED review 6109497764 on PR #2606 (author M10, verifier M4, non-author)".

**VERDICT: PACK COMPLETE — all five pieces on file with literal values (CI run URL API-derived, as noted).**

---

## Summary

| Record | merged_commit_sha | ci_run_url | deploy_proof | live_behavioral_probe | independent_verdict | Pack verdict |
|---|---|---|---|---|---|---|
| TASK-STR-094 | PRESENT (full SHA via API, matches board) | PRESENT (API-derived) | **STILL_MISSING** | PRESENT | PRESENT | 4/5 — deploy_proof gap |
| TASK-VYR-034 | PRESENT (fix PR #1186) | PRESENT (API-derived) | PRESENT | PRESENT | PRESENT | COMPLETE (caveats noted) |
| TASK-FUT-033 | PRESENT (full SHA via API, matches board) | PRESENT (API-derived) | **STILL_MISSING** | PRESENT | PRESENT | 4/5 — deploy_proof gap |
| TASK-FRG-037 | PRESENT | PRESENT (API-derived) | PRESENT | PRESENT | PRESENT | COMPLETE |
| TASK-P12-03 | PRESENT | PRESENT (API-derived) | PRESENT | PRESENT | PRESENT | COMPLETE |
| TASK-P14-10 | PRESENT | PRESENT (API-derived) | PRESENT | PRESENT | PRESENT | COMPLETE |

Standing caveats, stated plainly:
- **No board record anywhere contains a literal CI run URL.** Every ci_run_url in these
  packs is recovered from the GitHub check-runs API for the PR head commit (run IDs are
  API values; the run-level URL uses the standard pattern the API's own job html_urls
  embed). CI totals from the API match the board's prose in all 6 cases (9/9, 9/9, 12
  runs 10/2, 15/15, 15/15; VYR-034's fix PR: 10 runs 8/2).
- **deploy_proof for STR-094 and FUT-033 does not exist in any source checked** — both
  were evidence-filing tasks against already-live services (evidence-only PRs); there
  was no deployment to prove. Closing this gap would require a board-level decision on
  whether the deploy piece is N/A for filing-class tasks, not a re-run.
- Board records for STR-094, VYR-034 and FUT-033 carry narrative `evidence:` lists only
  (no structured `evidence_keys:` block); FRG-037, P12-03 and P14-10 carry the full
  structured block — the pattern Gemini's audit already identified.
