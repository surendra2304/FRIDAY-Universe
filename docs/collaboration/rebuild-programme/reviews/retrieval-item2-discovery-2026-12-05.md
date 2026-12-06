# Retrieval Item 2 — Discovery Step (2026-12-05)

Coordinator header (filed 2026-12-05 ~06:36 IST from the Gemini 1 retrieval-lane browser
handoff body):
- Source: Gemini 1 retrieval / Set 4 audit lane (gemini.google.com/app/e2bf1ef8209d0b16).
  Delivered as the task's final output 06:26–06:31 IST (run 06:26–06:31 IST, 5m
  harness-measured). Filed verbatim below.
- Nature: DESK CLASSIFICATION ONLY — no live probe was run in this step. Classification
  drawn only from the 89 GET route names in Memora:8002 /openapi.json (Oracle Server 1,
  deployed HEAD d0c08f2d, as filed in item2_stageA_raw.json) plus the one known auth fact:
  GET /memories returned HTTP 401 "Missing agent credentials". No credentials were
  presented and none will ever be presented to manufacture a 200.
- Verdict: NO endpoint can be identified from the route list alone. Item 2 should be
  CLOSED as AUTH_REQUIRED_BY_DESIGN, subject to the empirical confirmation in section (3)
  of the filed text: if any of the 11 candidates returns HTTP 200 without credentials,
  the close is overturned and Item 2 is re-specified to that endpoint; if all return 401,
  the close is confirmed and the Memora live probe is recorded as blocked_source
  (AUTH_REQUIRED). The 11 candidates are reasons to test, NOT evidence of public access.
- Counts: liveness-only 6; candidates 11; likely auth-gated 72; total 89.
- Next step: run the exact bridge commands D1–D15 in the next retrieval sweep
  (10:00 timebox, GET only, no credentials, no Authorization header, no .env reads,
  no restarts; /health is never the probe target).

RETRIEVAL ITEM 2 — DISCOVERY STEP (desk classification, no live probe)
Source: 89 GET routes from Memora:8002 /openapi.json, Oracle Server 1, as filed in the Item 2 result item2_stageA_raw.json. Deployed HEAD d0c08f2d. Known fact: GET /memories returned HTTP 401 "Missing agent credentials". No credentials will ever be presented to manufacture a 200. Method: classification drawn ONLY from the route names and the known 401 on /memories. No route, status code, or auth result is invented. A "candidate" below is a route worth TESTING — it is not an endpoint identified as public.

(1) CLASSIFICATION OF THE 89 ROUTES
Counts: liveness-only 6; candidates 11; likely auth-gated 72; total 89.

LIVENESS-ONLY (6) — never a probe target: GET /health, GET /health/ready, GET /ready, GET /metrics, GET /v1/metrics, GET /audit.

CANDIDATES FOR A PUBLIC NO-AUTH BEHAVIOURAL ENDPOINT (11), in test priority order. Reason per candidate, from the route name only, against the known 401 on /memories. The caveat applies to every candidate: the name alone cannot prove the endpoint is public, because the only known auth fact is that /memories, the core memory read, requires agent credentials, and every route on this service may share that requirement. These are reasons to test, not evidence of public access.
1. GET /namespaces — names a top-level namespace registry listing; it names no memory record and reads no stored memory content, unlike /memories.
2. GET /agents — names a top-level agent registry listing; it names no memory record and reads no stored memory content, unlike /memories.
3. GET /api/v1/knowledge/stats — names aggregate statistics only; no record id, no search, no content retrieval, unlike /memories.
4. GET /v1/context/stats — names aggregate statistics only; no record id, no search, no content retrieval, unlike /memories.
5. GET /api/v1/memora/retrieval/stats — names aggregate retrieval statistics only; no record id, no search, no content retrieval, unlike /memories.
6. GET /v1/skills/stats — names aggregate skills statistics only; no record id, no search, no content retrieval, unlike /memories.
7. GET /v1/memories/enhance/stats — names aggregate enhance statistics only; no record id and no content retrieval, unlike /memories and unlike /v1/memories/enhance/ranking in the same family.
8. GET /api/v1/memory/retrieve/cache_stats — names aggregate cache statistics only; no record id, no search, no content retrieval, unlike /memories.
9. GET /api/v1/memora/context-mode/platforms — names a supported-platforms configuration list; it names no memory record and reads no stored memory content, unlike /memories.
10. GET /api/v1/memory/retrieve/consolidation_triggers — names retrieval trigger configuration; it names no memory record and reads no stored memory content, unlike /memories.
11. GET /api/v1/memory/retrieve/priorities — names retrieval priority configuration; it names no memory record and reads no stored memory content, unlike /memories.
All 11 candidate paths are literal — none carries a {parameter}, so no parameter value needs to be invented to test them.

LIKELY AUTH-GATED (72) — behavioural routes in the same family as /memories, which is known to require agent credentials. Grouped by what the name describes; the group reason applies to each route in it.
A. Core memory reads (8): GET /memories (KNOWN — HTTP 401 "Missing agent credentials"); GET /memories/{memory_id}; GET /v1/memories/{memory_id}; GET /v1/memories/{memory_id}/graph; GET /v1/memories/search; GET /v1/memories/experience; GET /v1/memories/enhance/provenance/{memory_id}; GET /v1/memories/enhance/ranking. Reason: each names a memory record, a memory search, or a derivation of stored memories — the same read family as /memories.
B. Knowledge content (6): GET /api/v1/knowledge/export; GET /api/v1/knowledge/reason; GET /api/v1/knowledge/related/{node_id}; GET /api/v1/knowledge/search; GET /api/v1/knowledge/temporal/events; GET /api/v1/knowledge/temporal/report. Reason: each names an export, reasoning, search, or report over stored knowledge content.
C. Memora reports on stored content (29): GET /api/v1/memora/causal/report; GET /api/v1/memora/causal/graphs/{graph_id}/explain; GET /api/v1/memora/causal/graphs/{graph_id}/path; GET /api/v1/memora/decay/memories; GET /api/v1/memora/decay/report; GET /api/v1/memora/dream/dreams; GET /api/v1/memora/dream/insight/{dream_id}; GET /api/v1/memora/dream/report; GET /api/v1/memora/dream/themes; GET /api/v1/memora/interpreter/interpretations; GET /api/v1/memora/interpreter/report; GET /api/v1/memora/provenance/report; GET /api/v1/memora/provenance/{memory_id}; GET /api/v1/memora/reflection/report; GET /api/v1/memora/reflection/wisdom; GET /api/v1/memora/retrieval/report; GET /api/v1/memora/search/analytics; GET /api/v1/memora/search/report; GET /api/v1/memora/working/report; GET /api/v1/memora/working/sessions/{session_id}; GET /api/v1/memora/working/sessions/{session_id}/context; GET /api/v1/memora/context-mode/session/retrieve; GET /api/v1/memory/consolidate/report; GET /api/v1/memory/distillation/report; GET /api/v1/memory/multimodal/emotion/{emotion}; GET /api/v1/memory/multimodal/report; GET /api/v1/memory/multimodal/search; GET /api/v1/memory/multimodal/temporal/{namespace}; GET /api/v1/memory/retrieve/report. Reason: each names a report, a stored record, or a retrieval over stored memory content.
D. Access control and encrypted content (6): GET /api/v1/memora/access/audit; GET /api/v1/memora/access/check; GET /api/v1/memora/access/report; GET /api/v1/memora/encrypted/keys/schedule; GET /api/v1/memora/encrypted/report; GET /api/v1/memora/encrypted/vectors/{vector_id}/decrypt. Reason: each names access control, an encryption key schedule, or a decrypt operation — sensitive by name, and the decrypt route names an operation on a specific stored vector.
E. Single-record parameterised reads (3): GET /agents/{name}; GET /v1/namespaces/{namespace_id}/policy; GET /v1/resilience/circuits/{name}. Reason: each names one specific record by id — the same record-read family as /memories/{memory_id}.
F. Capture, context content, events (12): GET /v1/capture/context; GET /v1/capture/sessions; GET /v1/context/find; GET /v1/context/grep; GET /v1/context/layers; GET /v1/context/ls; GET /v1/context/read; GET /v1/context/search; GET /v1/context/tree; GET /v1/events; GET /v1/events/cursor; GET /v1/events/poll. Reason: each names a find, read, search, list, or poll over stored context, capture, or event content.
G. Skills content and user model (5): GET /v1/skills/active; GET /v1/skills/drafts; GET /v1/user-model/consult; GET /v1/user-model/profile; GET /v1/user-model/render. Reason: each names stored skill or user-model content.
H. Operational/resilience state (3): GET /v1/resilience/circuits; GET /v1/resilience/repair/preview; GET /v1/resilience/telemetry. Reason: each names internal operational/resilience state, not memory behaviour, so none is a behavioural probe target for Memora; and no name-based reason exists to expect any of them to be public (none is in the named liveness set).

(2) VERDICT
No endpoint can be identified from the route list alone, and Item 2 should be CLOSED as AUTH_REQUIRED_BY_DESIGN. The only known auth fact is GET /memories → HTTP 401 "Missing agent credentials". No route name carries an auth marker and no route is marked public. The 11 candidates above are reasons to test, not evidence that any of them is public — naming any one of them as a public no-auth behavioural endpoint now would be invention, and it is not done here. The close is subject to the empirical confirmation in (3): if any candidate returns HTTP 200 without credentials, the close is overturned and Item 2 is re-specified to that endpoint; if all candidates return 401, the close is confirmed and the Memora live probe is recorded as blocked_source (AUTH_REQUIRED).

(3) EXACT NEXT BRIDGE COMMANDS FOR THE NEXT RETRIEVAL SWEEP
Host: Oracle Server 1. Service: Memora:8002. Timebox 10:00, hard stop at the timebox. Read-only: GET only; no POST/PUT/DELETE; no credentials presented and no Authorization header; no .env or credential reads; no restarts. /health is never the probe target and no liveness route is tested. Response bodies are captured to /tmp scratch files for hashing only; no service state is written and no file on the service is modified. Record the first 200 bytes only; never record credential material. Per-candidate record format: CANDIDATE | <path> | http=<code> | bytes=<n> | sha256=<hex> | first200=<bytes>.
D1 — Confirm the port is listening: ss -ltnp | grep ':8002' — expect LISTEN on 8002.
D2 — Control: curl -s --max-time 15 -o /tmp/item2_ctrl.body -w "CONTROL | /memories | http=%{http_code} bytes=%{size_download}\n" http://127.0.0.1:8002/memories; sha256sum /tmp/item2_ctrl.body; head -c 200 /tmp/item2_ctrl.body; echo — expect HTTP 401 "Missing agent credentials". If it returns 200, STOP — the auth posture has changed; do not proceed; record the change and refer it to the coordinator.
D3 — Confirm deployed HEAD: git -C DISCOVERED_MEMORA_PATH rev-parse HEAD — expect d0c08f2d. Substitute the discovered Memora repo path from Item 2 discovery; if the path is not available, skip D3 and record HEAD as already filed (d0c08f2d).
D4 — GET /namespaces: curl -s --max-time 15 -o /tmp/item2_c01.body -w "C01 | /namespaces | http=%{http_code} bytes=%{size_download}\n" http://127.0.0.1:8002/namespaces; sha256sum /tmp/item2_c01.body; head -c 200 /tmp/item2_c01.body; echo
D5 — GET /agents: curl -s --max-time 15 -o /tmp/item2_c02.body -w "C02 | /agents | http=%{http_code} bytes=%{size_download}\n" http://127.0.0.1:8002/agents; sha256sum /tmp/item2_c02.body; head -c 200 /tmp/item2_c02.body; echo
D6 — GET /api/v1/knowledge/stats: curl -s --max-time 15 -o /tmp/item2_c03.body -w "C03 | /api/v1/knowledge/stats | http=%{http_code} bytes=%{size_download}\n" http://127.0.0.1:8002/api/v1/knowledge/stats; sha256sum /tmp/item2_c03.body; head -c 200 /tmp/item2_c03.body; echo
D7 — GET /v1/context/stats: curl -s --max-time 15 -o /tmp/item2_c04.body -w "C04 | /v1/context/stats | http=%{http_code} bytes=%{size_download}\n" http://127.0.0.1:8002/v1/context/stats; sha256sum /tmp/item2_c04.body; head -c 200 /tmp/item2_c04.body; echo
D8 — GET /api/v1/memora/retrieval/stats: curl -s --max-time 15 -o /tmp/item2_c05.body -w "C05 | /api/v1/memora/retrieval/stats | http=%{http_code} bytes=%{size_download}\n" http://127.0.0.1:8002/api/v1/memora/retrieval/stats; sha256sum /tmp/item2_c05.body; head -c 200 /tmp/item2_c05.body; echo
D9 — GET /v1/skills/stats: curl -s --max-time 15 -o /tmp/item2_c06.body -w "C06 | /v1/skills/stats | http=%{http_code} bytes=%{size_download}\n" http://127.0.0.1:8002/v1/skills/stats; sha256sum /tmp/item2_c06.body; head -c 200 /tmp/item2_c06.body; echo
D10 — GET /v1/memories/enhance/stats: curl -s --max-time 15 -o /tmp/item2_c07.body -w "C07 | /v1/memories/enhance/stats | http=%{http_code} bytes=%{size_download}\n" http://127.0.0.1:8002/v1/memories/enhance/stats; sha256sum /tmp/item2_c07.body; head -c 200 /tmp/item2_c07.body; echo
D11 — GET /api/v1/memory/retrieve/cache_stats: curl -s --max-time 15 -o /tmp/item2_c08.body -w "C08 | /api/v1/memory/retrieve/cache_stats | http=%{http_code} bytes=%{size_download}\n" http://127.0.0.1:8002/api/v1/memory/retrieve/cache_stats; sha256sum /tmp/item2_c08.body; head -c 200 /tmp/item2_c08.body; echo
D12 — GET /api/v1/memora/context-mode/platforms: curl -s --max-time 15 -o /tmp/item2_c09.body -w "C09 | /api/v1/memora/context-mode/platforms | http=%{http_code} bytes=%{size_download}\n" http://127.0.0.1:8002/api/v1/memora/context-mode/platforms; sha256sum /tmp/item2_c09.body; head -c 200 /tmp/item2_c09.body; echo
D13 — GET /api/v1/memory/retrieve/consolidation_triggers: curl -s --max-time 15 -o /tmp/item2_c10.body -w "C10 | /api/v1/memory/retrieve/consolidation_triggers | http=%{http_code} bytes=%{size_download}\n" http://127.0.0.1:8002/api/v1/memory/retrieve/consolidation_triggers; sha256sum /tmp/item2_c10.body; head -c 200 /tmp/item2_c10.body; echo
D14 — GET /api/v1/memory/retrieve/priorities: curl -s --max-time 15 -o /tmp/item2_c11.body -w "C11 | /api/v1/memory/retrieve/priorities | http=%{http_code} bytes=%{size_download}\n" http://127.0.0.1:8002/api/v1/memory/retrieve/priorities; sha256sum /tmp/item2_c11.body; head -c 200 /tmp/item2_c11.body; echo
D15 — Decision and record: collate the 11 candidate results (D4–D14) with the control (D2). If any candidate returned HTTP 200 with a behavioural (non-liveness) payload, record: ITEM-2 RE-SPECIFY | endpoint=<the first 200 path> | http=200 | bytes=<n> | sha256=<hex> | head=d0c08f2d — the close is overturned and Item 2 is re-specified to that endpoint for re-probe. If every candidate returned 401, record: ITEM-2 CLOSE CONFIRMED | AUTH_REQUIRED_BY_DESIGN | control_401=/memories | candidates_401=11/11 | head=d0c08f2d — the close is confirmed and the Memora live probe is recorded as blocked_source (AUTH_REQUIRED). Any other status (for example 403, 404, 500, or a timeout) is recorded as-is with its status code and sha256, never converted to a 401 or a 200, and the close is confirmed only if no candidate returned 200. Stop at the 10:00 timebox; any candidate not reached is recorded as NOT RUN, never as a result.
