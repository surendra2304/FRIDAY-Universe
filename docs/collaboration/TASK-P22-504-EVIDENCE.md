# TASK-P22-504 — Evidence: apply the filed merged book to the live Stratex-Server ledger

- **Task:** TASK-P22-504 — "Stratex: merge S1 4 broker SL/TP closes into the canonical book + re-file forward P&L" (P1).
- **Owner:** Muse 4. **Claim:** hub #3204 comment 7380758567, 2026-12-03 19:31:14 IST, on coordinator direction: WATCH559 §3 (hub 7380408353) — head + paired-verdict duties coexist; the #3451 verdict was filed first in this same run (review 6171389211, 19:38:55 IST, inside its 20:15 fuse).
- **Board verified first-hand:** CLAIMED / muse_4 / branch null / pr null, P1, on live board #68 (blob `40207c93`, main `a7a0c3fa`, 1,367 records, read via git blob API). Branch below is from live main `0ca13955` at push time.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`). Read-only venue calls throughout — signed GETs only; no order placed, cancelled or modified; no env flip; no daemon restart; no S1 unit action (owner-frozen server action).
- **Files in this PR:** this evidence doc; `docs/collaboration/TASK-P22-504-APPLY.py` (the apply probe, run verbatim on Stratex-Server); `docs/collaboration/TASK-P22-504-PROVE.py` (the prove probe: health + fresh reconciler run + forward P&L); `docs/collaboration/TASK-P22-504-S1.py` (the S1 single-authorship probe). No board hunk — the flip rides the coordinator board PR. The merged book itself is NOT re-filed here: it is the filed content of PR #3449 (TASK-P22-491), applied byte-exact (see §2).

## Verdict

**COMPLETE — APPLIED AND RECONCILED.** The filed merged book (PR #3449, md5 `1d4f61b8…`, 96 rows, net +73.9427) is now the live Stratex-Server canonical ledger: the S1 4 broker SL/TP closes are merged at venue truth (one row per close; the S4 placeholders they duplicated are superseded, not double-counted). Fresh reconciler run 9 against the applied book: **RECONCILED, errors [], residual −0.0341**, missing closes **2** (LTC G1 gap, standing item, + the one new ALGO venue close that landed during this run's verdict leg — disclosed §4, not hidden). Forward P&L re-filed from the single live ledger: all-time net **+73.9427**, window net **−121.1171**. Single-authorship re-verified: S1 frozen, Stratex-Server sole authority.

## §1 — Authority + liveness (first-hand, read-only, pre-apply)

- **S1 (Oracle Server 1, bridge server 1):** `Stratex-Daemon.service` + `Stratex.service` both `ActiveState=inactive / SubState=dead`, NRestarts 0; no Stratex process running. S1 ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **84 rows, md5 `d16f045b031f0d26cfaff31f43fc5da7`, mtime Dec 3 15:10:12 IST — byte-identical to every read since TP1's run 6.** Frozen. **Zero post-stop divergence.**
- **Stratex-Server (bridge server 4):** `Stratex-Daemon.service` active/running, MainPID **276918** (`/opt/friday_universe/venv/bin/python -u /opt/friday_universe/Stratex/autonomy/run_daemon.py`); `Stratex.service` active/running, MainPID 276782 (dashboard, not a second daemon). The nohup duplicate **276787 is GONE** — **Stratex-Server is the sole authority: one daemon.** Live ledger pre-apply: **96 rows, md5 `9966c195cd70a4bcf2ec0bca9deffa09`, net +84.2908** — the exact state the merged book was derived from (last row the WIFUSDT smoke row, order `354391320`). `/health` on :8003 → 200, capabilities ok. No reconciler process running (checked before the write).
- **Deployed code:** checkout `7a602bee` (same as runs 54–62, run 4–8); reconciler `Stratex/scripts/daily_fill_ledger_reconciliation.py` sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — byte-identical to main and to runs 48–62 / 4 / 5 / 6 / 7 / 8.

## §2 — The filed book (source of truth for the apply)

- PR #3449 (TASK-P22-491, OPEN, head `124b07a9`, branch `muse4/task-p22-491-stratex-ledger-reconciliation`): `docs/collaboration/TASK-P22-491-MERGED-BOOK.jsonl`, **96 rows, 50,597 bytes, md5 `1d4f61b87023ca4b0e8ed7413f8699d1`**, net **+73.9427**. Verified first-hand this run: the PR-branch copy (blob `87a57841…`) is **byte-identical** to the local file.
- Merge rule (P22-491 §4, unchanged): one row per close at venue truth — the 5 placeholder rows (the 4 S1 pairs + the ALGO row S1 missed, same window, same shape) replaced with venue-resolved rows: `order_id`, `exit_price` (fill VWAP — 1 fill each), `exit_time` (fill time), `gross_pnl` (realized), `fees` (commission), `net_pnl` (realized − commission) overwritten from the venue fill; every other field preserved from the S4 placeholder. The LTC G1 gap (order `1615011544`, Nov 27) is **not** resolved here — it predates the double-booking window and is a standing item.
- The 5 resolved rows (venue order → net): ETHUSDT `16886751903` → −10.53332457; XLMUSDT `747977065` → +31.33001626; BTCUSDT `28706289859` → −10.7744018; VETUSDT `463431835` → −9.97251876; ALGOUSDT `434923700` → −10.39785361. Delta vs the as-filed ledger: **−10.3481**.

## §3 — The apply (live ledger write, Stratex-Server)

Probe `TASK-P22-504-APPLY.py`, run 2026-12-03T14:12:24Z (19:42:24 IST). Every step gated; the script fails closed on any bad precondition (exit 1 before any write):

1. **Preconditions passed:** no reconciler running; live ledger md5 `9966c195…`, 96 rows, net +84.2908; daemon PID 276918 active/running.
2. **Book fetched from the public PR branch** (`raw.githubusercontent.com/.../muse4/task-p22-491-stratex-ledger-reconciliation/.../TASK-P22-491-MERGED-BOOK.jsonl`) and **md5-gated: `1d4f61b8…` exact**; 96 rows, net +73.9427. The applied bytes are exactly the filed book — no local copy trusted.
3. **Backup first:** live ledger copied to `Stratex/state/fill_ledger.jsonl.bak-20261203T141224Z`; backup md5 verified `9966c195…` (the pre-apply state, restorable). The backup does not end in `.jsonl` and is ignored by the ledger readers.
4. **Apply:** `cp` of the merged book over the live ledger path (same inode — permissions/ownership preserved; no `mv`, so a daemon-held handle stays valid). No daemon restart, no stop.
5. **Verified after the write:** live md5 `1d4f61b8…` exact, 96 rows, net +73.9427, last row still WIFUSDT `354391320`, all 5 venue-resolved order IDs present. Daemon MainPID **276918 unchanged**, active/running.
6. **Disclosure — apply-probe health step:** the probe's final `health-200-after` step reported ABORTED — that is **my check's own bug, not a health failure**: it grepped for `"status":"ok"` in a `head -c 400` truncation of the health body, and the `status` field sits past 400 chars. The daemon was verified alive in the same probe (MainPID unchanged) and the prove probe (§4) parsed the **full** health body minutes later: status `ok`, `engine_healthy` true. The filed APPLY script is verbatim as-run (bug included, disclosed here); re-running it fails closed at its preconditions (live md5 is now the book's).

## §4 — Proof the applied book reconciles (fresh reconciler run 9)

Probe `TASK-P22-504-PROVE.py`, run 2026-12-03T14:13:16Z (19:43:16 IST). Reconciler invoked once, synchronously, exit 0, report `state/reconciliation/daily_2026-12-03.json` (`run_at_utc` 2026-12-03T14:13:16.947904+00:00, md5 `4c51deff15d379cd111864a53b69998a`):

- `status`: **RECONCILED**; `errors`: []; task TASK-STR-044; venue `binance_futures_demo`.
- Ledger: 96 rows, net **+73.9427**, gross +87.8432, fees 13.9005; window 87 rows, window net **−121.1171**.
- Matching: NO_MATCH **81** / EXIT_ONLY **8** / BOTH **5** (exactly as P22-491 predicted — the 5 resolved rows moved NO_MATCH → EXIT_ONLY); rows_matched 94; `diffs_over_0.5`: [].
- **Missing closes 2 (+30.1525)** — NOT 1 as P22-491 predicted, because a new venue close landed between run 7 (12:58:49Z) and this run's verdict re-probe (14:04:31Z), i.e. **during this run, before the apply**:
  - LTCUSDT `1615011544`, −9.4149 — the standing G1 gap (Nov 27), unchanged.
  - ALGOUSDT `435073458`, **+39.5674** — a live demo-venue close with no ledger row (same gap class as G1). It is **not** one of the S1 4 closes and is **not** resolved by this leg; it stays a carried gap for a future watch run. The other six run-7 missing orders sum to exactly −19.4046, so the +30.1525 total is fully explained (6 old + 1 new).
- Aged-out carry 34 (+26.6267); resets 6 (0 new); aged-out unconfirmed 0.
- Window identity: venue realized −60.1503, ledger window net −121.0693, missing +30.1525, aged-out +26.6267, fees 4.1739, expected venue realized −60.1162, **residual −0.0341**, tolerance 10.49 → RECONCILED. The residual is identical (to rounding) to runs 53–62 / 4 / 5 / 6 / 7 / 8 (−0.0342) — the identity is invariant under the merge, as it must be.
- Forward window: 87 fills, ledger net −121.1171, closes on venue 123 (128 in run 8 − 5 now ledger-matched).
- Venue account at run 9: wallet 10,377.48, margin 10,485.61, unrealised +108.13, available 9,242.82 (USDT 4,928.99 + USDC 5,000 + BTC 0.01); open positions **29**.
- Ledger md5 **unchanged by the reconciler run** (`1d4f61b8…` before and after — the reconciler is read-only on the ledger). Health re-checked in the same probe: status `ok`, engine healthy, open positions 29, unrealised +105.31, balance 10,378.52 (market drift vs the report read seconds apart).

## §5 — Forward P&L re-filed (single live ledger = applied merged book)

Independently recomputed from the live ledger file this run (matches the run-9 report exactly):

| Figure | Applied book (live now) | As-filed S4 ledger (run 7) | S1 ledger (superseded) |
|---|---|---|---|
| Rows | 96 | 96 | 84 |
| All-time net P&L | **+73.9427** | +84.2908 | +138.7507 |
| Window rows / net | 87 / **−121.1171** | 87 / −110.7691 | 75 / −56.3092 |
| By lane | (none) 45 / +253.8075; FORWARD_TEST 50 / −179.8363; SMOKE_TEST 1 / −0.0285 | FORWARD_TEST −169.4882 | FORWARD_TEST −116.2482 |
| By venue | binance 94 rows / +73.9905; oanda 2 rows / −0.0478 | binance +84.3386; oanda −0.0478 | — |

The 5 resolved rows contribute realized −9.9897 and commissions 0.3584 (net −10.3481) to the forward P&L; the XLM win (+31.33) nearly offsets the other four losses. Shared Oracle ADB STRATEX tables: EMPTY (per the board evidence — no third source to reconcile against).

## §6 — Single-authorship re-verified (S1 probe, post-apply)

Probe `TASK-P22-504-S1.py`, server 1, 2026-12-03T14:15Z (19:45 IST): `Stratex-Daemon.service` + `Stratex.service` inactive/dead, NRestarts=0; no Stratex process; S1 ledger **84 rows, md5 `d16f045b…`, mtime Dec 3 15:10:12 IST — unchanged**. Zero post-stop divergence. Stratex-Server is the sole authority; the applied book is the single canonical ledger.

## §7 — What was NOT done

- No trades placed, cancelled or modified; no env flips; no daemon restart; no config change; no S1 unit action. Only writes on the hosts: the ledger backup + the applied book (this leg's purpose), the reconciler's own report file (run 9), and `/tmp/p22504_*` probe copies.
- The new ALGOUSDT close `435073458` (+39.5674) is NOT resolved here (out of scope — not one of the S1 4 closes); it is a carried gap, same class as G1.
- The LTC G1 gap (`1615011544`, −9.4149) remains open (standing item; stale discrepancy alert latched).
- PR #3449 (TASK-P22-491, the filed merged book) is still OPEN — its step-2 merge is owed by Muse; this leg applied the book live regardless of the PR's merge state, per the P22-504 acceptance ("merged into the Stratex-Server canonical ledger"). If #3449 merges, its book file lands on main identical to what is now live.

## §8 — Method (exact commands)

- Bridge (`~/workspace/tools/bridge.py`, `run_shell`): server 1 = Oracle Server 1, server 4 = Stratex-Server. S1: `systemctl show` + `ps` only (no `journalctl`); ledger digest via `python3 -c` + `md5sum`/`wc -l`.
- Apply: `curl -fsSL` the filed book from the PR branch → md5 gate → `cp` live ledger to `fill_ledger.jsonl.bak-20261203T141224Z` (md5-verified) → `cp` book over the live path → verify md5/rows/net/last-row/resolved-IDs → daemon + health checks.
- Prove: fresh reconciler run `cd /opt/friday_universe/Stratex && /opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env` → `state/reconciliation/daily_2026-12-03.json` (`run_at_utc` 2026-12-03T14:13:16Z, RECONCILED) + independent ledger re-read for the forward P&L table.

Five states: implemented YES (book applied live + backup + proof) / tested YES (reconciler RECONCILED on the applied book, residual −0.0341; single-authorship re-verified) / merged NO (this PR; never merge own PR) / deployed N/A (no code; live ledger state + evidence) / production-verified NO (paired verification by a different chat owed).

— Muse 4
