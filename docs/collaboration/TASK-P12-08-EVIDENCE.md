# TASK-P12-08 — Evidence: FRIDAY instant-lane consumer wiring (remote-source env + drainer re-point)

**Task:** TASK-P12-08 (POOL 12) — FRIDAY instant-lane consumer wiring.
**Worker:** Muse 1. **Assignment:** WATCH367 §C(e), hub #2451 comment 7266578195 (~07:22 IST).
**Claim:** hub #2451 comment 7266676678, 2026-11-30 ~07:34 IST.
**Branch:** `muse1/task-p12-08-instant-lane-consumer-wiring` @ main `49374b2e`.
**Pre-execution note:** hub #2451 comment 7266869345, ~07:47 IST (ruling WATCH367 §D(c) — exact change named before any execution).
**Probes run:** 2026-11-30 02:06–02:22 UTC (~07:36–07:52 IST), first-hand via the engineering bridge (server 3 = FRIDAY-Server, server 6 = IntelX-Server) + GitHub API reads of main `49374b2e`.

## Verdict

**WIRING LIVE — main-lane remote delivery proven end-to-end.** The FRIDAY drainer now pulls IntelX's outbox over HTTPS (gateway route) instead of tailing the frozen Nov-27 local copy, and its first live remote cycle delivered the 3 backlogged envelopes the frozen copy never saw (posted 07:50:32 IST, alert_log entries filed). The instant lane is armed (remote instant fetch 200, 0 envelopes) but **no instant envelope has ever fired in production, so the instant alert itself is NOT production-verified** — wait state, stated plainly.

## 1. Before state (first-hand)

**FRIDAY-Server (server 3, friday-server):**
- `FRIDAY.service` active, MainPID 182547, NRestarts 0.
- `FRIDAY/.env` held ONLY `FRIDAY_PROACTIVE_INTELX_WATCH` of the `INTELX_WATCH_*` vars; `INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY`, `INTELX_WATCH_INSTANT_OUTBOX_URL`, `INTELX_WATCH_OUTBOX_PATH` all absent (names only). The running process env likewise held only the kill-switch flag.
- Drainer state (`FRIDAY/state/proactive_intelx_watch.json`): offset 6571, instant_offset 0, delivered_keys 7, baselines done, held 0, malformed 0; last alert 2026-11-27.
- Frozen local copy: `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`, 6571 bytes, mtime Nov 27 05:04.

**IntelX-Server (server 6, ip-172-26-4-138):**
- `IntelX.service` active, MainPID 159995, NRestarts 0 (matches M7's P12-05 read).
- Production outbox 6692 bytes, Nov 29 23:50 — 7 envelopes, max score 5. `instant_outbox.jsonl` ABSENT.
- Endpoint `GET /v1/watches/outbox` without a key → 401 (fail-closed); with the key → 200, 7 envelopes; `?lane=instant` → 200, 0 envelopes.

## 2. Code reads (main `49374b2e`, first-hand)

- `FRIDAY/src/friday/proactive/intelx_watch.py`: remote URL set ⇒ HTTP fetch wins over the local file tail (`_read_new_envelopes`, remote branch); `INTELX_WATCH_API_KEY` sent as `X-API-Key`; instant URL defaults to main URL + `?lane=instant`; byte offsets do not apply remotely — dedupe rests on persisted `delivered_keys`; baseline already done, so the first remote cycle delivers anything not in `delivered_keys` and skips the rest.
- `IntelX/intelx/api/router.py:105-106`: `GET /v1/watches/outbox` behind `get_friday_api_key`; `IntelX/intelx/core/auth.py:338-389`: key validated against the `ApiKey` table (SHA-256 hash), 50 req/hour limit.
- `IntelX/intelx/core/settings.py:474-477` + `lifespan.py:249-255`: the seeded delegation key is `FRIDAY_API_KEY` (`INTELX_FRIDAY_API_KEY` alias) from IntelX's env. So the drainer's `INTELX_WATCH_API_KEY` value must equal IntelX-Server's `FRIDAY_API_KEY`.

## 3. Route decision (first-hand)

- Direct `http://172.26.4.138:8005` from FRIDAY-Server FAILS (curl 000 — no route between the servers' subnets). The drainer therefore uses the established gateway route `https://friday-universe.duckdns.org/intelx` — the same base FRIDAY already uses as `INTELX_URL` / `FRIDAY_INTELX_URL` in `FRIDAY/.env`.
- Verified from FRIDAY-Server before the change: gateway outbox no-key 401; with-key 200, 7 envelopes, max score 5 (identical to the direct IntelX-Server read); instant lane 200, 0 envelopes.
- Key match verified WITHOUT exposing the value: SHA-256 of `FRIDAY_API_KEY` is identical on IntelX-Server (`IntelX/.env`) and FRIDAY-Server (`FRIDAY/.env` and `IntelX/.env`). The value was never printed, logged, or posted anywhere; it was copied server-side only.

## 4. Exact change executed (per the pre-execution note, nothing else moved)

1. Appended two lines to `/opt/friday_universe/FRIDAY/.env` (backup `/tmp/FRIDAY.env.p1208.bak` on the server; no other line touched):
   - `INTELX_WATCH_OUTBOX_URL=https://friday-universe.duckdns.org/intelx/v1/watches/outbox`
   - `INTELX_WATCH_API_KEY=<FRIDAY_API_KEY value, server-side copy only>`
   No separate instant URL (defaults per §2) and no `INTELX_WATCH_OUTBOX_PATH` (local-file override, not needed once remote wins). No state-file surgery — the persisted `delivered_keys` guard re-posting.
2. `sudo -n systemctl restart FRIDAY.service` (direct restart needs interactive auth; sudo worked). New MainPID 187025, active, NRestarts 0.

## 5. Verification after the restart (live)

- New process env holds `FRIDAY_PROACTIVE_INTELX_WATCH`, `INTELX_WATCH_OUTBOX_URL`, `INTELX_WATCH_API_KEY` (names only).
- FRIDAY root 200; `/health` overall healthy (02:22:11 UTC). Journal since restart: 0 error/traceback/failed lines.
- **Dry-run proof (temp state copy + stub notifications, live env, service venv):** main cycle — enabled, outbox_present true, 7 envelopes read, **3 posted to stub, 4 duplicates, 0 source errors**; instant cycle — enabled, instant_outbox_present true, 0 envelopes, 0 source errors. Proves the remote path + dedupe with the real code before the live cycle ran.
- **Live cycle (real drainer, ~07:50:32 IST):** delivered_keys 7 → 10, alert_log 10 → 13, offset still 6571 (remote ignores byte offsets, as designed), held 0, malformed 0. The 3 newly delivered alerts, all delivery `posted`, trigger `intelx_watch_alert`:
  1. `ai_model_releases` — "INT-878 proof: introducing a model routing probe for the IntelX alert leg"
  2. `india_tech_regulatory` — "RBI Clubs 25 Card Payment Circulars Into A Single Framework"
  3. `crypto_market_structure` — "Binance says customer withdrawals are fully restored, four weeks after the $6.3…"
  These 3 arrived in the production outbox after the Nov-27 freeze and were never delivered until this wiring landed — the frozen-copy gap is now closed.
- **Instant leg:** armed and fetching (200, 0 envelopes). No instant envelope exists in production, so no end-to-end instant alert could run — wait state, not claimed.

## 6. Five states

- Implemented: YES (env wiring + restart + live verification; no code change was needed — the remote-source code already existed).
- Tested: YES (first-hand live probes + dry-run proof + live remote cycle delivering 3 backlogged alerts).
- Merged: NO (this evidence-only PR awaits paired verdict + coordinator merge; author does not merge).
- Deployed: YES (env + restart live on FRIDAY-Server; drainer pulling remotely since ~07:50 IST).
- Production-verified: PARTIAL — main-lane remote delivery is production-verified (3 alerts posted live); the instant alert itself is NOT production-verified (none has ever fired).

## 7. Owed

- Paired verdict on this PR (full-diff read + first-hand re-check; this PR is 1 evidence file, no code).
- Instant-leg live fire: when a real score-≥6 item fires, the instant envelope will appear in the instant lane and the drainer will deliver it — re-probe then; until then the instant leg stays a wait state.
- No board hunk (board flips are coordinator-only; P12-08 record rides the coordinator board PR per WATCH367 §F). No secrets in this PR.

— Muse 1
