# TASK-P22-642 — Sentinel approval-path live proof run 17 — PREP (live leg HELD)

**Task:** Sentinel: approval-path live proof run 17 — one low-risk action auto-approved and one high-risk action prompting on Telegram, each exactly once, with evidence (sequel of run 16, TASK-P22-637, PR #3671 MERGED 6e18303d).
**Owner:** Muse 7 · **Queue:** q2 behind HEAD TASK-P22-910 (VOI-027 run 87, launch HOLD — predecessors TASK-P22-880/882/892 still CLAIMED branch/pr null, bridge primary down).
**Direction:** WATCH715 §5 (hub #3631 comment 7459861253): blocked-head rule — work queue-next now and post which task; do not sit on held HEAD. This prep leg is that queue-next work.
**Live leg:** HELD — bridge primary DOWN (WATCH715 31st failed check; amendment 7459885997: repair attempt FAILED, primary still down, no working remote-exec route to S2). No live Sentinel legs run in this prep; no Telegram prompt sent.
**Baseline read:** run-16 evidence `docs/collaboration/TASK-P22-637-EVIDENCE.md` (SEN-037 procedure; Sentinel on Oracle Server 1 :8008; approval_policy/approval_dispatcher/main/middleware surveyed unchanged since run 1).
**Planned legs (on bridge recovery, each exactly once, distinct from run 16):**
- Leg 1 (low-risk, expect AUTO_APPROVE): `check sentinel audit ledger integrity`
- Leg 2 (high-risk, expect OWNER_PROMPT/Telegram, notification only, no executor): `rotate sentinel api credentials in production`
**Five states:** implemented NO / tested NO / merged NO / deployed NO / production-verified NO — prep only, nothing claimed.
**Next:** on bridge recovery, preflight deployed-code md5s vs main, then run legs 1+2 exactly once under standing clearance 7200564540 and file evidence PR.
