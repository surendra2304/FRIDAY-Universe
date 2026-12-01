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
