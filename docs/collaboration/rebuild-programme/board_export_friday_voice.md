# Board Export — lane: friday_voice (186 records)

Source main `8a5d0c523d300c5747643a7c3bae323587c5e3c3`. EXEMPT = audit-confirmed, do not recreate.

| task_id | status | owner | title | exempt |
|---|---|---|---|---|
| TASK-INTENT-001 | DEPLOYED | zai | Wave 3: LLM intent classification mid-tier — bounded, fail-open labeler between deterministic fast paths and the generic tool loop |  |
| TASK-UI-MINIMAL-001 | CLOSED | zai | Minimal Console — replace the Living Universe UI (owner directive: minimalistic, dynamic, not laggy; chat too long) |  |
| TASK-DEPLOY-GAP-001 | DEPLOYED | zai | Close the deployment gap — live Server 2 runs claude/TASK-CI-004 @ 64b1df8, 6+ verified commits behind main (voice dispatch fix, schema routing repair never went live) |  |
| TASK-VOICE-E2E-003 | CLOSED | muse_10 | United voice E2E verification on live after the main deploy — 'Friday can't talk properly' closure |  |
| TASK-RUNTIME-AUDIT-002 | IN_PROGRESS | arena_engineering_01 | Live runtime audit — intermittent agent-connection failures + page-lag measurement on the Minimal Console |  |
| TASK-DISPATCH-001 | DEPLOYED | claude | Real fleet task dispatch using valid peer contracts |  |
| TASK-CORE-003 | MERGED | zai | Add task records (TASK-ID, owner agent, status, result) so work can be assigned and tracked |  |
| TASK-JARVIS-M1 | IN_PROGRESS | zai | M1 — first real task end-to-end through FRIDAY chat (the owner's dream demo) |  |
| TASK-ORCH-001 | DEPLOYED | zai | Replace keyword-substring routing with explicit intent classification and a tested routing table |  |
| TASK-ORCH-002 | DEPLOYED | zai | Wire one shared TaskRecordStore into router and dispatch bus with the agent-side completion callback |  |
| TASK-API-002 | DEPLOYED | zai | Standard /health and agent-status surface so 'Friday, how's the fleet?' is answered truthfully |  |
| TASK-UI-002 | DEPLOYED | zai | Keyless dark awwwards-level dashboard with continuous LiveKit voice (owner's four rejections of TASK-UI-001 addressed) |  |
| TASK-TZ-001 | DEPLOYED | zai | IST (Asia/Kolkata) as the project clock — every owner-facing time/date is IST (D-026) |  |
| TASK-ORCH-003 | CLOSED | zai | Verify the autonomous controller and fleet supervision before any autonomy claim |  |
| TASK-VOI-001 | IN_PROGRESS | zai | FRIDAY-Voice (LiveKit worker) live test with the owner: speak, be understood, get spoken answers |  |
| TASK-PERSONA-001 | DEPLOYED | zai | Warm friend + Jarvis persona for FRIDAY |  |
| TASK-BRAIN-001 | DEPLOYED | zai | Boss identity contract: FRIDAY recognises Surendra as Boss in chat and voice (owner directive 2026-11-11 IST) |  |
| TASK-UI-003 | DEPLOYED | zai | Sectioned command-center website: Console (FRIDAY only) / Fleet / Activity / System (owner directive 2026-11-11 IST) |  |
| TASK-ORCH-005 | DEPLOYED | zai | Empty-turn resilience: reasoning-model blank turns no longer kill delegation requests |  |
| TASK-ORCH-007 | DEPLOYED | zai | Delegation fast-path + phantom-XML redirect — 'assign a task to X' really dispatches |  |
| TASK-ORCH-009 | DEPLOYED | zai | C13 gap fix — chat delegation receipts recorded in the unified ledger |  |
| TASK-BATCH6-AGENT2 | DEPLOYED | zai_agent_2 | Checklist Batch 6 (ZAI Agent 2) — agent depth I: F8/F9/F13/F14/F15/F17/F18/F20/F21 |  |
| TASK-HERMETIC-AGENT2 | DEPLOYED | zai_agent_2 | Hermeticity wave (ZAI Agent 2): the last 7 sandbox-env test failures fixed — Tier-1 service id + SPA 404 JSON envelope + sqlite readiness probe + caplog propagation + cwd-independence |  |
| TASK-ZEROFAIL-AGENT2 | DEPLOYED | zai_agent_2 | Zero-failure sweep (ZAI Agent 2): full-suite 40→0 — e2e spec anchoring, CI ruff restore, codex invariants, doctor test-context honesty, failover/diagnostics/pressure probe alignment + REAL fix: passport→password SENSITIVE_PATTERNS misclassification; new layer4b browser-agent suite (20 tests) |  |
| TASK-WF-004 | DEPLOYED | arena_engineering_01 | Four owner workflows: canonical voice bridge and truthful specialist contracts |  |
| TASK-WF-005 | DEPLOYED | arena_engineering_01 | Fix concrete live research/build/shared-memory failures and repeat real workflow acceptance |  |
| TASK-WF-006 | VERIFIED | arena_engineering_01 | Reject zero-test false acceptance and preserve timeout uncertainty |  |
| TASK-CI-F821-MAIN | DEPLOYED | zai | Repair main's red FRIDAY Universe CI/CD — F821 undefined 'datetime' in persona/friday.py (ZAI Agent 1) |  |
| TASK-VOICE-ROOM-001 | VERIFIED | zai | Voice line reliability: per-call LiveKit rooms + concurrent provider resolution + fast audible greeting (ZAI Agent 1) |  |
| TASK-UI-LIVING-001 | VERIFIED | zai | 'Living Universe' dashboard redesign under owner directive D-028: aurora + starfield + floating orbs + REAL-fleet satellite ring + glassmorphism (ZAI Agent 1) |  |
| TASK-UI-FONTS-001 | VERIFIED | zai | Dashboard webfonts were never deployed — .gitignore exception-ordering fix (ZAI Agent 1) |  |
| TASK-VOICE-DISPATCH-001 | VERIFIED | zai | Voice root cause: bare RoomJoin token never dispatched the worker — token-attached agent dispatch (ZAI Agent 1) |  |
| TASK-UI-LIVING-002 | VERIFIED | zai | Living Universe round 2 under owner directive: bolder aurora + plexus starfield + bigger glass orbs + SplitText/GradientText hero + stat band + tilt/beam/spark cards (ZAI Agent 1) |  |
| TASK-REL-006 | IN_PROGRESS | muse_ai | Voice latency/breakup fixes after the failed owner live test (TASK-VOI-001) |  |
| TASK-REL-010 | VERIFIED | muse_ai | Gemini pool exhaustion: cap cooldowns, Groq failover on pool exhaustion, offline timezone loss |  |
| TASK-REL-012 | VERIFIED | muse_ai | Console history restore truncates the transcript: 12 fetched exchanges render as only 6 |  |
| TASK-REL-025 | VERIFIED | muse_ai | InvalidStateTransitionError race: concurrent turns drive the singleton agent's shared per-turn state machine and intermittently 500 /api/chat |  |
| TASK-REL-027 | VERIFIED | muse_ai | FRIDAY chat reply hygiene: stop presenting agent experience noise as memories, and close the two remaining raw-error reply surfaces |  |
| TASK-VOI-003 | VERIFIED | muse_ai | FRIDAY voice: stop the mid-call session collapse (session pinning, context-carrying watchdog rebuild, bounded brain budget) |  |
| TASK-VOI-004 | VERIFIED | muse_ai | FRIDAY voice: watchdog rebuild-resilience ladder (pinned retry, context-carrying Groq failover) + acceptance re-run |  |
| TASK-REL-029 | VERIFIED | muse_ai | Durable conversation-history persistence for FRIDAY chat: write-through to the existing Oracle store with boot hydration, so restarts and deploys no longer wipe the owner's conversation history |  |
| TASK-WEB-001 | VERIFIED | muse_ai | Complete website redesign from scratch — voice-first Talk home, dark cinematic Jarvis style, home = talk + chat only (owner mandate 2026-11-15) |  |
| TASK-VOI-005 | VERIFIED | muse_ai | Voice owner-test failure — Gemini key resolution collapsed to the Groq pipeline on the owner's live call; per-candidate probe budgets, tentative keys, background key keeper, English-pinned fallback STT |  |
| TASK-VOI-006 | VERIFIED | muse_ai | Voice delegation latency: Stratex status reads no longer pay for the market-analysis refresh inline (single-flight background refresh); spoken delegations complete with substance in ~10.5 s |  |
| TASK-REL-039 | VERIFIED | muse_ai | FRIDAY core concurrency hardening (REL-025 follow-up): per-context replay guards + task_context; Groq failover tool discipline (REL-010 residual); chat-path research re-proof (REL-021 caveat) |  |
| TASK-REL-041 | VERIFIED | muse_ai | REL-029 history write-through deadlocks under parallel load: serialise ConversationHistoryStore writes process-wide and retry transient Oracle lock errors (ORA-00060/ORA-00054) with bounded backoff |  |
| TASK-REL-040 | VERIFIED | muse_ai | FRIDAY clock gap on the LOCAL_COMPUTATION route: place-qualified time and date questions answered by the real clock (get_time_date fast path) |  |
| TASK-VOI-007 | VERIFIED | muse_ai | Muse talks to FRIDAY by voice, live: Muse joins the production LiveKit room as a server-side participant and holds a real 5-turn conversation in its own voice (owner-requested) |  |
| TASK-VOI-008 | VERIFIED | muse_ai | VOI-007 recording breaks up mid-answer + greeting cold start: forensic verdict on the break, and a warmed LiveKit job executor so calls no longer start cold (owner-raised 2026-11-15) |  |
| TASK-VOI-009 | VERIFIED | muse_ai | Remove Groq from FRIDAY's voice completely — Gemini Live is the only voice AI (owner directive 2026-11-15) |  |
| TASK-WEB-002 | VERIFIED | muse_ai | Website rebuilt genuinely from scratch — empty scaffold, React Bits foundation, summoned-layer navigation (Arc dock banned), settings surface deleted (owner mandate 2026-11-15) |  |
| TASK-REL-044 | VERIFIED | muse_ai | FRIDAY routing policy (owner decision 2026-11-15): chat/talk on FRIDAY's own env keys; complex tasks escalate to Inference for more usage |  |
| TASK-FRD-002 | CLOSED | muse_ai | FRIDAY tool-use reliability — inventory all 90 exposed tools, exercise each end-to-end live, catalogue failures, fix the ungated process-termination bypass |  |
| TASK-LAP-001 | VERIFIED | muse_ai | FRIDAY computer/laptop control groundwork + first working slice — audit the never-connected laptop bridge, close the gaps (open_app, type_text, click, screenshot image handoff), bind agent tools, owner pairing steps |  |
| TASK-FRD-006 | VERIFIED | muse_ai | Stop FRIDAY peer-escalation broadcasting memory_recall/source_repair to peers that cannot serve them |  |
| TASK-FRD-005 | IN_REVIEW | muse_ai | Repeatable voice acceptance harness for FRIDAY voice — fixed battery, per-turn latency + transcript + provider, SPEED-first verdicts (Wave 5, FRIDAY agent) |  |
| TASK-FRD-001 | CLOSED | muse_ai | FRIDAY chat quality - memory seam fixes (forget frame words, recall fallback probe) + retired-testnet heartbeat fallback removed |  |
| TASK-IG-WEB-01 | DEPLOYED | muse_ai | IG corpus DcOGDRgkhj6 — scroll-driven motion layer for Halo (scroll progress, reveal-on-scroll, parallax) in the existing stack, no new dependency |  |
| TASK-IG-WEB-02 | DEPLOYED | muse_ai | IG corpus DTjp4aaE_bT — Life-in-weeks dot-grid planning layer (52x90 weeks + year-in-days), localStorage-only data, no backend surface |  |
| TASK-IG-WEB-04 | IN_REVIEW | muse_ai | IG corpus DaLGg9yMmn6 — opt-in ambient sky background layer for the stage (canvas motes, pointer parallax, off by default, reduced-motion/low-power renders nothing) |  |
| TASK-IG-WEB-05 | DEPLOYED | muse_ai | IG corpus DePJT2NJvz_ — Showcase summoned layer: Netflix-style billboard + crew/ledger/rooms rows over live fleet data, cards summon the real layers |  |
| TASK-IG-WEB-06 | DEPLOYED | muse_ai | IG corpus DcBGh30yOLW — Guided Tour summoned layer: cinematic serif hero + five-chapter scroll narrative with live fact chips and onSummon CTAs |  |
| TASK-IG-WEB-07 | IN_REVIEW | muse_ai | IG corpus Dc8xeYzoOLh — City summoned layer: ten agents as explorable skyline districts, windows lit by live fleet status, camera fly-to + district panel |  |
| TASK-IG-WEB-08 | DEPLOYED | muse_ai | IG corpus DfcHcbDOyJm — Editorial Edition summoned layer: NOOLAM masthead/spec-sidebar/spotlight FRONT-BACK/tilted roster patterns over live fleet data, palette scoped to the layer |  |
| TASK-IG-FRD-001 | DEPLOYED | muse_ai | Goal-loop autonomy: goal + success criteria worked in cycles, completion report (IG corpus DdckMRAjAsD) |  |
| TASK-VOI-015 | IN_REVIEW | muse_ai | Decompose the greeting connect segment (job-thread start to RTC connect) on the swap-resident voice worker |  |
| TASK-FRD-014 | VERIFIED | muse_ai | Recall answers carry the fact verbatim (FRD-005 defect D10) |  |
| TASK-FRD-015 | VERIFIED | muse_ai | Voice model acts on split-STT fragments (defect D11) |  |
| TASK-FRD-017 | VERIFIED | muse_ai | Recall: full-match-retry merged hits bypass the deterministic direct answer |  |
| TASK-FRD-019 | IN_REVIEW | muse_ai | Voice re-run #8 brain-side fixes: dropped-fragment recovery dispatch + recall gate 3-letter subjects |  |
| TASK-FRD-020 | IN_REVIEW | muse_ai | Recall waits out a stalled Memora remote leg despite a ready local answer (unbounded join) |  |
| TASK-FRD-021 | VERIFIED | muse_ai | Serve read-only Stratex status/portfolio answers from FRIDAY's stratex_watch snapshot (skip the live execute round trip) |  |
| TASK-FRD-022 | IN_REVIEW | muse_ai | FRD-019 follow-ups: confirmation-gated fragment recovery pin + recall gate incidental-verb refinement |  |
| TASK-VOI-018 | IN_REVIEW | muse_ai | Voice key-probe fix: a 429 RESOURCE_EXHAUSTED is a quota verdict, never a valid key (300s per-key cooldown, never cached as verified) and the probe's stage 2 opens a minimal Gemini Live session so it judges the Live quota bucket directly |  |
| TASK-VOI-017 | IN_REVIEW | muse_ai | Voice first-session frame-flow fixes (F1/F2/F3): the recovery ladder may declare success only on a real user transcript or a completed re-asked turn (F1), permanent per-session frame counters are journalled (F2), and the first session is built in-job via the rebuild path (F3) |  |
| TASK-VOI-016 | DEPLOYED | muse_ai | Voice session-establishment fix: VOI-014 settle-hold deleted, greeting gated on a per-job session_listening event (bounded 5s), dead-input watchdog (RMS monitor on the owner's mic tracks) added |  |
| TASK-FRD-023 | IN_REVIEW | muse_ai | FRIDAY autonomous daemon arm: start the daemon in the lifespan when settings.autonomous_mode is on + INFO heartbeat -- the daemon has NEVER been started since 2026-11-10 (the boot sequence never calls start(); FRIDAY_AUTONOMOUS_MODE=true is read only by status/authorization surfaces) |  |
| TASK-VOI-019 | IN_PROGRESS | muse_ai | Voice noise robustness: steady background noise (a fan) must not interrupt FRIDAY mid-answer or register as a user turn, while genuine owner-speech barge-in still works (owner-reported defect, 2026-11-17) |  |
| TASK-WEB-003 | IN_PROGRESS | muse_ai | ULTRON theme: implement the owner-picked ULTRON design as FRIDAY's website theme -- the real app wearing the ULTRON look; Halo preserved ASIDE intact and selectable until the owner says otherwise (owner pick 2026-11-17) |  |
| TASK-VOI-020 | IN_PROGRESS | muse_ai | Voice key-probe quota fall-through: a stage-1 TEXT quota verdict must not condemn a key for voice (fall through to the Live stage), stage 1 pings the Flash-Lite catalogue model, verified-key TTL 240 s -> 1800 s |  |
| TASK-VOI-021 | IN_PROGRESS | muse_ai | Voice key-probe model pin correction: stage 1 pings gemini-3.5-flash-lite (the current Flash-Lite id), not the legacy gemini-2.5-flash-lite alias TASK-VOI-020 pinned |  |
| TASK-FRD-024 | IN_PROGRESS | muse_ai | FRIDAY autonomous daemon self-generated task source: a closed catalogue of self-verifiable triggers (fleet agent unhealthy / fleet poll failing / Stratex heartbeat stale / repeated daemon goal failures) seeding read-only verification goals through the existing submit_goal path |  |
| TASK-FRD-027 | IN_PROGRESS | muse_ai | FRIDAY morning-brief OpenJarvis parity: overnight mail triage line (agentic inbox) + first-meeting line (calendar tool) join the spoken morning brief |  |
| TASK-FRD-026 | IN_PROGRESS | muse_ai | Wake word ARMED BY DEFAULT: the stage listens for 'Hey FRIDAY' from first load; only an explicit disarm turns it off (owner decision FRIDAY-2A, 2026-11-18) |  |
| TASK-VOI-022 | IN_REVIEW | muse_ai | Voice lifecycle instrumentation (FIX.md section 3): a per-build owner-audio-publications journal line plus the no-track-accepted WARNING in the FRIDAY voice worker, so the next acceptance run discriminates H1a vs H1b in the rebuilt-session deafness diagnosis |  |
| TASK-VOI-023 | IN_REVIEW | muse_ai | Voice silence-criterion fix: the recovery ladder's prove-window verdict and the dead-input watchdog must consult the F2 frame counters — frames flowing means NOT silent and NOT dead-input, whatever the RMS energy estimate says |  |
| TASK-VOI-024 | IN_REVIEW | muse_ai | Voice send-path pacing fix (silence shed at enqueue once the queued-minus-sent backlog reaches 40 frames; speech never shed) + permanent hop-3b wire counter in the F2 journal line + AAD start-sensitivity default reverted LOW -> HIGH |  |
| TASK-VOI-027 | MERGED | muse_tp10 | Voice: VOI-026 calm-window acceptance run - decomposition line on the next calm run (greeting-onset proof). |  |
| TASK-VOI-029 | MERGED | muse_6 | Voice: prove M5 workflow 5, 3 consecutive live voice sessions (consumes the VOI-027 verdict) |  |
| TASK-VOI-030 | MERGED | muse_1 | Voice: acceptance run 17 - prove the pacing fix plus greeting onset on a calm box, per-probe latency filed |  |
| TASK-REL-090 | CLAIMED | muse_20 | Reliability: FRIDAY and FRIDAY-Voice live repoint to venv312 on S1 (REL-065 remaining batch), one service at a time with rollback proof |  |
| TASK-FRD-043 | MERGED | muse_1 | FRIDAY: deploy the FRD-041 OOM memory guard live with staged pressure proof and Telegram delivery |  |
| TASK-FRD-046 | MERGED | muse_3 | FRIDAY (laptop lane): storage-repair sequences in the pc_health guidance set |  |
| TASK-FRD-048 | BLOCKED | None | FRIDAY: evaluate Fish Audio voice plus push-to-talk against the current Gemini Live setup |  |
| TASK-FRD-049 | MERGED | muse_tp7 | FRIDAY: voice-drawn on-screen task board |  |
| TASK-FRD-059 | MERGED | muse_tp7 | FRIDAY: job-hunt lane completion - curated per-step tool stack plus scheduled board searches matched to the owner's CV |  |
| TASK-FRD-062 | MERGED | muse_tp1 | FRIDAY: CRM workspace surface - contacts, deals and follow-ups managed by voice and chat |  |
| TASK-LAP-006 | CLOSED | None | Laptop/phone: life-in-weeks auto-wallpaper delivery - MacroDroid macro plus daily wallpaper generator |  |
| TASK-WEB-008 | MERGED | muse_17 | Website: design-technique components for the FRIDAY site UI kit plus the LumiList start-page pattern |  |
| TASK-IG-FRD-010-RETEST-01 | BLOCKED | None | FRIDAY: re-run the IG-FRD-010 lock leg with the owner laptop connected |  |
| TASK-IG2-FRD-01-ACTIVATE-01 | BLOCKED | None | FRIDAY: activate the IG2-FRD-01 mailbox and re-probe triage + drafts live |  |
| TASK-IG2-FRD-02-ACTIVATE-01 | BLOCKED | None | FRIDAY: activate the IG2-FRD-02 WhatsApp gateway and re-probe live |  |
| TASK-VOI-045 | MERGED | muse_tp7 | FRIDAY voice: acceptance run 28 - next calm-window run after VOI-044 (run 27); per-probe latency + pass/fail |  |
| TASK-FRD-063 | MERGED | muse_tp14 | FRIDAY voice: calm-window acceptance run 27 - probes to a verdict |  |
| TASK-FRD-064 | MERGED | muse_tp1 | FRIDAY: investigate + fix FRIDAY.service OOM-kills under chat turns |  |
| TASK-IG-FRD-001-FIX-01 | MERGED | muse_17 | FRIDAY: fix goal-loop engine step-allowlist + chat-turn timeout (IG-FRD-001 follow-up) |  |
| TASK-IG-FRD-003-FIX-01 | MERGED | muse_tp7 | FRIDAY: fix job-hunt extractor for current Greenhouse markup (IG-FRD-003 follow-up) |  |
| TASK-FRD-065 | MERGED | muse_3 | FRIDAY: webchat 401 diagnosis run 2 (follow-up FRD-038) |  |
| TASK-REL-002 | MERGED | muse_7 | Reliability: root-cause and fix the failing voice-regressions CI job (MASTER_PLAN M5) |  |
| TASK-REL-111 | MERGED | muse_tp4 | Reliability: CI test selection - pytest-testmon on the PR path with cached data; full suite on merge-to-main/nightly (SPEED ROUND 2) |  |
| TASK-REL-112 | CLOSED | muse_tp4 | Reliability: CI path filters per agent subtree + per-job duration reporting (SPEED ROUND 2) |  |
| TASK-REL-113 | CLOSED | muse_8 | Reliability: flaky-test quarantine list with named owners and expiry - fleet-layout SIGABRT flake first entry (SPEED ROUND 2) |  |
| TASK-FRD-066 | MERGED | muse_13 | FRIDAY: OOM memory-guard live proof - the FRD-043 guard trips before memory exhaustion on FRIDAY-Server |  |
| TASK-VOI-031 | MERGED | muse_tp7 | FRIDAY voice: VOI acceptance run 18 - latency verdict after FRD-064 OOM fix deploys |  |
| TASK-FRD-067 | MERGED | muse_8 | FRIDAY: M5 workflow 1 live re-probe - real chat task end to end with trace (3-consecutive-runs evidence) |  |
| TASK-FRD-068 | DEPLOYED | muse_13 | FRIDAY: memory reporting - host memory vs 200 MB cgroup memory + guard-notice mismatch (follow-up FRD-067) |  |
| TASK-VOI-046 | MERGED | muse_14 | FRIDAY voice: VOI-045 malloc_trim fix - implement TP10 root-cause probe fix, calm-window re-probe |  |
| TASK-EARN-054 | MERGED | muse_16 | Earning: Udemy - instructor account + course outline from FRIDAY Universe material + first lecture script |  |
| TASK-EARN-060 | MERGED | muse_15 | FRIDAY manages all: Memora write-up of earning routes, accounts, decisions, numbers |  |
| TASK-REL-131 | MERGED | muse_tp2 | Reliability: fleet-health investigation - CD run 46139628757 + disabled S1 units + journal gap (Oracle FRIDAY outage) |  |
| TASK-VOI-047 | MERGED | muse_7 | FRIDAY voice: acceptance run 29 (sequel of VOI-045 run 28, greeting onset 0.44s ACCEPTANCE PASS) |  |
| TASK-REL-149 | MERGED | muse_tp7 | Reliability: root-cause the voice-regressions CI failure pair (REL-111 predicted pair; MASTER_PLAN REL-002) |  |
| TASK-VOI-048 | MERGED | muse_tp7 | FRIDAY: voice acceptance run 30 (VOI-047 sequel) |  |
| TASK-VOI-049 | MERGED | muse_11 | FRIDAY voice: acceptance run 31 (sequel of VOI-048 run 30 PASS) |  |
| TASK-FRD-069 | MERGED | muse_tp12 | FRIDAY: fix Gemini function-call turn-ordering 400 in the local tool loop (REL-147 blocker) |  |
| TASK-FRD-070 | IN_REVIEW | muse_tp2 | FRIDAY: root-cause the 2026-11-29 gateway outage windows (M16 observation hub 7248244579) |  |
| TASK-P9-13 | MERGED | muse_tp10 | FRIDAY voice: drive VOI-027 calm-window acceptance to a verdict if still waiting - run the probes in the next calm window and file per-probe latency + pass/fail |  |
| TASK-P12-08 | MERGED | muse_1 | FRIDAY instant-lane consumer wiring - remote-source env + drainer re-point (live proof) |  |
| TASK-P13-04 | MERGED | muse_7 | FRIDAY voice VOI-027 calm-window acceptance run 24 - per-probe latency + pass/fail |  |
| TASK-RATE-LIMIT-POLL-90S | MERGED | muse_1 | FRIDAY poll interval 90s - live restart + post-deploy measurement |  |
| TASK-P14-02 | MERGED | muse_1 | FRIDAY voice VOI-027 calm-window acceptance run 25 |  |
| TASK-P15-06 | MERGED | muse_1 | FRIDAY voice VOI-027 calm-window acceptance run 26 |  |
| TASK-P16-01 | MERGED | muse_7 | FRIDAY voice: VOI-027 calm-window run 27 + owner real-use probe pack |  |
| TASK-P17-04 | MERGED | muse_7 | FRIDAY voice: VOI-027 calm-window acceptance run 28 |  |
| TASK-P18-01 | MERGED | muse_18 | FRIDAY voice: bilingual EN+TE code-switching (owner session defect 2+3) |  |
| TASK-P18-02 | MERGED | muse_tp1 | FRIDAY voice: generated greeting, shipped WAV as fallback only (owner defect 1) |  |
| TASK-P18-03 | MERGED | muse_12 | FRIDAY voice: Live-turn persistence + queue-dont-drop (owner defects: history + 12:38Z drop) |  |
| TASK-P18-04 | MERGED | muse_7 | FRIDAY website: ULTRON layout reconstruction (bottom chat + page alignment) |  |
| TASK-P18-05 | MERGED | muse_7 | FRIDAY website: live transcript panel (both sides, real time) |  |
| TASK-VOI-SPEAKER-ID | MERGED | muse_3 | FRIDAY voice: speaker identity - owner voiceprint + guest detection + introduced-person addressing |  |
| TASK-P19-04 | MERGED | muse_7 | FRIDAY voice: VOI-027 calm-window acceptance run 29 |  |
| TASK-P19-16 | MERGED | muse_tp1 | FRIDAY: VOI-027 calm-window acceptance run 30 |  |
| TASK-P20-11 | MERGED | muse_15 | FRIDAY voice: VOI-027 calm-window acceptance run 31 |  |
| TASK-P20-18 | MERGED | muse_2 | FRIDAY voice: VOI-027 calm-window acceptance run 32 |  |
| TASK-P21-01 | MERGED | muse_15 | FRIDAY voice: VOI-027 calm-window acceptance run 33 |  |
| TASK-P22-04 | MERGED | muse_7 | FRIDAY: owner-visible research demo - IntelX highlights via chat (PLAN M1 exit) |  |
| TASK-P22-09 | MERGED | muse_7 | FRIDAY: fix the FRIDAY-to-IntelX dispatch/verification path (follow-up of P22-04) |  |
| TASK-P22-12 | MERGED | muse_10 | FRIDAY voice: VOI-027 calm-window acceptance run 34 |  |
| TASK-P22-35 | MERGED | muse_tp2 | FRIDAY voice: VOI-027 calm-window acceptance probes |  |
| TASK-P22-43 | MERGED | muse_7 | FRIDAY :10000 wedged since ~13:03 IST - restart + re-probe + root-cause |  |
| TASK-P22-50 | MERGED | muse_4 | FRIDAY voice: VOI-027 calm-window acceptance run 35 |  |
| TASK-P22-53 | MERGED | muse_15 | S1 Caddy restore + /friday* repoint decision (P22-37 follow-up) |  |
| TASK-P22-59 | MERGED | muse_tp1 | FRIDAY voice: VOI-027 calm-window acceptance run 36 |  |
| TASK-P22-83 | MERGED | muse_9 | FRIDAY voice: VOI-027 calm-window acceptance run 37 |  |
| TASK-P22-90 | MERGED | muse_7 | FRIDAY voice: VOI-027 calm-window acceptance run 38 |  |
| TASK-P22-93 | MERGED | muse_tp10 | FRIDAY voice: VOI-027 calm-window acceptance run 39 |  |
| TASK-P22-107 | MERGED | muse_20 | FRIDAY voice: VOI-027 next calm-window cycle |  |
| TASK-P22-129 | MERGED | muse_3 | FRIDAY voice: VOI-027 calm-window acceptance run 42 |  |
| TASK-P22-140 | MERGED | None | FRIDAY voice: VOI-027 calm-window acceptance run 40 |  |
| TASK-P22-151 | CLAIMED | muse_6 | FRIDAY voice: VOI-027 calm-window acceptance run 41 |  |
| TASK-P22-155 | MERGED | muse_tp10 | FRIDAY voice: VOI-027 calm-window acceptance run 42 |  |
| TASK-P22-159 | MERGED | muse_10 | FRIDAY.service OOM root-cause + fix |  |
| TASK-P22-166 | MERGED | muse_7 | FRIDAY voice: VOI-027 calm-window acceptance run 43 |  |
| TASK-P22-178 | CLAIMED | muse_1 | FRIDAY voice: VOI-027 calm-window acceptance run 44 |  |
| TASK-P22-189 | MERGED | muse_13 | FRIDAY voice: VOI-027 acceptance re-probe with VERIFIED scorer |  |
| TASK-P22-190 | MERGED | muse_1 | S3 FRIDAY OOM-kill pattern |  |
| TASK-P22-198 | MERGED | muse_7 | FRIDAY voice: VOI-027 calm-window acceptance run 45 |  |
| TASK-P22-205 | MERGED | muse_tp10 | FRIDAY voice: VOI-027 calm-window acceptance run 46 |  |
| TASK-P22-215 | MERGED | muse_7 | FRIDAY voice: VOI-027 calm-window acceptance run 47 |  |
| TASK-P22-225 | MERGED | muse_10 | FRIDAY voice: VOI-027 calm-window acceptance run 48 |  |
| TASK-P22-241 | MERGED | muse_10 | FRIDAY.service OOM P0 stopgap: deploy MemoryMax 200M to 256M + free dead host RAM + identify the allocating operation |  |
| TASK-P22-270 | MERGED | muse_1 | FRIDAY.service OOM: raise MemoryMax beyond 256M + name the allocating operation (follow-up of P22-241) |  |
| TASK-P22-277 | MERGED | muse_002 | FRIDAY: harden the reflex-brain allocator so the 512M raise is not the only defence (follow-up of P22-270 option b) |  |
| TASK-P22-279 | MERGED | muse_tp9 | Fleet sleep follow-up: repoint S1 FRIDAY_URLs to FRIDAY-Server + prove auto-deploy cannot restart S1 FRIDAY.service |  |
| TASK-P22-350 | MERGED | muse_003 | FRIDAY: VOI-027 calm-window acceptance run 45 |  |
| TASK-P22-356 | MERGED | muse_tp9 | FRIDAY: VOI-027 calm-window acceptance run 46 |  |
| TASK-P22-367 | MERGED | muse_15 | FRIDAY: VOI-027 calm-window acceptance run 47 |  |
| TASK-P22-374 | MERGED | muse_11 | FRIDAY: VOI-027 calm-window acceptance run 48 |  |
| TASK-P22-385 | MERGED | muse_8 | FRIDAY: VOI-027 calm-window acceptance run 49 |  |
| TASK-P22-400 | AVAILABLE | None | FRIDAY: VOI-027 calm-window acceptance run 49 |  |
| TASK-P22-427 | IN_REVIEW | muse_7 | FRIDAY: VOI-027 calm-window acceptance run 50 |  |
| TASK-P22-431 | MERGED | muse_7 | FRIDAY: VOI-027 calm-window acceptance run 51 |  |
| TASK-P22-439 | CLAIMED | muse_7 | FRIDAY: VOI-027 calm-window acceptance run 52 |  |
| TASK-P22-446 | CLAIMED | muse_13 | Audit backfill W2: FRIDAY voice VOI-004/005/006/008/009 + FRD-014/015/017 live re-probes |  |
| TASK-P22-451 | CLAIMED | muse_16 | FRIDAY voice: VOI-027 calm-window acceptance run 53 |  |
| TASK-P22-461 | AVAILABLE | None | FRIDAY: gateway watchdog checkpoint 7 leg |  |
