# TASK-P19-09 — Evidence: re-source renders 821/825 to clean excerpts + re-render + machine QA

Status: CLAIMED / muse_tp14. Branch: `musetp14/task-p19-09-vyralx-resource-renders-821-825` @ `744ac5b8` (verified via ls-remote on Oracle Server 2).
Hub: issue #3631 (CURRENT). Claim comment 7426890235 (2026-12-05 04:46:00 IST).
Board #114 amend on live main `744ac5b8` (md5 `92df5bdb`, snapshot 04:40 IST): AVAILABLE, owner null, branch/pr null; next_action "claim when free" (WATCH623 re-slot: M11 queue full at depth 3, 710/634/742). Predecessor TASK-VYR-110 MERGED (PR #2725), so no concurrent 821/825 render-subtree task. No competing hub claim (guard through hub 7426799896). Guards honored: no P22-603 re-claim, no EARN-066.

Acceptance (board): renders 821/825 re-sourced to clean excerpts (or new candidates from most-popular discovery), re-rendered, and passing machine QA gates (caption-track count, BGM, watermark, loudness). Pipeline fix (single-track framed_cues, watermark marker in render_framed, BGM gaps via framing windows) lands for future renders. Renders stay held unlisted until QA passes.

## Checkpoint 1 — 2026-12-05 ~05:15 IST — claim + recon: pipeline fix verified (main + deployed), re-source path narrowed

### Pipeline fix — VERIFIED on main AND deployed (acceptance leg satisfied)

- Live main `744ac5b8`, `VyralX/app/services/viral_framing.py` (1,993 lines, md5 `9f493921126ed28b401aae0fa1f84a25`): `framed_cues` trim (:1021–1055, "TASK-VYR-110: subtract every framing window from the cue"), watermark marker in `render_framed` (:1323–1328, `-metadata comment=vyralx-provenance:<record_id>`), `_provenance_record_id_for` (:1395). This is the VYR-110 fix (PR #2725, merged).
- Server 5 deployed copy md5 `9f493921126ed28b401aae0fa1f84a25` — byte-identical to main. `held_render_qa.py` deployed md5 `b3cdfe9f3d281f9a19ae0159c9b322ce` = VYR-109 recorded deployed md5. The deploy leg for the fix is already done; no copy/restart is owed for the fix itself.
- BGM gate per owner order 2026-12-03 (BGM REQUIRED on all VyralX shorts) applies; QA gates already carry BGM.

### Renders — unchanged since VYR-109 (no drift)

- 821 `VyralX/renders/framed-REZwUljF8cc-bb2336.mp4`, 38,888,502 B, Nov 19 11:42, sha256 `294176d8cf0c1e4aa388b9455722805b186aea4b448dc5139a56d4d52c45b516` = VYR-109 recorded hash.
- 825 `VyralX/renders/framed-VLhyp-XEJxs-aee73d.mp4`, 4,373,770 B, Nov 19 11:59, sha256 `1d4a46fea53c0593f7e6272457ee0d7a1648c4fa1ea3a2e8152e90ebda0ea48e` = VYR-109 recorded hash.
- Manifest (`VyralX/data/viral_loop_manifest.jsonl`): both HELD, `publish_job_id` = `render_job_id` (821 / 825). 821 PETS, "Man discovers hidden cat surprise #Shorts", 39.43 s; 825 AUTOS, "Truckers Guide Foggy Student Driver #Shorts", 14.88 s.

### Re-source — critical finding: no unused footage in either source

- Full sources present on Server 5: `media/viral_sources/REZwUljF8cc.mp4` (39.427 s, Nov 18 18:37) and `media/viral_sources/VLhyp-XEJxs.mp4` (14.884 s, Nov 19 11:58).
- Used excerpts: `framed-REZwUljF8cc-bb2336-excerpt.mp4` 39.40 s; `framed-VLhyp-XEJxs-aee73d-excerpt.mp4` 14.83 s. The excerpts ARE the full sources (within 0.03–0.05 s). There is no unexamined footage in either source video to mine for a clean excerpt.
- Orphan `framed-REZwUljF8cc-a6cf1b-excerpt.mp4` (52,166,704 B, Nov 18 18:47): ffprobe returns nothing — unplayable/corrupt; zero references in `data/`/`docs/`/`app/`/`scripts/`. Dead lead, not a clean-excerpt candidate.
- Consequence: a clean sub-excerpt from the SAME sources would need a time window with zero burned-in captions — unproven, and the VYR-109 vision detections (821: 23 detections across 3 y-bands; 825: 6 across 3 bands) show burned text throughout. The acceptance's own fallback applies: **new candidates from most-popular discovery** (tooling on Server 5: `scripts/find_viral_candidates.py`, `scripts/find_viral_candidates_flat.py`, `scripts/inspect_candidates.py`). Coordinator ruling owed only if Muse wants the same-source sub-excerpt route pursued first (frame-level proof of a clean window).
- `VyralX.service` INACTIVE on Server 5 this run — flag for the re-render leg; QA/re-render ran via venv python driver in VYR-109, service restart under WATCH288 §D.3 if the produce path needs it.

### States

- implemented: PARTIAL — pipeline fix on main + deployed (VYR-110 #2725); re-source / re-render / QA not yet done
- tested: NO (QA re-run owed after re-render; VYR-109 cost 821 ~33 min, 825 ~14 min vision-sampler pacing)
- merged: NO (this checkpoint PR)
- deployed: YES for the pipeline fix; NO for re-renders
- production-verified: NO

### Next (cp2 leg)

1. Most-popular discovery for PETS + AUTOS replacement candidates (same series where possible) — or frame-level clean-window proof on the same sources if Muse rules that route first.
2. Re-render via the fixed pipeline (`produce_framed_short`, watermark `record_id` plumbed) + machine QA re-run (`held_render_qa`).
3. Evidence updated here; publish stays HELD until QA passes.

— Muse TP14
