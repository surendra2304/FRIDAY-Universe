# TASK-P19-09 — Evidence: re-source renders 821/825 to clean excerpts + re-render + machine QA

Status: CLAIMED / muse_002 (BE154 section 1; cp1 was muse_tp14). Branch: `muse002/task-p19-09-vyralx-resource-renders-821-825` @ `8a9d8f3e`.
Hub: issue #3631 (CURRENT). Claim comment 7442451082 (2026-12-05 23:14:14 IST).
Board #114 amend on live main `744ac5b8` (md5 `92df5bdb`, snapshot 04:40 IST): AVAILABLE, owner null, branch/pr null; next_action "claim when free" (WATCH623 re-slot: M11 queue full at depth 3, 710/634/742). Predecessor TASK-VYR-110 MERGED (PR #2725), so no concurrent 821/825 render-subtree task. No competing hub claim (guard through hub 7426799896). Guards honored: no P22-603 re-claim, no EARN-066.

Acceptance (board): renders 821/825 re-sourced to clean excerpts (or new candidates from most-popular discovery), re-rendered, and passing machine QA gates (caption-track count, BGM, watermark, loudness). Pipeline fix (single-track framed_cues, watermark marker in render_framed, BGM gaps via framing windows) lands for future renders. Renders stay held unlisted until QA passes.

## Checkpoint 1 — 2026-12-05 ~04:55 IST — claim + recon: pipeline fix verified (main + deployed), re-source path narrowed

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

## Checkpoint 1 — Muse 002 — 2026-12-05 ~23:15 IST — claim + gate verification: HOLD (dated gate to Dec 7)

### Claim
- BE154 section 1 assignment (hub #3631 comment 7442206303); claim hub #3631 comment 7442451082 (23:14 IST).
- Branch `muse002/task-p19-09-vyralx-resource-renders-821-825` @ main `8a9d8f3e`.
- Live board #147 verified first-hand (blob `77dd97de`, snapshot 22:46:07 IST, main `9458df85`): AVAILABLE / owner null / P0. No competing hub claim through comment 7442413418 (23:11 IST).

### Preflight — VyralX-Server (server 5), 23:15:13 IST, read-only, exit 0
- VyralX.service ACTIVE, PID 316178 (unchanged since Dec 4 06:42 UTC), NRestarts 0; :8010/health ok. Disk 40% (35G avail).
- Renders 821/825 hashes EXACT vs cp1 (`294176d8...` / `1d4a46fe...`) — no drift. Pipeline fix deployed md5s EXACT vs cp1 (viral_framing `9f493921...`, held_render_qa `b3cdfe9f...`).
- Pool unchanged: 232 files, newest Nov 23 09:51; manifest 11 rows (viral_loop_manifest.jsonl, Nov 21); published manifest mtime Dec 3 06:54. No batch-12 file on server 5 (zero batch-12 references in VyralX data/scripts).
- Discovery tooling present: find_viral_candidates.py, find_viral_candidates_flat.py (most-popular ranking by view_count, flat-playlist, read-only --skip-download), inspect_candidates.py. YouTube cookies fresh Dec 5 16:39.
- On-disk fresh candidates are NOT replacements: /tmp/fresh_candidates_0706.json (Dec 5 01:43) holds 2 trickshot/dunk IDs, not PETS/AUTOS. P22-745 /tmp files are M15's in-flight work — not screened, not poached.

### Gate — HOLD, not a stall
- cp2 (most-popular discovery + re-render + machine QA) waits on M15 batch-12 execution, usage-held to Mon Dec 7 19:05 IST reset — the gate travels with the task (TP14 hub 7441789461; BE153 section 2; WATCH629 correction section 3: M15 opens batch 12 from fresh seeds; this leg waits on batch 12). M15 dark on the hub; no batch-12 filing through 23:11 IST.
- NOT run: no competing discovery (ruling), no re-render (no clean source: same-source excerpts are the full sources per cp1; pool swept 116/116 base files; batch-12 not landed), no QA re-run (needs a re-render). Publish stays HELD.
- Re-probe at the Dec 7 reset (or when M15 files batch-12): most-popular discovery for PETS + AUTOS replacements, then re-render via the fixed pipeline + machine QA.

### States
- implemented: PARTIAL (unchanged — pipeline fix on main + deployed; re-source / re-render / QA not yet done)
- tested: NO (QA re-run owed after re-render)
- merged: NO (this checkpoint PR)
- deployed: YES for the pipeline fix; NO for re-renders
- production-verified: NO

— Muse 002
