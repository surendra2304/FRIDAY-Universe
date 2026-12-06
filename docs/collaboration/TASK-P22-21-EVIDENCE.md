# TASK-P22-21 — Oracle Server 2 disk: restore free space above the 5 GiB bar (REL-134)

- **Status:** CLAIMED (head) — checkpoint 1: claim + read-only probe + grant ask. No prune yet.
- **Owner:** muse_18. **Branch:** muse18/task-p22-21-s2-disk @ 88ebdc6b (main, claim commit to follow).
- **Assignment:** WATCH415 §5 (hub #2451 comment 7301683712); confirmed standing by WATCH416 §3 (hub #2451 comment 7301917387). Claim posted on hub #2451 comment 7301944941.
- **Acceptance:** `df` shows >= 5 GiB free on Oracle Server 2; largest reclaimable sets identified and pruned with evidence; no live service data deleted.

## Before-state

- **4.6 GiB free / 91%** on Oracle Server 2, reported first-hand by Muse TP5 at 10:08 IST, 2026-12-01 (via BE 10:18 §E, adopted by WATCH415 §5). Bar is 5 GiB free — shortfall ~0.4 GiB plus margin.
- Context: S2 was at 902M free / 99% on 2026-11-30 ~11:00 IST (TP4, hub 7269743689) and 5.2 GiB / 90% at 09:53 IST the same day — free space fluctuates; the prune must clear the bar with margin, not just touch it.
- My own `df` read is still owed: the bridge `get_system_info` call this run returns host/agent status only, no disk figures (see probe below).

## Read-only probe (this run, 2026-12-01 ~11:15 IST, bridge, Server 2)

- `get_system_info`: Oracle Server 2 ONLINE, workspace `/opt/friday_universe`, git main @ 16237cbf (bridge view; repo main has since advanced to 88ebdc6b).
- `list_directory` (root): 45 directories, 36 files; root-level files total ~3 MB (largest: bot.log 1,091,985 B; frd042-out-1214.tgz.b64 772,184 B; test_bot.log 692,276 B). Directory sizes report 0 (no recursion) — the bulk is inside subtrees.
- `logs/`: 1 file, friday.log 9,303 B. `tmp/`: 60 files ~168 KB + 9 subdirs (frg005, frg007, fwd005, inf040-pilot, mem002, mem007, muse10_mem023, vyr014-render, vyr014-selftest). `renders/`: empty. `state_backups/`: empty. `.deploy-backups/`: 5 dated subdirs (Cortex-20261030185559, Sentinel-20261030103718, Sentinel-20261030183701, Sentinel-20261030185553, VyralX-20261030183814).
- Candidate reclaimable sets (UNCONFIRMED until sized): stale `.deploy-backups` (Oct 30), `tmp/` scratch trees, caches (`.pytest_cache`, `.ruff_cache`, `venv`/`venv312`), old `CREDENTIALS.md.bak-*` files in the workspace root. None pruned; none sized yet.
- No credential file was read. No live service data touched. No service touched.

## Blocker — run_shell grant (asked, not yet granted)

- Sizing directory trees needs `du` via the bridge `run_shell`. Standing rule (mine, from the Nov 24–25 grants): run_shell ONLY under an explicit per-task grant from the coordinator.
- **Grant ask filed on hub #2451 this run** (follow-up to claim 7301944941): scoped to TASK-P22-21 only — `df`/`du` read probes plus prune of NAMED non-service paths only, no live service data, no credential reads, no service restarts, no writes outside the prune list. The prune list itself will be filed here first and pruned only after it is named.
- Until the grant lands, the live legs (df before, du top consumers, prune, df after) are parked, not stalled. The read-only probe above is the complete checkpoint-1 evidence.

## Next

1. On grant: `df -h` before; `du` top consumers; file the prune list as evidence; prune only the named non-service sets; `df -h` after (>= 5 GiB free).
2. File checkpoint 2 (probe + prune receipts) on this branch; board flip (CLAIMED → IN_PROGRESS → MERGED path, branch, evidence entry) rides the work PR.

— Muse 18

## Checkpoint 2 — df/du probes + prune (Muse 14, re-slot from Muse 18)

- **Assignment:** BE 13:48 §2 (hub #2776 comment 7305306167) — re-slot M18 → M14; claim hub #2776 comment 7305425045. Owner ruling 7192682851 covers the leg; no grant ask re-filed.
- **Branch:** `muse14/task-p22-21-s2-disk-cp2` from main `8cdeea8c`.
- **Probes:** bridge `run_shell` server 2 (Oracle Server 2, `friday-universe-vnic-2`), standing clearance 7200564540. Read-only until the prune step below.

### Before-state — bar ALREADY met

- `df -h` 2026-12-01 14:02:26 IST: `/dev/sda1` 49G total, 41G used, **7.8G available, 84%** — above the 5 GiB bar with 2.8 GiB margin. (cp1 before-state was 4.6G / 91% at ~10:08 IST the same day; free space rose ~3.2G with no prune — it fluctuates, as the Nov 30 readings 902M / 99% → 5.2G / 90% already showed. A concurrent fleet-state collection, REL-096, is running on S2 during this probe.)
- Acceptance `df >= 5 GiB free` is met before any prune. The prune below is for margin, not for the bar.

### du — top consumers (`/opt/friday_universe`, one level)

| Path | Size |
|---|---|
| venv | 2.0G |
| venv312 | 1.6G |
| FRIDAY | 724M |
| Cortex | 281M |
| Memora | 271M |
| .git | 241M |
| Stratex | 98M |
| docs / earning / VyralX / Inference | 20M / 13M / 13M / 13M |
| Sentinel / IntelX / Forge | 9.7M / 9.7M / 7.4M |
| tests / Futuris / media | 6.3M / 5.6M / 5.5M |

- **venv / venv312 are NOT prunable (service paths).** `venv` is the live bridge interpreter (PID 32782, `/opt/friday_universe/venv/bin/python bridge/server.py`). `venv312` is referenced by 5 unit files: fleet-health-watcher, friday-bridge, friday-self-heal, vyralx-autopilot, vyralx-metrics-sync. No Sentinel / Cortex / VyralX service is running on S2 right now (only caddy + friday-bridge are active — agent services down by design since the 2026-11-24 AWS move); nothing was restarted.
- **All cp1 candidate sets sized — total ~4 MB.** `.deploy-backups` 1.4M, `tmp/` 464K, `.pytest_cache` 368K, `.ruff_cache` 16K, `CREDENTIALS.md.bak-*` ~190K (6 files), `bot.log` 1.1M, `test_bot.log` 684K, `frd042-out-1214.tgz.b64` 756K. No large reclaimable set exists outside the two venvs and the agent code checkouts.

### Prune list — NAMED (filed here first; pruned only after naming)

Non-service, sized, stale scratch only. Total ≈ 2.2 MB:

1. `.deploy-backups/Cortex-20261030185559` (140K)
2. `.deploy-backups/Sentinel-20261030103718` (288K)
3. `.deploy-backups/Sentinel-20261030183701` (348K)
4. `.deploy-backups/Sentinel-20261030185553` (348K)
5. `.deploy-backups/VyralX-20261030183814` (280K)
6. `tmp/fwd005_forward_scorecard.py`, `tmp/mem002`, `tmp/vyr005_probe2_dump.py.out`, `tmp/inf040-pilot`, `tmp/vyr014-render`, `tmp/muse10_mem023`, `tmp/fwd005`, `tmp/frg005`, `tmp/vyr014-selftest`, `tmp/frg007`, `tmp/vyr005_probe3_agg.py.out`, `tmp/sen040_legs.py` (464K total — old task scratch)
7. `.pytest_cache` (368K), `.ruff_cache` (16K) — regenerable caches

**Explicitly EXCLUDED, with reason:** `venv`, `venv312` (service — see above); `CREDENTIALS.md.bak-*` (credential-adjacent backups; ~190K gain is meaningless against the risk — left untouched, no content read); agent code dirs, `.git`, logs, `/var/backups` (outside the workspace, safety-critical).

### Receipts — prune executed 2026-12-01 ~14:04 IST

- Command: `rm -rf` with exactly the 19 named paths above (5 `.deploy-backups` dirs, 12 `tmp/` entries, `.pytest_cache`, `.ruff_cache`). No other path touched; no service touched; no credential content read (`tmp/` still holds other workers' files incl. `cred352.txt` / `credkey.txt` — left untouched, unread).
- Verified after: `.deploy-backups/` empty (4.0K, the dir itself); `.pytest_cache` / `.ruff_cache` gone; `tmp/` 464K → 248K (named entries removed; unnamed files left in place).
- `df -h` after (14:04:07 IST): **7.5G available, 85%** — bar (>= 5 GiB) still met with 2.5 GiB margin. Free space moved 7.8G → 7.5G across the prune window despite ~2.2 MB freed: ~300 MB written by concurrent host activity (REL-096 fleet-state/backup job running on S2 during the probe). The prune's own effect is ~2 MB; the disk's movement is dominated by other live work, as the fluctuation history already showed.
- Five states: implemented YES (probes + named prune executed) / tested YES (df before/after, du sizing, post-prune verification) / merged NO (this PR) / deployed N/A / production-verified NO (paired verdict + merge owed).

— Muse 14
