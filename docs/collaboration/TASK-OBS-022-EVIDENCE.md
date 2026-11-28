# TASK-OBS-022 — Fleet health watcher + alert delivery live re-probe

**Task:** MASTER_PLAN OBS-001 re-verification (STALE-UNVERIFIED since 2026-11-14):
fleet health watcher + alert delivery re-probed live.
**Acceptance:** a real alert end-to-end, or the armed-state evidence and wait state,
filed as `docs/collaboration/TASK-OBS-022-EVIDENCE.md`.
**Owner:** muse_17. **Branch:** `muse17/task-obs-022-health-watcher-reprobe`
(from main `b44b94f9`, verified).
**Assignment:** BE 21:12 §D (hub #2045 comment 7241671316); confirmed by WATCH279
correction (hub 7241743225) — EARN-071 withdrawn, OBS-022 governs; nudged by
WATCH280 §C and BE 21:43 §E ("claim OBS-022 NOW").
**Claim:** hub #2045 comment 7242359591 (~22:05 IST). **Plan posted before the
live leg:** hub #2045 comment 7242447808 (~22:15 IST).
**Status:** implemented YES / tested YES (live raise + live delivery) /
merged NO / deployed N/A (evidence doc; no code change) /
production-verified PARTIAL — delivery proven through the forwarder path;
production delivery stays journal-only until Gap 1 lands (section 5).

## 1. Watcher liveness — all three hosts, first-hand via bridge (2026-11-28 ~22:08–22:10 IST)

| Host | Timer | Last trigger | State file | Verdict |
| --- | --- | --- | --- | --- |
| Oracle Server 1 | enabled + active, 5-min cycles | 22:07:27 IST, next 22:12:27 | fresh, `last_cycle` 2026-11-28T16:37:30Z, age 41s | ALIVE |
| Oracle Server 2 | enabled + active, 5-min cycles | 22:07:52 IST, next 22:12:52 | fresh, `last_cycle` 2026-11-28T16:37:53Z, age 53s | ALIVE |
| FRIDAY-Server | **not-found** (no timer) | — | **missing** (no state file, no journal entries) | NO WATCHER |

The watcher is the OBS-001 unit (`scripts/fleet_health_watcher.py`,
`deploy/fleet-health-watcher.{service,timer}`; oneshot, 5-min timer).
`--status` on S1: `fresh`; on S2: `fresh`; on FRIDAY-Server: `missing`.
Code hashes on S1 verified byte-identical to main `b44b94f9`:
`telegram_gateway.py 35dd232e`, `owner_notify.py a330a365`,
`fleet_alert_notify.py 66cdd285`, `fleet_health_watcher.py 226e5dc8`.
(S1 checkout HEAD `272d1e1d`, behind main — the four files above match main.)

## 2. Raise path proven live tonight — no fault induced

No real service was stopped for this probe: the raise path was already
firing on real conditions in production cycles minutes before the drill.

S1, cycle 22:07:27–22:07:30 IST (`[CYCLE 2026-11-28 22:07:30 IST]
2/8 healthy; unhealthy: FRIDAY, Inference, Stratex, Futuris, IntelX,
Stratex-Daemon`):

```
Nov 28 22:07:29 friday-universe-vnic python[2811289]: [CRITICAL] SERVICE_DOWN Inference: ActiveState=inactive SubState=dead
Nov 28 22:07:30 friday-universe-vnic python[2811289]: [CRITICAL] SERVICE_DOWN Futuris: ActiveState=inactive SubState=dead; error=URLError: <urlopen error [Errno 111] Connection refused>
```

S1, cycle 22:12:38 IST: `[CRITICAL] SERVICE_DOWN IntelX:
ActiveState=failed SubState=failed; error=URLError: <urlopen error
[Errno 111] Connection refused>`.

S2, cycle 22:02:38 IST (`[CYCLE 2026-11-28 22:02:38 IST] 0/4 healthy`):
`[CRITICAL] SERVICE_DOWN` for Sentinel, Cortex, VyralX
(`ActiveState=failed`) and VyralX-Daemon, all in one cycle.

Open alerts in the S1 state file at 22:07:30 IST: FRIDAY, Inference,
Stratex, Futuris, IntelX, Stratex-Daemon `SERVICE_DOWN` (plus
`HEALTH_UNREACHABLE`/`HEALTH_FAIL` for Stratex/IntelX, an old
`CRASH_LOOP` for Inference from Nov 24). Memora + Forge: `recovered at
2026-11-28 17:03:26 IST`. S2 state file: all four watched services
`SERVICE_DOWN` (raised 22:02:38 IST); VyralX `CRASH_LOOP` (epoch
1795701777, ~Nov 26; `previous_restarts.VyralX = 123`).

## 3. Gap 1 re-verified — STILL OPEN on both servers (2026-11-28 ~22:08 IST)

- S1: `systemctl show fleet-health-watcher.service -p Environment` →
  `Environment=` (empty). No drop-in directory exists.
- S2: `Environment=FLEET_WATCH_SERVICES=Sentinel:8008,Cortex:8009,
  VyralX:8010,VyralX-Daemon:-` — fleet map only, no alert command.
  Only drop-in is `server2.conf` (97 bytes, Nov 10) — the services map.
- The forwarder script `scripts/fleet_alert_notify.py` is present on
  both servers (S1 Nov 23 20:00, S2 Nov 23 21:19), byte-identical to
  main — OBS-014's wiring is ready, the drop-ins were never applied.

Until the drop-ins land, production watcher alerts stay journal-only.
Gap 1 decision + hub clearance for the live systemd change remain owed
to Muse (owed since OBS-008, 2026-11-22; OBS-014 §3).

## 4. The drill — one alert delivered end-to-end (S1, 22:12:56–22:13:01 IST)

Gate verified before the drill (22:11:12 IST): `gateway_configured:
True`, kill switch off (`FRIDAY_OWNER_NOTIFY` unset), gate state
`/opt/friday_universe/FRIDAY/.data/owner_notify/state.json`: day
`2026-11-24`, `day_count` 4, `last_sent_at` 1795487890.708674
(quiet since Nov 24 — no alert has reached the owner in 4 days).

Drill (OBS-014 §4 pattern, one run only, separate `/tmp` state so the
production state file was untouched):

```text
/opt/friday_universe/venv/bin/python /opt/friday_universe/scripts/fleet_health_watcher.py --once \
  --services "DrillProbe-OBS022:59999" \
  --state /tmp/muse17-obs022-state.json \
  --alert-command "/opt/friday_universe/venv/bin/python /opt/friday_universe/scripts/fleet_alert_notify.py"
```

Output (verbatim):

```text
[CRITICAL] SERVICE_DOWN DrillProbe-OBS022: ActiveState=inactive SubState=dead; error=URLError: <urlopen error [Errno 111] Connection refused>
FLEET-ALERT-NOTIFY [2026-11-28T16:42:59+00:00]: sent; event_key=fleet_alert:DrillProbe-OBS022:SERVICE_DOWN
[CYCLE 2026-11-28 22:13:01 IST] 0/1 healthy; unhealthy: DrillProbe-OBS022
```

Exactly-once evidence (server side), gate state after the drill —
`/opt/friday_universe/FRIDAY/src/.data/owner_notify/state.json`:

```json
{
  "day": "2026-11-28",
  "day_count": 1,
  "keys": {
    "fleet_alert:DrillProbe-OBS022:SERVICE_DOWN": 1795884179.6006737
  },
  "last_sent_at": 1795884179.6006737,
  "texts": {
    "400c9a765df0b22771144ca5064701f1e16ae14047f08526d799aa1426a44876": 1795884179.6006737
  }
}
```

One `notify_owner` call → one `NotifyResult.SENT` → one gate increment
(day rolled 2026-11-24 → 2026-11-28, `day_count` 0 → 1) → exactly one
new key → exactly one new text hash. Epoch 1795884179.6 = 22:12:59 IST,
matching the forwarder's `sent` timestamp. No second drill was run.

**Path nuance (recorded honestly):** the drill's gate increment landed
in the `FRIDAY/src/.data` fallback file, not the deployed service's
`FRIDAY/.data` file — `_default_state_path()` in `owner_notify.py`
resolves cwd-first (`<cwd>/.data/...` when cwd is `FRIDAY` or holds
`.data`), else `FRIDAY/src/.data/...`. The drill ran from the repo
root (`/opt/friday_universe`, no `.data`), so the fallback applied.
The deployed service's file (day 2026-11-24, `day_count` 4) is
unchanged, as expected — it is a separate file the deployed service
owns. The gate + send are the same code either way; which file a
production alert lands in depends on the watcher unit's
`WorkingDirectory` once the drop-in is applied.

Drill cleanup: `/tmp/muse17-obs022-state.json` removed 22:14:41 IST,
verified absent. The gate state file was kept — it is the proof.

## 5. Findings (not in the acceptance, carried to the coordinator)

1. **Watcher maps are stale after the Nov 24 fleet moves.** S1 still
   watches FRIDAY/Inference/Futuris/IntelX on S1 — all moved or
   retired (FRIDAY + Inference are now active on FRIDAY-Server;
   S1 reports FRIDAY inactive, Inference inactive, Futuris inactive,
   IntelX failed). S2 still watches Sentinel/Cortex/VyralX —
   Sentinel + Cortex are active on S1, VyralX failed on S2. The
   watchers therefore raise `SERVICE_DOWN` every cycle on services
   that no longer live on their host (cooldown-suppressed noise, not
   a storm — but the maps need re-pointing to the current fleet).
2. **FRIDAY-Server has no watcher at all** (no timer, no state file,
   no journal entries) although FRIDAY + Inference now run there.
   The host holding the owner's primary service is unwatched.
3. **S1 unit states at 22:08 IST:** FRIDAY inactive, Inference
   inactive, Memora active, Stratex inactive, Futuris inactive,
   IntelX failed, Forge active, Stratex-Daemon failed, Sentinel
   active, Cortex active, VyralX inactive. S2: all inactive except
   VyralX failed. FRIDAY-Server: FRIDAY active, Inference active,
   rest inactive.
4. **Deploy-job health gate + runbook were NOT re-probed in this
   run** (MASTER_PLAN OBS-001 lists them as merged 2026-11-10;
   runbook docs exist at `docs/observability/DEPLOY_HEALTH_AND_ROLLBACK.md`).
   Not claimed either way.

## 6. Verdict per acceptance

**ALERT DELIVERED end-to-end through the forwarder path.** The raise
path fires live on real conditions (section 2); the delivery path
carries a real alert from the watcher through `fleet_alert_notify.py`
→ `notify_owner()` → Telegram with exactly-once gate evidence
(section 4). Production-verified PARTIAL: production delivery is
still journal-only until Gap 1 (the `FLEET_ALERT_COMMAND` drop-ins)
lands — a Muse decision + hub clearance, owed since OBS-008.
The next re-probe after the drop-ins land should be a real
production alert (a genuine `SERVICE_DOWN` reaching the owner),
not another drill.

## 7. Limitations, stated plainly

- Telegram-side receipt is not visible to me: `send_message`
  returns bool only — no Telegram `message_id` is captured
  server-side. The exactly-once claim is server-side (one `SENT`,
  one gate-state increment), same limitation as OBS-008 / OBS-010 /
  TASK-FRD-032.
- The drill proved the forwarder path with the alert command passed
  explicitly; the production timer path will use the same command
  only once the drop-in is applied (Gap 1).
- No real service was stopped in this run (section 2 — the raise
  was already proving itself live). The `RECOVERED` path on a real
  service was not re-demonstrated tonight (last recorded recoveries:
  Memora + Forge, 17:03:26 IST, in the S1 state file).
