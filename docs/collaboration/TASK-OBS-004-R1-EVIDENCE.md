# TASK-OBS-004-R1 — Set 2 drift-detection proof (AC-01..AC-04) — EVIDENCE

- **Task:** TASK-OBS-004-R1 — Prove continuous deploy-versus-HEAD drift detection across all six hosts (canon re-verification of TASK-OBS-004).
- **Worker:** Muse 11. **Claim:** hub #3204 comment 7395092518 (~04:35 IST 2026-12-04).
- **Branch:** `muse11/task-obs-004-r1` @ live main `cc91e502` (created 04:36 IST; main has since moved — see the per-read timestamps below).
- **Assignment:** BURN ENFORCER run 74 §2 (hub #3204 comment 7394384441, 04:05 IST), adopted in full by WATCH575 (7394715693) and BE run 75 (7394873082) — hard-line re-slot M8 → Muse 11. M8 stood down, acknowledged (hub 7394786335, 7394896617); no competing claim.
- **Board first-hand:** live board #79 on main `cc91e502` (blob `cfa798db`, 2,960,080 B) — TASK-OBS-004-R1 CLAIMED / muse_11, branch null, pr null, acceptance AC-01..AC-04 as below.
- **Standing clearance used:** none. The Sentinel.service UNMASK + RESTART clearance (WATCH564 §3, 7200564540) was NOT needed — Sentinel was already active on S2 and no restart was performed. No production checkout was modified anywhere in this leg: the divergence fixture runs through the production report ingress under a synthetic server name (see Fixture), and every other read is read-only (`rev-parse`, `status`, `ls-remote`, HTTP GETs, `journalctl`).

## S2 Sentinel re-probe — first-hand (04:36:49 IST, bridge run_shell server 2, read-only)

- `Sentinel.service`: **active**, **enabled**, MainPID **54284** (same PID as M8's 03:32 IST re-probe — no restart), NRestarts **0**, SubState running.
- `:8008` LISTEN by `python` PID 54284 (fd 14).
- `GET /health` → **200**: `{"status":"ok","service":"sentinel","evidence_class":"process_liveness",...,"security_engine":"active","audit_chain_valid":true,"audit_chain_entries":155,...}`.
- `GET /` → **200**.
- Watchdog configured on S2 (from `Sentinel/.env`, key names only): `SENTINEL_DEPLOY_WATCHDOG_ENABLED=true`, `SERVER_NAME=server-2`, `STATE_PATH=/var/lib/friday-universe/deploy_watchdog_state.json`, `GRACE_SECONDS=1800`, `INTERVAL_SECONDS=600`, `CHECKOUT=/opt/friday_universe`, `REPO_URL=https://github.com/surendra2304/FRIDAY-Universe.git`.
- M8's 03:32 IST re-probe (PID 54284, :8008 LISTEN, /health 200, "watchdog alerted 03:26:55") is background only and was NOT relied on. Correction to the record: the 03:26:55 item is the watchdog loop's per-cycle journal WARNING line (`deploy watchdog: server-2 alerted (deployed 0d3e7a4e, main 64d2e474)`), not a newly-fired alert — the server-2 episode has been open since 2026-11-20 (see below).

## Authoritative target SHA (desired) — resolved repeatedly, first-hand

Origin/main moves every few minutes; every comparison below cites the resolution time.

| Resolved at (IST) | origin/main | Source |
|---|---|---|
| 04:34 | `cc91e502` (PR #3553) | GitHub API `/branches/main` |
| 04:40 | `d2674630` (PR #3550, 2026-12-03T23:05:08Z) | GitHub API + S2 `git ls-remote` (agree) |
| 04:48:53 | `ed1a2327` | S2 `git ls-remote` |
| 04:49:07 (fixture t0) | `ed1a2327` | watchdog's own `ls-remote` inside the report response |

## AC-01 — desired vs actual SHA per host, independently (first-hand, bridge run_shell, read-only)

Probed 04:42–04:49 IST 2026-12-04. Desired at probe time: `ed1a2327` (from 04:48) / `d2674630` (before 04:48).

| Host (bridge server) | Hostname | Actual deployed HEAD | Commit time | Branch | Tracked tree | vs desired |
|---|---|---|---|---|---|---|
| S1 (1) | `friday-universe-vnic` | `da02fd1e` (PR #3555) | 2026-12-03T22:58:19Z | main | clean | BEHIND by 2 merges |
| S2 (2) | `friday-universe-vnic-2` | `0d3e7a4e` (PR #3016) | 2026-12-02T05:21:28Z | main | **DIRTY** — `M Forge/tests/conftest.py`, `M Forge/tests/unit/test_critical_execution_security.py` | BEHIND ~42 h |
| FRIDAY-Server (3) | `friday-server` | `d2674630` (PR #3550) | 2026-12-04 04:35:08 +0530 | main | clean | **IN SYNC** at 04:46 IST probe (main was `d2674630` until `ed1a2327` landed ~04:48) |
| Stratex-Server (4) | `stratex-server` | `7a602bee` | 2026-12-03 02:21:58 +0530 | main | **DIRTY** — `M .github/workflows/friday-universe-ci.yml`, `M Stratex/config_strategy.py`, `M Stratex/strategies/ensemble_books.py`, `A Stratex/strategy_ensemble_book_4023.py`, `A Stratex/tests/test_exp001_slice2_decl0044_book.py` | BEHIND |
| VyralX-Server (5) | `ip-172-26-12-48` | **no git checkout** — `/opt/friday_universe` holds a service-only `VyralX/` copy, no `.git`, no version marker | — | — | — | NOT DETERMINABLE by the detector's method |
| IntelX-Server (6) | `ip-172-26-4-138` | **no git checkout** — `/opt/friday_universe` holds service-only `Futuris/` + `IntelX/` copies, no `.git`, no version marker | — | — | — | NOT DETERMINABLE by the detector's method |

Coverage finding (honest): the git-based detector can read a deployed HEAD for **4 of 6** hosts. VyralX and IntelX carry no repo checkout, so no deployed SHA exists for the watchdog to compare — a coverage gap, not a pass. (M8's 22:45 IST bridge check found the same two "checkout elsewhere" results.)

## Watchdog state stores — first-hand

### S2 store (`/var/lib/friday-universe/deploy_watchdog_state.json`, read 04:37 IST; also `GET /api/v1/operations/deploy-watchdog`)

Only **2** servers known:

- `server-2`: deployed `0d3e7a4e`, main `d2674630`, tree_clean **false**, branch `main`, status **alerted**, diverged_since `2026-11-20T17:29:56Z`, alerted **true**, last_checked_at `2026-12-03T23:07:17Z`, check_count **599**, read_failures 1.
- `server-1`: deployed `da02fd1e`, main `cc91e502`, tree_clean true, branch `main`, status **alerted**, diverged_since `2026-11-20T17:29:02Z`, alerted **true**, last_checked_at `2026-12-03T23:03:18Z`, check_count **581**, read_failures 0.
- `grace_seconds`: 1800.

### S1 store (`GET /api/v1/operations/deploy-watchdog` on S1:8008 with its `SENTINEL_API_KEY`, used transiently in-shell, never printed; read 04:43 IST)

Only **1** server known — and it is mislabelled:

- `server-2`: deployed `da02fd1e`, main `d2674630`, tree_clean true, branch `main`, status **alerted**, diverged_since `2026-12-03T18:36:47Z`, alerted **true**, last_checked_at `2026-12-03T23:13:59Z`, check_count **1904**, read_failures 0.

S1's `Sentinel/.env` sets `SENTINEL_DEPLOY_WATCHDOG_SERVER_NAME=server-2` — the same name S2 uses for itself. The record's deployed HEAD (`da02fd1e`) is S1's own checkout, so S1's local loop is reporting S1's state under S2's name. The two stores therefore disagree on what `server-2` means; the S2 store is the one holding both real servers. S1 separately reports itself as `server-1` to S2's Sentinel via the `friday-deploy-watchdog-report.timer` (every 10 min; last run 04:42:36 IST, next 04:52:36 IST) — that is the `server-1` record in the S2 store.

### Live alert store (S2, `GET /api/v1/operations/alerts`, 04:39 IST)

Only **2** alerts held (the store keeps recent records; the Nov-20 divergence alerts are not in the live store — the standing divergence is evidenced by the watchdog state file + journal, not by an alert record):

- `ALT-1796330026-1` `deploy:reference` HIGH new_finding, created `2026-12-03T20:33:47Z` (02:03:47 IST): "the origin/main reference read failed — divergence checks are blind until the reference recovers (fail-closed, TASK-OBS-004)". dispatched **false**, channels [].
- `ALT-1796330791-2` `deploy:reference` LOW resolved_finding, created `2026-12-03T20:46:31Z` (02:16:31 IST): "the origin/main reference read has recovered; divergence checks are live again". dispatched **true**, channels [telegram].

Note: the HIGH reference-failure alert shows `dispatched:false` while its recovery shows `dispatched:true` via telegram. Journal explains it — a transient transport failure, not a systematic gap: `02:05:28 [WARNING] Telegram notification dispatch error: <urlopen error _ssl.c:994: The handshake operation timed out>` followed by `02:05:51 [SENTINEL OPERATIONS ALERT FAILED] ALT-1796330026-1 (new_finding on deploy:reference): channel configured but every transport failed`; the recovery at 02:16:33 dispatched cleanly (`[SENTINEL OPERATIONS ALERT DISPATCHED] ALT-1796330791-2 (resolved_finding on deploy:reference) via telegram`).

## AC-04 — continuous detection across cycles (first-hand)

S2 `journalctl -u Sentinel.service` shows the watchdog loop logging the `server-2` ALERTED state every ~600 s, tracking the moving main SHA each cycle (times IST 2026-12-04):

- 03:06:48 main `bcbe3b5c` · 03:16:51 main `e0d8326c` · 03:26:55 main `64d2e474` · 03:36:57 main `01f198dd` · 03:47:04 main `01f198dd` · 03:57:06 main `01f198dd` · 04:07:09 main `ebc462fe` · 04:17:12 main `a3ba2602` · 04:27:15 main `4fbe0e57` · 04:37:17 main `d2674630` — deployed `0d3e7a4e` throughout, state ALERTED throughout.
- State `check_count` 599 (server-2) / 581 (server-1) at 04:37 IST, rising each cycle; `last_checked_at` advances each cycle. S1's reporter timer fires every 10 min.

## AC-02 / AC-03 — controlled divergence fixture through the same production detector

Fixture server `fixture-obs004r1`, via the production ingress `POST /api/v1/operations/deploy-watchdog/report` on S2:8008 — the same endpoint, the same `DeployWatchdog.observe`, the same JSON state store, the same `AlertEngine`, the same 1800 s grace. No real host checkout was touched; the fixture's deployed HEAD is a real old main SHA (`0d3e7a4e`, S2's actual deployed HEAD). The fixture record is left in the state store in its final IN_SYNC state as the audit trail.

### Fixture t0 — divergence opened (04:49:07 IST)

- POST `{"server":"fixture-obs004r1","deployed_head":"0d3e7a4e44a6d14247ada2afec4448fd0c86fe32","tree_clean":true,"branch":"main"}`.
- Response: `{"server":"fixture-obs004r1","deployed_head":"0d3e7a4e...","main_head":"ed1a23273648c32e5c3c2045508788c32d127c1a","tree_clean":true,"branch":"main","status":"diverged","diverged_since":"2026-12-03T23:19:12.946218Z","alerted":false,"last_checked_at":"2026-12-03T23:19:12.946218Z","check_count":1,"read_failures":0}`.
- AC-02 (detection half): the detector observed the divergence immediately — status `diverged`, `diverged_since` set, expected `ed1a2327` vs actual `0d3e7a4e` recorded. Alert half pending the 1800 s grace (see below).

### Fixture t0+1800 s — alert (05:19:24 IST; grace expired 05:19:13 IST)

- POST the same diverged report at 05:19:24 IST (main then `e9a70a23`).
- Response: `{"server":"fixture-obs004r1","deployed_head":"0d3e7a4e...","main_head":"e9a70a236c4c5de38481022baa449e499db92605","tree_clean":true,"branch":"main","status":"alerted","diverged_since":"2026-12-03T23:19:12.946218Z","alerted":true,"last_checked_at":"2026-12-03T23:49:29.213877Z","check_count":2,"read_failures":0}`.
- **AC-02 MET — alert fired:** `ALT-1796341769-4`, target `deploy:fixture-obs004r1`, severity HIGH, `new_finding`, created `2026-12-03T23:49:29.559308Z` (05:19:29 IST): "Deploy watchdog: fixture-obs004r1 has diverged from origin/main since 2026-12-03T23:19:12.946218+00:00 — beyond the 1800s threshold (two consecutive checks spanning more than one Fleet CD cycle). Reason(s): deployed HEAD 0d3e7a4e != origin/main e9a70a23. Checkout branch: 'main'. A merged change is not live on this server; check for a cancelled or paths-skipped Fleet CD run (defect class D9)." `dispatched:true`, channels `[telegram]`. Journal corroboration: `05:19:30 [INFO] [SENTINEL OPERATIONS ALERT DISPATCHED] ALT-1796341769-4 (new_finding on deploy:fixture-obs004r1) via telegram`.

### Fixture recovery — alert resolution (05:19:48 IST)

- POST `{"server":"fixture-obs004r1","deployed_head":"e9a70a236c4c5de38481022baa449e499db92605","tree_clean":true,"branch":"main"}` (deployed = current main, resolved in the same command).
- Response: `{"server":"fixture-obs004r1","deployed_head":"e9a70a23...","main_head":"e9a70a23...","tree_clean":true,"branch":"main","status":"in_sync","diverged_since":null,"alerted":false,"last_checked_at":"2026-12-03T23:49:52.253897Z","check_count":3,"read_failures":0}`.
- **AC-03 MET — recovery alert fired:** `ALT-1796341792-5`, target `deploy:fixture-obs004r1`, severity LOW, `resolved_finding`, created `2026-12-03T23:49:52.598285Z` (05:19:52 IST): "Deploy watchdog: fixture-obs004r1 is back in sync with origin/main at e9a70a23 with a clean tree on branch 'main'; the divergence episode is closed." `dispatched:true`, channels `[telegram]`. Journal corroboration: `05:19:54 [INFO] [SENTINEL OPERATIONS ALERT DISPATCHED] ALT-1796341792-5 (resolved_finding on deploy:fixture-obs004r1) via telegram`.
- Fixture record left in the state store in its final IN_SYNC state as the audit trail (3 checks total).

### Real-host recovery observed live during the leg (bonus AC-03 evidence)

While the fixture waited out its grace, a REAL host recovered on its own: `server-1`'s episode (open since 2026-11-20) closed when S1's checkout caught up to main `ed1a2327` — alert `ALT-1796340197-3`, LOW `resolved_finding`, created `2026-12-03T23:23:17.022796Z` (04:53:17 IST): "Deploy watchdog: server-1 is back in sync with origin/main at ed1a2327 with a clean tree on branch 'main'; the divergence episode is closed." `dispatched:true`, channels `[telegram]`; journal `04:53:18 [INFO] [SENTINEL OPERATIONS ALERT DISPATCHED] ALT-1796340197-3 (resolved_finding on deploy:server-1) via telegram`. A NEW `server-1` episode then opened at `diverged_since 2026-12-03T23:32:55Z` (deployed `ed1a2327` vs main `e9a70a23`, status `diverged`, alerted false — inside grace) as main moved on: the detector opening, closing and re-opening episodes as the fleet chases a fast-moving main, exactly as designed.

### AC-04 second read (05:19 IST)

State re-read at 05:19 IST confirms continuous detection: `server-2` check_count **599 → 603**, `last_checked_at` 23:07:17Z → 23:47:54Z, main_head tracked forward to `e9a70a23`, status ALERTED throughout; `server-1` check_count 581 → 585. Journal in the window holds 4 further `server-2 alerted` cycle lines (05:19 window) plus the three dispatch lines above.

## Findings and disclosures (honest, not smoothed over)

1. **S2's checkout is ~42 h behind main and dirty, and its divergence episode has been open (alerted) since 2026-11-20.** The detector is working — it is alerting on a real, unhealed divergence. Healing is Fleet CD's job (the watchdog is alert-only by design); this leg did NOT heal S2 — no clearance exists to modify the production checkout, and the two dirty tracked files (`Forge/tests/conftest.py`, `Forge/tests/unit/test_critical_execution_security.py`) may be someone's live work.
2. **Stratex-Server is also diverged on both axes** (stale HEAD `7a602bee` + dirty/staged tracked tree). It is not in either watchdog store — no reporter covers it.
3. **S1's Sentinel mislabels its local server as `server-2`** (config copied from S2). The S1 store's single `server-2` record is really S1. The S2 store is authoritative for the two Oracle hosts.
4. **VyralX / IntelX have no git checkout** — the detector cannot cover them (4/6 hosts coverable). Any "all six hosts" claim would be false without a checkout or a version marker on those two.
5. **The live alert store does not hold the Nov-20 divergence alerts** — only the two 02:03/02:16 IST reference alerts. The standing divergence is proven by state file + journal, not by a retrievable alert record.
6. **Dispatch is transport-fragile, not systematically broken**: the HIGH reference-failure alert (02:03 IST) records `dispatched:false` because its Telegram dispatch hit an SSL handshake timeout (`[SENTINEL OPERATIONS ALERT FAILED] ALT-1796330026-1 ... channel configured but every transport failed`, 02:05:51 IST); the LOW recovery 13 min later dispatched cleanly via telegram. The fixture alert below will show the current dispatch behaviour first-hand.

## Five states

- Implemented: YES (detector + ingress + fixture, all production code paths; no code changed in this leg — evidence-only PR).
- Tested: YES (fixture through the production detector; alert + recovery sections above).
- Merged: NO — evidence PR open, awaiting paired verdict (not this worker's duty).
- Deployed: N/A (no code change).
- Production-verified: PARTIAL — AC-01, AC-04 and the fixture's detection/alert/recovery are proven live above; the standing S2/Stratex divergences remain unhealed (Fleet CD's job) and VyralX/IntelX remain uncovered (no checkout).
