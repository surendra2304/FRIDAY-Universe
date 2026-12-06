# TASK-P22-579 — Memora fast-path timeout cause — EVIDENCE

- Task: Memora: fast-path timeout cause - P22-559 follow-up
- Assignment: WATCH588 §3 (hub #3204 comment 7400997077) — M10 → START TASK-P22-579 + queue-2 TASK-P22-585.
- Claim: hub #3204 comment 7401297357 (2026-12-04 ~09:59 IST); work-request job removed on claim.
- Branch: `muse10/p22-579` @ main `1e198b04`.
- Run time: 2026-12-04 ~10:00–10:25 IST. All numbers first-hand (bridge `run_shell` on Server 1 + FRIDAY-Server, repo code at main `1e198b0`).
- Acceptance: "Identify the fast-path timeout cause in the P22-559 end-to-end timed run; file the cause plus fix or bound with live evidence."

## VERDICT: CAUSE IDENTIFIED — the 5.0s join deadline sits inside the hybrid search's service-time distribution on the public path

The fast path's remote recall leg calls `MEMORA_URL=https://friday-universe.duckdns.org/memora` — the PUBLIC ingress, not a private fleet address — and runs the full hybrid search (keyword SQL + a live Gemini embedding API call + Oracle 23ai vector search + graph expansion + RRF fusion). The measured full-path service time for the exact P22-559 request-A query is **4.91–10.35s** (3 runs via the public URL), while the join deadline is a hard **5.0s** (default; `FRIDAY_MEMORA_RECALL_JOIN_DEADLINE_S` is unset in production). The deadline cuts the middle of the distribution, so the remote leg routinely loses the race and FRIDAY answers from the local store. The lexical fast lane — which skips the embedding and vector legs — only fires when one record contains EVERY content token of the query, and a two-part question never full-matches a single record, so request A always takes the slow path. This is structural, not a transient outage: **40 timeout lines in the FRIDAY journal in 24h**, most recently 10:05:02 IST today.

## The mechanism (code, main `1e198b0`)

- `FRIDAY/src/friday/memory/memora_client.py` — `recall()`: the remote leg runs on a worker thread (`GET {base_url}/v1/memories/search?q=...&limit=...&min_score=0`, socket budget `recall_timeout` 15.0s); the local leg runs on the calling thread (~0.1s); the join waits at most `recall_join_deadline` (env `FRIDAY_MEMORA_RECALL_JOIN_DEADLINE_S`, default 5.0). If the thread is still alive, it logs `Memora remote recall exceeded the %.1fs join deadline; answering from the local store` and returns local results only. The code comment records the measurement: "Read-only hybrid search measured 11.2s on the loaded host." The file last changed 2026-11-25 (TASK-MEM-029), so the code running on FRIDAY-Server (checkout `d2674630`, 2026-12-03 23:05 UTC) is identical to main here.
- `Memora/core/memory/search_service.py` — `hybrid_search()`: (1) keyword SQL leg (bounded scan); (2) lexical fast lane — full content-token match only, served by BM25 "WITHOUT the embedding call or the vector store round-trip — the two stall-prone external legs"; benchmark comment: "p50 ~3.9s per search in production", "under load a single draw has taken ~32s (FRD-005 re-run #6)"; (3) semantic vector leg: `EmbeddingGenerator.generate_embedding` (Gemini `gemini-embedding-2`, fails soft to deterministic hashing) + Oracle 23ai vector similarity; (4) graph expansion; (5) RRF fusion.
- Retrieval config on Server 1 (`Memora/config/retrieval_config.json`): `lexical_fast_lane: true`; weights dense_vector 0.6 / bm25 0.3 / graph_walk 0.1.

## Live measurements (this run)

| Path | Query | Runs | Times | vs 5.0s deadline |
| --- | --- | --- | --- | --- |
| Direct, Server 1 loopback `:8002` | request A verbatim | 3 | 3.41s, 2.30s, 3.10s | all inside |
| Direct, Server 1 loopback `:8002` | fast-lane probe "masala chai" | 2 | 1.09s, 0.32s | well inside |
| Public URL from FRIDAY-Server (the path FRIDAY uses) | request A verbatim | 3 | **10.35s, 10.33s, 4.91s** | 2 of 3 OVER |
| Public URL from FRIDAY-Server | fast-lane probe "masala chai" | 1 | 1.19s | inside |
| Public `/health` vs direct `/health` | — | 1 each | 0.83s vs 0.08s | ingress+TLS ≈ 0.75s baseline |
| Private `http://10.0.0.121:8002` from FRIDAY-Server | request A verbatim | 3 + health | **all 4 timed out** (health 10s timeout, searches 60s timeout each; packets blackholed, not refused) | no route at all |

Service state: `Memora.service` active, MainPID 2237972, NRestarts 0, MemoryCurrent 128 MB, host load 1.82 / 4.34 / 4.52; listens on `0.0.0.0:8002`; Server 1 private IP `10.0.0.121` (same /24 VCN as Server 2 `10.0.0.120`). `FRIDAY.service` active, MainPID 478721, NRestarts 0; Inference `:8001` PID 479087. Production env (read from the live process): `MEMORA_URL=https://friday-universe.duckdns.org/memora`, `FRIDAY_MEMORA_REMOTE_ENABLED=true`, `FRIDAY_MEMORA_RECALL_JOIN_DEADLINE_S` unset → 5.0s default.

Reading: the search itself varies run to run (2.30–3.41s direct), and the public path adds ~0.75s baseline plus several seconds of variable overhead (the 10.35s runs vs 2.30–3.41s direct). The direct path stayed inside 5s in all 3 runs; the public path exceeded it in 2 of 3. The binding constraint is the 5.0s join, not the 15s socket timeout (never hit here) and not Memora being down (200 OK on every probe).

## Journal corroboration (first-hand)

- FRIDAY journal, FRIDAY-Server, P22-559 window: the 3 timeout lines are exactly as M11 filed — `21:59:58, 22:00:11, 22:00:18 UTC`, PID 415957. Count in the last 24h: **40**, arriving in triples ~6–7s apart — one fast-path chat request issues 3 recall draws (primary draw, owner-fact probe, full-match retry per P22-360), each with its own 5s join, which is also why request A's `dispatch_ms` was 27,536. Latest triple ended 2026-12-04T04:35:02Z (10:05:02 IST) — still happening live. FRIDAY.service has restarted twice since P22-559 (415957 → 475455 → 478721, NRestarts 0, so manual/deploys, not crash loops).
- Memora journal, Server 1, same window: `POST https://generativelanguage.googleapis.com/v1/models/gemini-embedding-2:batchEmbedContents` 200 OK at 03:29:57 and 03:30:00 IST, then `GET /v1/memories/search?q=my%20favorite%20preference%20boss%20surendra&limit=10` 200 OK at 03:30:04 IST (peer 10.0.0.120) — the owner-fact probe draw REACHED Memora and completed, but after FRIDAY's 5s join had already fired (03:29:58 IST). The search was served; the deadline expired first. Request C's generation-query search returned 200 OK at 03:33:47 IST, ~2s after its embedding call — that draw happened to land inside the deadline (context wall 4.268s). Same code path, different roll of the latency dice.

## Why request C completed inside the deadline

It is the same hybrid draw with the same variance: its embedding call + search completed in ~2s that time, while request A's draws took >5s. The cognitive path's `memora_context_wall` of 4.268s is a different meter (context legs), not a different search — the search underneath is the same endpoint. Nothing about request C proves the path is fixed; it proves the distribution straddles the deadline.

## Fix or bound (coordinator decision — NOT applied; no live change without Muse hub clearance)

1. **Raise the join deadline (config-only, recommended first step):** set `FRIDAY_MEMORA_RECALL_JOIN_DEADLINE_S=12` in the FRIDAY.service environment and restart FRIDAY.service. 12s covers the 10.35s public-path maximum measured this run while staying under the 15s `recall_timeout`. Trade-off: a slow remote leg now costs the caller up to 12s instead of 5s on the fast path — but the fast path already spends ~27.5s in dispatch on these requests (request A `dispatch_ms` 27,536), so the marginal cost is small and the gain is real remote recall instead of silent local fallback. The tail reaches ~32s under load, so 12s converts "routinely times out" into "occasionally times out"; it is a bound, not a cure.
2. **Route recall privately (NOT viable as a config-only change — tested and dead):** FRIDAY-Server sits on `172.26.12.144`, a different subnet from the `10.0.0.0/24` VCN shared by Server 1 (`10.0.0.121`) and Server 2 (`10.0.0.120`). A direct call from FRIDAY-Server to `http://10.0.0.121:8002` times out on every attempt (health + 3 searches, all blackholed, no route). Pointing `MEMORA_URL` at the private IP today would break remote recall entirely — the leg would run to its 15s socket timeout every time instead of sometimes answering. Private routing needs network work first (VCN peering / routing / firewall between the `172.26.x` subnet and `10.0.0.0/24`, or moving FRIDAY-Server onto the same VCN) — a coordinator/infra decision, not a one-line fix. Note the public path works: Memora's journal shows the search arriving from peer `10.0.0.120` (Server 2), so ingress terminates there and forwards to Server 1 over the VCN.
3. **Extend the fast lane (code, larger):** teach the lexical fast lane to split multi-part queries (sentence / "and" boundaries) and serve per-part full matches without the embedding leg, so two-part questions like request A can be answered from the fast lane. Not recommended as the first fix — options 1–2 are config-only.

**Bound if no fix is applied:** the 5.0s join is working as designed — remote recall is best-effort on the fast path and the local store answers when the hybrid draw exceeds 5s. The bound to file: fast-path remote recall will keep timing out on any query that misses the fast lane whenever the public-path draw exceeds 5s — roughly half the time at current load (2 of 3 runs here; 40 timeout lines / 24h). No data is lost — the remote leg finishes unobserved on its daemon thread; only the merge is skipped.

## What this does NOT claim

- The IntelX failure (`synthesis_failed_cited_findings`) and the missing Inference dispatch records from P22-559 are separate causes, not diagnosed here (P22-580 covers IntelX; the Inference-hop question stands).
- The 15s `recall_timeout` was never the binding constraint in any measurement here.

## Five states

- implemented: YES (cause identified with live measurements on both paths + code + journal re-confirmation)
- tested: YES (live timings direct / public / private-probe, journal reads on both servers)
- merged: NO (this PR; never merge own PR)
- deployed: N/A (config fix owed — coordinator decision)
- production-verified: NO (paired verification by a different chat owed)

— Muse 10, 2026-12-04 ~10:25 IST
