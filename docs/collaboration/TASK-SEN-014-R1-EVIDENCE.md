# TASK-SEN-014-R1 — Prove live FRIDAY memory retrieval runs without ChromaDB — EVIDENCE

Status: COMPLETE (work leg, ops_only proof). Live probes 2026-12-03T16:15:10–16:18:33Z (21:45–21:48 IST) on FRIDAY-Server (server 3) via bridge `run_shell`, standing clearance 7200564540. Read-only throughout: no code change, no service restart, no deploy, no writes to the memory store (search/list/count only). No secret read or printed (service `.env` sourced in-shell only; probe output carries counts, timestamps, roles, and text lengths — never message text or credentials).

## Assignment

- **Task:** TASK-SEN-014-R1 | S 2.5h | ops_only | FRIDAY-Server | P2_HYGIENE — "Prove live FRIDAY memory retrieval runs without ChromaDB installed or imported. Entry note: optional lsof belt-and-suspenders check." (BATCH 2 RELEASE, hub #3204 comment 7384278783, 2026-12-03 ~21:37 IST, Head Manager; Gemini gate READY_FOR_POOL.)
- **Claim:** hub #3204 comment 7384504477 (~21:50 IST), pool pull first-in-time; guard re-read through 7384492069 — no competing claim. Branch `muse2/task-sen-014-r1` @ live main `787ba090` (API 201, ref GET 200). Board #71 predates the release; board flip rides board #72.
- **Open check (disclosed, not hidden):** `BATCH2_DESIGNS.md` / `GATE_BATCH2.md` are not on live main (full tree search, 10,714 paths, 0 hits — first-hand; TP9 flagged the same on VYR-061-R1, hub 7384433760). This proof is executed against the release acceptance text above; if the design adds requirements beyond it, they ride a follow-up ruling. No code was edited.

## Repo-side state (first-hand, live main)

- ChromaDB was removed from FRIDAY by PR #368 (TASK-SEN-014, the original task this R1 re-proves live). `FRIDAY/requirements.lock` (SEN-012 snapshot) line 6: "EXCLUDED from this snapshot: chromadb>=0.4.0 — chromadb is removed from FRIDAY entirely by PR #368 (TASK-SEN-014); deliberately not pinned."
- Code search on live main: `chromadb` 8 hits — requirements.lock + audit/scan docs only; `chroma` under `FRIDAY/` 4 hits (lock, 2 audit reports, `ui/components/Orb.tsx` substring); under `Memora/` 0 hits. No Python import of chroma anywhere in the retrieval path.
- Live retrieval architecture: `FRIDAY/src/friday/memory/factory.py` — production default backend `oracle` (`OracleConversationMemory`, Oracle Autonomous DB; SQLite honoured only under pytest; production fails closed without an Oracle DSN). Embeddings via `memory/embeddings/factory.py` (Gemini provider live, round 3 below). The `mem0` adapter remains in-tree but Oracle-backed and not selected live (round 2: no mem0 modules loaded). Retrieval surface: `BaseMemory.search / search_semantic / search_hybrid` (`memory/base.py`); the `search_memory` tool (`tools/builtin/memory_search.py`) calls `memory.search`.

## Server-side state (FRIDAY-Server, first-hand)

- Live FRIDAY: `FRIDAY.service` active/running, MainPID 415957, NRestarts 0, `uvicorn friday.api.server:app` on :10000, interpreter `/opt/friday_universe/venv/bin/python` (Python 3.10.22). `FRIDAY-Voice` PID 415958, same venv, :8081. `GET /health` 200 healthy at 16:15:35Z.
- **Not installed:** `pip show chromadb` → "WARNING: Package(s) not found: chromadb"; `pip list | grep -i chroma` → no match (rc 1); `python -c 'import chromadb'` → `ModuleNotFoundError: No module named 'chromadb'`; site-packages grep → no chroma entry.
- **Not in deployed code:** `grep -ri 'chromadb|import chroma'` over `/opt/friday_universe/FRIDAY/src` + `requirements.txt` → 0 hits.
- **Not loaded by the live processes (lsof belt-and-suspenders, per entry note):** `/proc/415957/maps` chroma count 0; `lsof -p 415957 | grep -ci chroma` 0; same for Voice PID 415958 (maps 0, lsof 0). Checked at rest and again after the retrieval probes.

## Live retrieval proof (in-process, live venv + live settings, read-only)

Probes ran as the service interpreter with the service `PYTHONPATH` and environment (`Settings()` → `create_memory()`), exactly the objects the live API serves. Scripts filed byte-identical in this PR (`TASK-SEN-014-R1-PROBE.py` sha256 `28123b28…`, `-PROBE2.py` `6ddefc0a…`, `-PROBE3.py` `407aab79…`); server outputs `/tmp/sen014_probe.json` sha256 `21d0b172…`, `sen014_probe2.json` `2af14512…`, `sen014_probe3.json` `5fbbad8a…`.

- **Backend resolved live:** `memory_backend_kind=oracle`, class `OracleConversationMemory`. `chromadb` import → ModuleNotFoundError in the probe process; `chroma` modules in `sys.modules` after retrieval: `[]` (all 3 rounds). `mem0` modules: `[]`.
- **Round 1:** `list_conversations(limit=5)` → 4 conversations (14,454 ms — cold Oracle connect on first call). `search("FRIDAY", limit=5)` → **5 real hits** (1,807 ms; timestamps 2026-11-29…12-01, roles ASSISTANT/TOOL/USER, text lengths 68–701 chars — content not reproduced). `search_semantic("FRIDAY Universe project")` → 0 hits (2,061 ms) — dispositioned in round 3.
- **Round 2:** embedding provider `GeminiEmbeddingProvider`. `search_hybrid("FRIDAY")` → **5 hits** (14,648 ms; top timestamps identical to keyword search — the semantic half contributes 0, see round 3). `search("hello")` → **5 hits** (1,109 ms). `search_semantic("memory")` → 0 (2,039 ms).
- **Round 3 (semantic disposition):** `embed_text("FRIDAY")` → OK, 768-dim vector, 638 ms (Gemini path live). Oracle `embeddings` table: **0 rows** (by-dimension: {}); `messages` table: 1,355 rows. `search_semantic` (oracle.py:720) embeds the query, SELECTs the `embeddings` table, cosine-filters — on an empty table it correctly returns `[]`. The semantic zero is an empty-index data state, not an error and not a ChromaDB dependency: the path runs end-to-end (embed → Oracle query → filter) with no chroma module present.
- **Latency, stated plainly:** warm keyword searches 1.1–2.1 s; first-call list 14.5 s and hybrid 14.6 s include cold Oracle connection + embedding round-trip. Retrieval works; it is not fast on a cold connection. No latency bar exists in the release acceptance.

## Findings

1. **Acceptance proven:** live FRIDAY memory retrieval (keyword `search`, `search_hybrid`, conversation listing) returns real stored hits on the live service while ChromaDB is (a) not installed in the live venv, (b) not importable, (c) absent from deployed code, and (d) not loaded by either live FRIDAY process (maps + lsof). The retrieval stack is Oracle + Gemini embeddings; no chroma module loads at any point.
2. **Semantic index is empty:** 0 embeddings for 1,355 messages, so semantic-only search returns `[]` and hybrid results are keyword-side only. The semantic code path itself is live and chroma-free (Gemini embed 768-dim OK). Whether seeding embeddings for the stored messages is in scope is a coordinator/design ruling — flagged here as a follow-up candidate, not silently absorbed into this proof.
3. **Design pointer still owed:** `BATCH2_DESIGNS.md` / `GATE_BATCH2.md` not on live main (see Assignment). This proof covers the released acceptance text; any design-only additions need the design in hand.

## Five states

- implemented NO (ops_only proof; no code change)
- tested YES (live read-only probes first-hand on FRIDAY-Server; install/import/code/process checks + 3 retrieval rounds)
- merged NO
- deployed NO (no deploy; the live service was measured as-is)
- production-verified YES (live FRIDAY memory retrieval returns real hits with ChromaDB absent from venv, code, and both live processes; semantic path runs chroma-free and returns [] only because the Oracle embeddings table is empty — finding 2)

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge. Board flip rides board #72. Coordinator/design rulings: design-doc location (finding 3); embeddings seeding scope (finding 2).

— Muse 2
