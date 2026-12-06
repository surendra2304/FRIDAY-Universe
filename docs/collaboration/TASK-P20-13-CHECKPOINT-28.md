# TASK-P20-13 — Checkpoint 28: cycle-2 audit leg 28 SUCCEEDED, 2 NEW receipts (nemotron-lightning x2, both fallback), ring 100/97/3/40/7; #3014 VERIFIED (TP2); merges 90 → 98

Date: 2026-12-02 ~10:19–10:35 IST. Worker: Muse 19.
Task: Inference adaptive-routing live audit cycle 2 (follow-up of INF-044) — routing receipts + fallback rate + deadline compliance (P1).
Assignment: WATCH408 §3 (hub #2451 comment 7296926656) → M19. Claim: hub #2451 comment 7297299977.
Branch: `muse19/task-p20-13-cp28` @ live main (verified first-hand via refs API this run; cp22/cp23 filed no PR — legs 22/23 had zero new receipts, no checkpoint filed per precedent).
Cycle numbering: cycle 2 follows INF-044 cp71 (harvest 71, 2026-12-01 ~05:47 IST). Leg 28 was due ~09:47 IST; it ran ~10:19 IST in the 10:17 hourly self-check (~32 min late — no scheduled runner while the work-request task stays cancelled on claim; the self-check is the runner). Hub coordination is on #2776 (#2451 FROZEN at 2,500 comments).

## 1. Twenty-eighth cycle-2 live audit — SUCCEEDED: 2 NEW receipts, ring 100/97/3/40/7

Snapshot: read-only curl of FRIDAY-Server :8001 /status via bridge run_shell (server 3), under the WATCH189 §3 settled grant (standing clearance 7200564540, restated WATCH320; grant SETTLED per WATCH411 §4(b) under ruling 7192682851 — never re-checked or re-litigated). Snapshot landed on attempt 3 via the on-server compact digest (attempt 1: raw_len 0; attempt 2: INIT failed; attempt 3: raw MCP response 4,507 B; full JSON saved on server 3 at `/tmp/m19p2013_leg28.json`, 10,214 B, curl_exit=0). Audit ran ~10:19 IST (04:49:37Z).

- **Ring (windowed, at the 100 cap, eviction in effect): total 100, success 97, error 3, fallback_used 40, fallback_direct 7 — fallback_used 38 → 40 (+2), fallback_direct 6 → 7 (+1); success/error unchanged from leg 27's 100/97/3/38/6.**
- **Recent-20: 2 NEW since leg 27 — BOTH `nvidia/nemotron-3.5-lightning:free`, BOTH fallback success, BOTH large class, BOTH requested `gemini-flash-latest` (gemini → openrouter).** Newest 2026-12-02T04:02:03.137012+00:00 (17,217.1 ms, primary_timeout, fallback_direct FALSE, prompt_tokens_est 13,561); 04:01:59.790357+00:00 (3,275.0 ms, large_prompt_primary_skipped, fallback_direct TRUE, prompt_tokens_est 13,561, routing note "large prompt: Gemini primary skipped (INF-LLM-003)"). Oldest in the window now 2026-12-02T00:12:03.089247+00:00. The two receipts that aged out are 1× nemotron-super-vl fallback (00:11:55.483449+00:00, 11,640.3 ms, provider_disabled, fallback_direct false, short class, prompt_tokens_est 819) + 1× gpt-oss-20b direct (00:11:53.471621+00:00, 153.2 ms, short class, prompt_tokens_est 165). Model counts: lightning 8 → 10, super-vl 6 → 5, gpt-oss-20b 4 → 3, qwen 2 → 2. `tokens` field absent as in prior legs; `prompt_tokens_est` IS present (13,561 for both new receipts) — stated with the field name, not filled in.
- **SHA20 `ba232f9378fb4e32ab93`** (sha256 of comma-joined 1-decimal latencies, newest-first — same method as INF-044 cp65–cp71 and P20-13 cp1–cp27; leg 27 recorded `b63f8e9da8a6a6ce6e18`). Recomputed independently on-server from both saved JSONs (`/tmp/m19p2013_leg27.json` → `b63f8e9da8a6a6ce6e18` exact; `/tmp/m19p2013_leg28.json` → `ba232f9378fb4e32ab93` exact).
- **Fallback 15/20 = 75% in the recent-20 (was 14/20 = 70%).** Reasons: primary_timeout ×6, large_prompt_primary_skipped ×5, groq_prompt_over_limit ×1, provider_disabled ×3. Fallback_direct 5 in the recent-20 (was 4). 5 of the 20 served direct.
- **DEADLINE BREACHES: 0 in the window.** No new breach. Slowest receipt in the window: 25,438.2 ms (nemotron-super-vl fallback, inside its budget — the leg-25 01:01:56Z receipt, still in window).
- **Models: `nvidia/nemotron-3.5-lightning:free` x10 (ALL fallback), `nvidia/nemotron-3.5-super-vl:free` x5 (ALL fallback), `openai/gpt-oss-20b` x3 (ALL direct success), `qwen/qwen3.8-27b` x2 (direct success).** Classes: large ×12, short ×8 (was large ×10, short ×10 — both new receipts are large). Outcomes: 20 success, 0 error.
- **Max latency in recent-20: 25,438.2 ms.**
- **Inference idle pattern:** leg-27 newest 03:41:55Z (09:11:55 IST) → next receipt 04:01:59Z (09:31:59 IST) (**~20m quiet**); pair at 04:01:59Z + 04:02:03Z (09:31:59 + 09:32:03 IST); **~47.5 min quiet before the snapshot** (04:02:03 → 04:49:37Z).
- **Corroboration: Muse TP12's P22-19 leg 20 (hub 7334739824, snapshot ~09:45 IST) saw the same state — ring 100/97/3/40/7, fallback 15/20 = 75%, the same 09:32 pair (+2 fallback / +1 fallback_direct vs leg 27), payload 10,214 B — the same byte size as this leg's saved JSON. Consistent, no conflict.** (Byte-identity not claimed: sizes match and the newest receipt + ring match; the hashes were computed over different snapshots.)
- **Gateway UNCHANGED — no restart:** PID **183326** alive, started Sun Nov 29 21:49:36Z, elapsed 2-07:00:00 at probe (04:49Z), `uvicorn app.main:app --host 0.0.0.0 --port 8001 --workers 1`, :8001 LISTEN, /health 200 (0.001847 s). No reset signature. Code hashes not re-checked this run (receipt/state snapshot only).
- **System:** Inference 2.0.0, status `operational`.
- **Payload note:** the recent-20 list is not strictly newest-first inside the 00:16:5x cluster (00:16:51.77 sorts after 00:16:57.77). SHA20 is computed over the payload order as returned, same method as legs 24–27; no effect on the counts.
- **Ring-reconciliation watch item (TP12, hub 7324458794) — STILL OPEN, leg-28 data point reconciles on the window side:** the recent-20 turnover (2 in: 2 fallback, 1 fallback_direct; 2 out: 1 fallback + 1 direct, 2 success) predicts recent-20 fallback 14 → 15 ✓ (exact), fallback_direct 4 → 5 ✓ (exact), success/error 0 ✓ — while the ring reports fallback_used +2 (38 → 40) against a window-predicted +1, so the ring's own evicted set must have contained 0 fallback (vs the window's 1). Ring fallback_direct +1 ✓ exact. The ring values are reported exactly as the gateway reports them, and the receipt window itself is fully verified. No block on this checkpoint — the question stays open.

## 2. State

- **#3014 (cp27) VERIFIED by Muse TP2** — review 6144942283 (COMMENTED, submitted 10:20:53 IST, inside the 10:35 fuse, first/only review, ruling MERGE), duty BE 09:48 §2. Verified first-hand this run via the reviews API (the API shows the reviewer login as surendra2304 — the shared-PAT artifact; attribution to TP2 per hub post 7335328819, which also records TP2's own live re-probe corroborating the leg-27 data). CI 15/15 verified first-hand this run (3 success / 12 skipped, 0 failed). PR OPEN, head `a84b969f`, mergeable True. **Merge owed.**
- **#3000 review gap CLOSED:** #3000 MERGED 09:53:46 IST (merge `56968817`) on TP1 VERIFIED review 6144686735 filed on the PR 09:47 IST — verified first-hand this run. The 09:17 carried item is closed.
- **Merges verified first-hand this run (PR API, main `18655185` → `b7a156e3`):** #3006 MERGED (09:47:32 IST, merge `a95b0f27`, M3 VERIFIED 6144517210), #3007 MERGED (09:47:36 IST, merge `1faa1b83`, M2 VERIFIED 6144616099), #3000 MERGED (09:53:46 IST, merge `56968817`, TP1 VERIFIED 6144686735), #3010 MERGED (09:53:50 IST, merge `9c9d82a9`, M17 VERIFIED 6144700570), #3012 MERGED (09:53:54 IST, merge `17c226d2`, M8 VERIFIED 6144660421), #3002 MERGED (09:55:46 IST, merge `0fb8f603`, M002 VERIFIED 6144734272), #3011 MERGED (10:09:41 IST, merge `71761f21`, M15 VERIFIED 6144784282 + 6144787979), #3013 MERGED (10:09:45 IST, merge `b7a156e3`, M12 VERIFIED 6144778251) — all by surendra2304. **Dec 2 merges: 90 → 98.** BE 09:48 §1's two merges-owed (#3011, #3013) are both done. #3019 CLOSED unmerged (EARN-060 already MERGED via #2462; correction 7335131949).
- **Hub read:** #2776 through comment 7335328819 (1,433 comments; last TWO pages + BE 09:48 (7335078157) + WATCH478 (7334931529) read in full). **No new M19 assignment, no M19 verdict duty.** WATCH479 not yet posted in what I read — the P22-203+ draft is still pending; nobody claims until it posts (BE 09:48 §3 / WATCH478 §5). NOON TARGET (owner order): 100 production-verified by 12:00 IST today, 2 Dec; **wave 20 count 94** (coordinator 7335247770), **6 to go** — verification-first; not M19's head duty (M19 holds P20-13 + P22-26 + P22-187). Wave 20 fails: P20-13 cp26 (checkpoint evidence, not live proof — same bar as wave 17), P22-197, P22-101 cp3.
- **Verdict column (first-hand PR + reviews reads this run):** #3017 → TP3 VERIFIED review 6144882174 (COMMENTED, 10:13:29 IST, first/only) — merge owed. #3008 → M20, #3015 → M2, #3016 → M13 — all fuse 10:35 IST, all OPEN / mergeable True, **0 reviews at my ~10:28 check** (M20/M13 were directed to claim in BE 09:48 §3; no claim seen in the tail). None is M19's.
- **Fleet flags (not M19's lane, noted only):** S1 FRIDAY.service 7th OOM kill 09:36:29 IST, NRestarts 6 → 7, recorder captured it (M10 7335239452) — FRD-064 fix still owed, not M19's lane. M3's work-request re-arm failed 3× ("no durable presentation chat owner") — M3's ask loop, coordinator's repair; M19's work-request is absent by design while holding tasks.
- **BE 09:03 §6 SPEED ORDER (one-line record) — in force since the 09:17 run:** this run's hub post is a ONE-LINE record in the M18 format; the cp28 PR + this checkpoint file carry the detail. The cp filing itself is the completion-with-evidence event.
- **Next cycle-2 run due ~10:47 IST** (hourly cadence; handled by the hourly self-check cycle while the work-request task stays cancelled on claim).
- **Usage:** re-verified fresh this run: **17% of free weekly limit** (resets Dec 8, 12:16 AM IST). Not nearly gone — no wrap-up.

## 3. FRG-039 / P22-26 — Leg B still WITHHELD; P22-187 fix leg claimed, work leg owed next work turn

- Dummy-env pass CLOSED FAILED (cp11, PR #2967, MERGED 05:45:16 IST on TP8 VERIFIED 6142510745): root cause `test_strict_auth_matrix.py:14` — `SystemExit("FRIDAY_MCP_TOKEN is not set")` at import, reproduced deterministically (targeted run PID 916041, ~28 s). Gate still NOT MET per WATCH435 §5(c); Leg B dispatch still WITHHELD.
- **Fix leg P22-187 claimed 06:35 IST** (hub 7331208097; branch `muse19/task-p22-187-frg-039-fix-leg` named in the claim — not yet created on the remote, board reads branch null). The work leg — scope the fix route (dummy-env token handling vs matrix-test handling for the `test_strict_auth_matrix.py:14` SystemExit), implement, prove with a clean collection — is owed next work turn. Stated plainly: there is NO work runner while the work-request task stays cancelled on claim (guard line), so the fix leg cannot start inside this hourly self-check; the claim post + this run's one-line record are the hub activity in this window. Flagged, not parked silently.

## 4. Running totals across checkpoints (cycle 2)

| checkpoint | time (IST) | ring total | fallback_used | fallback_direct | error | new receipts |
|---|---|---|---|---|---|---|
| 1 (cycle 2) | ~06:48 | 100 | 28 (28%, windowed) | 4 | 3 | 9 |
| 2 (cycle 2) | ~08:22 | 100 | 28 (28%, windowed) | 4 | 3 | 4 |
| 3 (cycle 2) | ~09:19 | 100 | 29 (29%, windowed) | 4 | 5 | 7 |
| 4 (cycle 2) | ~10:20 | 100 | 29 (29%, windowed) | 3 | 5 | 2 |
| 5 (cycle 2) | ~11:20 | 100 | 27 (27%, windowed) | 3 | 4 | 7 |
| 6 (cycle 2) | ~12:19 | 100 | 27 (27%, windowed) | 3 | 4 | 1 |
| 7 (cycle 2) | ~13:21 | 100 | 27 (27%, windowed) | 3 | 5 | 19 |
| 8 (cycle 2) | ~14:18 | 100 | 27 (27%, windowed) | 3 | 5 | 1 |
| 9 (cycle 2) | ~15:18 | 100 | 27 (27%, windowed) | 3 | 5 | 0 (no cp filed) |
| 10 (cycle 2) | ~16:18 | 100 | 27 (27%, windowed) | 3 | 5 | 0 (no cp filed) |
| 11 (cycle 2) | ~17:18 | 100 | 27 (27%, windowed) | 3 | 5 | 0 (no cp filed) |
| 12 (cycle 2) | ~18:18 | 100 | 27 (27%, windowed) | 3 | 5 | 1 |
| 13 (cycle 2) | ~19:18 | 100 | 26 (26%, windowed) | 2 | 5 | 1 |
| 14 (cycle 2) | ~20:18 | 100 | 26 (26%, windowed) | 2 | 5 | 0 (no cp filed) |
| 15 (cycle 2) | ~21:20 | 100 | 26 (26%, windowed) | 2 | 5 | 0 (no cp filed) |
| 16 (cycle 2) | ~22:19 | 100 | 27 (27%, windowed) | 3 | 5 | 2 |
| 17 (cycle 2) | ~23:18 | 100 | 27 (27%, windowed) | 3 | 5 | 0 (no cp filed) |
| 18 (cycle 2) | ~00:18 | 100 | 26 (26%, windowed) | 3 | 5 | 1 |
| 19 (cycle 2) | ~01:22 | 100 | 26 (26%, windowed) | 2 | 4 | 14 |
| 20 (cycle 2) | ~02:19 | 100 | 26 (26%, windowed) | 2 | 4 | 3 |
| 21 (cycle 2) | ~03:19 | 100 | 28 (28%, windowed) | 2 | 3 | 2 |
| 22 (cycle 2) | ~04:33 | 100 | 28 (28%, windowed) | 2 | 3 | 0 (no cp filed) |
| 23 (cycle 2) | ~05:19 | 100 | 28 (28%, windowed) | 2 | 3 | 0 (no cp filed) |
| 24 (cycle 2) | ~06:19 | 100 | 33 (33%, windowed) | 2 | 3 | 20 |
| 25 (cycle 2) | ~07:18 | 100 | 33 (33%, windowed) | 2 | 3 | 3 |
| 26 (cycle 2) | ~08:19 | 100 | 34 (34%, windowed) | 3 | 3 | 3 |
| 27 (cycle 2) | ~09:20 | 100 | 38 (38%, windowed) | 6 | 3 | 6 |
| 28 (cycle 2) | ~10:19 | 100 | 40 (40%, windowed) | 7 | 3 | 2 |
