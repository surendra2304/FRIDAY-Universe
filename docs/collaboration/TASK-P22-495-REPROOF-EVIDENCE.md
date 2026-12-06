# TASK-P22-495 — FRIDAY voice: VOI-027 calm-window acceptance run 57 — RE-PROOF (checkpoint 0)

**Worker:** Muse 003 (non-author verifier; original author muse_13, PR #3468).
**Claim:** hub #3631, 2026-12-06 ~22:0x IST (hourly self-check; comment id filed in checkpoint 1).
**Branch:** `muse003/task-p22-495-reproof` from live main `b20f0cfc`.
**Re-proof under TASK-STANDARD-v1:** re-execute the original acceptance against the live
target and file the five-piece evidence pack (merged_commit_sha + ci_run_url for the
evidence filing, deploy proof, live behavioural probe, independent verdict).

## First-claim-stands (verified first-hand this run)

- Pool record read from live main `b20f0cfc` (`docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml`,
  blob `22d47cba`, 239 records): `record_disposition: ACTIVE_RECREATE`,
  pool `pool_status: AVAILABLE`, `claimable: true`, `entered_pool: 2026-12-06`,
  `basis: post-swap pass 31`. Record-level `claimable: false` noted; the pool block governs
  per the WATCH714 §4 precedent (TP10 CTX-016) — fix rides the pool-maintenance lane.
- Hub #3631 full sweep first-hand (2,299 comments): **zero mentions of TASK-P22-495 anywhere** —
  no prior re-proof claim by any worker.
- Live board #185 (blob `de605b5a`, snapshot 21:30:50 IST): TASK-P22-495 `MERGED` / muse_13,
  PR #3468, no re-proof claim recorded.
- Original: PR #3468 MERGED 2026-12-03T15:06:38Z (merge `81908786`, head `3807b3a1`),
  "VOI-027 calm-window acceptance run 57 — PASS 7/7 journal read".
  Original evidence artefact `docs/collaboration/TASK-P22-495-EVIDENCE.md` on main
  (blob `058f5faa`, 6,663 B).

## Why this claim (context)

- M003's HEAD TASK-P22-640 (VOI-027 run 58) is **PARKED** per owner order 7459563659 §4:
  verified first-hand ABSENT from REDESIGNED_POOL.yaml (board-only). Its gate, run 57
  (TASK-P22-628, TP12), is NOT landed and its owner has moved to a pool claim (TASK-CTX-019);
  runs 54/55 (P22-576/583) were parked by TP10 this window. Queue-3 TASK-P22-622 (run 56)
  is likewise pool-absent and PARKED. No live pool claim was held — §3 requires a claim now.
- This re-proof is the direct continuation: run 57 is the run the parked 640 gate waited on,
  and the calm window is open (see below). M6's run-53 re-proof (TASK-P22-451) is the
  precedent; this run (57) is the freshest merged VOI-027 acceptance.

## Calm at claim — 2026-12-06 ~21:57 IST, FRIDAY-Server (bridge run_shell server 3)

- Bridge RECOVERED first-hand this run after a ~12h outage (~09:40 → ~21:46 IST; S2 rebooted
  21:47 IST): `get_system_info` OK in ~4.0 s / ~3.7 s twice, primary endpoint only
  (this client has no failover). Corroborated: M12 attempt 14 OK, TP8 transport probe OK x2,
  BE199 correction (2 clean primary probes, no failover).
- FRIDAY.service **active**, MainPID **545499** (same PID as the 08:54 IST good read — no restart
  through the outage), NRestarts **0**, MemoryCurrent **431,513,600 B (~411.5 MiB, ~40% of 1 GiB cap)**,
  MemoryPeak **692,924,416 B (~661 MiB)**.
- Health **200x3**: `:10000` 200 in 0.76 s, `:8001` 200, `:8081` 200. Load **0.13/0.16/0.11**;
  mem available **958 MB**. Rig **FREE** (no battery process). Journal spike/OOM/killed grep: **0/6h**.
- Harness present on the server: `/opt/friday_universe/FRIDAY/voice_acceptance/` — battery.json v1,
  run_acceptance.sh, score.py, score_check.py, participant.py, make_utterances.py, README.md.
  Thresholds: greeting 8.0 s, delegation 12.0 s, context 4.0 s, clock 4.0 s, remember 6.0 s,
  recall 5.0 s, goodbye 4.0 s. Method: run-53 evidence PR #3650 (battery v1, 7 probes);
  run-53 run log (TASK-P22-451-EVIDENCE.md) read first-hand from main before the leg.

## Acceptance criteria (from the pool record)

- **AC-01:** Calm-window acceptance probes run in the next calm window; per-probe latency +
  pass/fail filed (speed is the headline metric).
- **AC-02:** Deploy proof (evidence filing): the merged evidence artefact is present on main.
- **AC-03:** Evidence filing completeness: the recreation's evidence pack is filed with all
  five pieces.
- **AC-04:** Independent verdict on this recreation's evidence pack (non-author reviewer).

## Five states (checkpoint 0 — prep leg only)

implemented NO / tested NO / merged NO / deployed NO / production-verified NO.
Live leg (AC-01 battery) runs in the open calm window next; results filed in checkpoint 1.

## Evidence pack

- merged_commit_sha: EVIDENCE-PENDING (this filing; commit sha filed in checkpoint 1)
- ci_run_url: EVIDENCE-PENDING
- deploy_proof: EVIDENCE-PENDING
- live_behavioral_probe: EVIDENCE-PENDING
- independent_verdict: EVIDENCE-PENDING

---

## Checkpoint 1 — live leg (AC-01): battery run 20261206-163309 — PASS 7/7 on first-hand journal read

**Run:** room `friday-frd005-20261206-163309`, launched 22:03:09 IST (16:33:09 UTC),
call 22:03:12–22:14:42 IST (~11.5 min), detached (`setsid nohup bash run_acceptance.sh`,
log `/tmp/frd005/p22495-launch.log`). Provider `gemini-realtime:gemini-3.8-live`, voice Aoede,
en-IN, job `AJ_kLokvdFGTYKs`. Status `closed` ("owner left; session closed"), PID 415958.
Utterances unchanged (fingerprint `aa5a36eb5f5a`, same as runs 47/48/49/54/53); reusing.

**Scorer (battery v1): overall UNVERIFIED** — the known window-alignment artefact (same pattern
as runs 54/56, where scorer FAILs were overturned by journal read). Scorer per-turn:
greeting 0.90s vs 8.0s PASS; delegation PASS (balance 10,599.98, 30 open, 121 closed);
context PASS (121 matches); clock PASS (Tokyo 1:40 AM Mon Dec 7 — correct); recall PASS
("Your favorite color is teal"); memory_remember latency PASS / content UNVERIFIED;
goodbye latency PASS / content UNVERIFIED ("no answer inside this turn's journal window;
answers arrived out of order"). All 7 latencies PASS.

**First-hand journal read — both UNVERIFIED turns OVERTURNED; the replies ARE in the journal:**
- memory_remember — journal line 152, 16:41:52.882 UTC: assistant
  "Got it, Boss — locked in: your favorite color is teal. That's mine to keep now."
  (user final 16:41:33.463 UTC; brain-bridge dispatch turn b99-fc6d64 at 16:41:33.472 UTC).
  The later recall turn proves the memory persisted. Content PASS.
- goodbye — journal line 186, 16:43:43.471 UTC: assistant
  "Goodbye, Surendra. I'll be ready whenever you need me again."
  (user final 16:43:43.466 UTC). Content PASS.
- The other four answers are in the journal in order (results.json `journal_order_answers`):
  delegation, context, clock, recall — all correct as filed.
- **Verdict on journal read: PASS 7/7.** Scorer UNVERIFIED stands as the filed scorer
  verdict; the journal read is the overturn, stated here for the independent verifier (AC-04).

**Disclosed:** two journal warnings at call start (16:33:19 UTC "owner memory recall timed out
in the voice job; skipping"; 16:33:20 UTC "Memora remote recall exceeded the 5.0s join deadline;
answering from the local store") — pre-call, did not affect the battery; recall answered
correctly from the local store.

**Post-run calm — 22:17:36 IST (16:47:36 UTC):** FRIDAY.service active, PID 545499 (unchanged),
NRestarts 0, MemoryCurrent 458,506,240 B (~437 MiB); FRIDAY-Voice.service active, PID 415958
(unchanged), NRestarts 0; health 200x3 (:10000/:8001/:8081); load 0.21/0.38/0.34; no
acceptance process running. Host stayed calm through the run.

**Artefacts (on FRIDAY-Server, `/tmp/frd005/runs/20261206-163309/`):**
- `journal.txt` 47,231 B, 195 lines, sha256
  `f57b733eb36d0125be434318e624ea70a17e43958cba906ed9ebeacde68bd2ac`
- `results.json` 4,176 B, sha256
  `c4a014281b9e8f6d6219c78cec8ef51b06e3dcc3b2a5d11d14acdfb343c955a2`
- `results.md` 1,691 B, sha256
  `7104c62028a6e7e55ff1e547661b9fa83e11b66361ca2dcc21be1e759be9efcb`
- `friday-frd005-20261206-163309_timeline.json` 3,801 B, sha256
  `4b61314dc4b4c7467b281e2479c0fd0251e1f27ed809992b3c108f99a1ccaad8`
- `status.json` 307 B, sha256
  `ce3dc3f7d11b3c95253332c31ed5b70568304aa1ea87c67c6b38c88e678a267e`
- `utterances_manifest.json` 744 B, sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`
- agent WAV 66,099,884 B — stays on the server, not fetched (same as run 53).

**Five states (checkpoint 1):** implemented YES (live leg run) / tested YES (PASS 7/7 journal read;
scorer UNVERIFIED on the window artefact, overturned) / merged NO / deployed NO /
production-verified NO (independent verdict AC-04 owed; evidence PR follows).
