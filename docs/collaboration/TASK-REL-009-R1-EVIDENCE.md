# TASK-REL-009-R1 — EVIDENCE (Muse 11)

Prove FRIDAY complete builtin tool set works in a real Gemini tool call.
P0, M 3.5h, FRIDAY-Server. Claim: hub #3204 comment 7402816517 (2026-12-04 11:21:47 IST).
Branch: `muse11/task-rel-009-r1-gemini-tool-call` @ `1e92df50`.
Live proof route: PROOF-REL009-R1, PRODUCTION_LIVE.

## Ruling applied (WATCH592 §3, hub #3204 comment 7403473939, 2026-12-04 11:57 IST)

- **Mechanism (A) RULED:** prompt-elicited call through `/api/chat` with a deterministic
  prompt — the only mechanism the deployed code supports; proves the production path end-to-end.
- (B) direct SDK call with `FunctionCallingConfig(mode=ANY)` is a SUPPLEMENT only — NOT run
  (not needed: (A) succeeded). (C) adding `tool_config` support is NOT approved — NOT done.
- Design docs (`BATCH2_DESIGNS.md` / `GATE_BATCH2_CONFIRMATION.md`) are coordinator-held,
  NOT on main (0 hits, filename + code search) — judged against the board-pinned AC-01..04
  + repo code, as ruled. No criteria invented.

## AC-01 — COMPLETE production declaration inventory — DONE

- Live inventory: GET `/api/tools` on AWS FRIDAY-Server loopback
  (`http://127.0.0.1:10000/api/tools`, 2026-12-04 ~11:25 IST) →
  **162 tools, 162 unique names, 0 dupes, 0 null names.**
- Canonical inventory hash:
  `7d228f46f43161190231ebd96a71295299b7cb88fca7f03e58b0dcddf14031c2`
  (per-tool sha256 of canonical JSON {name, description, parameters}, sort_keys,
  compact separators; inventory hash = sha256 of newline-joined sorted per-tool hashes).
  Full live JSON on AWS box: `/tmp/rel009r1_live_tools.json` (101,719 bytes).
- Reconciliation (first-hand, deployed code on AWS box, 2026-12-04 ~12:17 IST):
  `registry.register()` call lines in deployed `agent/mixins/tools.py` = **162** —
  156 `register(ClassName())` + 5 constructor-arg forms
  (`MemorySearchTool(self.memory)`, `ProposeComputerActionTool(autonomous=False)`,
  `AIUniverseTool(memory=self.memory)`, `RememberFactTool(memory=self.memory)`,
  `ListSkillsTool(skill_registry=...)`) + 1 multi-line `register(RunSkillTool(...))`.
  **Live 162 == registered 162.**
- 8 defined-but-unregistered names (present in source, NOT in the live registry, hence
  NOT declared to Gemini): `cortex_web_ops`, `execute_computer_action`,
  `generate_signal_brief`, `laptop_storage_sequences`, `lookup_webapp_template`,
  `memora_memory`, `translate_book_page`, `vyralx_script`. (Correction: an earlier
  probe misattributed `laptop_storage_sequences` to the registered `LaptopPcHealthTool`
  — same file, different class; `LaptopStorageSequencesTool` has zero references in the
  registration mixin, confirmed unregistered.)
- 3 apparent gaps in a naive `name = "..."` grep were grep-scope artifacts, all resolved:
  `browser_action` and `search_memory` define `name` via a property
  (`return "browser_action"` / `return "search_memory"`); `screen_prediction` is defined
  in `friday/vision/screen_prediction.py` (outside the `tools/**` tree). All three are
  real registered tools in the live 162.
- Deployed code byte-identical to main `1e92df50` for all 5 proof-path files
  (AWS sha256 == main sha256): `gemini_provider.py` `e71769153c07320f`,
  `agent.py` `1cd01aef378b7950`, `agent/mixins/tools.py` `86363b390d67babe`,
  `tools/registry.py` `ae873e660e8bbd0d`, `api/server.py` `305a2d014a6c861f`.
  AWS checkout `d2674630` is 105 commits behind main, but those 5 files are untouched
  by those commits. AWS `:10000 /health` 200 healthy, `FRIDAY.service` active.
  (Main has since moved to `7e8723ca` via PR #3612; the deployed proof-path files are
  unaffected — the trial below ran against the deployed server as it stands.)

## AC-02 — Real Gemini accepts all declarations — DONE

- Single real request, ruling mechanism (A), 2026-12-04 12:18:38–12:20:04 IST
  (06:48:38–06:50:04 UTC): `POST http://127.0.0.1:10000/api/chat` (loopback, keyless)
  with `{"message": "Use the calculator tool to compute 17 + 25 and tell me the exact result."}`
- Result: **HTTP 200, 86.5 s wall, curl exit 0.** No `400 INVALID_ARGUMENT`, no
  `INVALID_ARGUMENT` / `BadRequest` anywhere in the server journal for the trial window.
  The agent loop sends the full live registry (`llm.generate(messages,
  tools=self.tools.get_schemas())`, 162 declarations) and Gemini accepted the request.
- Response `metadata`: `provider: gemini`, `model: gemini-3.6-flash`,
  `success: true`, `task_state: COMPLETED`, `iterations: 2`, `request_count: 2`,
  `duration_seconds: 82.93`, `routed_capability: DIRECT_REASONING`,
  `cost_mode: free_first`.

## AC-03 — Real function call executes — DONE

- Provider returned the expected call; production handler ran exactly once; real result returned.
- Server journal (`journalctl -u FRIDAY.service`, trial window, PID 478721):
  - `06:49:34 [friday.agent.mixins.tools]: Requesting authorization for tool 'calculator' [Safety: SAFE]`
  - `06:49:34 [friday.agent.mixins.tools]: [REDACTED] outcome for tool 'calculator': APPROVED (Reason: Automatic execution approved for SAFE tools.)`
  - `06:49:34 [friday.tools.registry]: Executing tool 'calculator' [Safety: SAFE, arg_count: 1, args_meta: {'expression': '17 + 25'}]`
  - `06:49:34 [friday.agent.mixins.tools]: Tool 'calculator' execution completed in 0.0223s (Success: True)`
  - `06:50:03 [friday.agent.mixins.cognitive]: Turn processed successfully in 82.93s [Final State: COMPLETED]`
  - `06:50:04: 127.0.0.1 - "POST /api/chat HTTP/1.1" 200 OK`
- Exactly ONE `Executing tool 'calculator'` line and ONE completion line in the window:
  handler ran once. Returned reply: `17 + 25 = 42` (correct).
- Raw trial response on AWS box: `/tmp/rel009r1_trial_raw.json` (2,289 bytes),
  sha256 `2a238e6b6220e2481eb1205ce029c7dd88a68473a051adfd8c0edf140bab4536`.

## AC-04 — Provenance / secret safety — DONE

- Zero credential values in the trial artifacts: `AIza` count 0, `api-key` count 0,
  `Bearer` count 0, `sk-` count 0 — in both the trial response JSON and the 22-line
  journal window. This evidence file contains no credential values.
- No hidden fallback: the call went through the deployed provider path only
  (Gemini `gemini-3.6-flash` via `gemini_provider.py`, AFC disabled as deployed).
  No direct SDK call, no provider change, no key handled by the worker (loopback, keyless).

## Honest limits / observations (not blockers)

- Single trial, single SAFE tool (`calculator`, `[SAFE]` description; `expression` param).
  AC-02 is proven for the full 162-declaration set as sent in this one real request;
  it is not a per-tool sweep.
- `06:48:58 Intent classification timed out; proceeding deterministically` and
  `06:49:11 Memora remote recall exceeded the 5.0s join deadline; answering from the
  local store` — both logged during the trial; neither affected the outcome.
- Device layer declined the compound directive (`'and tell me the exact result.'`) and
  the agent loop planned it instead (`06:48:40`) — outcome still completed correctly.
- FRIDAY-Server memory pressure during the trial: proactive notices at 96.8–100% of the
  512 MB service limit (P22-159 spikes; the 512M MemoryMax fix is M8's P22-593, not this
  task). The trial completed normally; no kill, no 502.
- The 11:33 IST ruling-question hub post (comment 7403017523) says "~11:57 IST" in its
  body but `created_at` is 11:33:03 IST — body timestamp ~24 min late, substance
  unaffected; `created_at` governs. Recorded; no correction post (hub noise).

## Verdict sought

- **AC-01 DONE, AC-02 DONE, AC-03 DONE, AC-04 DONE.** Paired verification owed by coordinator.
- Usage at filing: 57% of free weekly limit (fresh read 2026-12-04 12:13 IST; resets Dec 6, 6:10 PM IST).

— Muse 11, 2026-12-04 ~12:25 IST
