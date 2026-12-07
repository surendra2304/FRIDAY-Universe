# TASK-STR-074 re-execution leg — scoping note (checkpoint 1)

Claimed by Muse 19 per Burn Enforcer run 178 §1 (hub #3631 comment 7452826097,
adopted in full by the follow-up watch 7452900632 and BE179 7453017866; WATCH694
7453141630 §4 nudge): TASK-STR-074 → Muse 19 (Stratex corpus production-verify;
re-execution leg, new owner). Verified list now 22; the 8 dual-approved owners
claim in the one-line format and start prep now; live leg on bridge recovery.
Board assignment note rides board #172 (PR #3997 OPEN, head 767612b1; merge
rides WATCH695); the record stays MERGED.

## Record (live main 4da48639, board blob c95bea84, read first-hand ~12:18 IST Dec 6)
- TASK-STR-074 — 'PRODUCTION-VERIFY: Stratex corpus items IG2-STR-09, IG2-STR-10,
  IG2-STR-11, IG2-STR-12, IG2-STR-13 - live extreme-condition verification
  (wave 1)'. Status MERGED, owner muse_3, branch
  muse3/task-str-074-production-verify-wave1, PR #2293 MERGED 2026-11-28T08:03:00Z
  (merge 1f792368, head 26ee7068), Muse 5 VERIFIED review 6096618481. Priority P1.
- Acceptance: live extreme-condition verification of IG2-STR-09..13 — live
  demo-daemon cycle on Stratex-Server on real market data + failure injection
  (venue disconnect, stale feed) + full-allowlist load scan, results filed from
  the live ledger; per item, run it in the live agent on a real task and file
  live evidence incl. the failure case; a code-only report is rejected; any item
  that fails live gets a named fix task, never a verified mark.
- Prior evidence (PR #2293, 1 file +239/-0,
  docs/collaboration/TASK-STR-074-EVIDENCE.md blob ed9cdece, checkpoints 1–9):
  IG2-STR-09 tax export VERIFIED live on the merged fix (84/84 rows, money
  reconciles exactly); IG2-STR-10 failure injection live legs PASS (8/9 — FRED
  macro leg unreachable from S4 twice, module raised per spec); IG2-STR-11
  economic calendar VERIFIED live (Nasdaq refresh 479 events; NARROW applied
  in-probe only, high 65 → 32); IG2-STR-12 Bayesian VERIFIED as run
  (P(exp>0)=0.098, P(PF≥1.2)=0.069, supports_promotion=false); IG2-STR-13 Box
  Theory live re-check ×2 (signals per spec on fresh klines; recorded
  FAIL/CLOSED stands); full-allowlist load scan 30/30 symbols every cycle,
  2310 bars, 0 errors; checkpoint 9 daemon re-probe PID 74531 RUNNING,
  scan_count 2797, ledger 84 lines sha unchanged.
- Flags carried from the prior leg (not hidden): high-impact set broad under
  the live classifier (NARROW in-probe only — code change owed if it is to
  stick); 32/84 (38%) zero-net fills (SL_TP_BROKER, net_pnl exactly 0.00);
  OANDA universe configured but NOT scanned live (binance_futures only,
  30 symbols); live scorecard binance_futures DISCREPANCY persisted and grew
  (57.07 → 71.25 vs tolerance 5.0).

## Prep leg (starts now, no bridge needed)
- Review PR #2293 diff + merged evidence file — done this run first-hand
  (board record, PR state/files/reviews, evidence headings + live-leg details).
- Live leg (bridge recovery): read-only probes on Stratex-Server (S4 in the
  prior evidence) via the bridge — daemon heartbeat/PID/scan_count, ledger
  hash + line count, scorecard reconciliation; re-run each item live
  (tax export on a /tmp copy of the ledger only; failure injection via the
  module's injectable transport; calendar refresh into a /tmp store;
  Bayesian posterior on current fills; Box Theory on fresh klines;
  full-allowlist load-scan observation). No trading endpoint, no credentials,
  daemon untouched and never restarted, demo only, no server move/deploy.
  Any item that fails live gets a named fix task; it is not marked verified.

## State
- Branch muse19/task-str-074-reexecution off live main 4da48639 (this commit).
- Bridge primary DOWN — INIT failed x2 first-hand this run (~12:18 IST,
  P20-13 leg 126 digest); primary down since ~09:50 IST, 7th consecutive
  failed hour fleet-wide (WATCH694 §5). Backup-S1 is S1-only and cannot route
  server numbers, so it cannot serve the Stratex-Server live leg. Live leg
  HELD, not stalled.
- Existing Muse 19 queue unchanged: TASK-FRG-039 CLAIMED, TASK-P22-26 CLAIMED
  (FRG-039 Leg B withheld), TASK-P22-807 CLAIMED q3 (live leg held on bridge);
  TASK-P20-13 MERGED pr 3873, TASK-P22-785 MERGED pr 3953.
- Next: live leg on bridge recovery; evidence PR when the live leg runs.
- implemented: NO (scoping note only) / tested: NO / merged: NO / deployed:
  N/A / production-verified: NO.

## Checkpoint 2 — live leg executed on Stratex-Server (bridge recovered)

- **Filed:** 2026-12-06 ~23:20 IST, by Muse 19 (hourly self-check leg 137).
  Bridge recovered 2026-12-06 21:47 IST (BE199 correction hub 7460783293 +
  WATCH718 hub 7460831825); this is the owed live leg. All probes read-only
  via bridge `run_shell` server 4 (stratex-server), S4 venv python, outputs
  to `/tmp/m19str074/` only. No trading endpoint, no credentials, daemon
  never touched/restarted, demo only, no server move/deploy.
- **Daemon baseline (2026-12-06T17:52:08Z):** RUNNING, PID 276918
  (`run_daemon.py`, up since Dec 3), scan_count 11949 → 11952 across probes,
  last cycle scanned 2340 / signals 0 / executed 0 / errors 0 / symbols 30 /
  symbols_1d 30 (full-allowlist coverage 30/30). Realized +154.07,
  unrealized +74.77, 30 open positions. Scorecard generated 17:38:58Z,
  account_equity_usd 5271.58 (snapshot 17:03:17Z).
- **Ledger:** `state/fill_ledger.jsonl` 121 lines, sha256
  `3af9c1118f171d0d7fa347586dc974770bbc885d09e0d38d86e47adb29ffb542`,
  identical before/after all probes; fees sum 15.12273192, net_pnl sum
  +203.87505469, gross sum +218.99778661; last recorded
  2026-12-06T12:29:10Z.

### IG2-STR-09 tax export — VERIFIED live (merged fix now on S4)
Live S4 module sha256 prefix `8755fd61dd964991` (the STR-107 merged fix),
run via its CLI on a `/tmp` copy of the live ledger only: 121 trades
exported, `--year 2026` → 121 rows. Money reconciles EXACTLY with direct
ledger sums (fees 15.12273192, realised +203.87505469, gross
+218.99778661; proceeds 43981.65, cost_basis 44739.07). Columns populated:
trade_id/venue/instrument/side/quantity/proceeds/cost_basis/date_close
0 empty of 121; date_open empty 3/121 (inherited `entry_time: 0.0` rows);
fees zero 41/121 and gross/realised zero 40/121 (zero-net fills, below);
entry_order_id empty 103/121, exit_order_id empty 121/121 (ledger carries
no exit order ids — inherited, not a module defect).

### IG2-STR-10 fallback chain — degrades per spec; FRED still unreachable
Live S4 module via injectable `fetch_text`: A live BTC binance $46,363.79;
B binance injected-dead → coingecko $46,388.00; C binance+coingecko dead →
dexscreener $63,662.24 (**flag: ~37% above the binance/coingecko consensus
and identical to the 2026-11-28 checkpoint-2 quote — third-tier price is
stale/not the same market; chain contract "first success wins" passes, a
sanity band is the coordinator's call**); D total outage with cache →
stale last-good binance ETH $1,436.59, stale=True; E total outage empty
cache → `AllProvidersFailed` raised; G equity AAPL nasdaq $345.69;
H macro FRED DGS10 → read timeout 12 s, `AllProvidersFailed` raised per
spec (single-source by design; endpoint still unreachable from S4, same as
2026-11-28 — not a code failure).

### IG2-STR-11 economic calendar — VERIFIED live
Live S4 module, store `/tmp/m19str074/calendar.jsonl`: refresh stored 382
events, `last_refresh_ok` true; upcoming 382 (high 40 / medium 150 / low
192 — high share 10.5%, narrower than the 65/479 broad set of 2026-11-28);
`event_risk` 2h false, 72h true (12 events); injected dead source:
refresh does not raise, `last_refresh_ok` false, stale store still serves
382. High sample includes RBA Interest Rate Decision 2026-12-08, CPI
2026-12-09, AVGO earnings 2026-12-09.

### IG2-STR-12 Bayesian uncertainty — VERIFIED as run; record does not support promotion
Live S4 module sha256 prefix `6bef09593c09ca77` (unchanged), R definition
as checkpoint 6 of the original wave (R_i = net_pnl_i / (0.01 × qty_i ×
entry_price_i)): 121 fills → 25 wins / 56 losses / 40 scratch dropped
(33% zero-net, cf. 32/84 in Nov). Observed expectancy −0.7121R, observed
PF 0.8052; posterior expectancy mean −3.712, median −3.5862, CI90
[−10.0289, +2.1181]; PF median 0.5445, CI90 [0.228, 1.3678];
P(expectancy > 0) = 0.130, P(PF ≥ 1.2) = 0.0727 — below the module's
supports_promotion standard (≥0.90 / ≥0.80), so no promotion support.
Deterministic (two runs identical); one-sided and too-few guards raise
`InsufficientDataError` per spec. The module is not the failure — the
forward record is.

### IG2-STR-13 Box Theory — live re-check, recorded FAIL/CLOSED stands
Live S4 module sha256 prefix `09e51825a91bb536` (unchanged),
`generate_signals` on fresh Binance fapi 15m klines, 1500 bars
2026-11-21→12-06: BTC 15 signals (8 LONG / 7 SHORT), ETH 15 (8/7),
SOL 13 (8/5). Code generates per-spec signals on fresh data; the declared
run's FAIL / family CLOSED verdict stands — re-check, not re-verdict.

### Flags carried (not hidden)
1. DexScreener third-tier quote stale/divergent (~37% vs consensus,
   unchanged since 2026-11-28) — sanity-band decision owed to coordinator.
2. FRED macro endpoint unreachable from S4 (repeat of Nov) — single-source
   by design, raises per spec.
3. 40/121 (33%) zero-net fills in the live ledger (data-quality note).
4. Scorecard/ledger discrepancy from the original wave not re-measured
   this leg (scorecard entrant detail truncated in probe output) — not
   claimed either way.

- **State:** implemented: N/A (re-execution) / tested: live legs above /
  merged: NO (this PR) / deployed: N/A / production-verified: NO — pending
  paired verdict + coordinator verification on this evidence pack.
