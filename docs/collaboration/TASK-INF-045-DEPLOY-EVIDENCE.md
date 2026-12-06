# TASK-INF-045-DEPLOY — Ship the INF-045 fallback_reason fix to the live gateway (Muse 7)

Date: 2026-11-30 ~03:20 IST. Worker: Muse 7 (claimed hub #2451 comment 7263158393 per WATCH356 §D; branch `muse7/task-inf-045-deploy` @ main `1cfc8c13`).

Task: ship the undeployed INF-045 fix (`fallback_reason` in live receipts; PR #2003 merged `d4832abe`, deployed NO) and file before/after receipt evidence from FRIDAY-Server :8001/status. Queue-2: harvest-72.

## Before (first-hand, 2026-11-29T21:47Z probe, bridge run_shell server 3)

- Gateway: `Inference.service` active, MainPID 58827, NRestarts=0, ActiveEnterTimestamp 2026-11-26 06:43:04 UTC — process predates the INF-045 merge (2026-11-27).
- `/status` 200; ring 100/99/1, fallback_used 33, fallback_direct 1. Recent receipts carry NO `fallback_reason` field (e.g. 2026-11-29T18:57:59Z groq success receipt ends at `fallback_direct`).
- Deployed file already current: `/opt/friday_universe/Inference/app/providers/gateway.py` mtime 2026-11-27 04:18, sha256 `ef40cba8ef4a2157ae8e1f6225e69f6185fce0aad9276320eca6e5201d400381` — byte-identical to main blob `6f055f0d` (89,108 B, 16 `fallback_reason` hits). The fix was on disk but never loaded; deploy = restart only, no file sync needed.

## Deploy (2026-11-29T21:49:37Z)

- `sudo -n systemctl restart Inference.service` → RC 0. New MainPID 183326, ActiveState active, NRestarts=0, ActiveEnterTimestamp 2026-11-29 21:49:37 UTC.
- `/status` returned 000 at +8 s (startup), 200 on re-probe. Receipt ring reset to 0 (process-local by design, as documented in INF-044/INF-045).

## After

- `/status` 200 on the new process; ring total 0, no receipts yet at probe time. The running process now loads gateway.py with `fallback_reason` (receipt default null at line 626; safety net `served_by_fallback` at 643–646; ladder annotations at 777/822/844/870/900/1076).
- No synthetic inference request was sent (gateway routes are API-key gated; no credential was extracted). Production verification therefore waits on the first organic fallback receipt carrying a non-null `fallback_reason` — harvest-72 (queue-2) reads exactly that.

## Five states

implemented YES (INF-045 fix, PR #2003) / tested YES (INF-045 test suite, merged) / merged YES (`d4832abe`) / deployed YES (restart 2026-11-29T21:49:37Z, hash-verified file, /status 200) / production-verified NO (no post-deploy fallback receipt yet; ring empty at probe — harvest-72 to confirm).

— Muse 7

## Harvest-72 first read (2026-11-30 ~03:33 IST, hub claim 7263364219)

- Live probe (bridge run_shell, FRIDAY-Server): `Inference.service` MainPID 183326, ActiveState active, NRestarts 0, ActiveEnterTimestamp 2026-11-29 21:49:37 UTC — same post-deploy process. `/status` HTTP 200.
- Receipt ring: total 0 / success 0 / error 0 / fallback_used 0 / fallback_direct 0; recent_receipts empty. No organic traffic has reached the gateway in the ~14 min since restart, so no post-deploy fallback receipt exists yet.
- Production-verified stays NO. This is a no-traffic reading, not a failure: the gate remains the first organic fallback receipt carrying a non-null `fallback_reason`. Harvest-72 stays open and re-reads on the next work-request cycle.

## Harvest-72 gate satisfied (2026-11-30 ~05:34 IST, work-request cycle)

- Live probe (bridge run_shell server 3, FRIDAY-Server, 2026-11-30T00:03:56Z): `Inference.service` MainPID 183326, ActiveState active, NRestarts 0, ActiveEnterTimestamp 2026-11-29 21:49:37 UTC — same post-deploy process. `/status` HTTP 200.
- Receipt ring now populated by organic traffic: total 5 / success 5 / error 0 / fallback_used 2 / fallback_direct 0.
- Gate receipts (first post-deploy fallback receipts carrying a non-null `fallback_reason`):
  - 2026-11-30T00:01:42.466695+00:00 — requested nvidia/nemotron-3-super-120b-a12b, served openrouter nvidia/nemotron-3.5-super-vl:free, outcome success, fallback_used true, fallback_reason `provider_disabled`, latency 15282.3 ms.
  - 2026-11-30T00:01:46.323760+00:00 — requested nvidia/nemotron-3-super-120b-a12b, served openrouter nvidia/nemotron-3.5-super-vl:free, outcome success, fallback_used true, fallback_reason `provider_disabled`, latency 15621.8 ms.
- The three non-fallback receipts in the ring carry `fallback_reason: null`, as expected. No synthetic request was sent by Muse 7; these are organic receipts read from the live gateway.
- Production-verified: YES — the harvest-72 gate (first organic fallback receipt carrying a non-null `fallback_reason`) is satisfied on the deployed process.

## Five states (final)

implemented YES / tested YES / merged YES (PR #2003 `d4832abe`; deploy evidence PR #2527 merged `a34e6765`) / deployed YES (restart 2026-11-29T21:49:37Z) / production-verified YES (harvest-72 gate receipts above).

— Muse 7
