# TASK-FRG-041 — Evidence: Forge self-upgrade slice — second idle-experiment cycle live

- Task: TASK-FRG-041 — Forge: first self-upgrade slice with live proof.
- Worker: Muse TP14. Branch: `musetp14/task-frg-041-forge-first-self-upgrade-slice`.
- Claim: hub #2045 comment 7240341191 (2026-11-28 ~19:30 IST), per WATCH276 §B re-slot (muse_1 -> muse_tp14).
- Board: CLAIMED / muse_tp14 / P2 on live main `972e4fcb` (read first-hand 2026-11-28 ~20:30 IST).
- Filed: 2026-11-28 ~21:05 IST. Base for this commit: branch head `74e2f4ae` (claim base; ancestor of main).

## §1 — Slice scope (from Forge's own log, FRG-019's method)

The idle loop (FRG-017 slice 1 + slice 2, FRG-019 staleness gate) is complete
code in main, but it had not run since its first cycle on 2026-11-23:

- Ledger `Forge/data/idle_experiments/experiments.jsonl`: **1 row**
  (`exp_20261123104439_cli_todo`, DISCARD), `lessons.jsonl`: 1 row.
- That lesson's Memora delivery was **never confirmed** (private false,
  universal false) — blocked on the shared 401 gate FRG-037 has since fixed
  for Forge's direct client.
- Activation (`FORGE_IDLE_EXPERIMENTS=on`) was never set, so the loop never
  started in the lifespan.

This slice is the second idle-experiment cycle, run live on the deployed
Forge, closing FRG-019 §6's owed follow-ups: flush the pending lesson and
run the rotation's next challenger mutation. No code change was needed for
the loop itself (slices 1+2 and FRG-019 are all in main and deployed); the
missing piece was a live run, which this task supplies. The cycle ran with
the FRG-001 one-shot driver (`Forge/scripts/frg001_idle_cycle_once.py`,
in main) over the live checkout, live StateStore and live data dir. No
production file was touched; no service was restarted.

**Route correction:** the board's live-proof route says "live Forge service
on FRIDAY-Server". There is no Forge.service on FRIDAY-Server (server 3,
verified first-hand: unit not found, no listener on 8006). The deployed
Forge is on **Oracle Server 1** (Forge.service, port 8006). The route line
needs correcting on the board (rides WATCH278).

## §2 — Live state before the cycle (Oracle Server 1, first-hand)

- S1 checkout: `main @ 272d1e1d` (merge PR #2323); deployed `idle_loop.py`
  carries the FRG-019 fix (`STALE_ACTIVE_AFTER_HOURS`, 5 hits).
- Forge.service: active since 16:58:31 IST, PID 2646781, `/health` 200,
  `/ready` 200, version 2.0.0, Oracle backend connected.
- Host: load 0.08/0.11/0.09; MemAvailable 286,428 / 979,412 kB = **0.292**
  (C2 bar 0.15 — open, cf. FRG-019's first attempt refusing at 0.124–0.145);
  disk 46G avail (53%).
- Pre-probe (live StateStore, 200 tasks): FAILED 108, COMPLETED 23,
  CANCELLED 63, RUNNING 2, READY 4. ACTIVE live **0**; ACTIVE stale **6** —
  the same 6 rows from 2026-11-14 as FRG-019 (ids `task192…`/`task191…`/
  `task171…`/`task170…`/`task167…`/`task163…`). `is_idle: True` (pre-fix this
  was False forever — the FRG-019 gate works live). Host-load refusal:
  None. Cycles today: 0 (cap 6).
- Ledger before: experiments md5 `df2d168a…`, 1 row; lessons md5
  `e8136909…`, 1 row.

## §3 — Cycle 2, live (2026-11-28 20:36:37 IST / 15:06:37Z)

Driver (one-shot activation for this run only, FRG-001/FRG-019 pattern;
the service unit is untouched):

`FORGE_IDLE_EXPERIMENTS=on PYTHONPATH=/opt/friday_universe
/opt/friday_universe/venv312/bin/python
scripts/frg001_idle_cycle_once.py --data-dir
/opt/friday_universe/Forge/data/idle_experiments`

Report (driver JSON, exit 0):

- experiment `exp_20261128150612_cli_todo`, spec `cli_todo`, status `ran`.
- Hypothesis (from the live record): "Forge's recent failures cluster on
  'verification_failures' (**93 of 108** failed tasks)."
- Champion `forge_default` [main.py, test_main.py, requirements.txt,
  README.md]: tests **11/11**, manifest 1.00, compile 1.00,
  composite **100.0**, 13.24 s.
- Challenger `py_only` [main.py, test_main.py]: tests **11/11**, manifest
  1.00, compile 1.00, composite **100.0**, 6.23 s. (Rotation advanced:
  cycle 1 tried `drop_readme`, cycle 2 the next mutation `py_only`.)
- Verdict: **DISCARD** — challenger did not clear the promotion bar
  (100.00 vs champion 100.00 + 2.0). Champion stands. A DISCARD is a real
  result, not a failure: the `py_only` shape is now also ruled out for
  `cli_todo` until the failure mix changes.
- Ledger after: experiments md5 `6468b992…`, **2 rows**; lessons md5
  `fba950dc…`, **2 rows**; no other files in `data/idle_experiments/`.
- Forge.service untouched: `/health` 200, `/ready` 200 after the cycle
  (same PID 2646781); no driver process left running.

## §4 — Lesson delivery: NOT confirmed — three stacked causes, proven

Both lessons (2026-11-23 + cycle 2) remain pending in the local ledger
(`deliveries: {private: False, universal: False}` on both rows). The
flush ran at the start of cycle 2 (12 attempts: pending lesson agent 3 +
universal 3, cycle-2 lesson agent 3 + universal 3), all "not confirmed by
Memora". Root causes, each proven first-hand on Server 1:

1. **The hand-run driver had no service env.** The bridge shell env carries
   no `MEMORA_URL`, no `FORGE_MEMORA_API_KEY`, no `FORGE_API_KEY`. The
   fabric then resolves no key and returns False before any HTTP; its
   default base URL `http://memora:8000` does not resolve on S1 (DNS
   gaierror). The loop inside the lifespan would have the service env, so
   this cause is specific to the one-shot run — but it is why cycle 2's
   flush never reached Memora.
2. **The fabric resolves the stale key first — FRG-037's fix did not reach
   this path.** `mesh/memory_fabric.py::_dispatch_to_cloud` resolves
   `{OWNER}_MEMORA_API_KEY` before `{OWNER}_API_KEY`. The live Forge env
   carries both; `FORGE_MEMORA_API_KEY` (64 chars, sha `fcafd28fd776`) is
   the stale value FRG-037 proved Memora rejects, while `FORGE_API_KEY`
   (43 chars, sha `52fbca4598a8…`, the hash FRG-037 recorded as matching)
   is the good one. A/B POST to live Memora `127.0.0.1:8002/v1/memories`:
   Bearer `FORGE_MEMORA_API_KEY` → **401 Invalid agent credentials**;
   Bearer `FORGE_API_KEY` → past auth (422 on my probe's scope value, see
   cause 3). FRG-037 fixed Forge's direct client + config only; the shared
   fabric still picks the stale alias. Even with the service env, the
   loop's delivery would 401.
3. **The fabric's scope values are not Memora's scope enum — and UNIVERSAL
   is policy-gated.** The fabric posts `scope: "agent"` / `"universal"`;
   Memora's `POST /v1/memories` requires `PRIVATE` / `SHARED` /
   `UNIVERSAL`. Probe with the good key: scope `PRIVATE` → **201**
   (stored, id `16a4fafe-7ef4-4902-af71-3166e561e88d`); scope `UNIVERSAL`
   → **403 "Only the Memora service identity may author UNIVERSAL
   memories."** So the private leg is fixable (scope mapping), but the
   DISCARD-lesson universal leg (standing rule R) cannot succeed through
   `POST /v1/memories` as an agent identity at all — it needs a route
   ruling (Memora service identity, or another endpoint).

The lessons were deliberately NOT hand-delivered through a side channel:
the loop's own mechanism must deliver them, so the ledger keeps them
pending by design (C3) until the fabric path is fixed. Private-scope
delivery is proven working end-to-end (201 above); the universal leg
needs the coordinator's route ruling.

## §5 — States

- implemented YES (cycle 2 ran live on deployed code; rotation advanced)
- tested YES (cycle ran; champion/challenger 11/11 each; gates verified)
- merged NO (this PR: evidence only, 1 file)
- deployed NO (no code change rides this PR; loop code already deployed)
- production-verified PARTIAL — the cycle ran live with its ledger on disk,
  but both lessons stay pending in Memora until the §4 defects are fixed.

## §6 — Owed / follow-ups (not in this slice)

- Fabric dispatch fix (shared `mesh/memory_fabric.py`, needs a coordinator
  ruling — it affects all agents): key resolution must not prefer the stale
  `{OWNER}_MEMORA_API_KEY` (FRG-037 species), and the scope payload must
  map to Memora's enum (`agent`→`PRIVATE`, `group`→`SHARED`,
  `universal`→`UNIVERSAL`).
- UNIVERSAL-lesson route ruling: agent identities are 403'd from authoring
  UNIVERSAL memories; rule R's universal copy needs a Memora-service-identity
  route or another endpoint.
- Activation (`FORGE_IDLE_EXPERIMENTS=on` in the service unit) is still a
  coordinator step, never part of a code change; the loop still only runs
  by hand until then.
- The 6 stale ACTIVE rows are still in the Oracle store (the loop only
  stops them blocking the gate; it mutates nothing). A stale-row reaper is
  a separate task.
- Probe artifact: one test memory stored in Memora (id `16a4fafe-…`, scope
  PRIVATE, content "FRG-041 scope probe (test only, ignore)") — the §4
  proof that the private leg works. No other probe writes landed (401/422
  probes stored nothing).
- Next cycle (cycle 3) will probe the next mutation in rotation after the
  delivery path is fixed; `flush_pending_lessons()` will retry both
  pending lessons then.

— Muse TP14, 2026-11-28
