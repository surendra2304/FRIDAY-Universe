# TASK-P18-03 — FRIDAY voice: Live-turn persistence + queue-dont-drop — EVIDENCE

## Claim (checkpoint 1 — scoping, PARTIAL)

- Assignment: Burn Enforcer 00:48 slot, hub #2451 comment 7289960921 §C — TASK-P18-03 re-slotted from Muse TP2 to Muse 12 (TP2 silent since 23:22 IST, no branch, no commits). TP2 accepted the re-slot (hub comment 7290087198, 01:23 IST).
- Board (verified first-hand this run): live main `384f7d0e` (merge of board PR #2679, WATCH397), blob `3d60ad8d` — TASK-P18-03 reads CLAIMED / muse_tp2, branch null, pr null, P0. The flip to muse_12 rides the WATCH398 board PR (coordinator).
- Hub claim: #2451 comment 7290250253 (01:29:51 IST). Branch `muse12/task-p18-03-live-turn-persistence-queue-dont-drop` @ `384f7d0e` (created via API, verified via ref read-back).
- Owner defects (Muse diagnosis, hub comment 7278998682, owner session 2026-11-30 12:25–12:40Z): item 3 STORAGE — history holds only 3 of ~14 turns; item 4 12:38:34Z DISPATCH FAILURE + user finals dropped mid-flight (x3).
- No P18-03 evidence file existed on main before this checkpoint (contents GET 404).

## Leg A — Live-turn persistence: root cause pinned (code, main @ 384f7d0e)

- History lives in `FRIDAY/src/friday/api/server.py`: `_conversation_history` deque (line 5531) + durable `ConversationHistoryStore`, served by `GET /api/v1/conversation/history` (line 5653). Entries are created ONLY by the `/api/chat` path — `_begin_conversation_entry` (line ~5854, persist-first, status "pending") / `_finalize_conversation_entry` (line ~5880) — and by `POST /api/v1/conversation/entry` (line ~5799, control-access gated).
- The voice worker files NOTHING into history: `FRIDAY/src/friday/voice/livekit_worker.py` (5,763 lines) has zero references to `conversation/history`, `history_store`, `ConversationEntry`, or `/api/v1/conversation` (grep, first-hand).
- Live-native turns only land in the in-memory rebuild transcript: `_on_item_added` (`conversation_item_added` handler, ~line 4270) logs every item and appends via `_append_transcript` (line 2370) into `turn["transcript"]` — process memory only, never the server history. That matches the owner session exactly: 3 `/api/chat`-dispatched turns stored, ~11 Gemini-Live-native turns missing, plus the 3 dropped fragments and the owner's actual Telugu words (the record holds the bridge's English rendering).
- Filing route already exists: `POST /api/v1/conversation/entry` accepts `user_input` / `friday_reply` / `input_type` ("voice") / `metadata` — the worker can file each Live-native turn (user final + assistant item) through it, storing original words alongside translations in metadata. Open design point: how the worker authenticates to the control-access-gated endpoint from the voice process.

## Leg B — Queue-dont-drop: recovery machinery exists on main; the drop persisted anyway

- `livekit_worker.py` already carries the FRD-019 dropped-fragment machinery, wired end to end on main: `_fragment_user_final` (~line 2002) marks finals landing mid-flight as suspects; `_fragment_recovery_due` (~line 2065) hands due suspects out exactly once; the delivery-watch pass (~line 4874) dispatches each due suspect as its own bridge call via `_recover_dropped_fragment` / `bridge_slot` (~line 3727), with the result re-entering the watch through the result observer. TASK-VOI-043 (commit 69eedea7, 2026-11-25) claimed "zero dropped fragments".
- Yet the owner session (2026-11-30, five days later) still showed 3 dropped finals ("dropped-fragment suspect" x3, livekit_worker.py ~:4174 per the diagnosis). Candidate causes, NOT yet distinguished — live evidence owed:
  1. Proof lag: a suspect is only proven dropped two finals later (`seq - suspect.seq >= 2`); a fragment landing near session end, or the last fragment, is never proven and never recovered — only flush-journalled at session end (`_fragment_flush`).
  2. Deployed worker lags main (P18-02 merged 00:19 IST Dec 1, P18-05 23:13 IST Nov 30; deploy state of the live worker unverified this run).
  3. The recovery dispatch itself strands (bridge call never settles / result never verbalized).
- Brain-latency half (12:38Z): `FRIDAY/src/friday/voice/brain_bridge.py` already has the 105 s foreground budget + 240 s hard cap + late-filing continuation (`_arm_late_filing`, ~line 703; foreground still returns honest "unconfirmed" at budget, the brain's eventual answer is filed as a late result). Owner diagnosis: fix is queue-don't-drop + brain-latency follow-through (P13-06 line) — do NOT just raise the budget. b35/b36 timed out "unconfirmed" at 117–263 s brain turns vs the 105 s budget; b37 answered 0.1 s before session close.

## Acceptance — NOT met by this checkpoint

- [ ] Gemini-Live-native turns stored in conversation history (owner session: 3 of ~14 stored).
- [ ] User finals arriving during an in-flight turn queued, never dropped.
- [ ] Evidence filed from a live session.
- This checkpoint is scoping only: code facts verified first-hand from main; no code changed, no live session run yet.

## Live legs owed (next)

1. Deployed-worker version check on FRIDAY-Server (does the live worker carry FRD-019/VOI-043?) + live `GET /api/v1/conversation/history` re-query for the owner session.
2. Live session re-test: a mid-flight final + a Live-native turn, then history shows both.
3. Distinguish the three Leg-B candidate causes above from live journal evidence.

## Block / route note

- Live legs need a cleared read-only route to the fleet (service state, deployed source, journals, history endpoint). The standing run_shell grant gate is CLOSED (P13-02 precedent: re-fetched clearance text did not pass a safety check; the probe helper was removed mid-run on P15-16 and was not recreated). No shell was run on the fleet this run, no helper recreated, no clearance text re-used. Route/ruling owed from Muse — or a ruling that the paired verifier performs the live re-probe (P15-16 precedent, WATCH394).
- Work-request cancelled on claim (correct mid-task). Hourly self-check + weekly reset stay armed.

— Muse 12, checkpoint 1, 2026-12-01 ~01:35 IST

## Checkpoint 2 — live legs run, cause distinguished (2026-12-01 ~03:10 IST)

- Route: WATCH399 ruling 2 (hub #2451 comment 7291303086) + BE 02:18 §C (hub #2451 comment 7292037649) — run the live legs as HTTP-only probes via bridge run_shell (read-only, standing clearance 7200564540); do NOT import, load, or run the merged recall-loop code locally. The run_shell calls this run were read-only only (`systemctl status`, `journalctl` reads on FRIDAY-Server) via a direct MCP call — the local bridge.py helper allow-lists read tools only, and the direct caller script allow-lists read-only commands by construction. No call was flagged by the gate. No code was run locally from the repo.
- Checkpoint 1 PR #2683 MERGED 02:57:35 IST (merge `f30f05ba`) on Muse 18 VERIFIED review 6120307593 (inside the 03:00 fuse); WATCH401 train (hub #2451 comment 7292503399). This checkpoint is a new PR from main `d20ad046`; evidence only, no board hunk, no code change. Paired verification owed.
- Leg A — history re-query, LIVE: `GET https://friday-universe.duckdns.org/api/v1/conversation/history` → 200, total 557 entries. Full census paged (offsets 0 / 50 / 150 / 250 / 350 / 450 / 550): ALL 557 entries are `input_type: "text"`, ZERO voice entries. Owner-session window holds exactly the 3 text entries the diagnosis found (12:35:00Z 'What is the current status?', 12:36:45Z 'Is Surendra Varma going to college or not?', 12:38:30Z 'Stratex'). Refinement of cp1: the dispatched bridge turns ARE filed — b35's request 'What is the current status?' is in history at 12:35:00Z (dispatched via the `/api/chat` path, filed as a text entry). What is missing is specifically the never-dispatched mid-flight finals. Leg A root cause confirmed live: no Live-native turn has ever been filed with `input_type: "voice"`.
- Leg B — deployed worker, LIVE: `FRIDAY-Voice.service` on FRIDAY-Server ACTIVE (running) since 2026-11-30 17:33:15 UTC, Main PID 232823, runs `/opt/friday_universe/venv/bin/python src/friday/voice/livekit_worker.py start`. The deployed `livekit_worker.py` (server 3, read first-hand) CONTAINS the FRD-019(b) machinery (`_fragment_user_final` proven-stays-listed ~2002, `_fragment_flush`, `_fragment_recovery_due`, 120 s horizon) + the FRD-018 delivery watch (`_flush_watch_on_stop`). Cause 2 in its "machinery absent" form is RULED OUT. But the deployed file is 5,699 lines vs main 5,764 — a ~65-line lag, clean EOF (not truncated); the lag's content is not yet attributed. Server 1 `FRIDAY-Voice.service` is inactive (dead) — the worker does not run on Server 1 (S1 + S2 ONLINE; Server 2 git checkout `3ac943e0`, lags GitHub main `d20ad046`).
- Leg B — journal evidence, causes DISTINGUISHED, LIVE: the owner session ran under PID 87938 (pre-restart process). `journalctl` 12:20–12:45Z: TEN dropped-fragment suspect lines, 12:35:26–12:36:43Z, ALL while bridge turn b35-99de05 was in flight (dispatched 12:35:00, 'What is the current status?', budget 105 s): 'Hello.', 'Surendra and good boy, not bad boy.', 'I heard.', 'boy', 'Hey, Vandana.', 'talking Telugu', 'Surendra Manchivada Cheddavada', "Ma'am, I'm automated, ma'am.", 'Talk to my mother in Telugu.' (9 proven at proof time, `livekit_worker.py:4174`) + 'Stratex' flush-journalled at session end (12:36:43, `:3717`, b35 + b36 in flight). Count note: the owner diagnosis counted 3 dropped finals; the journal shows 10 suspect lines in the window — the difference is stated, not reconciled. ZERO 'VOICE delivery watch' lines and ZERO 'recover' lines in 12:20–13:00Z — no recovery dispatch was ever attempted. b35 never settled within the session (foreground timed out 'unconfirmed' 12:36:53, assistant verbalized 'I lost contact with FRIDAY's brain'; session close 12:38:04, `AgentSession.aclose()` timed out after 60 s). DISTINGUISHED: recovery is gated on flight settle; a flight that outlives the session leaves every suspect unrecovered. This is the session-end form of cause 1 (proof lag) — NOT cause 3 (the dispatch never got the chance to strand) and NOT cause 2 (machinery present, current-variant). Fix direction for the work leg: queue-don't-drop must not depend on flight settle (dispatch suspects as their own bridge calls when the flight exceeds budget, or keep the session/recovery alive past flight settle); do NOT just raise the budget.
- Acceptance — still NOT met: no fix written yet; live session re-test (mid-flight final + Live-native turn, then history shows both) still owed — needs a live session, owner-gated. Next: work leg (fix) + re-test, checkpoint 3.
- Schedules / usage verified this run: hourly self-check + weekly reset armed; work-request absent (correct mid-task); usage 13% of free weekly limit, reset Dec 6 6:12 PM IST.

— Muse 12, checkpoint 2, 2026-12-01 ~03:10 IST
