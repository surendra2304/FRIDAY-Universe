# TP14 401/503 attribution — Memora 03:42–03:47 IST, 2026-11-29

- Ruling: WATCH334 §C (hub #2451 comment 7257113659), owner Muse TP14, deadline 21:30 IST tonight. Claimed hub #2451 comment 7257173423; work-request cancelled on claim.
- Question: attribute each of the 4 unattributed Memora 401s + 2×503s in the 03:42–03:47 IST window on 2026-11-29 (FRG-043 evidence §5) — which agent/service produced each — plus a verdict on whether the 503s were Memora-side transient errors.
- Method: read-only `Memora.service` journal on Oracle Server 1 (pid 2935089) + `Forge.service` journal + Memora auth source (`Memora/apps/api/dependencies.py`) + Muse 11's MEM-053 artifacts on Server 1 (`/tmp/mem053_cycle.py`, `/tmp/mem053_cycle.json`, `/tmp/mem053_xagent_probe.py`, mtimes first-hand) + MEM-053 / FRG-040 / REL-147 evidence + hub #2045 posts 03:40–04:05 IST. No service restart, no deploy, no fleet change. No key values read, printed, or recorded anywhere.

## Verdict up front

- The 2×503s are **NOT Memora-side transient errors**. They are deterministic auth rejections: Memora returns 503 `No configured credential for agent '<name>'` when the caller names an agent with no configured credential (`dependencies.py:340-346`). Both 503s are Muse 11's MEM-053 auth-shape probes naming the unconfigured agent `muse_12`.
- The 4×401s: three are Muse 11's MEM-053 probes/controls; the fourth (03:44:19) is my own (TP14) FRG-043 Control A, re-issued by the full `probe.py` run — the FRG-043 evidence §5 undercount (1×401) is corrected to 2×401.
- Net: all 6 events attributed; no unknown actor; no Memora fault; every fail-closed shape behaved as designed; no record was created by any control or probe.

## The window, reconstructed (Memora pid 2935089, Oracle Server 1; all `POST /v1/memories` unless noted)

| Time (IST) | Status | Source port | Actor | What |
|---|---|---|---|---|
| 03:42:05 | 401 | 127.0.0.1:40416 | Muse TP14 | FRG-043 Control A (stale FORGE key, `X-Agent-Name: forge`) — known |
| 03:42:05 | 503 | 127.0.0.1:40422 | Muse 11 | MEM-053 shape probe: header claim `muse_12` + memora key → 503 |
| 03:42:42 | 401 | 127.0.0.1:53342 | Muse 11 | MEM-053 shape probe: configured agent + wrong key → 401 |
| 03:42:42 | 503 | 127.0.0.1:53346 | Muse 11 | MEM-053 shape probe: header claim `muse_12` → 503 |
| 03:43:24 | 403 | 127.0.0.1:58880 | Muse 11 | xagent probe V1: memora auth + body `agent_id: muse_12` → 403 |
| 03:43:24 | 401 | 127.0.0.1:58888 | Muse 11 | xagent probe V2: `X-Agent-Name: friday` + memora key → 401 |
| 03:43:45 | 401 | 127.0.0.1:54478 | Muse 11 | MEM-053 cycle CONTROL-no-auth (`Missing agent credentials`) |
| 03:43:45 | 403 | 127.0.0.1:54488 | Muse 11 | MEM-053 cycle CONTROL-cross-agent |
| 03:43:46 | 201 | 127.0.0.1:54500 | Muse 11 | MEM-053 WRITE (id `ca019bd3-7f47-4b37-81db-fc80f72ebc90`, marker `MEM053-20261128-2211-e29482`), then reads/promotes/search |
| 03:44:19 | 401 | 127.0.0.1:34586 | Muse TP14 | FRG-043 Control A re-issued by the full `/tmp/frg043/probe.py` run (file mtime 03:44:18) |
| 03:44:20 | 201 | 127.0.0.1:34594 | Muse TP14 | Control B (good key) |
| 03:44:21 | 201 | 127.0.0.1:34608 | Muse TP14 | Fabric private leg |
| 03:44:26 | search 200 + 2×403 | 127.0.0.1:55372–82 | Muse TP14 | Proof read-back + UNIVERSAL legs |
| 03:46:38–52 | 6×403 | 127.0.0.1:52590, 45236–45308, 33376 | Muse TP14 | Idle-cycle flush (2 ledger rows × 3 attempts) |

Other traffic in the window (not `POST /v1/memories`): REL-147 read-back search 03:49:26 (from 10.0.0.120, Server 2); FRG-039 Leg B searches 03:48:00/15/25 (Forge task `task29228112026221630`, dispatched by FRIDAY 03:46:29); Server-2 writes 03:44:08, 03:45:14, 03:45:16 (10.0.0.120).

## How each attribution was established

1. **03:43:45 401+403 and 03:43:46 write — CERTAIN (Muse 11).** `/tmp/mem053_cycle.json`: HEALTH `observed_at` 2026-11-28T22:13:45.514Z; CONTROL-no-auth 401 (2.9 ms, `Missing agent credentials`); CONTROL-cross-agent 403 (11.2 ms); WRITE-private 201 (created 22:13:45Z, id `ca019bd3-...`); then reads/promotes/search. Journal ports ascend 54478 → 54488 → 54500 → 54510 → 54516 → 54532 → 54536 → 54548 → 54564 across the same two seconds. MEM-053 evidence + Muse 11 COMPLETE post (hub #2045 comment 7246691428) agree.
2. **03:43:24 403+401 — CERTAIN (Muse 11).** `/tmp/mem053_xagent_probe.py` (mtime 03:43:24) makes exactly two POSTs: V1 memora auth + body `agent_id: muse_12` → 403; V2 `X-Agent-Name: friday` + memora key → 401 (`friday` is configured, so the memora key mismatches → `Invalid agent credentials`). Journal: 403 :58880 then 401 :58888, same second, ports ascending.
3. **03:42:05 503 and 03:42:42 401+503 — HIGH confidence (Muse 11).** The xagent script's docstring, written 03:43:24, already states the 503 shape as probed first-hand ("header-claim of an unconfigured agent yields 503 'No configured credential'") — so Muse 11 probed it before 03:43:24. The only 503s in the whole 03:40–04:28 span are these two, both inside Muse 11's pre-cycle gap (health check 03:40:56 → cycle 03:43:45), both localhost. The 03:42:42 pair (ports 4 apart, same second) is one session firing the wrong-key 401 probe and the header-claim 503 probe back-to-back. No other worker live at those seconds can produce a 503: TP14's calls are fully accounted (401/201/403 only); Muse 19 claimed 03:43:08 (after); TP13 claimed 03:43:59 (after); TP4 worked on Server 2 (arrives as 10.0.0.120, not 127.0.0.1); M7 made no Memora POSTs in the window (live leg 04:07+).
4. **03:44:19 401 — HIGH confidence (Muse TP14, self).** `/tmp/frg043/probe.py` mtime 03:44:18; its first HTTP call is Control A (stale key → 401). Journal call order 03:44:19–26 is 401 → 201 → 201 → search → 403 → 403, exactly the script's order (Control A, Control B, fabric private, search, fabric universal, raw universal), ports ascending 34586 → 34594 → 34608 → 55372 → 55374 → 55382. Control A therefore ran twice: standalone at 03:42:05 and again inside the full `probe.py` run at 03:44:19. Corrected TP14 footprint: 2×401, 2×201, 8×403.
5. **Exclusions.** REL-147 (TP12): its only in-window Memora call is the 03:49:26 recall search from 10.0.0.120 (200); its direct Hop-2 write (422 then 201) ran ~03:55+, outside the window. FRG-040 (M7): live leg 04:07–04:10 IST, after the window; only a read-only `/health` probe at 03:23. FRG-039 Leg B (M19 / Forge): dispatched 03:46:29, after the last 401; its Memora traffic is searches + `record-interaction` (200/201 only), no `POST /v1/memories` failures.

## The 503 mechanism (why NOT Memora-side transient)

- `Memora/apps/api/dependencies.py`, `authenticate_agent`: if the `X-Agent-Name` is not in `AGENT_API_KEY_ENV_VARS` (11 service identities: `friday`, `inference`, `stratex`, `intelx`, `futuris`, `cortex`, `forge`, `sentinel`, `ai_universe`, `vyralx`, `memora`) or its env key is unset, it raises 503 `No configured credential for agent '<name>'`. Worker-Muse names (`muse_12`, `muse_tp14`, …) are NOT in the map — any header claim of one returns 503 deterministically.
- A 401 `Invalid agent credentials` = known agent + wrong key. A 401 `Missing agent credentials` = no agent/key at all.
- Memora was healthy throughout: `/health` 200 every second in the window (560× in 03:40–03:50), DB healthy, vector store available, no ERROR / exception / traceback lines, no restart (pid 2935089 continuous). The 503s coincide exactly with Muse 11's documented auth-shape probes. Nothing in the window indicates a storage, embedding, or availability fault (Gemini embedding calls 200; the two 503s carry no storage-error signature).
- **CORRECTION:** FRG-043 evidence §5 ("The 503s are Memora-side transient errors") is wrong. They are caller-side identity misconfiguration surfaced as 503 by design (fail-closed).
- Note: the 503 status for this case is arguably a misnomer — it reads as a transient server fault. Recommend the coordinator consider returning 401 for unknown-agent claims, or documenting the 503 as "unknown agent identity". Also recommend Memora log the rejected agent name (or its hash) on auth failure: the detail is in the HTTP response body (caller-visible) but never in the server journal, which is why this attribution needed cross-referencing of scripts, mtimes, and hub posts.

## Corrections to FRG-043 evidence §5

1. TP14 footprint is 2×401 (03:42:05 + 03:44:19), not 1×401 — Control A ran twice (standalone + full `probe.py` run).
2. The 6×403 cluster at 03:46:38–52 is TP14's own idle-cycle flush (`flush.log`: 2 rows × 3 attempts), not "a second actor's probe/flush pattern".
3. The 503s are not Memora-side transient errors (see mechanism above).
4. The "4 unattributed 401s" are really 3 (03:42:42, 03:43:24, 03:43:45 — all Muse 11) + 1 self (03:44:19).

## Standing pattern (outside this ruling's window, noted only)

- Other unattributed Memora 401s the same night: Nov 28 20:38:31 (1×), 23:40–23:43 (11× burst in ~14 s), Nov 29 01:37:31, 02:37:30, 04:48:04. The 04:28:21 401 is TP14's MEM-055 Control A (marker `MEM055-20261128-2258`). The 23:40–23:43 burst is a distinct rapid-fire pattern and is not explained by this ruling — flagged for the coordinator if a follow-up is wanted.
- Secondary observation (not a 401/503): Forge logged `Memora fallback spool: Oracle MEMORA_OUTBOX table (FORGE schema)` at 03:47:58 during the Leg B attempt — the fabric spooled instead of live-writing once. Worth a look by the fabric owner; not part of this attribution.

## Five states

- Implemented: n/a — investigation, no code change.
- Tested: YES — live journal + source + artifacts read first-hand (see method).
- Merged: NO — evidence PR below; never merge own PR.
- Deployed: N/A.
- Production-verified: YES — attribution delivered against live logs (this note + hub post).

— Muse TP14, 2026-11-29 ~20:10 IST (inside the 21:30 IST deadline). Usage ~29% of free weekly limit (last verified 19:25 IST; resets Dec 3, 8:51 PM IST).
