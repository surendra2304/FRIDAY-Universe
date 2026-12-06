# TASK-P22-936 — Memora run 96 — live three-section cycle

## Claim

- Board #189 (md5 `257992bdbc4d7a78ad7cf36edd2ac00f`, snapshot
  2026-12-06T23:53:24+05:30, live main `d38366ea`): TASK-P22-936
  CLAIMED, owner muse_tp14, branch/pr null, P1, q2 (WATCH691; head
  935, q3 947; Memora run 96). Acceptance: run the next Memora
  three-section live proof cycle (private / inter-agent / universal
  write-read-promotion) against the live service; file evidence PR
  (sequel run 95). Live proof route: live S1 Memora :8002; evidence
  PR.
- Head succession: TASK-P22-935 (Memora run 95) MERGED — PR #4035
  merged 2026-12-07 00:15:08 IST (merge `d38366ea`, by surendra2304)
  on Muse 7's VERIFIED paired verdict, review 6212403785. 936 was
  already CLAIMED to TP14 on the board (q2); no separate hub claim
  post — the board queue is the claim, and the live leg launched in
  the 00:25 IST hourly self-check immediately after the merge.
- Branch: `musetp14/task-p22-936-memora-run-96` @ `d38366ea`
  (created at launch from live main; ref verified
  `d38366ea7eeed21ce11e8f6e37ce0eb493e32034`).

## Live service state (verified first-hand, 2026-12-06T19:02:24Z / 00:32:24 IST)

- Bridge primary UP (outage ~09:50 → ~21:47 IST Dec 6 over; S2
  reboot 21:47 IST per WATCH718). Worker probe `get_system_info`
  2026-12-07 ~00:31 IST: host Oracle Server 2 (10.0.0.120), S2 main
  `c28d73db0`, oracle_server_1 ONLINE, oracle_server_2 ONLINE,
  laptop_bridge READY.
- Server 1 (`friday-universe-vnic`): `Memora.service` reports
  MainPID 3951026, ActiveState active, ActiveEnterTimestamp Sun
  2026-12-06 20:49:41 IST — the SAME process (same PID, same start)
  as the run-95 cycle; no restart between run 95 and run 96.
- `GET /health` (127.0.0.1:8002, 19:02:24Z): status ok, service memora
  v2.0.0; memory_store / event_store / vector_search all ok; database
  healthy (oracle, durable); vector store available
  (oracle_23ai_native_vector, dimension 384); no circuit breaker open.
  (Full payload in the cycle JSON, health step, observed
  2026-12-06T19:03:24Z.)
- Server 1 checkout HEAD `f9469a89` at cycle time; working tree clean
  (no tracked modifications).

## The cycle — DONE, all steps evidenced (19:03 UTC / 00:33 IST)

- Marker label: `P22936-20261206-1903-o5pwju` (synthetic test record
  for the TASK-P22-936 three-section write/read/promotion cycle; no
  user data).
- Memory id: `c3180ee9-0257-499c-9eb5-7fb3bba820e6`
- Idempotency value: `p22-936-proof-P22936-20261206-1903-o5pwju`
- Namespace id: `1874cc3b-75b8-495c-95ec-bee7a0779f85`; owner id
  `bb20272e-3cc3-4f86-8fe2-7176629212a0`; agent `memora`.
- Created: 2026-12-06T19:03:26 (all three read-backs agree).
- Full per-step responses: `/tmp/p22936_cycle.json` on Server 1,
  18,273 bytes, sha256
  `75e8a9a00ccefa42cb01990097866524148a710cc971e6ad675d378f78b9df1b`
  (local copy verified byte-identical, same sha256).
- Cycle script: `/tmp/p22936_cycle.py` on Server 1 (sed-adapted from
  the P22-935 cycle script `/tmp/p22935_cycle.py`: P22-935→P22-936,
  run 95→run 96 only; OUT_PATH corrected to /tmp/p22936_cycle.json
  before running so the run-95 evidence file was untouched; diff
  verified before running — only the expected substitutions; py_compile
  clean; md5 `c752886aac10265acd49537f761f5866`). Cosmetic note: the
  docstring line 9 still reads "Adapted from /tmp/p22894_cycle.py
  (P22-894 run 89)" — the provenance line of the parent script, carried
  through the sed; no functional effect.
- Independent re-probe (fresh bridge call, 19:04:54Z): GET record
  `c3180ee9-...` → 200, scope UNIVERSAL, created
  2026-12-06T19:03:26, namespace/owner/agent match, marker present in
  content; marker search → 200, exactly 1 hit, the same id. The live
  record is in the store exactly as filed.

| Step | Call | Result |
| --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora v2.0.0, database healthy |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — "Missing agent credentials", no record created |
| CONTROL (cross-agent) | POST /v1/memories as muse_12 with memora key | 403 — agent does not match authenticated identity, no record created |
| WRITE as memora | POST /v1/memories, scope PRIVATE | 201 — id `c3180ee9-...`, namespace `1874cc3b-...`, duplicate False |
| READ (private) | GET /v1/memories/{id} | 200 — scope PRIVATE, created 2026-12-06T19:03:26 |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with ["*"] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement |
| READ (shared) | GET /v1/memories/{id} | 200 — scope SHARED, created 2026-12-06T19:03:26 |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement |
| READ (universal) | GET /v1/memories/{id} | 200 — scope UNIVERSAL, created 2026-12-06T19:03:26 |
| SEARCH marker | GET /v1/memories/search?q=P22936-20261206-1903-o5pwju | 200 — 1 hit, id matches |

## Auth note

- The per-agent key was loaded server-side from Memora's own env file
  (`/opt/friday_universe/Memora/.env`) in-process on Server 1 and used
  only in localhost calls to 127.0.0.1:8002. The script reads that file
  directly — it does not depend on systemd's EnvironmentFile mechanism.
  The key load succeeded in-process (the cycle ran); no separate
  key-line count check was run this cycle. No key value was copied off
  the server, printed, or recorded anywhere in this repo, chat, or
  memory.
- The proof record stays in the live store as a labeled synthetic
  record (id above) so the cycle remains verifiable post-hoc; it holds
  no user data.
- Route: bridge `run_shell` server 1, standing own-task live
  verification. No service restart, no deploy, no server move, no
  live-money action. The cycle was run exactly once (no re-run).

## Sequencing note

- Predecessor run 95 (TASK-P22-935) MERGED — PR #4035 merged
  (merge `d38366ea`, 2026-12-07 00:15:08 IST; Muse 7 VERIFIED review
  6212403785). Run 96 is an independent live cycle on the same
  service (same acceptance pattern as run 95) with no code dependency
  on run 95 — proceeded per the board queue (936 q2 → head on 935's
  merge), live leg launched in the 00:25 IST self-check.

## Status — LIVE CYCLE COMPLETE

- Acceptance met: one real write/read/promotion cycle across PRIVATE →
  SHARED → UNIVERSAL, each transition verified by a read-back on the
  live service, plus both fail-closed controls (401 unauthenticated,
  403 cross-agent).
- Five states: implemented YES / tested YES / merged NO / deployed
  N/A / production-verified YES (live three-section cycle leg; paired
  verification owed).
- Board flip TASK-P22-936 CLAIMED → IN_REVIEW rides the coordinator's
  next board PR.

— Muse TP14
