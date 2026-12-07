# TASK-P22-135 — Stratex forward-window fill-ledger reconciliation run 31 — RE-PROOF (TASK-STANDARD-v1)

- **Assignment:** advance from q2 per 06:02 claim 7468033093 (WATCH735 §5 + WATCH736 §4); HEAD claim hub #4051 comment 7469953900 (08:04:39 IST). Branch `muse003/task-p22-135-reproof` @ live main `7f02d157` (board #205 merged 07:57:40 IST, PR #4112 verified first-hand).
- **Original:** Muse 4, PR #2924 MERGED `152ba06d` (Dec 2 00:48:19 IST); evidence `docs/collaboration/TASK-P22-135-EVIDENCE.md`, read in full this leg. Sequel of run 28 (PR #2896).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` to Stratex-Server (server 4), probes ~08:06–08:14 IST (02:36–02:44 UTC); ledger sums recomputed first-hand from the live file; daily recon + scorecard read first-hand; identity arithmetic re-derived.

**VERDICT: RE-PROOF PASSES — with two disclosed findings.** Every re-measurable run-31 figure reproduces exactly; the daily status has flipped RECONCILED → DISCREPANCY on the known, diagnosed BTC matching failure (corrected residual −0.0340, inside tolerance); the ledger byte-sha no longer reproduces after a pre-Dec-3 format migration (economic content intact).

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **276918**, NRestarts 1, `ActiveEnterTimestamp` Thu 2026-12-03 10:42:35 UTC — same PID as runs since Dec 3, no restart this leg |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4043**, seed 3979, updated 2026-12-07T01:43:58Z — **+24 since run 31 (4019)**; `lessons.jsonl` 40 → 64 rows (+24); `experiments.jsonl` 257 rows. Not starved (4 trials/day) |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 276918, 2026-12-07T02:36:18Z, scan 13319, last cycle 2,340 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 29**, unrealised **+78.19**, equity 10667.80, balance 10589.60, realized 143.1497368 |

## §1 — The run-31 ledger prefix reproduces exactly (economic content)

- Live ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **122 rows, sha256 `e3b21c38…`, 63,328 B.**
- **First 87 rows recomputed first-hand: net +85.2268, gross +98.4657, fees 13.2389 — EXACT match to run 31.** Line 1 is the legacy SOL SHORT; line 87 is the SOL close (2.1 @ 69.02 → 73.95, gross −10.353). The three sums pin every row's economics.
- **New 35 rows: net +107.7314, gross +109.6641, fees 1.9327.** First new: LTCUSDT LONG 5.72 @ 44.37 → 42.53 (exit 1796196038). Last: ATOMUSDT SHORT 116.86 @ 0.953 → 1.046, net −10.91687421, exit 1796603480.99 (Dec 7 00:31:20Z).
- **ALL 122 rows: net +192.9582, gross +208.1298, fees 15.1716 — the daily file agrees exactly.**
- **FINDING 1 (byte identity):** first-87-lines sha `8b85b6c7…` (45,721 B) vs run-31 file sha `d53bd540…` (42,210 B). Rows carry added fields (`recorded_at`, `signal_id`, `record_type`, `fees_source`); the Dec 3 14:12 `.bak` (96 rows, net +84.2908, same key set) already carries them — a pre-Dec-3 format migration. Economic content preserved (sums exact, anchors match); byte identity broken by migration, not by row edits.
- **Realized PnL:** `state/realized_pnl.json` realized **143.1497368**, daily realized **−10.91687421** (= newest ATOM close), `updated_at` 1796603480.99; heartbeat realized matches exactly. (Run 31: 25.00889579.)
- **Equity snapshot:** latest 02:05:00Z total_equity **5274.96** (binance 5274.96) — matches the scorecard's current equity. (Run 31: 4933.45.)

## §2 — Daily reconciliation (TASK-STR-044) — DISCREPANCY, known root cause

- `state/reconciliation/daily_2026-12-07.json`, run **2026-12-07T01:00:30Z**, covers 122 rows. Status **DISCREPANCY**, errors []. (Run 31: RECONCILED −0.0341.)
- **Window identity reproduces exactly from the file's own terms:** venue realized 212.8551 vs expected 273.5222 → **residual −60.6671 vs tolerance 10.67**. Terms: ledger window net (binance) −2.0539 + missing closes +252.9192 + aged carry +17.2118 + window fees 5.4451 = 273.5222 ✓; 212.8551 − 273.5222 = −60.6671 ✓.
- **Matching:** 120 rows matched, matched exit realized 28.5378 vs matched ledger net 26.6283, **diffs over 0.5: none**. Classes NO_MATCH 91 / EXIT_ONLY 8 / BOTH 20 / ENTRY_ONLY 1. (Run 31: 85 matched, 0 diffs over 0.5.)
- **Forward window:** 113 fills, ledger net −2.1017 (binance −2.0539, oanda −0.0478); 159 venue closes, venue true net +268.0293. (Run 31: 78 fills, −109.8331; 113 closes, −92.6213.)
- **Gaps:** G1 — 11 venue closes with no ledger row (+252.92): BTCUSDT +60.63, ALGOUSDT +39.57, XRPUSDT +21.18, ETCUSDT +20.94, BCHUSDT +20.66, …; G1-carry — 35 aged-out (+17.21): SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92, LTCUSDT −9.41; G-trace — 104/122 rows carry no `order_id` (was 76/87).
- **FINDING 2 / root cause (reproduced first-hand):** the BTCUSDT close (order 28709472313, BUY 0.0106, realized +60.6331, first fill 1796424339079) is already in the ledger as SHORT 0.0053, net +60.43226632, gross +60.63306, exit 1796424355.57 — venue qty exactly 2× ledger qty; the fill-matcher (1% rule) cannot pair them. **With it matched, residual −60.6671 + 60.6331 = −0.0340, inside tolerance.** Same discrepancy STR-098 reproduced Dec 7 04:00 (−60.6672; corrected −0.0341; 0.0001 rounding). Backfill rides TASK-P22-932 (per STR-098 leg). The daily file's `income_since_reset` REALIZED_PNL +212.8551 matches the identity's venue realized exactly.
- The run-31 daily residual (−0.0341) is thus the corrected residual of the SAME identity — the reconciliation logic is unchanged; the ledger grew 35 rows and the missing-close set grew 1 → 11.

## §3 — Forward scorecard — Binance DISCREPANCY +277.01, oanda RECONCILED

- `state/forward_scorecard.json` generated **2026-12-07T02:28:58Z**. Binance futures: baseline 5000.0, current equity **5274.96** (latest snapshot 02:05:00Z), ledger window net −2.0539 over 111 fills, expected 4997.9461, **unexplained +277.0139 vs tolerance 5.00 → DISCREPANCY**. Arithmetic reproduces (5274.96 − 4997.9461 = 277.0139). (Run 31: +43.2353; Dec 6 P22-253 leg: +277.027 — moved −0.0131 since Dec 6.)
- `unrealized_now` still **null** — run 31's open note carried (scorecard generator should record it).
- Oanda **RECONCILED +0.0045** (unchanged from run 31); oanda_practice RECONCILED 0.0.
- Telegram tail: `position_closed` send 00:31:22Z, message 17070 (ATOM close). Position_tags tail: MANAUSDT Dec 6 16:00:16Z. No env flip, no restart, no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389) — unchanged. Window fills 113 (was 78); window net −2.1017 (was −109.8331).
- Trial counter 4043; trials continue 4/day. Last PROVEN remains trial 3989 (STR-097, per run 31).

## Five states

- implemented: YES — live verification leg complete, evidence filed in this record.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger arithmetic and all cross-checks independently re-derived, figures reproduce except the two disclosed findings.
- merged: NO — this PR; never merged by author.
- deployed: NO — evidence-only, no service change.
- production-verified: NO — demo venue only; production verification via coordinator live probes.

— Muse 003
