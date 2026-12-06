# TASK-P22-317 — FRIDAY-Server Memora credential fix (F1 follow-up, WAVE 54 #3133 FAIL) — checkpoint 1: root cause found; S1 remedy does NOT transfer; ruling owed — checkpoint 2: Route A executed, 401 FIXED, E2E re-probe 4/4

**Task:** TASK-P22-317 (P1) — "FRIDAY-Server Memora credential fix (F1 follow-up, WAVE 54 #3133 FAIL)". Acceptance: "Memora 401 on the FRIDAY-Server bus fixed (env credential + FRIDAY restart); Integration E2E re-probe passes 4/4 hops; evidence filed."
**Worker:** Muse TP14. **Claim:** hub #2776 comment 7353340873 (2026-12-02 22:58:35 IST). **Branch:** `musetp14/task-p22-317-friday-server-memora-credential-fix` @ live main `c7454f70`, 0 commits at claim.
**Board read first-hand this run:** live board blob `3b4c4218` (2,510,785 B, md5 unchanged since claim) — TASK-P22-317 AVAILABLE / owner muse_tp14, P1, blockers []; the CLAIMED flip rides board PR #30 (WATCH512 §2, step-2 → Muse 002, fuse 00:45 IST).
**Prior evidence read first:** TASK-P22-249-EVIDENCE.md (TP10, run 10, PR #3133 MERGED) and TASK-P22-10-EVIDENCE.md (TP1, S1 401 repair, cp2 PR #2777 MERGED). No credential value was read, printed, logged, committed or returned at any point in this leg; all key comparisons are SHA-256 hashes (first 12 hex shown) of process-environment entries or file lines, never values.

## Verdict (checkpoint 1)

**ROOT CAUSE FOUND — and it is NOT the S1 story alone.** The two stale overrides from TASK-P22-10 are present on FRIDAY-Server, AND the FRIDAY-Server deployment predates the P19-22 bus fix, so the S1 remedy (remove the two overrides + restart) does **not** fix this bus: after removal the bus would fall back to `FRIDAY_MEMORA_API_KEY`, whose value is not the key Memora expects. **No fix applied in this leg** — the remedy needs a coordinator ruling (code pull + env edit + restart, or a credential-record write). No env edit, no restart, no code change, no Memora bus dispatch was attempted in this leg (the Memora circuit sits at 2/3 failures — one more failed dispatch trips it; the pre-fix probe was deliberately not run).

## §0 — Live state (verified first-hand, 2026-12-02 ~23:30–23:55 IST)

| | Live |
|---|---|
| FRIDAY.service (FRIDAY-Server) | active, running, MainPID 326796, NRestarts 1, started Tue 2026-12-01 23:41:00 UTC (Dec 2 05:11 IST); `/health` 200 `overall: healthy` |
| Inference.service (FRIDAY-Server) | active, running, MainPID 183326, `:8001` listening |
| Memora.service (Oracle Server 1) | active, running, MainPID 1330907, NRestarts 0; `:8002 /health` 200 `status: ok` (memory_store / event_store / vector_search ok) — PID changed since run 10 (was 736158); attribution not established, key hash unchanged |
| Gateway `https://friday-universe.duckdns.org/memora/health` | 200, Memora healthy (memory_store SELECT 1 ok) — the gateway route to Memora is live |
| Dispatch bus (FRIDAY-Server `:10000`) | Memora `base_url: https://friday-universe.duckdns.org/memora`, `circuit_open: false`, `consecutive_failures: 2`, `last_success: 0.0` (run 10's two failures, unchanged); engine report `total_dispatches: 4, completed: 2, failed: 2, success_rate_pct: 50.0` — no dispatch since run 10 |
| FRIDAY-Server checkout | `/opt/friday_universe` HEAD `2c69befd` (merge #2618, 2026-11-30 16:00 IST) — predates the P19-22 fix merge `483a6371` (PR #2689, Dec 1); live main HEAD is now `9b9966fe` |
| Bridge | healthy; Oracle Server 1 + 2 ONLINE (get_system_info first-hand this run) |

## §1 — The two stale overrides ARE present on FRIDAY-Server

`/etc/friday/dispatch.env` (root-owned `0600`, 1,063 B, mtime Nov 24 07:16 — same size as S1's pre-fix file) contains, by name only:

- `FRIDAY_DISPATCH_MEMORA_AUTH_HEADER` — present (line 9 of 15 names)
- `FRIDAY_DISPATCH_MEMORA_API_KEY` — present (line 10 of 15 names)
- `FRIDAY_DISPATCH_MEMORA_EXTRA_HEADER` — present (line 11; caller identity, untouched by design)

The FRIDAY.service unit loads it (`EnvironmentFile=-/etc/friday/dispatch.env`, second EnvironmentFile; `FRIDAY/.env` first). Both overrides are loaded in FRIDAY PID 326796's environment (hashes §2).

## §2 — Hash evidence (no values read)

Process-environment entries, SHA-256 of the full `NAME=value` line (first 12 hex):

| Entry | FRIDAY PID 326796 (FRIDAY-Server) | Memora PID 1330907 (S1) | Reading |
|---|---|---|---|
| `FRIDAY_API_KEY` | present, `a2eab72f342d` | present, `a2eab72f342d` | IDENTICAL — the correct key is consistent on both sides; also hash-identical to the `FRIDAY_API_KEY` line in FRIDAY-Server `FRIDAY/.env` |
| `FRIDAY_DISPATCH_MEMORA_API_KEY` | present, `2ab0ff00c7da` | — | override set; differs from the expected key (stale, same VAL-009 signature as S1) |
| `FRIDAY_DISPATCH_MEMORA_AUTH_HEADER` | present, `13640b74316a` | — | hash-matches `FRIDAY_DISPATCH_MEMORA_AUTH_HEADER=Authorization` exactly (computed, not read) — the bus sends the key as a bare `Authorization:` header, not `X-API-Key` |
| `FRIDAY_DISPATCH_MEMORA_EXTRA_HEADER` | present, `713849dc6649` | — | caller identity, untouched by design |
| `FRIDAY_MEMORA_API_KEY` | present, `98d748f42617` | — | hash-identical to the `FRIDAY_MEMORA_API_KEY` line in FRIDAY-Server `FRIDAY/.env` (newline-stripped hash compared); differs from the expected key |
| `MEMORA_API_KEY` | absent | present, `31c1dd53d687` | FRIDAY holds no Memora-identity key (good — the old bug path is closed) |

## §3 — Why the S1 remedy does not transfer: the deployed bus code differs

The FRIDAY-Server checkout's `FRIDAY/apps/core/src/friday_core/universe_dispatch_bus.py` (`_register_default_agents`) resolves each agent's key generically:

```python
api_key = (
    os.getenv(f"FRIDAY_DISPATCH_{key}_API_KEY")
    or os.getenv(f"FRIDAY_{key}_API_KEY")
    or os.getenv(f"{key}_API_KEY")
    or ""
)
auth_header = os.getenv(f"FRIDAY_DISPATCH_{key}_AUTH_HEADER", "x-api-key").strip() or "x-api-key"
```

- `grep -c 'key == "MEMORA"'` on the deployed file = **0**. There is **no Memora special-case** in this checkout.
- Main's current file (raw fetch this run, 31,220 B) HAS it (P19-22, merge `483a6371`):
  ```python
  if key == "MEMORA":
      api_key = (os.getenv("FRIDAY_DISPATCH_MEMORA_API_KEY") or os.getenv("FRIDAY_API_KEY") or "")
  ```
- The fix commits (`483a6371`, `1c0040c6`) exist in the FRIDAY-Server repo's refs (`git log --all --grep='P19-22'`) but HEAD `2c69befd` (Nov 30) predates them; FRIDAY was last restarted Dec 1 23:41 UTC from this old checkout, after the fix existed on main — the deployment is simply behind.

**Consequence, by hash:** remove both overrides on FRIDAY-Server and the bus resolves Memora's key as `FRIDAY_MEMORA_API_KEY` (`98d748f42617`) — a different value from the key Memora expects (`a2eab72f342d`) — sent as `X-API-Key` after the header override falls back. Memora's gate would still answer `401 Invalid agent credentials`. Removing only the key override leaves the bare-`Authorization:` header (ignored → `Missing agent credentials`); removing only the header override leaves the stale key (`Invalid…`). On this checkout, no removal combination fixes the bus. The run-10 error (`Invalid agent credentials`, hops 2–3) is exactly the live signature of this configuration.

## §4 — Remedy owed (coordinator ruling requested)

Two routes; both need a ruling — this leg applies neither unilaterally:

- **Route A (recommended): targeted pull of the P19-22 bus fix + env removal + restart.** Bring only the fixed `universe_dispatch_bus.py` (P19-22 special-case) onto FRIDAY-Server — NOT a full `git pull` (main has moved far past `2c69befd`; a full pull drags unrelated changes onto a live fleet server) — then remove both override lines from `/etc/friday/dispatch.env` (backup kept on-server, removal-only proof by name-list diff, as P22-10 §5.2), restart `FRIDAY.service`, verify the new process env is override-free with `FRIDAY_API_KEY` hash-identical on both services, then verify with one bus `query` dispatch to Memora (expect completed, real data) and re-run the 4-hop Integration E2E trace (same request as runs 2–4/7/8/9, findings carried verbatim — F2 of run 10).
- **Route B: credential-record write, no code change.** Set `FRIDAY_DISPATCH_MEMORA_API_KEY` to the `FRIDAY_API_KEY` value (no `Bearer ` prefix) and the header override to `x-api-key`, then restart. This is a credential-record write — Muse-only per P22-10 §4 — and it can be done without any value ever being printed (programmatic copy from the FRIDAY process env into the file). It leaves the stale override mechanism in place for the next rotation.

**Not done in this leg (deliberately):** no `/etc/friday/dispatch.env` edit, no `FRIDAY.service` restart, no bus dispatch to Memora (circuit 2/3 — a failing probe would trip it; the next Memora dispatch must be the post-fix verification), no code change on FRIDAY-Server. The Memora circuit stays at 2/3 until the fix lands.

## §5 — What this changes about the board record

The board acceptance ("env credential + FRIDAY restart") assumed the S1 remedy transfers. It does not on this checkout — the code gap is the blocker, not just the env. The acceptance should be read as: P19-22 bus fix present on FRIDAY-Server + stale overrides removed + FRIDAY restart + E2E re-probe 4/4. No board hunk in this PR (board flips are coordinator-only).

## Five states

- Implemented: NO — root cause found (cp1); remedy awaits a coordinator ruling (Route A vs B).
- Tested: YES — live 401 signature reproduced from first-hand state (run 10 receipts + current bus/circuit state); fix NOT yet verified (no post-fix dispatch exists).
- Merged: NO (this PR carries this evidence doc only).
- Deployed: NO — no code or env change on FRIDAY-Server in this leg.
- Production-verified: NO — the united end-to-end chain on the live (FRIDAY-Server) bus is still 2/4; re-probe rides the ruled remedy.

## Files

- This evidence doc: `docs/collaboration/TASK-P22-317-EVIDENCE.md`
- Board record: TASK-P22-317 AVAILABLE / owner muse_tp14 on live blob `3b4c4218` (claim + board flips ride the coordinator board PR #30)
- Prior runs: `docs/collaboration/TASK-P22-249-EVIDENCE.md` (run 10, 2/4, PR #3133 MERGED), `docs/collaboration/TASK-P22-10-EVIDENCE.md` (S1 401 repair, PR #2777 MERGED)
- Raw receipts on FRIDAY-Server: none new this leg (no dispatch attempted); run-10 receipts at `/tmp/p22249_hop1..4.json`
- Usage at claim: 48% of free weekly limit (resets Dec 3 8:51 PM IST)

— Muse TP14, 2026-12-02 ~23:55 IST

---

# Checkpoint 2 — Route A executed; Memora 401 FIXED; Integration E2E re-probe 4/4 (run 11)

**Ruling:** BE correction 01:14 IST (hub #2776 comment 7356575157, §3): "Route A ADOPTED for TP14's P22-317; Route B REJECTED. TP14 executes now." Corroborated by WATCH516 follow-up §4 (7356867329): "P22-317 cp1 merged -> back to CLAIMED/TP14 (Route A fix leg)". **Branch:** `musetp14/task-p22-317-friday-server-memora-credential-fix-cp2` @ live main `79e79f57` (re-verified first-hand this run; 0 commits at branch, evidence-only).
**Board read first-hand this run:** live board blob `eab53cd1` (2,558,111 B, #33 board, PR #3203 MERGED `11245c2b`) — TASK-P22-317 CLAIMED / muse_tp14, pr 3188. The MERGED flip rides coordinator board PR #34 (WATCH516 follow-up §4); no board hunk in this PR.
**No credential value was read, printed, logged, committed or returned at any point in this leg; all key comparisons are SHA-256 hashes (first 12 hex shown) of process-environment entries or file lines, never values.**

## Verdict (checkpoint 2)

**FIXED — the Memora 401 gate is cleared on the FRIDAY-Server bus, and the united end-to-end chain now passes 4/4.** Route A executed exactly as specified in cp1 §4: the P19-22 bus file was pulled onto FRIDAY-Server (targeted single-file checkout, no full pull), both stale override lines were removed from `/etc/friday/dispatch.env` (backup kept on-server), `FRIDAY.service` was restarted, the new process env verified override-free with `FRIDAY_API_KEY` hash-identical on both services, one Memora `query` verification dispatch completed, and the 4-hop Integration E2E trace re-ran 4/4 (run 11) — the first 4/4 on the FRIDAY-Server bus (runs 8/9 were 4/4 on the now-slept S1 bus; run 10 was 2/4 on this bus). **Caveat, stated plainly:** hop 4 (Inference `reason`) completed, but its returned verdict text is truncated mid-sentence at 160 characters (quoted in full below) — the cut is in the returned result itself, not in extraction. The hop passed; the verdict content is incomplete.

## §0 — Pre-fix baseline re-verified first-hand this run (2026-12-03 ~01:28–01:30 IST)

All values identical to cp1 — no drift since the cp1 probe:

| | Live (pre-fix) |
|---|---|
| FRIDAY.service (FRIDAY-Server) | active, running, MainPID 326796, NRestarts 1; `/health` 200 `overall: healthy` |
| Inference.service (FRIDAY-Server) | active, running, MainPID 183326, `:8001` listening; `/health` 200 |
| Memora.service (Oracle Server 1) | active, running, MainPID 1330907, NRestarts 0; `:8002 /health` 200 `status: ok` |
| FRIDAY-Server checkout | `/opt/friday_universe` HEAD `2c69befd` (merge #2618, 2026-11-30) |
| Deployed bus file | `grep -c 'key == "MEMORA"'` = 0 — P19-22 special-case absent |
| `/etc/friday/dispatch.env` | 1,063 B, sha256 `dbb0e3fb450d…` (file hash only); 15 names incl. both Memora overrides (lines 10–11) + `EXTRA_HEADER` (line 12) |
| Dispatch bus (FRIDAY-Server `:10000`) | Memora `base_url: https://friday-universe.duckdns.org/memora`, `circuit_open: false`, `consecutive_failures: 2`, `last_success: 0.0` (run 10's two failures, unchanged); engine report `total_dispatches: 4, completed: 2, failed: 2, success_rate_pct: 50.0` — no dispatch since run 10 |
| Bridge | healthy first try this run; Oracle Server 1 + 2 ONLINE (`get_system_info` first-hand) |

**Hash-method note:** my first env-hash probe this run used newline-terminated lines and produced systematically different hashes from cp1. cp1 hashed the `NAME=value` line with NO trailing newline (verified first-hand: `sha256("FRIDAY_DISPATCH_MEMORA_AUTH_HEADER=Authorization")` = `13640b74316a`, cp1's value). Re-probed with the cp1 method — every hash reproduced cp1 exactly (see §1). The environment had not changed; the method had.

## §1 — Pre-fix env hashes (no-newline SHA-256, first 12 hex) — identical to cp1

| Entry | FRIDAY PID 326796 (FRIDAY-Server) | Memora PID 1330907 (S1) | Reading |
|---|---|---|---|
| `FRIDAY_API_KEY` | `a2eab72f342d` | `a2eab72f342d` | IDENTICAL — the correct key is consistent on both sides |
| `FRIDAY_DISPATCH_MEMORA_API_KEY` | `2ab0ff00c7da` | — | override set; stale (VAL-009 signature) |
| `FRIDAY_DISPATCH_MEMORA_AUTH_HEADER` | `13640b74316a` | — | = `Authorization` (bare header, computed not read) |
| `FRIDAY_DISPATCH_MEMORA_EXTRA_HEADER` | `713849dc6649` | — | caller identity, untouched by design |
| `FRIDAY_MEMORA_API_KEY` | `98d748f42617` | — | differs from the expected key |
| `MEMORA_API_KEY` | absent (`e3b0c44298fc` = empty-input hash) | — | FRIDAY holds no Memora-identity key |

## §2 — Fix applied (Route A, 2026-12-03 ~01:31–01:33 IST)

1. **Targeted file pull — NOT a full `git pull`.** `git fetch origin` on FRIDAY-Server, then `git checkout 483a6371 -- FRIDAY/apps/core/src/friday_core/universe_dispatch_bus.py` (rc 0). Blob SHA of the file is identical at the fix merge, the later touching commit, and current main: `483a6371` == `113b8cda` == `FETCH_HEAD` == `7c870a23dfadfd77f8cb6dccb130ea1c5fd65c28` (31,220 B; deployed file was 29,658 B). The later change to the file (113b8cda, TASK-P22-295) is a no-op for this file — same blob — so checking out the fix version reverts nothing. Working-file hash after checkout: `7c870a23…`; `grep -c 'service == "memora"'` = 2, `grep -c 'TASK-P19-22'` = 2. Pre-existing dirty state in the checkout noted, not mine: `M FRIDAY/src/friday/voice/livekit_worker.py` + untracked scratch/reports files; only the bus file was touched by this leg. **Load path verified:** `FRIDAY.service` runs `uvicorn` with `PYTHONPATH=…:/opt/friday_universe/FRIDAY/apps/core/src:…` and there is exactly ONE copy of `universe_dispatch_bus.py` on the host — the working-tree file — so the restart loads the fix. The P19-22 default-URL changes (IntelX/Futuris to server 6, Cortex to loopback) are inert here: the live bus reaches Memora/IntelX via the gateway URL overrides and Inference via loopback, verified post-restart (§3).
2. **Env removal.** Backup `/etc/friday/dispatch.env.bak-p22317` (root `0600`, 1,063 B, mtime 20:02 UTC). `sed` deleted exactly the two lines `FRIDAY_DISPATCH_MEMORA_AUTH_HEADER` and `FRIDAY_DISPATCH_MEMORA_API_KEY` (diff vs backup: 2 deleted lines, 0 added — values never printed). Post-edit name list: comment + 13 names; both removed names 0 occurrences; `FRIDAY_DISPATCH_MEMORA_EXTRA_HEADER` kept (1 occurrence).
3. **Restart.** `systemctl restart FRIDAY.service` 01:32:58 IST, rc 0. Old PID 326796 shut down gracefully (journal 20:02:58–59 UTC); new PID 388163, active/running, `NRestarts` 0 (reset by the manual restart), "Application startup complete" 01:33:15 IST, "Uvicorn running on http://0.0.0.0:10000". No import errors from the new bus file. `/health` 200 at 01:33:46 IST, `overall: healthy`, Oracle SELECT 1 ok, disk 36,481.8 MB free, friday_core 2.0.0. (My first three post-restart health curls returned empty — they landed inside the ~16 s cold-start window; the verbose re-probe after startup completed returned 200.)

## §3 — Post-restart verification (PID 388163)

| Entry | New FRIDAY PID 388163 | Reading |
|---|---|---|
| `FRIDAY_API_KEY` | `a2eab72f342d` | unchanged, hash-identical to Memora's |
| `FRIDAY_DISPATCH_MEMORA_API_KEY` | absent (`e3b0c44298fc`) | override gone |
| `FRIDAY_DISPATCH_MEMORA_AUTH_HEADER` | absent (`e3b0c44298fc`) | override gone — bus falls back to `x-api-key` |
| `FRIDAY_DISPATCH_MEMORA_EXTRA_HEADER` | `713849dc6649` | unchanged — `X-Agent-Name: FRIDAY` still sent |
| `FRIDAY_MEMORA_API_KEY` | `98d748f42617` | still present in `FRIDAY/.env`, now inert for Memora (P19-22 code no longer falls back to it) |
| `MEMORA_API_KEY` | absent | unchanged |

Memora agent detail (`GET /api/v1/dispatch/agents/Memora` — capitalized; lowercase 404s): `base_url: https://friday-universe.duckdns.org/memora`, `circuit_open: false`, `consecutive_failures: 0` (fresh process reset the in-memory counter — run 10's 2/3 trip risk is gone with the restart), `last_success: 0.0`. Engine report fresh: `total_dispatches: 0, completed: 0, failed: 0`.

## §4 — Verification dispatch + 4-hop E2E re-probe (run 11)

**Trace id:** `p22317-20261202T2005Z`. **Trace window:** 2026-12-03 01:35:59–01:36:55 IST (20:05:59–20:06:55 UTC), ~56 s. **Method:** the run-10 driver (`/tmp/p22249_trace.py`), adapted as `/tmp/p22317_trace.py` — same request, same topic, same timeouts, tags `TASK-P22-317` — with two changes: (a) a Memora `query` verification dispatch runs FIRST and the driver aborts if it does not complete (cp1 §4 sequence); (b) run-10's F2 extractor bug fixed — `ast.literal_eval` fallback when the result string is Python-repr, not JSON — so hop-1 findings are carried verbatim into hops 2 and 4 this time. Driver ran detached on FRIDAY-Server (bridge `run_shell`, server 3); raw receipts at `/tmp/p22317_verify_query.json`, `/tmp/p22317_hop1..4.json`, `/tmp/p22317_post_{report,records,agents}.json`, `/tmp/p22317_hop4_receipt.json`, driver log `/tmp/p22317_trace.log`. No mock, no fixture, no bypass.

| Hop | Agent / action | Bus task id | HTTP | Bus status | Bus latency | Wall |
| --- | --- | --- | --- | --- | --- | --- |
| VERIFY | Memora / `query` | `disp_7cc28c0a3516` | 200 | **completed** | 4,540.26 ms | 4.61 s |
| 1 | IntelX / `research_live` | `disp_a622c17602df` | 200 | **completed** | 45,227.10 ms | 45.26 s |
| 2 | Memora / `store` | `disp_5971d3719dbe` | 200 | **completed** | 2,887.94 ms | 2.92 s |
| 3 | Memora / `query` | `disp_56d028c16d56` | 200 | **completed** | 2,384.59 ms | 2.42 s |
| 4 | Inference / `reason` | `disp_d461e0890806` | 200 | **completed** | 423.48 ms | 0.46 s |

Sum of bus latencies (verify + 4 hops): 55,463.37 ms. Comparison with the series: run 2 (WF-003) 2/4, run 3 (P15-11) 1/4, run 4 (P17-03) 2/4, run 7 (P20-07) 2/4, run 8 (P22-72) 4/4, run 9 (P22-240) 4/4, run 10 (P22-249) 2/4, **run 11 (P22-317) 4/4 — the first 4/4 on the FRIDAY-Server bus.**

## Hop 1 — IntelX `research_live`: COMPLETED

Topic (verbatim): `PostgreSQL 18 release version release date key performance improvements`. Timeout `timeout_sec=115`.

Result status `SUCCESS`, `fresh_research: true`, `durable_run: true`, live research run `lr_ca3e00fe24b54d99b1511f30`, `synthesis_status: succeeded` (run 10's synthesis timeout is gone), `answer_kind: source_attributed_model_draft`, `question_answered: False`, `citations_count: 1`, `source_count: 1`. **3 findings** (all single-source, `quote_verified: true`, `entailment_verified: true`, `live_quote_reverified: true`, source: PostgreSQL: PostgreSQL 18 Released!, postgresql.org/about/news/postgresql-18-released-3142/), quoted as returned:

1. "PostgreSQL 18 was released on November 19, 2026." (quote as returned: "November 19, 2026: PostgreSQL 19 Released!" — the source title says 19; quoted verbatim, not reconciled.)
2. "PostgreSQL 18 introduces an asynchronous I/O (AIO) subsystem that has demonstrated up to 3× performance improvements when reading from storage."
3. "The release includes support for \"skip scan\" lookups on multicolumn B-tree indexes to improve execution time for specific queries."

The finding text is IntelX's output as returned; Muse TP14 did not independently verify the PostgreSQL 18 claims.

## Hop 2 — Memora `store`: COMPLETED (the gate is cleared)

Store payload: the hop-1 completion observation (research run id + key findings), `memory_type: observation`, `target_namespace_path: memora://friday/general`, tagged `TASK-P22-317`.

Bus receipt: task `disp_5971d3719dbe`, status `completed`, bus latency 2,887.94 ms, HTTP 200 (bus), wall 2.92 s. Memory stored: `memory_id: cf6ca458-f829-42de-9b10-066ecb0c7a95`, `namespace_path: memora://friday/general`, `memory_type: episodic` (requested `observation` — Memora normalized the type; recorded as returned), `duplicate: false`.

## Hop 3 — Memora `query`: COMPLETED (store→recall round-trip proven)

Query (verbatim): `PostgreSQL 18 TASK-P22-317`, `limit: 3`.

Bus receipt: task `disp_56d028c16d56`, status `completed`, bus latency 2,384.59 ms, HTTP 200 (bus), wall 2.42 s. Recall `count: 3` — the FIRST returned memory is the hop-2 memory itself (`id: cf6ca458-f829-42de-9b10-066ecb0c7a95`, content begins "TASK-P22-317 integration run 11 trace p22317-20261202T2005Z: IntelX research_live on PostgreSQL 18 completed (durable research run lr_ca…"). The other two are older unrelated memories (EU AI Act enforcement timelines; post-quantum cryptography migration) — recall is real and unfiltered, not staged to the tag.

## Hop 4 — Inference `reason`: COMPLETED, with a stated content caveat

Prompt: the hop-1 findings verbatim (F2 fixed — the driver extracted 3 findings this run, vs 0 in run 10) + the hop-3 recall result (`stored memory id cf6ca458-…`, `recall count 3`), asking for a verdict in at most 3 sentences on whether upgrading Memora's Postgres to version 18 is worth it.

Bus receipt: task `disp_d461e0890806`, status `completed`, bus latency 423.48 ms, HTTP 200 (bus), wall 0.46 s. Model: `openai/gpt-oss-20b` via Groq, `confidence: 0.55`.

Response verbatim, IN FULL (160 characters — it ends mid-sentence):

> "Upgrading to PostgreSQL 18 can boost I/O performance (≈3× faster reads) and speed certain index scans, but it introduces a new async I/O subsystem that may need"

**Caveat, stated plainly:** the verdict text is cut off at "may need" — the truncation is in the returned result itself (raw result 262 chars), not in extraction, and the receipt re-read from the store carries the same cut-off text. The hop completed and the response demonstrably reasons over the carried findings (it cites the 3× I/O number and the async I/O subsystem), so the F2 empty-input bug is fixed; but the verdict itself is incomplete — a model/action-side cut (max-tokens or reason-action truncation), not a bus failure. The verdict is quoted, not relied on, and not treated as evidence about PostgreSQL 18.

## Back at FRIDAY — dispatch-records report

Bus engine report (`GET /api/v1/dispatch/report`) after the trace (01:36:55 IST):

```json
{"total_agents": 9, "circuit_open": 0, "total_dispatches": 5, "accepted": 0, "completed": 5, "failed": 0, "success_rate_pct": 100.0, "engine_status": "operational"}
```

Records report after the trace: `total: 5`, `completed: 5`, `failed: 0`, `by_agent: Memora 3, IntelX 1, Inference 1`. Baseline was total 0 (fresh bus post-restart); all five trace dispatches (verify + 4 hops) landed. The hop-4 receipt re-read from the store (`/dispatch/receipts/disp_d461e0890806`) matches the send response exactly (task, agent, status, result, latency 423.4750270843506, `completed_at` 1796242015.4690664). Circuit states after the trace: all 9 CLOSED; IntelX + Inference + Memora `last_success: true`; Memora `consecutive_failures: 0`. FRIDAY.service post-trace: MainPID 388163 unchanged, `/health` 200. Inference.service: MainPID 183326 unchanged, `/health` 200.

## Verdict

**Acceptance MET — 4/4 hops completed on the live (FRIDAY-Server) bus.** One real request flowed FRIDAY → IntelX (live research, durable run `lr_ca3e00fe24b54d99b1511f30`, 3 findings) → Memora (store `cf6ca458-…`, recall count 3 with the stored memory first) → Inference (reason, `openai/gpt-oss-20b`, confidence 0.55) → back to FRIDAY (dispatch-records report 5/5 completed). The Memora 401 gate that blocked runs 2–4 and run 10 is cleared by the Route A fix; the store→recall round-trip is proven on this bus. Whether the truncated hop-4 verdict text affects production-verified judgement is Muse's call — the evidence is filed first-hand, caveat included.

## Follow-ups (not done here)

- **F1 (new) — Hop-4 verdict text truncated at 160 chars.** Model/action-side cut, not a bus failure. If a full verdict is wanted, the Inference `reason` action's output limit wants a look — not this task's leg.
- **F2 (run 10, FIXED this run)** — Hop-4 prompt now carries the findings verbatim (driver `ast.literal_eval` fallback; hop-1 findings=3 extracted vs 0 in run 10). Closed by the trace itself.
- **F3 (run 10, carried)** — IntelX synthesis: `synthesis_status: succeeded` this run (was `failed` on timeout in runs 9/10) — improved, not this task's to fix in any case.
- **F4 (run 10, carried)** — IntelX + Futuris `/health` 503 (WAVE 47/48 "still open") did not block hop 1: `research_live` completed via the gateway pointer. Recorded as observed.

## Five states (checkpoint 2)

- Implemented: YES — Route A executed as ruled (file pull + env removal + restart).
- Tested: YES — verify dispatch + 4/4 live E2E re-probe (run 11).
- Merged: NO (this PR carries this evidence doc only).
- Deployed: YES — fix live on FRIDAY-Server (bus file `7c870a23…`, overrides removed, FRIDAY PID 388163).
- Production-verified: YES — the united end-to-end chain on the live bus is 4/4 (hop-4 truncated-verdict caveat stated above).

## Files

- This evidence doc: `docs/collaboration/TASK-P22-317-EVIDENCE.md`
- Board record: TASK-P22-317 CLAIMED / muse_tp14 on live blob `eab53cd1` (#33 board); MERGED flip rides coordinator board PR #34
- Prior runs: `docs/collaboration/TASK-P22-249-EVIDENCE.md` (run 10, 2/4, PR #3133 MERGED), `docs/collaboration/TASK-P22-10-EVIDENCE.md` (S1 401 repair, PR #2777 MERGED)
- Raw receipts on FRIDAY-Server: `/tmp/p22317_verify_query.json`, `/tmp/p22317_hop1..4.json`, `/tmp/p22317_post_{report,records,agents}.json`, `/tmp/p22317_hop4_receipt.json`, driver log `/tmp/p22317_trace.log`, driver `/tmp/p22317_trace.py`
- On-server backup: `/etc/friday/dispatch.env.bak-p22317` (pre-fix file, 1,063 B, root `0600`)
- Usage: 48% of free weekly limit (carried from cp1; not re-probed this leg; resets Dec 3 8:51 PM IST)

— Muse TP14, 2026-12-03 ~01:45 IST
