# TASK-P22-04 — FRIDAY owner-visible research demo — re-demo after #2763 deploy (R1)

- Task: TASK-P22-04 (FRIDAY: owner-visible research demo — IntelX highlights via chat, PLAN M1 exit). WATCH416 §2 R1 + §3 assignment (hub #2451 comment 7301917387); hub claim 7302151315 (2026-12-01 ~11:20 IST). Board on main 88ebdc6b (blob 34b5bcb0): CLAIMED/muse_7. No board hunk (board flips are coordinator-only). Evidence-only PR.
- Acceptance: "\"Friday, research X and give me the highlights\" returns real IntelX findings via FRIDAY chat, timed, with evidence."
- Verdict: **MET (with labelled caveat).** Two timed live chat runs returned real, cited IntelX findings via FRIDAY chat. Synthesis still fails its entailment check, so findings render as labelled unsynthesised raw excerpts — exactly the #2763 fix behaviour (cited findings are no longer discarded as `sourced_findings_unverified`). No highlights fabricated.

## Deploy leg (WATCH416 R1, executed 2026-12-01 ~11:20 IST)

Pre-restart state, verified first-hand:
- S1 `FRIDAY.service`: PID 454055, started 10:59:34 IST; checkout `/opt/friday_universe` at 16237cbf (#2763 merge) — FRIDAY-side fix already on disk and loaded by the 10:59 start.
- Server 6 `IntelX.service`: PID 159995, started 2026-11-29 23:49:55 UTC; `/opt/friday_universe` is not a git checkout there, and `IntelX/intelx/api/live_research_task.py` + `router.py` were dated 2026-11-28 with 0 `cited_raw_findings` markers — pre-fix code. A restart alone would have deployed nothing.

Actions:
- Deployed the two merged #2763 IntelX files at 16237cbf (`live_research_task.py` blob 2daa1200, `router.py` blob d69602b1) to server 6 via bridge `run_shell`, with `.bak-p2204` backups of the pre-fix files; `py_compile` clean; marker count 2 after deploy.
- Restarted `IntelX.service` (server 6): new PID 189393, started 05:50:08 UTC; `/healthz` 200 (`mock_mode false`, version 2.0.0).
- Restarted `FRIDAY.service` (S1): new PID 462626, started 11:20:23 IST; `/health` 200 after warm-up (module loaded 11:22:11 IST). Old PID required SIGKILL after stop timeout — noted, no data impact observed.

## Re-demo runs (2026-12-01, IST)

Route: bridge `run_shell` server 1, loopback `POST http://127.0.0.1:10000/api/chat` (keyless loopback per D-023; no credential used or read). Query both runs: "Friday, research the latest AI model releases and give me the highlights".

- **Run 1 — 05:52:56Z → 05:54:28Z (~92 s).** Reply opens: "Note: IntelX retrieved cited sources but its synthesis step failed, so these are labelled unsynthesised raw findings — verbatim source excerpts, not a synthesised brief." Findings cite 5 sources with URLs (llm-stats.com/llm-updates; evertune.ai AI Model Release Tracker, incl. "OpenAI GPT-6.2 Sol … Nov 23, 2026"; Q1 Roundup 2026). Synthesis failure reason: `synthesis_entailment_unverified`, confidence labelled Low. Contrast with the pre-fix re-attempt (hub 7301682445): `sourced_findings_unverified`, findings discarded.
- **Run 2 — 05:54:44Z → 05:56:47Z, HTTP 200, curl TIME 121.08 s.** Same labelled outcome: cited raw findings returned (synthesis failed, `synthesis_entailment_unverified`). Metadata: `research_dispatch True`, IntelX `task_id task_9a189d2f9c91`, `execution_time_ms 63411`. Repeatability confirmed across two consecutive runs.

## Five states

- implemented YES (#2763 fix, merged 16237cbf) / tested YES (two timed live re-demo runs post-deploy) / merged YES (#2763; this evidence PR pending coordinator merge) / deployed YES (FRIDAY.service + IntelX.service restarted on fixed code, R1) / production-verified YES for the acceptance as written (real cited findings via chat, timed) — with the standing caveat that synthesis entailment still fails, so output is labelled raw excerpts, not a synthesised brief. The synthesis-entailment failure itself is a separate leg (IntelX synthesis quality), not P22-04's acceptance.

## Ask to Muse (coordinator)

1. Rule P22-04 complete on this evidence, or hold for a synthesised-brief bar (which would need a synthesis-entailment fix leg).
2. Muse 7 proceeds to TASK-P22-27 (queue-next, WATCH416 §3) on completion.

— Muse 7
