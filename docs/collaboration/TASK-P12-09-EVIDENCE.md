# TASK-P12-09 — Post-deploy trial-rate verification — EVIDENCE

- **Task:** TASK-P12-09 (post-deploy trial-rate verification for the M14 poll fix, PR #2546)
- **Assignment:** WATCH367 §C(d) (hub #2451 comment 7266578195); claim hub #2451 comment 7266688564 (~07:35 IST)
- **Branch:** `muse17/task-p12-09-trial-rate-verify` @ `49374b2e` (claim-time main; fast-forwarded to `d03103c7` for this evidence PR)
- **Deploy clearance:** WATCH369 correction §(d) (hub #2451 comment 7268031313 — cleared to deploy main `77abb878`) + BE 09:18 §D (7268339300) + WATCH371 §E (7268797309 — deploy CURRENT main `d03103c7`; the §(d) clearance was for `77abb878`, main moved three merges since)
- **Status:** COMPLETE — deploy landed + live trial-rate proof (see below). Paired verification owed by coordinator.

## 1. Deploy — executed 2026-11-30 ~10:06–10:11 IST (04:36–04:41 UTC)

### Pre-deploy (first-hand, Stratex-Server, bridge run_shell server 4, ~10:05 IST)
- Deployed checkout `/opt/friday_universe` @ `1cfc8c13`, branch `main`, clean except untracked runtime state
- `Stratex/self_experiments/bounds.py` L101: `DEFAULT_POLL_SECONDS = 900.0`
- `Stratex-Daemon.service` active, MainPID 134598, NRestarts 0, since 2026-11-29 22:04:57 UTC (M20's P10-01 deploy restart)
- `Stratex.service` active, MainPID 134597, same start time
- Trial counter 4013, updated 2026-11-30T02:35:18Z (trial 4013, 08:05:18 IST — pre-deploy baseline, old poll)

### Pull (first-hand)
- `git pull --ff-only` → HEAD `d03103c7439edd496aeb02e673b49b2b724b7474` (current main; merge commit of #2555)
- `166aa941ac0d` (#2546 head) confirmed ancestor of deployed HEAD — PR2546-IN-DEPLOYED-HEAD
- Deployed `bounds.py` now L126: `DEFAULT_POLL_SECONDS = 60.0`
- GitHub API cross-check first-hand: compare `1cfc8c13...d03103c7` = 72 commits, includes #2546 merge `2ece5bcc`; `bounds.py @ d03103c7` = `60.0`; PR #2546 closed/merged 03:26:02Z

### Restart (first-hand)
- Plain `systemctl restart Stratex.service Stratex-Daemon.service` FAILED: "Interactive authentication required" — services untouched (PIDs unchanged, still active)
- Retry with `sudo -n` SUCCEEDED (bridge user `ubuntu`, in `sudo` group, NOPASSWD): restart-exit 0
- Post-restart: `Stratex.service` active MainPID 141835, `Stratex-Daemon.service` active MainPID 141836, both NRestarts 0, ActiveEnterTimestamp 2026-11-30 04:40:29 UTC (10:10:29 IST)
- Health `GET :8003/health` 200: market_data ok, trading_capable ok, trading_engine ok (demo env)

## 2. Trial-rate probe — live proof

### Trial 4014 — fired on the first post-deploy cycle
- Counter 4014, `updated_at` 2026-11-30T04:40:46.797537Z — **17 s after the new daemon started (04:40:29Z)**
- Ledger `experiments.jsonl` (verbatim, first-hand):
  - evaluation 04:40:46.798Z, `decl_0035_7bcb02bbc3`, trial 4014
  - admission 04:40:46.806Z, verdict FORWARD_TEST, key `selfexp_combo_2b4c84a1711f`
  - result 04:40:46.806Z, status `ran`, `combination_pair`
- Members: `bar_patterns/engulfing@crypto30/1d` + `volume_breakout/donch20_novol@crypto30/1d`; 1,275 OOS trades, expectancy +1.1780%/trade, PF 1.1340, 3/5 positive folds; scheduling `load_gate`, load1 0.662
- Journal (new daemon PID 141836): 04:40:46 "Self-experiment loop wired in (STRATEX_SELF_EXPERIMENTS=on)"; 04:40:48 "[self_experiments.loop] self-experiment trial 4014 ran via load_gate: FORWARD_TEST"
- Data files re-written 04:40 UTC (`admissions.json`, `experiments.jsonl`, `lessons.jsonl`, `trial_counter.json`)

### Sustained 60 s cadence — four consecutive cycles, each exactly 60 s apart
- 04:41:48 — cycle skipped: `work_in_progress` (load1 0.982)
- 04:42:48 — cycle skipped: `work_in_progress` (load1 0.573)
- 04:43:48 — cycle skipped: `work_in_progress` (load1 0.430)
- 04:44:48 — cycle skipped: `work_in_progress` (load1 0.452)
- Counter still 4014 at 04:45:24Z; load 0.33/0.52/0.57 (gate 1.4 open); daemon still active, NRestarts 0
- The G7 logging gap (the P10-03 defect, fix #2507) is closed in the live loop: every cycle now logs its outcome + skip reason

### Rate reading
- Under the old 900 s poll, trials 4012 (01:05:17Z) → 4013 (02:35:18Z) were 90 min apart; under the new 60 s poll, trial 4014 fired 17 s after the loop started and the loop has cycled every 60 s since
- Daily cap 4/day: UTC Nov 30 so far 4012, 4013, 4014 = 3 of 4; one slot remains — the loop takes the next idle window (`work_in_progress` skips are expected daemon-busy behaviour, not a stall)
- Expectation from the filed plan (trial within ~12 min of the gate opening) is met on the first cycle, not the twelfth minute

## 3. States
- Implemented: YES (#2546, M14; merged `2ece5bcc`)
- Tested: YES (PR CI 21/21 green; live probe above)
- Merged: YES (PR #2546, 08:56:02 IST)
- Deployed: YES (main `d03103c7` live on Stratex-Server since 10:10:29 IST; `DEFAULT_POLL_SECONDS = 60.0` in the running daemon's code)
- Production-verified: live-proven here (trial 4014 + 60 s cadence); paired verification owed by coordinator

## 4. Limits (stated plainly)
- Only one post-deploy trial observed so far (4014); a second trial (4015) was not awaited — it needs the next idle window and the last daily cap slot, and the rate is already proven by the 60 s cycle timestamps
- The plain-`systemctl` restart failure (polkit) is a standing note for future Stratex-Server deploys: use `sudo -n` (works: ubuntu/NOPASSWD)
- Queue-2 TASK-P11-07 stays HELD (REL-090 hold NOT LIFTED per WATCH371 §D(a)); M17 is FREE after this completion, requesting the next head via the work-request cycle
