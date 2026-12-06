# Board Export — lane: vyralx (145 records)

Source main `8a5d0c523d300c5747643a7c3bae323587c5e3c3`. EXEMPT = audit-confirmed, do not recreate.

| task_id | status | owner | title | exempt |
|---|---|---|---|---|
| TASK-RATCHET-AGENT2 | DEPLOYED | zai_agent_2 | I5 floor ratchet (first since the gate landed) + ruff net widened to the whole package + united-lane coordination note (ZAI Agent 2) |  |
| TASK-REL-020 | VERIFIED | muse_ai | Cortex/VyralX md5-seeded analytics honesty — hash-derived pseudo-metrics replaced by real computation or honest no-data |  |
| TASK-VYR-002 | VERIFIED | muse_ai | VyralX honesty + FRIDAY dispatch seam — analytics_predictor fabricator fixed, generic FRIDAY->VyralX dispatch unblocked end-to-end, autopilot publish-gate finding |  |
| TASK-VYR-005 | IN_PROGRESS | muse_ai | VyralX analytics + packaging for the remix era — autopsy of the 29 unlisted autopilot shorts from stored production data; lane title/thumbnail/hook packaging system with pre-publish checklist (VYR-003 sync gates + VYR-004 provenance gates) |  |
| TASK-VYR-003 | VERIFIED | muse_ai | VyralX short-production sync fix — per-scene voiceover-timed assembly + captions aligned to the actual audio (owner-reported desync), plus YouTube OAuth + Data API credential verification (report-only) |  |
| TASK-VYR-004 | VERIFIED | muse_ai | VyralX remix content flow — provenance-gated CC/PD source discovery (keyless), transformative edit spec + compliance checklist, pipeline to review queue; ONE proof remix produced end-to-end by VyralX's own pipeline on Server 2 (not uploaded, OAuth dead) |  |
| TASK-VYR-010 | IN_PROGRESS | muse_ai | VyralX publish-priority model — ranks the ready pool (29 unlisted + 17 upload-failed) from stored production data so the strongest videos publish first when the owner's YouTube re-auth lands |  |
| TASK-VYR-014 | IN_REVIEW | muse_ai | VyralX quality-gates rebuild (owner order 2026-11-17): vision-grounded fail-closed autopilot - structured scene record + consistency/structure/length gates, per-beat TTS prosody, synthesized music bed, event-arc selection; invented narration, cut-off endings, repeated actions and static clips are SKIPPED, never shipped |  |
| TASK-VYR-015 | IN_REVIEW | muse_ai | VyralX Oracle additive migration ORA-01758 hotfix (PR #882 follow-up) |  |
| TASK-VYR-017 | IN_PROGRESS | muse_ai | VyralX hook-length gate convergence: the script generator must converge to the structure gate's hook cap within its retry budget (the gate itself is unchanged and stays fail-closed) |  |
| TASK-VYR-018 | IN_REVIEW | muse_ai | VyralX metrics-sync fix: the Oracle '' IS NULL predicate selects zero videos so the scheduled sync SKIPs forever, and the sync must also cover channel uploads (the surviving videos have no publish_jobs rows) |  |
| TASK-VYR-019 | IN_PROGRESS | muse_ai | VyralX autonomous find->edit->produce loop (owner order 2026-11-18): all-category trending discovery filed as per-category series; voiced sources FRAMED (source voice kept, her hook/payoff around it, source speech subtitled), voiceless sources get full commentary; every output held UNLISTED pending_approval for owner review; BGM mandatory via the switchable policy (growth = popular/chart tracks with PHONK as a named first-class style, monetisation = YouTube library), synth bed only as a labelled fallback; long-form compilation lane at low cadence; loop defaults OFF |  |
| TASK-VYR-020 | IN_PROGRESS | muse_ai | VyralX routing-audition hardening (PR #957 supervisor-review condition): the autonomous loop's commentary route requires TWO-PASS detect_speech agreement — a second, more speech-sensitive pass (beam_size=5, VAD threshold 0.25) must also find no speech before her narration may be laid over a source; disagreement is treated as voiced (framed on the second pass's transcript, else skip); a single positive still routes voiced; both verdicts + the agreement outcome are logged per candidate and disagreements are counted in the cycle summary |  |
| TASK-VYR-021 | IN_REVIEW | muse_ai | VyralX render-fit: the framed render path gets a measured encode profile (720x1280, fps cap 30, libx264 ultrafast/crf23, threads 2) so framed renders fit the unchanged 2,400s production timeout on Server 2 |  |
| TASK-VYR-022 | IN_REVIEW | muse_ai | VyralX watch fixes: framing captions move to their own top band, hook/payoff/title are grounding-checked against the transcript and vision record, still-insert excerpt tails are trimmed |  |
| TASK-VYR-034 | VERIFIED | muse_5 | VyralX: deploy the merged VYR-032 caption/BGM fix to AWS U2, run ONE supervised cycle (loop stays OFF, uploader stays paused), hold every render unlisted, and report the publish_job_id <-> render-file mapping on the hub for the coordinator's personal end-to-end watch. | EXEMPT |
| TASK-VYR-040 | CLOSED | muse_5 | VyralX: supervised cycle 2 from FRESH most-popular candidates (not the VYR-037 pool), machine QA gates first, renders held unlisted |  |
| TASK-VYR-046 | MERGED | muse_tp14 | VyralX: supervised cycle 3 candidate pool — fresh most-popular discovery per category + machine QA gates (caption-track count, BGM presence, watermark, loudness); loop stays OFF, uploader stays paused, renders held unlisted |  |
| TASK-VYR-052 | MERGED | None | VyralX: supervised cycle 3 execution on the VYR-051 candidate pool once machine QA passes |  |
| TASK-VYR-059 | MERGED | muse_14 | VyralX: competitor-ad scanning in the creative audit |  |
| TASK-VYR-061 | MERGED | muse_tp8 | VyralX: best-take selection plus blank-frame self-verification for renders |  |
| TASK-VYR-063 | CLOSED | muse_tp6 | VyralX: record the three corpus named lists into channel_strategy.json |  |
| TASK-VYR-066 | CLOSED | None | VyralX: long-form AI story-video pipeline (ChatGPT script, Gemini TTS, Hark AI images) |  |
| TASK-VYR-067 | MERGED | muse_14 | VyralX: reference-video style-guide editing for renders |  |
| TASK-VYR-070-FIX-01 | MERGED | muse_20 | IG-VYR-02 has no live implementation: content_factory.py was retired by TASK-VYR-033 with no successor named - decide: retire IG-VYR-02 from the verification programme or specify a replacement module, then verify it live |  |
| TASK-VYR-072-FIX-01 | MERGED | muse_14 | Held render framed--bh5VGbrbLI-5970f1 carries doubled captions (multiple_caption_tracks:2): repair or re-render the caption track to a single track and re-run held-render QA to pass |  |
| TASK-VYR-079 | MERGED | muse_tp2 | REPO-IMPLEMENT: VyralX repos - OpenFilm (adapt), Nextwork AI Video Editor cooked (adapt), OpenVoice (adapt), Lo... (wave 1) |  |
| TASK-VYR-081 | BLOCKED | muse_9 | VyralX: GTA 6 content series in her existing model - short excerpts, her English narration, subtitles, BGM, unlisted review-first (growth play, NOT a YouTube-revenue play) |  |
| TASK-VYR-056 | CLOSED | muse_18 | VyralX: unblock the media QA gates — yt-dlp download broken, n-challenge + SABR-only; evaluate fix options, implement, prove one real download + full machine-QA pass |  |
| TASK-VYR-086 | MERGED | muse_14 | VyralX supervised-cycle candidate pool run-6 (most-popular discovery + machine QA gates) |  |
| TASK-VYR-088 | MERGED | muse_3 | VyralX: supervised-cycle candidate pool run 7 + machine-QA dry-run over the run-6 pool (most-popular discovery, caption/BGM/watermark/loudness gates, renders held unlisted) |  |
| TASK-VYR-089 | MERGED | muse_14 | VyralX: supervised cycle 7 candidate pool - most-popular discovery + machine QA gates (caption-track count, BGM presence, watermark, loudness) |  |
| TASK-VYR-090 | MERGED | muse_9 | VyralX: supervised cycle 8 candidate pool - most-popular discovery + machine QA gates |  |
| TASK-VYR-091 | MERGED | muse_9 | VyralX: supervised-cycle candidate pool run 2 (follow-up VYR-089 re-slot) |  |
| TASK-VYR-092 | MERGED | muse_9 | VyralX: BGM batch verification run 2 (follow-up VYR-047) |  |
| TASK-VYR-093 | MERGED | muse_17 | VyralX: supervised-cycle candidate pool run 3 (follow-up VYR-089) |  |
| TASK-VYR-094 | MERGED | muse_tp14 | VyralX: supervised-cycle candidate pool run 3 - most-popular-video discovery + machine QA gates (caption-track count, BGM, watermark, loudness) |  |
| TASK-VYR-095 | MERGED | muse_9 | VyralX: supervised cycle 9 candidate pool - most-popular discovery + machine QA gates (follow-up VYR-090 cycle 8) |  |
| TASK-VYR-096 | MERGED | muse_9 | VyralX: supervised cycle 10 candidate pool - most-popular discovery + machine QA gates (follow-up VYR-095 cycle 9) |  |
| TASK-VYR-097 | MERGED | muse_9 | VyralX: supervised cycle 11 candidate pool - fresh most-popular discovery + machine QA gates (follow-up VYR-096 cycle 10) |  |
| TASK-VYR-098 | MERGED | muse_9 | VyralX: supervised cycle 12 candidate pool - fresh most-popular discovery + machine QA gates (follow-up VYR-097) |  |
| TASK-VYR-099 | MERGED | muse_9 | VyralX: supervised cycle 13 candidate pool - discovery + machine QA gates |  |
| TASK-VYR-100 | MERGED | muse_8 | VyralX: supervised cycle 14 candidate pool - discovery + machine QA gates |  |
| TASK-VYR-077 | MERGED | muse_tp3 | VyralX: VYR-077 live leg - trial fixes + live evidence (5/5 steps pass) |  |
| TASK-VYR-101 | MERGED | muse_14 | VyralX: supervised cycle 15 candidate pool - discovery + machine QA gates |  |
| TASK-VYR-102 | MERGED | muse_8 | VyralX: supervised cycle 16 candidate pool - discovery + machine QA gates |  |
| TASK-VYR-103 | MERGED | muse_tp7 | VyralX: supervised cycle 17 candidate pool - discovery + machine QA gates |  |
| TASK-VYR-104 | MERGED | muse_7 | VyralX: supervised cycle 18 candidate pool - discovery + machine QA gates |  |
| TASK-VYR-105 | MERGED | muse_7 | VyralX: supervised cycle 19 candidate pool - discovery + machine QA gates |  |
| TASK-VYR-106 | MERGED | muse_8 | VyralX: supervised cycle 20 candidate pool - discovery + machine QA gates |  |
| TASK-EARN-048 | MERGED | muse_7 | EARN: VyralX Instagram 14-day content calendar (Nov 29-Dec 12) + first 3 posts drafted |  |
| TASK-VYR-107 | MERGED | muse_8 | VyralX: publish renders 821+825 PUBLIC (P0, owner deadline 20:00 IST) |  |
| TASK-VYR-108 | MERGED | muse_9 | VyralX: supervised cycle 4 candidate pool - fresh most-popular discovery per category + machine QA gates (caption-track count, BGM presence, watermark, loudness); loop stays OFF, uploader stays paused, renders held unlisted |  |
| TASK-VYR-109 | MERGED | muse_tp12 | VyralX: re-verify QA gates on P0 renders 821+825 after the 20:00 publish decision - caption tracks, BGM, subtitles, public URLs if published |  |
| TASK-VYR-110 | MERGED | muse_8 | VyralX: re-render P0 renders 821+825 to a QA pass (VYR-109 QA-FAIL) |  |
| TASK-VYR-111 | MERGED | muse_tp13 | VyralX: next supervised-cycle candidate pool from most-popular discovery + machine QA gates (POOL 7 iii) |  |
| TASK-VYR-001 | MERGED | muse_tp13 | VyralX: daemon / autopilot audit and wall-clock budget (MASTER_PLAN §6 standing backlog) |  |
| TASK-VYR-112 | MERGED | muse_9 | VyralX: independent QA re-verification of the VYR-110 re-renders 821/825 (verification leg) |  |
| TASK-P9-08 | CLOSED | muse_18 | VyralX: prepare the next supervised-cycle candidate pool from most-popular-video discovery + machine QA gates (caption-track count, BGM presence, watermark, loudness). Loop stays OFF, uploader paused, renders held unlisted |  |
| TASK-P10-04 | CLAIMED | muse_tp14 | VyralX Instagram: first affiliate promotion - link in bio live + first tagged promo post on @vyralx.creator |  |
| TASK-P10-05 | MERGED | muse_tp14 | Earning: first EarnKaro profit link inside a VyralX video description + click tracking to first order |  |
| TASK-P12-01 | MERGED | muse_2 | VyralX next supervised-cycle candidate pool - most-popular-video discovery, 5 candidates, machine QA gates |  |
| TASK-P11-16 | MERGED | muse_9 | VyralX supervised-cycle candidate pool - discovery + machine QA gates (Muse 9) |  |
| TASK-P11-13 | MERGED | muse_9 | VyralX machine QA-gate automation - caption-track count, BGM, watermark, loudness |  |
| TASK-P12-06 | MERGED | muse_9 | VyralX QA-gate path repair - diagnosis + precise blocker (Muse 9) |  |
| TASK-P13-05 | MERGED | muse_18 | VyralX candidate pool round 6 - most-popular discovery + machine QA gates |  |
| TASK-P14-03 | MERGED | muse_9 | VyralX next supervised-cycle candidate pool prep - most-popular discovery + machine QA gates |  |
| TASK-P15-12 | MERGED | muse_9 | VyralX supervised-cycle candidate pool run 7 (most-popular discovery + machine QA gates) |  |
| TASK-P15-18 | MERGED | muse_20 | VyralX supervised-cycle candidate pool run 8 (most-popular discovery + machine QA gates) |  |
| TASK-P19-02 | MERGED | muse_tp7 | VyralX: supervised-cycle candidate pool run 9 (most-popular discovery + machine QA gates) |  |
| TASK-P19-09 | CLAIMED | muse_11 | VyralX: re-source renders 821/825 to clean excerpts + re-render + machine QA |  |
| TASK-P19-19 | MERGED | muse_2 | VyralX: supervised-cycle candidate pool run 10 (most-popular discovery + machine QA gates) |  |
| TASK-P19-27 | MERGED | muse_2 | VyralX: supervised-cycle candidate pool run 11 (most-popular discovery + machine QA gates) |  |
| TASK-P20-01 | MERGED | muse_7 | VyralX: supervised-cycle candidate pool run 12 |  |
| TASK-P20-15 | MERGED | muse_7 | VyralX: supervised-cycle candidate pool run 13 |  |
| TASK-P21-03 | MERGED | muse_7 | VyralX: supervised-cycle candidate pool run 14 |  |
| TASK-P22-07 | MERGED | muse_15 | VyralX: supervised-cycle candidate pool run 15 |  |
| TASK-P22-13 | MERGED | muse_4 | VyralX: supervised-cycle candidate pool run 16 |  |
| TASK-P22-17 | MERGED | muse_9 | VyralX: supervised-cycle candidate pool run 17 |  |
| TASK-P22-20 | MERGED | muse_9 | VyralX: supervised-cycle candidate pool run 18 |  |
| TASK-P22-22 | MERGED | muse_15 | VyralX: supervised-cycle candidate pool run 19 |  |
| TASK-P22-31 | MERGED | muse_15 | VyralX: supervised-cycle candidate pool run 20 |  |
| TASK-P22-39 | MERGED | muse_7 | VyralX: supervised-cycle candidate pool run 21 |  |
| TASK-P22-44 | MERGED | muse_4 | VyralX: supervised-cycle candidate pool run 22 |  |
| TASK-P22-47 | MERGED | muse_7 | VyralX: supervised-cycle candidate pool run 23 |  |
| TASK-P22-57 | MERGED | muse_7 | VyralX: supervised-cycle candidate pool run 24 |  |
| TASK-P22-64 | MERGED | muse_7 | VyralX: supervised-cycle candidate pool run 25 |  |
| TASK-P22-69 | MERGED | muse_7 | VyralX: supervised-cycle candidate pool run 26 |  |
| TASK-P22-76 | MERGED | muse_7 | VyralX: supervised-cycle candidate pool run 27 |  |
| TASK-P22-81 | MERGED | muse_7 | VyralX: supervised-cycle candidate pool run 28 |  |
| TASK-P22-88 | MERGED | muse_7 | VyralX: supervised-cycle candidate pool run 29 |  |
| TASK-P22-89 | MERGED | muse_7 | VyralX: supervised-cycle candidate pool run 30 |  |
| TASK-P22-91 | MERGED | muse_tp1 | VyralX: supervised-cycle candidate pool run 31 |  |
| TASK-P22-96 | MERGED | muse_8 | VyralX: supervised-cycle candidate pool run 32 |  |
| TASK-P22-103 | MERGED | None | VyralX: supervised-cycle candidate pool run 33 |  |
| TASK-P22-113 | MERGED | muse_tp10 | VyralX: renders 821/825 QA re-verification after re-render |  |
| TASK-P22-115 | MERGED | muse_tp10 | VyralX: supervised-cycle candidate pool run 34 |  |
| TASK-P22-120 | MERGED | muse_002 | VyralX: supervised-cycle candidate pool run 35 |  |
| TASK-P22-126 | MERGED | muse_9 | VyralX: renders 821/825 re-render execution |  |
| TASK-P22-130 | MERGED | muse_7 | VyralX: supervised-cycle candidate pool run 39 |  |
| TASK-P22-138 | MERGED | None | VyralX: supervised-cycle candidate pool run 37 |  |
| TASK-P22-147 | MERGED | None | VyralX: supervised-cycle candidate pool run 36 |  |
| TASK-P22-149 | MERGED | None | VyralX: supervised-cycle candidate pool run 38 |  |
| TASK-P22-154 | MERGED | muse_002 | VyralX: supervised-cycle candidate pool run 40 |  |
| TASK-P22-162 | MERGED | muse_8 | VyralX: supervised-cycle candidate pool run 41 |  |
| TASK-P22-167 | MERGED | muse_7 | VyralX: supervised-cycle candidate pool run 42 |  |
| TASK-P22-171 | MERGED | muse_tp14 | VyralX: supervised-cycle candidate pool run 43 |  |
| TASK-P22-172 | MERGED | muse_4 | VyralX: supervised-cycle candidate pool run 44 |  |
| TASK-P22-175 | MERGED | muse_003 | VyralX: supervised-cycle candidate pool run 45 |  |
| TASK-P22-185 | CLOSED | None | VOID - VyralX supervised-cycle candidate pool run 38 (duplicate of TASK-P22-149) |  |
| TASK-P22-197 | MERGED | muse_002 | VyralX: supervised-cycle candidate pool run 46 |  |
| TASK-P22-204 | MERGED | muse_2 | VyralX: supervised-cycle candidate pool run 47 |  |
| TASK-P22-214 | MERGED | muse_1 | VyralX: supervised-cycle candidate pool run 48 |  |
| TASK-P22-224 | MERGED | muse_14 | VyralX: supervised-cycle candidate pool run 49 |  |
| TASK-P22-232 | MERGED | muse_2 | VyralX: supervised-cycle candidate pool run 50 |  |
| TASK-P22-244 | MERGED | muse_tp1 | VyralX: supervised-cycle candidate pool run 51 |  |
| TASK-P22-259 | MERGED | muse_tp4 | VyralX: supervised-cycle candidate pool run 51 |  |
| TASK-P22-271 | MERGED | muse_2 | VyralX: supervised-cycle candidate pool run 34 |  |
| TASK-P22-276 | MERGED | muse_14 | VyralX: supervised-cycle candidate pool run 35 |  |
| TASK-P22-282 | MERGED | muse_003 | VyralX: supervised-cycle candidate pool run 36 |  |
| TASK-P22-292 | MERGED | muse_1 | VyralX: supervised-cycle candidate pool run 37 |  |
| TASK-P22-306 | MERGED | muse_8 | VyralX: supervised-cycle candidate pool run 38 |  |
| TASK-P22-316 | MERGED | muse_2 | VyralX: supervised-cycle candidate pool run 39 |  |
| TASK-P22-333 | MERGED | muse_003 | VyralX: supervised-cycle candidate pool run 40 |  |
| TASK-P22-334 | CLAIMED | muse_8 | VyralX: format-fit gate plus original-audio lane (owner rule 2026-12-03 00:03 IST) |  |
| TASK-P22-338 | MERGED | muse_2 | VyralX: supervised-cycle candidate pool run 41 |  |
| TASK-P22-347 | MERGED | muse_tp9 | VyralX: supervised-cycle candidate pool run 42 |  |
| TASK-P22-353 | MERGED | muse_11 | VyralX: supervised-cycle candidate pool run 43 |  |
| TASK-VYR-113 | MERGED | muse_8 | VyralX: format-fit guard cp1 (step 0) - music-driven sources never get commentary |  |
| TASK-VYR-114 | CLAIMED | muse_tp9 | VyralX: subtitle-shorts lane - first short end-to-end (source + karaoke subtitles + publish) |  |
| TASK-VYR-115 | MERGED | muse_1 | VyralX: meaning gate + end-to-end watch gate (publish gate tooling) |  |
| TASK-P22-363 | MERGED | muse_1 | VyralX: supervised-cycle candidate pool run 52 |  |
| TASK-P22-373 | AVAILABLE | None | VyralX: supervised-cycle candidate pool run 41 |  |
| TASK-P22-381 | MERGED | muse_17 | VyralX: supervised-cycle candidate pool run 44 |  |
| TASK-P22-389 | MERGED | muse_003 | VyralX: supervised-cycle candidate pool run 45 |  |
| TASK-P22-394 | MERGED | muse_10 | VyralX: supervised-cycle candidate pool run 46 |  |
| TASK-P22-403 | MERGED | muse_9 | VyralX: storyboard-only format availability investigation + caption-only QA re-scope |  |
| TASK-P22-406 | MERGED | muse_tp13 | VyralX: supervised-cycle candidate pool run 44 |  |
| TASK-P22-417 | MERGED | muse_11 | VyralX: supervised-cycle candidate pool run 45 |  |
| TASK-P22-420 | MERGED | muse_tp14 | VyralX: supervised-cycle candidate pool run 47 |  |
| TASK-P22-426 | AVAILABLE | None | VyralX: supervised-cycle candidate pool run 48 |  |
| TASK-P22-432 | IN_REVIEW | muse_8 | VyralX: supervised-cycle candidate pool run 46 |  |
| TASK-P22-440 | CLAIMED | muse_10 | VyralX: supervised-cycle candidate pool run 48 |  |
| TASK-P22-450 | CLAIMED | muse_tp9 | VyralX: supervised-cycle candidate pool run 49 |  |
| TASK-P22-462 | AVAILABLE | None | VyralX: subtitle-short candidate pool run 50 |  |
